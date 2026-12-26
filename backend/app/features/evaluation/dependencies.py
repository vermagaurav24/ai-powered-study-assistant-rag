from app.features.evaluation.service import (
    RAGASEvaluationService,
)


def get_ragas_evaluation_service() -> (
    RAGASEvaluationService
):
    return RAGASEvaluationService()