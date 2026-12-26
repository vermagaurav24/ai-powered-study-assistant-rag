from fastapi import UploadFile
from uuid import UUID

from app.core.exceptions import AppException
from app.features.documents.extractors.factory import (
    ExtractorFactory,
)
from app.features.documents.model import Document, DocumentStatus
from app.features.documents.repository import (
    DocumentRepository,
)
from app.features.documents.storage import (
    LocalFileStorage,
)
from app.features.documents.chunking.service import (
    ChunkingService,
)
from app.features.retrieval.embeddings import (
    EmbeddingService,
)
from app.features.retrieval.qdrant import (
    QdrantService,
)
from app.features.documents.ocr.detector import (
    OCRDetector,
)
from app.features.documents.ocr.service import (
    OCRService,
)
from app.core.redis import RedisService
# from app.features.retrieval.cache import (
#     RetrievalCache,
# )



ALLOWED_TYPES = {
    "application/pdf": ".pdf",
    "text/plain": ".txt",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": ".pptx",
}


MAX_FILE_SIZE = 20 * 1024 * 1024


class DocumentService:

    def __init__(
        self,
        repository: DocumentRepository,
        storage: LocalFileStorage,
        embedding_service: EmbeddingService,
        qdrant_service: QdrantService,
        chunking_service: ChunkingService,
    ):
        self.repository = repository
        self.storage = storage
        self.embedding_service = embedding_service
        self.qdrant_service = qdrant_service
        self.chunking_service = chunking_service

        self.ocr_service = OCRService()
        self.ocr_detector = OCRDetector()

    async def upload(
        self,
        file: UploadFile,
        file_bytes: bytes,
        filename: str,
        owner_id: str,
        subject: str | None = None,
        chapter: str | None = None,
        author: str | None = None,
        tags: list[str] | None = None,
    ) -> Document:

        await self.qdrant_service.ensure_collection()

        extension = ALLOWED_TYPES[
            file.content_type
        ]

        content = file_bytes

        storage_filename = await self.storage.save(
            file_bytes,
            extension,
        )

        file_path = self.storage.get_path(
            storage_filename
        )

        extractor = ExtractorFactory.create(
            file_path
        )

        extracted_document  = await extractor.extract(
            file_path
        )

        if not extracted_document :
            raise AppException(
                "No text could be extracted from the document.",
                status_code=422,
            )

        document = Document(
            owner_id=owner_id,
            original_filename=file.filename or "unknown",
            storage_filename=storage_filename,
            mime_type=file.content_type,
            file_size=len(content),
            subject=subject,
            chapter=chapter,
            author=author,
            tags=tags,
            status=DocumentStatus.UPLOADED,
            processing_error=None,
        )

        document = await self.repository.create(
            document
        )

        return document


    async def get_document(
        self,
        document_id: UUID,
        user_id: UUID,
    ) -> Document | None:

        return await self.repository.get_by_id(
            document_id=document_id,
            user_id=user_id,
        )


    async def list_documents(
        self,
        user_id: UUID,
    ) -> list[Document]:

        return await self.repository.get_all_by_user(
            user_id=user_id,
        )


    async def delete_document(
        self,
        document_id: UUID,
        user_id: UUID,
    ) -> bool:

        document = await self.repository.get_by_id(
            document_id=document_id,
            user_id=user_id,
        )

        if document is None:
            return False

        await self.qdrant_service.ensure_collection()

        await self.qdrant_service.delete_document(
            document_id=str(document.id),
            owner_id=str(document.owner_id),
        )

        
        await self.storage.delete(
            document.storage_filename
        )

        await self.repository.delete(
            document
        )

        return True

        # chunks = (
        #     self.chunking_service.chunk_document(
        #         document_id=document.id,
        #         extracted_document=extracted_document,
        #     )
        # )

        # if not chunks:
        #     raise AppException(
        #         "No chunks were created.",
        #         status_code=422,
        #     )

        # texts = [
        #     chunk.text
        #     for chunk in chunks
        # ]

        # vectors = (
        #     self.embedding_service.embed_documents(
        #         texts
        #     )
        # )


        # await self.qdrant_service.upsert_chunks(
        #     chunks=chunks,
        #     vectors=vectors,
        # )

        # return len(chunks)

