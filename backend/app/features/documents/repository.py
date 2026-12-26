from unittest import result

from sqlalchemy.ext.asyncio import AsyncSession

from app.features.documents.model import Document, DocumentStatus
from uuid import UUID

from sqlalchemy import select
from uuid import UUID


class DocumentRepository:

    def __init__(
        self,
        db: AsyncSession,
    ):
        self.db = db

    async def create(
        self,
        document: Document,
    ) -> Document:

        self.db.add(document)

        await self.db.commit()

        await self.db.refresh(document)

        return document

    async def update(
        self,
        document: Document,
    ) -> Document:

        await self.db.commit()

        await self.db.refresh(document)

        return document


    async def get_by_id(
        self,
        document_id: UUID,
        user_id: UUID,
    ) -> Document | None:

        result = await self.db.execute(
            select(Document).where(
                Document.id == document_id,
                Document.owner_id == user_id,
            )
        )

        return result.scalar_one_or_none()

    async def update_status(
        self,
        document_id: UUID,
        status: DocumentStatus,
        processing_error: str | None = None,
    ) -> Document | None:

        document = await self.get_by_id(
            document_id
        )

        if document is None:
            return None

        document.status = status
        document.processing_error = processing_error

        await self.db.commit()
        await self.db.refresh(document)

        return document


    async def get_all_by_user(
        self,
        user_id: UUID,
    ) -> list[Document]:

        result = await self.db.execute(
            select(Document)
            .where(
                Document.owner_id == user_id
            )
            .order_by(
                Document.created_at.desc()
            )
        )

        return list(result.scalars().all())


    async def delete(
        self,
        document: Document,
    ) -> None:

        await self.db.delete(document)
        await self.db.commit()