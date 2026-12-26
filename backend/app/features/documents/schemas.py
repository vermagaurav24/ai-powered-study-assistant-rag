from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field
from app.features.documents.model import DocumentStatus


class DocumentResponse(BaseModel):
    id: UUID
    owner_id: UUID
    original_filename: str
    mime_type: str
    file_size: int

    subject: str | None
    chapter: str | None
    author: str | None
    tags: list[str] | None

    # status: str

    status: DocumentStatus
    processing_error: str | None

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )

class DocumentMetadata(BaseModel):
    subject: str | None = Field(
        default=None,
        max_length=200,
    )

    chapter: str | None = Field(
        default=None,
        max_length=200,
    )

    author: str | None = Field(
        default=None,
        max_length=200,
    )

    tags: list[str] = Field(
        default_factory=list,
        max_length=20,
    )
