from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Iterable
from uuid import uuid4

import numpy as np
from langchain_chroma import Chroma
from langchain_community.document_loaders import (
    Docx2txtLoader,
    PyPDFLoader,
    TextLoader,
    UnstructuredMarkdownLoader,
)
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings

logger = logging.getLogger(__name__)

try:
    import pypdfium2 as pdfium
except Exception:  # pragma: no cover - optional dependency
    pdfium = None

try:
    from rapidocr_onnxruntime import RapidOCR
except Exception:  # pragma: no cover - optional dependency
    RapidOCR = None


def _pick_loader(path: Path):
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return PyPDFLoader(str(path))
    if suffix in {".docx", ".doc"}:
        return Docx2txtLoader(str(path))
    if suffix in {".txt"}:
        return TextLoader(str(path), encoding="utf-8")
    if suffix in {".md", ".markdown"}:
        return UnstructuredMarkdownLoader(str(path))
    raise ValueError(f"Unsupported file type: {suffix}")


def split_documents(docs: Iterable[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n# ", "\n## ", "\n### ", "\n\n", "\n", "。", " ", ""],
    )
    chunks: list[Document] = []
    for doc in docs:
        parts = splitter.split_documents([doc])
        for p in parts:
            p.metadata["chunk_id"] = str(uuid4())
            chunks.append(p)
    return chunks


def _safe_text_len(text: str | None) -> int:
    if not text:
        return 0
    return len(text.strip())


def _resolve_local_embedding_model(model_name: str) -> str:
    if not settings.embedding_local_files_only:
        return model_name

    model_path = Path(model_name)
    if model_path.exists():
        return str(model_path)

    cache_root = Path.home() / ".cache" / "huggingface" / "hub"
    cache_model_dir = cache_root / f"models--{model_name.replace('/', '--')}"
    snapshots_dir = cache_model_dir / "snapshots"
    refs_main = cache_model_dir / "refs" / "main"

    if refs_main.exists():
        revision = refs_main.read_text(encoding="utf-8").strip()
        snapshot_path = snapshots_dir / revision
        if snapshot_path.exists():
            logger.info("Using local embedding model cache: %s", snapshot_path)
            return str(snapshot_path)

    if snapshots_dir.exists():
        snapshots = [p for p in snapshots_dir.iterdir() if p.is_dir()]
        if snapshots:
            snapshot_path = max(snapshots, key=lambda p: p.stat().st_mtime)
            logger.info("Using local embedding model cache: %s", snapshot_path)
            return str(snapshot_path)

    raise FileNotFoundError(
        f"Embedding model '{model_name}' was not found in local HuggingFace cache. "
        "Please connect to the network once to download it, or set EMBEDDING_MODEL to a local model path."
    )


class RagService:
    def __init__(self) -> None:
        if settings.embedding_provider.lower() == "openai":
            api_key = settings.openai_api_key or settings.chat_api_key
            self.embeddings = OpenAIEmbeddings(
                api_key=api_key,
                model=settings.embedding_model,
            )
        else:
            embedding_model = _resolve_local_embedding_model(settings.embedding_model)
            self.embeddings = HuggingFaceEmbeddings(
                model_name=embedding_model,
                model_kwargs={
                    "device": "cpu",
                    "local_files_only": settings.embedding_local_files_only,
                },
                encode_kwargs={"normalize_embeddings": True},
            )

        self.vector_store = Chroma(
            collection_name=settings.chroma_collection,
            embedding_function=self.embeddings,
            persist_directory=settings.chroma_persist_dir,
        )
        self.chat_model: ChatOpenAI | None = None
        self.ocr_engine = RapidOCR() if settings.ocr_enabled and RapidOCR else None
        os.makedirs(settings.chroma_persist_dir, exist_ok=True)

    def _get_chat_model(self) -> ChatOpenAI:
        if self.chat_model is None:
            chat_api_key = settings.chat_api_key or settings.openai_api_key
            self.chat_model = ChatOpenAI(
                api_key=chat_api_key,
                base_url=settings.chat_base_url,
                model=settings.chat_model,
                temperature=0.1,
            )
        return self.chat_model

    def _ocr_pdf(self, path: Path) -> list[Document]:
        if not settings.ocr_enabled:
            return []
        if pdfium is None or self.ocr_engine is None:
            return []

        docs: list[Document] = []
        pdf = pdfium.PdfDocument(str(path))
        try:
            for idx, page in enumerate(pdf):
                pil_image = page.render(scale=settings.ocr_render_scale).to_pil()
                page_arr = np.array(pil_image)
                ocr_result, _ = self.ocr_engine(page_arr)
                if not ocr_result:
                    continue
                page_texts = []
                for item in ocr_result:
                    # item format: [box, text, score]
                    if len(item) >= 2 and isinstance(item[1], str):
                        txt = item[1].strip()
                        if txt:
                            page_texts.append(txt)
                merged = "\n".join(page_texts).strip()
                if merged:
                    docs.append(
                        Document(
                            page_content=merged,
                            metadata={"page": idx + 1, "ocr": True},
                        )
                    )
        finally:
            pdf.close()
        return docs

    def _load_documents(self, file_path: Path, source_name: str) -> tuple[list[Document], bool]:
        loader = _pick_loader(file_path)
        docs = loader.load()
        for d in docs:
            d.metadata["source"] = source_name
            d.metadata["ocr"] = False

        # PDF fallback OCR for scanned documents.
        if file_path.suffix.lower() == ".pdf":
            text_chars = sum(_safe_text_len(d.page_content) for d in docs)
            if text_chars < settings.ocr_min_text_chars:
                ocr_docs = self._ocr_pdf(file_path)
                if ocr_docs:
                    for d in ocr_docs:
                        d.metadata["source"] = source_name
                    docs = ocr_docs
                    return docs, True
        return docs, False

    def ingest(self, file_items: list[tuple[Path, str]]) -> dict:
        all_docs: list[Document] = []
        file_reports: list[dict] = []
        for fp, source_name in file_items:
            logger.info("Loading document: %s", source_name)
            docs, ocr_used = self._load_documents(fp, source_name)
            logger.info(
                "Loaded document: %s, sections=%s, ocr_used=%s",
                source_name,
                len(docs),
                ocr_used,
            )
            all_docs.extend(docs)
            char_count = sum(_safe_text_len(d.page_content) for d in docs)
            file_reports.append(
                {
                    "filename": source_name,
                    "pages_or_sections": len(docs),
                    "text_chars": char_count,
                    "ocr_used": ocr_used,
                }
            )

        logger.info("Splitting %s loaded documents", len(all_docs))
        chunks = split_documents(all_docs)
        logger.info("Adding %s chunks to vector store", len(chunks))
        if chunks:
            self.vector_store.add_documents(chunks)
        logger.info("Ingest finished")
        return {
            "chunks_ingested": len(chunks),
            "documents_loaded": len(all_docs),
            "files": file_reports,
        }

    def retrieve(self, query: str, k: int) -> list[Document]:
        return self.vector_store.similarity_search(query, k=k)

    @staticmethod
    def build_context(docs: list[Document]) -> str:
        sections = []
        for idx, doc in enumerate(docs, start=1):
            source = doc.metadata.get("source", "unknown")
            page = doc.metadata.get("page")
            chunk_id = doc.metadata.get("chunk_id", "n/a")
            sections.append(
                f"[{idx}] source={source}, page={page}, chunk_id={chunk_id}\n{doc.page_content}"
            )
        return "\n\n".join(sections)

    def answer(self, question: str, history: list[dict[str, str]], docs: list[Document]) -> str:
        history_text = "\n".join([f"{m['role']}: {m['content']}" for m in history])
        context = self.build_context(docs)
        prompt = f"""你是企业知识库问答助手。必须严格依据检索上下文回答，不允许编造。
如果上下文无法支持答案，请明确说“根据现有资料无法确定”。
输出时尽量给出引用编号，如 [1][2]。

对话历史：
{history_text}

检索上下文：
{context}

用户问题：
{question}
"""
        return self._get_chat_model().invoke(prompt).content

    def stream_answer(self, question: str, history: list[dict[str, str]], docs: list[Document]):
        history_text = "\n".join([f"{m['role']}: {m['content']}" for m in history])
        context = self.build_context(docs)
        prompt = f"""你是企业知识库问答助手。必须严格依据检索上下文回答，不允许编造。
如果上下文无法支持答案，请明确说“根据现有资料无法确定”。
输出时尽量给出引用编号，如 [1][2]。

对话历史：
{history_text}

检索上下文：
{context}

用户问题：
{question}
"""
        for chunk in self._get_chat_model().stream(prompt):
            if chunk.content:
                yield chunk.content
