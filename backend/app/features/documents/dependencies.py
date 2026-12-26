from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.dependencies import get_db
from app.features.documents.chunking.service import (
    ChunkingService,
)
from app.features.documents.repository import (
    DocumentRepository,
)
from app.features.documents.service import (
    DocumentService,
)
from app.features.documents.storage import (
    LocalFileStorage,
)
from app.features.retrieval.embeddings import (
    EmbeddingService,
)
from app.features.retrieval.qdrant import (
    QdrantService,
)
from app.workers.connection import (
    get_document_queue,
)
# from app.features.retrieval.cache import (
#     RetrievalCache,
# )
from app.core.redis import RedisService


def get_document_repository(
    db=Depends(get_db),
) -> DocumentRepository:

    return DocumentRepository(db)


def get_document_storage() -> LocalFileStorage:

    return LocalFileStorage(
        base_path="storage"
    )


def get_chunking_service() -> ChunkingService:

    return ChunkingService(
        parent_chunk_size=2400,
        child_chunk_size=800,
        child_chunk_overlap=120,
    )


def get_embedding_service() -> EmbeddingService:

    return EmbeddingService()

def get_document_queue_dependency():
    return get_document_queue()


def get_qdrant_service() -> QdrantService:

    return QdrantService()


def get_document_service(
    repository: DocumentRepository = Depends(
        get_document_repository
    ),
    storage: LocalFileStorage = Depends(
        get_document_storage
    ),
    chunking_service: ChunkingService = Depends(
        get_chunking_service
    ),
    embedding_service: EmbeddingService = Depends(
        get_embedding_service
    ),
    qdrant_service: QdrantService = Depends(
        get_qdrant_service
    ),
) -> DocumentService:

    return DocumentService(
        repository=repository,
        storage=storage,
        chunking_service=chunking_service,
        embedding_service=embedding_service,
        qdrant_service=qdrant_service,
    )


# def get_document_service(
#     repository: DocumentRepository = Depends(
#         get_document_repository
#     ),
# ) -> DocumentService:

#     return DocumentService(
#         repository=repository,
#         storage=DocumentStorage(),
#         qdrant_service=QdrantService(),
#     )