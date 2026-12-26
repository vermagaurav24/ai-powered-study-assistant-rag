from uuid import uuid4

import pytest

from app.features.retrieval.schemas import (
    RetrievalRequest,
)
from app.features.retrieval.service import (
    RetrievalService,
)


class FakeEmbedding:

    def embed_text(self, text):
        return [0.1, 0.2, 0.3]


class FakeQdrant:

    async def search(
        self,
        **kwargs,
    ):
        return []

    async def get_chunks_for_owner(
        self,
        **kwargs,
    ):
        return []


class FakeBM25:

    def search(
        self,
        query,
        documents,
        top_k,
    ):
        return []


class FakeCache:

    def build_key(self, **kwargs):
        return "test-key"

    async def get(self, key):
        return None

    async def set(
        self,
        key,
        value,
        ttl,
    ):
        pass


@pytest.mark.asyncio
async def test_retrieval_empty_result():

    service = RetrievalService(
        embedding_service=FakeEmbedding(),
        qdrant_service=FakeQdrant(),
        bm25_service=FakeBM25(),
        retrieval_cache=FakeCache(),
    )

    result = await service.search(
        request=RetrievalRequest(
            query="test question",
            top_k=5,
        ),
        owner_id=uuid4(),
    )

    assert result.results == []