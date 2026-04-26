from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from app.config import settings
from app.models import ChatRequest, ChatResponse, SourceItem
from app.rag import RagService
from app.session_store import SessionStore

logger = logging.getLogger(__name__)

app = FastAPI(title="RAG Enterprise KB API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[x.strip() for x in settings.allowed_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

session_store = SessionStore()
rag_service: RagService | None = None


def get_rag_service() -> RagService:
    global rag_service
    if rag_service is None:
        rag_service = RagService()
    return rag_service


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
async def upload(files: list[UploadFile] = File(...)):
    temp_paths: list[Path] = []
    file_items: list[tuple[Path, str]] = []
    try:
        for file in files:
            suffix = Path(file.filename).suffix
            with NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                content = await file.read()
                tmp.write(content)
                temp_path = Path(tmp.name)
                temp_paths.append(temp_path)
                file_items.append((temp_path, file.filename))
        result = get_rag_service().ingest(file_items)
        if result.get("chunks_ingested", 0) == 0:
            result["warning"] = "未提取到可用文本，可能是扫描件/空文档/格式异常。"
        return result
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        for p in temp_paths:
            if p.exists():
                os.remove(p)


def _sources_from_docs(docs):
    seen = set()
    out = []
    for d in docs:
        item = SourceItem(
            source=str(d.metadata.get("source", "unknown")),
            page=d.metadata.get("page"),
            chunk_id=str(d.metadata.get("chunk_id", "n/a")),
        )
        key = (item.source, item.page, item.chunk_id)
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    history = session_store.get(req.session_id)
    top_k = min(req.top_k, settings.max_context_chunks)
    docs = get_rag_service().retrieve(req.question, k=top_k)
    answer = get_rag_service().answer(req.question, history, docs)

    session_store.append(req.session_id, "user", req.question)
    session_store.append(req.session_id, "assistant", answer)

    return ChatResponse(answer=answer, sources=_sources_from_docs(docs))


@app.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    history = session_store.get(req.session_id)
    top_k = min(req.top_k, settings.max_context_chunks)
    docs = get_rag_service().retrieve(req.question, k=top_k)
    sources = [s.model_dump() for s in _sources_from_docs(docs)]

    async def event_gen():
        full_answer = []
        try:
            yield f"event: sources\ndata: {json.dumps(sources, ensure_ascii=False)}\n\n"
            for token in get_rag_service().stream_answer(req.question, history, docs):
                full_answer.append(token)
                yield f"event: token\ndata: {json.dumps({'text': token}, ensure_ascii=False)}\n\n"

            answer = "".join(full_answer)
            session_store.append(req.session_id, "user", req.question)
            session_store.append(req.session_id, "assistant", answer)
            yield "event: done\ndata: {}\n\n"
        except Exception as exc:
            logger.exception("Streaming chat failed")
            payload = {"message": str(exc) or exc.__class__.__name__}
            yield f"event: error\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"

    return StreamingResponse(event_gen(), media_type="text/event-stream")
