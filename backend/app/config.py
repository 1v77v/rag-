from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    chat_api_key: str = Field(default="", alias="CHAT_API_KEY")
    chat_base_url: str | None = Field(default=None, alias="CHAT_BASE_URL")
    chat_model: str = Field(default="gpt-4o-mini", alias="CHAT_MODEL")
    embedding_provider: str = Field(default="local", alias="EMBEDDING_PROVIDER")
    embedding_model: str = Field(
        default="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        alias="EMBEDDING_MODEL",
    )
    embedding_local_files_only: bool = Field(default=True, alias="EMBEDDING_LOCAL_FILES_ONLY")
    chroma_persist_dir: str = Field(default="./data/chroma", alias="CHROMA_PERSIST_DIR")
    chroma_collection: str = Field(default="enterprise_kb", alias="CHROMA_COLLECTION")
    chunk_size: int = Field(default=1200, alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=200, alias="CHUNK_OVERLAP")
    max_context_chunks: int = Field(default=6, alias="MAX_CONTEXT_CHUNKS")
    allowed_origins: str = Field(default="*", alias="ALLOWED_ORIGINS")
    ocr_enabled: bool = Field(default=True, alias="OCR_ENABLED")
    ocr_min_text_chars: int = Field(default=80, alias="OCR_MIN_TEXT_CHARS")
    ocr_render_scale: float = Field(default=2.0, alias="OCR_RENDER_SCALE")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
