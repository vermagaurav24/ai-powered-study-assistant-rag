# from app.features.llm.client import OllamaClient
# from app.features.llm.query_rewriter import (
#     QueryRewriter,
# )
# from app.features.llm.service import RAGService
# from app.features.retrieval.dependencies import (
#     get_retrieval_service,
# )
# from app.features.llm.validator import GroundingValidator



# def get_ollama_client() -> OllamaClient:
#     return OllamaClient()


# def get_query_rewriter() -> QueryRewriter:
#     return QueryRewriter(
#         ollama_client=get_ollama_client()
#     )


# def get_rag_service() -> RAGService:
#     ollama_client = get_ollama_client()
#     grounding_validator = GroundingValidator(ollama_client)

#     return RAGService(
#         retrieval_service=get_retrieval_service(),
#         ollama_client=ollama_client,
#         query_rewriter=get_query_rewriter(),
#         grounding_validator=grounding_validator,
#     )


from app.features.llm.client import OllamaClient
from app.features.llm.query_rewriter import QueryRewriter
from app.features.llm.service import RAGService
from app.features.llm.validator import GroundingValidator

from app.features.retrieval.bm25 import BM25Service
from app.features.retrieval.cache import RetrievalCache
from app.features.retrieval.embeddings import EmbeddingService
from app.features.retrieval.qdrant import QdrantService
from app.features.retrieval.service import RetrievalService

from app.core.redis import RedisService


def get_ollama_client() -> OllamaClient:
    return OllamaClient()


def get_query_rewriter() -> QueryRewriter:
    return QueryRewriter(
        ollama_client=get_ollama_client()
    )


def get_rag_service() -> RAGService:

    ollama_client = get_ollama_client()

    grounding_validator = GroundingValidator(
        ollama_client
    )

    embedding_service = EmbeddingService()
    qdrant_service = QdrantService()
    bm25_service = BM25Service()

    redis_service = RedisService()

    retrieval_cache = RetrievalCache(
        redis=redis_service
    )

    retrieval_service = RetrievalService(
        embedding_service=embedding_service,
        qdrant_service=qdrant_service,
        bm25_service=bm25_service,
        retrieval_cache=retrieval_cache,
    )

    query_rewriter = QueryRewriter(
        ollama_client=ollama_client
    )

    return RAGService(
        retrieval_service=retrieval_service,
        ollama_client=ollama_client,
        query_rewriter=query_rewriter,
        grounding_validator=grounding_validator,
    )