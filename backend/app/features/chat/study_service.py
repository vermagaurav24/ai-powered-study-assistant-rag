import json

from app.features.chat.schemas import Flashcard
from app.features.llm.client import OllamaClient
from app.features.retrieval.schemas import RetrievalRequest
from app.features.retrieval.service import RetrievalService
from app.features.chat.schemas import (
    Flashcard,
    QuizQuestion,
)


class StudyContentService:

    def __init__(
        self,
        retrieval_service: RetrievalService,
        ollama_client: OllamaClient,
    ):
        self.retrieval_service = retrieval_service
        self.ollama_client = ollama_client

    async def generate_summary(
        self,
        document_id,
        owner_id,
    ) -> str:

        retrieval = await self.retrieval_service.search(
            request=RetrievalRequest(
                query="main topics key concepts important information summary",
                document_id=document_id,
                top_k=10,
            ),
            owner_id=owner_id,
        )

        context = "\n\n".join(
            result.text
            for result in retrieval.results
        )

        prompt = f"""
Create a concise study summary using ONLY the document context below.

Do not add information that is not present in the document.

DOCUMENT CONTEXT:
{context}
"""

        return await self.ollama_client.generate(prompt)

    async def generate_revision_notes(
        self,
        document_id,
        owner_id,
    ) -> str:

        retrieval = await self.retrieval_service.search(
            request=RetrievalRequest(
                query="important concepts definitions key facts formulas rules exam revision",
                document_id=document_id,
                top_k=10,
            ),
            owner_id=owner_id,
        )

        context = "\n\n".join(
            result.text
            for result in retrieval.results
        )

        prompt = f"""
    Create structured revision notes using ONLY the document context.

    Format the notes with:
    - Important concepts
    - Definitions
    - Key facts
    - Formulas or rules when available

    Keep the notes concise and useful for exam revision.

    Do not add outside information.

    DOCUMENT CONTEXT:
    {context}
    """

        return await self.ollama_client.generate(prompt)

    async def generate_flashcards(
        self,
        document_id,
        owner_id,
        count: int,
    ) -> list[Flashcard]:

        retrieval = await self.retrieval_service.search(
            request=RetrievalRequest(
                query=(
                    "important concepts definitions facts "
                    "questions answers exam preparation"
                ),
                document_id=document_id,
                top_k=10,
            ),
            owner_id=owner_id,
        )

        context = "\n\n".join(
            result.text
            for result in retrieval.results
        )

        prompt = f"""
    Create exactly {count} study flashcards using ONLY the document context.

    Each flashcard must test an important concept from the document.

    Return ONLY valid JSON in this exact format:

    [
    {{
        "question": "Question",
        "answer": "Answer"
    }}
    ]

    Rules:
    - Create exactly {count} flashcards.
    - Do not use outside knowledge.
    - Questions must be clear and useful for studying.
    - Answers must be directly supported by the document.
    - Do not include markdown.

    DOCUMENT CONTEXT:
    {context}
    """

        raw_response = await self.ollama_client.generate(prompt)

        try:
            data = json.loads(raw_response)

            return [
                Flashcard(
                    question=item["question"],
                    answer=item["answer"],
                )
                for item in data
            ]

        except (json.JSONDecodeError, KeyError, TypeError):
            return []


    async def generate_quiz(
        self,
        document_id,
        owner_id,
        count: int,
        difficulty: str,
    ) -> list[QuizQuestion]:

        retrieval = await self.retrieval_service.search(
            request=RetrievalRequest(
                query=(
                    "important concepts definitions facts "
                    "exam questions"
                ),
                document_id=document_id,
                top_k=10,
            ),
            owner_id=owner_id,
        )

        context = "\n\n".join(
            result.text
            for result in retrieval.results
        )

        prompt = f"""
    Create exactly {count} multiple-choice questions
    using ONLY the document context.

    Difficulty: {difficulty}

    Difficulty rules:
    - easy: test basic facts and definitions.
    - medium: test understanding and relationships between concepts.
    - hard: test deeper reasoning using information from the document.

    Return ONLY valid JSON:

    [
    {{
        "question": "Question",
        "options": [
        "Option A",
        "Option B",
        "Option C",
        "Option D"
        ],
        "correct_answer": "Option A",
        "explanation": "Short explanation"
    }}
    ]

    Rules:
    - Exactly {count} questions.
    - Exactly 4 options per question.
    - Only one correct answer.
    - correct_answer must exactly match one option.
    - Questions must be answerable from the document.
    - Do not use outside knowledge.
    - Do not include markdown.

    DOCUMENT CONTEXT:
    {context}
    """

        raw_response = await self.ollama_client.generate(prompt)

        try:
            data = json.loads(raw_response)

            return [
                QuizQuestion(
                    question=item["question"],
                    options=item["options"],
                    correct_answer=item["correct_answer"],
                    explanation=item["explanation"],
                )
                for item in data
            ]

        except (json.JSONDecodeError, KeyError, TypeError):
            return []