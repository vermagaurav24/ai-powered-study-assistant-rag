from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.features.llm.service import RAGService


class FakeQueryRewriter:

    async def rewrite(
        self,
        query,
        history,
    ):
        return query


class FakeOllamaClient:

    async def generate(self, prompt):
        return (
            "Photosynthesis converts light energy "
            "into chemical energy. [Source 1]"
        )


class FakeGroundingValidator:

    async def validate(
        self,
        answer,
        context,
    ):
        return SimpleNamespace(
            grounded=True,
            confidence=0.95,
            unsupported_claims=[],
        )


class FakeRetrievalService:

    async def search(
        self,
        request,
        owner_id,
    ):

        result = SimpleNamespace(
            chunk_id=uuid4(),
            parent_id=uuid4(),
            document_id=uuid4(),
            owner_id=owner_id,
            filename="biology.pdf",
            page_number=2,
            chunk_index=0,
            score=0.91,
            text=(
                "Photosynthesis converts light "
                "energy into chemical energy."
            ),
        )

        return SimpleNamespace(
            results=[result]
        )


@pytest.mark.asyncio
async def test_rag_answer():

    service = RAGService(
        retrieval_service=FakeRetrievalService(),
        ollama_client=FakeOllamaClient(),
        query_rewriter=FakeQueryRewriter(),
        grounding_validator=FakeGroundingValidator(),
    )

    request = SimpleNamespace(
        query="What is photosynthesis?",
        top_k=5,
        document_id=None,
        subject=None,
        chapter=None,
        author=None,
        tags=None,
        score_threshold=0.35,
        difficulty="beginner",
    )

    result = await service.answer(
        request=request,
        owner_id=uuid4(),
    )

    assert result.answer

    assert len(result.sources) == 1

    assert result.sources[0].filename == "biology.pdf"

    assert result.grounding.grounded is True