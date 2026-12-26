from uuid import UUID

from pydantic import BaseModel, Field


class RetrievalRequest(BaseModel):
    query: str = Field(
        min_length=1,
        max_length=2000,
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
    )

    document_id: UUID | None = None

    subject: str | None = None

    chapter: str | None = None

    author: str | None = None

    tags: list[str] = Field(
        default_factory=list,
    )

    score_threshold: float | None = Field(
        default=0.35,
        ge=0.0,
        le=1.0,
    )

class RetrievalResult(BaseModel):
    chunk_id: UUID
    parent_id: UUID

    document_id: UUID
    owner_id: UUID

    filename: str

    page_number: int
    chunk_index: int

    text: str

    score: float


class RetrievalResponse(BaseModel):
    query: str
    results: list[RetrievalResult]

