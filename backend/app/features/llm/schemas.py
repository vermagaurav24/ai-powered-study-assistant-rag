from uuid import UUID

from pydantic import BaseModel


class RAGResultSource(BaseModel):
    chunk_id: UUID
    parent_id: UUID

    document_id: UUID
    owner_id: UUID

    filename: str

    page_number: int
    chunk_index: int

    score: float

class GroundingValidation(BaseModel):
    grounded: bool
    confidence: float
    unsupported_claims: list[str] = []

class RAGResult(BaseModel):
    answer: str
    sources: list[RAGResultSource]
    rewritten_query: str
    grounding: GroundingValidation


class QueryRewriteResult(BaseModel):
    rewritten_query: str
