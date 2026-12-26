import asyncio
from uuid import UUID

from app.db.session import SyncSessionLocal
from app.features.documents.model import (
    Document,
    DocumentStatus,
)
from app.features.documents.storage import (
    LocalFileStorage,
)
from app.features.documents.extractors.factory import (
    ExtractorFactory,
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


def process_document_job(
    document_id: str,
) -> None:

    db = SyncSessionLocal()

    try:

        document = db.get(
            Document,
            UUID(document_id),
        )

        if document is None:
            raise ValueError(
                f"Document {document_id} not found."
            )

        # Start a new processing attempt
        document.status = (
            DocumentStatus.PROCESSING
        )

        # document.processing_attempts += 1
        document.processing_error = None
        # document.processing_status = "processing"

        db.commit()

        try:

            storage = LocalFileStorage(
                base_path="storage"
            )

            file_path = storage.get_path(
                document.storage_filename
            )

            if not file_path.exists():
                raise FileNotFoundError(
                    f"Document file not found: "
                    f"{file_path}"
                )

            extractor = ExtractorFactory.create(
                file_path
            )

            # PDFExtractor is async because
            # Vision processing is async.
            #
            # RQ worker itself is synchronous,
            # so run the async extraction here.
            extracted_document = asyncio.run(
                extractor.extract(
                    file_path
                )
            )

            if not extracted_document.pages:
                raise ValueError(
                    "No text extracted from document."
                )

            chunking_service = ChunkingService()

            parents, chunks = (
                chunking_service.chunk_document(
                    document_id=document.id,
                    owner_id=document.owner_id,
                    filename=document.original_filename,
                    extracted_document=(
                        extracted_document
                    ),
                    subject=document.subject,
                    chapter=document.chapter,
                    author=document.author,
                    tags=document.tags,
                )
            )

            if not parents:
                raise ValueError(
                    "No parent chunks generated."
                )

            if not chunks:
                raise ValueError(
                    "No child chunks generated."
                )

            embedding_service = (
                EmbeddingService()
            )

            texts = [
                chunk.text
                for chunk in chunks
            ]

            vectors = (
                embedding_service.embed_documents(
                    texts
                )
            )

            if not vectors:
                raise ValueError(
                    "No embeddings generated."
                )

            if len(vectors) != len(chunks):
                raise ValueError(
                    "Number of embeddings does not "
                    "match number of chunks."
                )

            qdrant_service = QdrantService()

            asyncio.run(
                qdrant_service.ensure_collection()
            )

            asyncio.run(
                qdrant_service.upsert_parents(
                    parents
                )
            )

            asyncio.run(
                qdrant_service.upsert_chunks(
                    chunks=chunks,
                    vectors=vectors,
                )
            )

            # Document processing completed successfully
            document.status = (
                DocumentStatus.INDEXED
            )

            # document.processing_status = (
            #     "completed"
            # )

            document.processing_error = None

            db.commit()

        except Exception as exc:

            # Document processing failed
            document.status = (
                DocumentStatus.FAILED
            )

            # document.processing_status = (
            #     "failed"
            # )

            document.processing_error = (
                str(exc)[:2000]
            )

            db.commit()

            raise

    finally:
        db.close()



# from uuid import UUID

# from app.features.documents.model import (
#     DocumentStatus,
# )
# from app.db.session import SyncSessionLocal

# from app.features.documents.model import Document
# from app.features.documents.repository import (
#     DocumentRepository,
# )
# from app.features.documents.storage import (
#     LocalFileStorage,
# )
# from app.features.documents.extractors.factory import (
#     ExtractorFactory,
# )
# from app.features.documents.chunking.service import (
#     ChunkingService,
# )
# from app.features.retrieval.embeddings import (
#     EmbeddingService,
# )
# from app.features.retrieval.qdrant import (
#     QdrantService,
# )


# def process_document_job(
#     document_id: str,
# ) -> None:

#     db = SyncSessionLocal()

#     try:
#         document = db.get(
#             Document,
#             UUID(document_id),
#         )

#         if document is None:
#             raise ValueError(
#                 f"Document {document_id} not found."
#             )

#         document.status = DocumentStatus.PROCESSING
#         document.processing_error = None
#         db.commit()

#         storage = LocalFileStorage(
#             base_path="storage"
#         )

#         file_path = storage.get_path(
#             document.storage_filename
#         )

#         extractor = ExtractorFactory.create(
#             file_path
#         )

#         extracted_document = extractor.extract(
#             file_path
#         )

#         if not extracted_document.pages:
#             raise ValueError(
#                 "No text extracted from document."
#             )

#         chunking_service = ChunkingService()

#         parents, chunks = (
#             chunking_service.chunk_document(
#                 document_id=document.id,
#                 owner_id=document.owner_id,
#                 extracted_document=extracted_document,
#                 subject=document.subject,
#                 chapter=document.chapter,
#                 author=document.author,
#                 tags=document.tags,
#             )
#         )

#         if not chunks:
#             raise ValueError(
#                 "No chunks generated."
#             )

#         embedding_service = (
#             EmbeddingService()
#         )

#         texts = [
#             chunk.text
#             for chunk in chunks
#         ]

#         vectors = (
#             embedding_service.embed_documents(
#                 texts
#             )
#         )

#         qdrant_service = QdrantService()

#         import asyncio

#         asyncio.run(
#             qdrant_service.ensure_collection()
#         )

#         asyncio.run(
#             qdrant_service.upsert_parents(
#                 parents
#             )
#         )

#         asyncio.run(
#             qdrant_service.upsert_chunks(
#                 chunks=chunks,
#                 vectors=vectors,
#             )
#         )

#         document.status = DocumentStatus.INDEXED

#         db.commit()

#     except Exception:

#         document = db.get(
#             Document,
#             UUID(document_id),
#         )

#         if document:
#             document.status = DocumentStatus.FAILED
#             db.commit()

#         raise

#     finally:
#         db.close()