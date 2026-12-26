from pydantic import BaseModel


class RAGEvaluationRequest(BaseModel):
    question: str
    answer: str
    contexts: list[str]


class RAGEvaluationResponse(BaseModel):
    faithfulness: float
    answer_relevancy: float
    context_precision: float