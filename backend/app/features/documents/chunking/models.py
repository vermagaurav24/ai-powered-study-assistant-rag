from uuid import UUID

from pydantic import BaseModel


class DocumentParentChunk(BaseModel):
    parent_id: UUID

    document_id: UUID
    owner_id: UUID

    filename: str

    parent_index: int
    page_number: int

    text: str

    subject: str | None = None
    chapter: str | None = None
    author: str | None = None
    tags: list[str] = []


class DocumentChunk(BaseModel):
    chunk_id: UUID
    parent_id: UUID

    document_id: UUID
    owner_id: UUID

    filename: str

    chunk_index: int
    page_number: int

    text: str
    token_count: int

    subject: str | None = None
    chapter: str | None = None
    author: str | None = None
    tags: list[str] = []