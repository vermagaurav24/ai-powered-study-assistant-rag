from uuid import UUID

from app.core.config import get_settings
from app.features.retrieval.bm25 import (
    BM25Document,
    BM25Service,
)
from app.features.retrieval.cache import (
    RetrievalCache,
)
from app.features.retrieval.embeddings import (
    EmbeddingService,
)
from app.features.retrieval.qdrant import (
    QdrantService,
)
from app.features.retrieval.rrf import (
    reciprocal_rank_fusion,
)
from app.features.retrieval.schemas import (
    RetrievalRequest,
    RetrievalResponse,
    RetrievalResult,
)
from app.core.redis import RedisService



class RetrievalService:

    def __init__(
        self,
        embedding_service: EmbeddingService,
        qdrant_service: QdrantService,
        bm25_service: BM25Service,
        retrieval_cache: RetrievalCache,
    ):
        self.embedding_service = (
            embedding_service
        )

        self.qdrant_service = (
            qdrant_service
        )

        self.bm25_service = bm25_service

        self.retrieval_cache = (
            retrieval_cache
        )

    async def search(
        self,
        request: RetrievalRequest,
        owner_id: UUID,
    ) -> RetrievalResponse:

        # -----------------------------------
        # STEP 8
        # Build Redis cache key
        # -----------------------------------

        cache_key = (
            self.retrieval_cache.build_key(
                owner_id=str(owner_id),
                query=request.query,
                top_k=request.top_k,
                document_id=(
                    str(request.document_id)
                    if request.document_id
                    else None
                ),
                subject=request.subject,
                chapter=request.chapter,
                author=request.author,
                tags=request.tags,
            )
        )

        # -----------------------------------
        # STEP 9
        # Check Redis cache
        # -----------------------------------

        cached_results = (
            await self.retrieval_cache.get(
                cache_key
            )
        )

        if cached_results is not None:

            return RetrievalResponse(
                query=request.query,
                results=[
                    RetrievalResult.model_validate(
                        result
                    )
                    for result in cached_results
                ],
            )

        # -----------------------------------
        # Cache MISS
        # Continue normal retrieval
        # -----------------------------------

        query_vector = (
            self.embedding_service.embed_text(
                request.query
            )
        )

        # -----------------------------------
        # Vector Search
        # -----------------------------------

        vector_points = (
            await self.qdrant_service.search(
                query_vector=query_vector,
                top_k=request.top_k,
                owner_id=str(owner_id),

                document_id=(
                    str(request.document_id)
                    if request.document_id
                    else None
                ),

                subject=request.subject,
                chapter=request.chapter,
                author=request.author,
                tags=request.tags,

                score_threshold=(
                    request.score_threshold
                ),
            )
        )

        vector_results = []

        for point in vector_points:

            vector_results.append(
                RetrievalResult(
                    chunk_id=UUID(
                        str(point.id)
                    ),

                    parent_id=UUID(
                        point.payload["parent_id"]
                    ),

                    document_id=UUID(
                        point.payload["document_id"]
                    ),

                    owner_id=UUID(
                        point.payload["owner_id"]
                    ),

                    page_number=int(
                        point.payload[
                            "page_number"
                        ]
                    ),

                    chunk_index=int(
                        point.payload[
                            "chunk_index"
                        ]
                    ),

                    text=str(
                        point.payload["text"]
                    ),

                    score=float(
                        point.score
                    ),
                )
            )

        # -----------------------------------
        # Get BM25 candidate documents
        # -----------------------------------

        all_chunks = (
            await self.qdrant_service
            .get_chunks_for_owner(
                owner_id=str(owner_id),

                document_id=(
                    str(request.document_id)
                    if request.document_id
                    else None
                ),

                subject=request.subject,
                chapter=request.chapter,
                author=request.author,
                tags=request.tags,
            )
        )

        bm25_documents = [

            BM25Document(
                chunk_id=UUID(
                    str(chunk["chunk_id"])
                ),

                parent_id=UUID(
                    chunk["parent_id"]
                ),

                document_id=UUID(
                    chunk["document_id"]
                ),

                owner_id=UUID(
                    chunk["owner_id"]
                ),

                page_number=int(
                    chunk["page_number"]
                ),

                chunk_index=int(
                    chunk["chunk_index"]
                ),

                text=str(
                    chunk["text"]
                ),

                subject=chunk.get(
                    "subject"
                ),

                chapter=chunk.get(
                    "chapter"
                ),

                author=chunk.get(
                    "author"
                ),

                tags=chunk.get(
                    "tags",
                    [],
                ),
            )

            for chunk in all_chunks
        ]

        # -----------------------------------
        # BM25 Search
        # -----------------------------------

        bm25_results = (
            self.bm25_service.search(
                query=request.query,
                documents=bm25_documents,
                top_k=request.top_k,
            )
        )

        # -----------------------------------
        # Reciprocal Rank Fusion
        # -----------------------------------

        vector_ranking = [
            result.chunk_id
            for result in vector_results
        ]

        bm25_ranking = [
            document.chunk_id
            for document, _
            in bm25_results
        ]

        fused_scores = (
            reciprocal_rank_fusion(
                rankings=[
                    vector_ranking,
                    bm25_ranking,
                ]
            )
        )

        # -----------------------------------
        # Combine Vector + BM25 results
        # -----------------------------------

        result_map = {
            result.chunk_id: result
            for result in vector_results
        }

        for document, _ in bm25_results:

            if document.chunk_id not in result_map:

                result_map[
                    document.chunk_id
                ] = RetrievalResult(

                    chunk_id=document.chunk_id,

                    parent_id=document.parent_id,

                    document_id=(
                        document.document_id
                    ),

                    owner_id=document.owner_id,

                    page_number=(
                        document.page_number
                    ),

                    chunk_index=(
                        document.chunk_index
                    ),

                    text=document.text,

                    score=0.0,
                )

        # -----------------------------------
        # Sort by RRF score
        # -----------------------------------

        sorted_results = sorted(
            result_map.values(),

            key=lambda result:
                fused_scores.get(
                    result.chunk_id,
                    0.0,
                ),

            reverse=True,
        )

        final_results = []

        for result in sorted_results[
            : request.top_k
        ]:

            final_results.append(
                RetrievalResult(

                    chunk_id=result.chunk_id,

                    parent_id=result.parent_id,

                    document_id=result.document_id,

                    owner_id=result.owner_id,

                    page_number=(
                        result.page_number
                    ),

                    chunk_index=(
                        result.chunk_index
                    ),

                    text=result.text,

                    score=fused_scores.get(
                        result.chunk_id,
                        0.0,
                    ),
                )
            )

        # -----------------------------------
        # Parent-child expansion
        # -----------------------------------

        final_results = (
            await self._expand_results(
                final_results
            )
        )

        # -----------------------------------
        # STEP 10
        # Store retrieval result in Redis
        # -----------------------------------

        await self.retrieval_cache.set(
            cache_key,

            [
                result.model_dump(
                    mode="json"
                )
                for result in final_results
            ],

            ttl=get_settings().redis_cache_ttl,
        )

        # -----------------------------------
        # Return final result
        # -----------------------------------

        return RetrievalResponse(
            query=request.query,
            results=final_results,
        )

    async def _expand_results(
        self,
        results: list[RetrievalResult],
    ) -> list[RetrievalResult]:

        expanded = []

        seen_parents: set[UUID] = set()

        for result in results:

            if (
                result.parent_id
                in seen_parents
            ):
                continue

            parent = (
                await self.qdrant_service
                .get_parent(
                    parent_id=str(
                        result.parent_id
                    ),

                    owner_id=str(
                        result.owner_id
                    ),
                )
            )

            if parent is None:

                expanded.append(
                    result
                )

                continue

            expanded.append(
                RetrievalResult(

                    chunk_id=(
                        result.chunk_id
                    ),

                    parent_id=(
                        result.parent_id
                    ),

                    document_id=(
                        result.document_id
                    ),

                    owner_id=(
                        result.owner_id
                    ),

                    page_number=(
                        result.page_number
                    ),

                    chunk_index=(
                        result.chunk_index
                    ),

                    text=parent["text"],

                    score=result.score,
                )
            )

            seen_parents.add(
                result.parent_id
            )

        return expanded