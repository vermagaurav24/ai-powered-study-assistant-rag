from fastapi import APIRouter, Depends

from app.features.evaluation.dependencies import (
    get_ragas_evaluation_service,
)

from app.features.evaluation.schemas import (
    RAGEvaluationResponse,
)

from app.features.evaluation.service import (
    RAGASEvaluationService,
)


router = APIRouter(
    prefix="/evaluation",
    tags=["Evaluation"],
)


@router.post(
    "/rag",
    response_model=RAGEvaluationResponse,
)
async def evaluate_rag(
    question: str,
    answer: str,
    contexts: list[str],
    service: RAGASEvaluationService = Depends(
        get_ragas_evaluation_service
    ),
) -> RAGEvaluationResponse:

    result = service.evaluate_answer(
        question=question,
        answer=answer,
        contexts=contexts,
    )

    return RAGEvaluationResponse(
        **result
    )