from uuid import UUID
from enum import Enum

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.common.models.base import Base
from app.common.models.mixins import TimestampMixin, UUIDMixin

class DocumentStatus(str, Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    INDEXED = "indexed"
    FAILED = "failed"

class Document(
    Base,
    UUIDMixin,
    TimestampMixin,
):
    __tablename__ = "documents"

    owner_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    ocr_processed: Mapped[bool] = mapped_column(
        default=False,
        nullable=False,
    )

    original_filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    status: Mapped[DocumentStatus] = mapped_column(
        SAEnum(
            DocumentStatus,
            name="documentstatus",
            native_enum=False,
            length=30,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        default=DocumentStatus.UPLOADED,
        nullable=False,
        index=True,
    )

    processing_error: Mapped[str | None] = mapped_column(
        nullable=True,
    )

    storage_filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )

    mime_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    file_size: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    subject: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    chapter: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    author: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    tags: Mapped[list[str] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    # status: Mapped[str] = mapped_column(
    #     String(30),
    #     nullable=False,
    #     default="uploaded",
    # )

    