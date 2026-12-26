# from fastapi import Depends

# from app.features.retrieval.bm25 import (
#     BM25Service,
# )
# from app.features.retrieval.embeddings import (
#     EmbeddingService,
# )
# from app.features.retrieval.qdrant import (
#     QdrantService,
# )
# from app.features.retrieval.service import (
#     RetrievalService,
# )
# from app.features.retrieval.cache import (
#     RetrievalCache,
#     get_retrieval_cache,
# )


# def get_embedding_service() -> EmbeddingService:
#     return EmbeddingService()


# def get_qdrant_service() -> QdrantService:
#     return QdrantService()


# def get_bm25_service() -> BM25Service:
#     return BM25Service()


# def get_retrieval_service(
#     retrieval_cache: RetrievalCache = Depends(
#         get_retrieval_cache
#     ),
#     embedding_service: EmbeddingService = Depends(
#         get_embedding_service
#     ),
#     qdrant_service: QdrantService = Depends(
#         get_qdrant_service
#     ),
#     bm25_service: BM25Service = Depends(
#         get_bm25_service
#     ),
# ) -> RetrievalService:

#     return RetrievalService(
#         embedding_service=embedding_service,
#         qdrant_service=qdrant_service,
#         bm25_service=bm25_service,
#         retrieval_cache=retrieval_cache,
#     )


from app.features.retrieval.bm25 import BM25Service
from app.features.retrieval.embeddings import EmbeddingService
from app.features.retrieval.qdrant import QdrantService
from app.features.retrieval.service import RetrievalService
from app.features.retrieval.cache import get_retrieval_cache


def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()


def get_qdrant_service() -> QdrantService:
    return QdrantService()


def get_bm25_service() -> BM25Service:
    return BM25Service()


def get_retrieval_service() -> RetrievalService:
    retrieval_cache = get_retrieval_cache()
    embedding_service = get_embedding_service()
    qdrant_service = get_qdrant_service()
    bm25_service = get_bm25_service()

    return RetrievalService(
        embedding_service=embedding_service,
        qdrant_service=qdrant_service,
        bm25_service=bm25_service,
        retrieval_cache=retrieval_cache,
    )