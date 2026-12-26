import pytest

from app.features.evaluation.service import (
    RAGASEvaluationService,
)


@pytest.mark.asyncio
async def test_rag_evaluation():

    service = RAGASEvaluationService()

    result = service.evaluate_answer(
        question="What is photosynthesis?",

        answer=(
            "Photosynthesis is the process "
            "by which plants convert light "
            "energy into chemical energy."
        ),

        contexts=[
            (
                "Photosynthesis is the process "
                "by which plants convert light "
                "energy into chemical energy."
            )
        ],
        reference=(
            "Photosynthesis is the process "
            "by which plants convert light "
            "energy into chemical energy."
        ),
    )

    assert "faithfulness" in result
    assert "answer_relevancy" in result
    assert "context_precision" in result

    assert 0.0 <= result["faithfulness"] <= 1.0
    assert 0.0 <= result["answer_relevancy"] <= 1.0
    assert 0.0 <= result["context_precision"] <= 1.0