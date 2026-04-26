from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1)
    session_id: str = Field(..., min_length=1)
    top_k: int = Field(default=6, ge=1, le=20)


class SourceItem(BaseModel):
    source: str
    page: int | None = None
    chunk_id: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceItem]

