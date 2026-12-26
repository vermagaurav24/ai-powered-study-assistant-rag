from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class CreateConversationRequest(BaseModel):
    title: str | None = Field(
        default=None,
        max_length=200,
    )


class ConversationResponse(BaseModel):
    id: UUID
    title: str | None
    created_at: datetime
    updated_at: datetime


class ConversationMessageResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    role: str
    content: str
    created_at: datetime

class ChatRequest(BaseModel):
    query: str = Field(
        min_length=1,
        max_length=2000,
    )

    conversation_id: UUID | None = None

    top_k: int = Field(
        default=5,
        ge=1,
        le=10,
    )

    document_id: UUID | None = None

    difficulty: Literal[
        "beginner",
        "exam",
        "interview",
        "expert",
    ] = "beginner"

    subject: str | None = None

    chapter: str | None = None

    author: str | None = None

    tags: list[str] = Field(
        default_factory=list,
    )


class ChatSource(BaseModel):
    chunk_id: UUID
    parent_id: UUID

    document_id: UUID
    owner_id: UUID

    filename: str

    page_number: int
    chunk_index: int

    score: float

class ChatGrounding(BaseModel):
    grounded: bool
    confidence: float
    unsupported_claims: list[str] = []

class ChatResponse(BaseModel):
    conversation_id: UUID
    answer: str
    rewritten_query: str
    sources: list[ChatSource]
    grounding: ChatGrounding

class StudyContentRequest(BaseModel):
    document_id: UUID


class SummaryResponse(BaseModel):
    document_id: UUID
    summary: str


class RevisionNotesResponse(BaseModel):
    document_id: UUID
    notes: str

class FlashcardRequest(BaseModel):
    document_id: UUID
    count: int = 10


class Flashcard(BaseModel):
    question: str
    answer: str


class FlashcardResponse(BaseModel):
    document_id: UUID
    flashcards: list[Flashcard]


class QuizRequest(BaseModel):
    document_id: UUID
    count: int = 5
    difficulty: Literal["easy", "medium", "hard"] = "medium"


class QuizQuestion(BaseModel):
    question: str
    options: list[str]
    correct_answer: str
    explanation: str


class QuizResponse(BaseModel):
    document_id: UUID
    questions: list[QuizQuestion]

