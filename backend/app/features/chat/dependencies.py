from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.dependencies import get_db

from app.features.chat.repository import (
    ChatRepository,
)
from app.features.chat.service import (
    ChatService,
)
from app.features.chat.study_service import (
    StudyContentService,
)

from app.features.retrieval.dependencies import (
    get_retrieval_service,
)

from app.features.retrieval.service import (
    RetrievalService,
)

from app.features.llm.client import (
    OllamaClient,
)


def get_chat_repository(
    db: AsyncSession = Depends(get_db),
) -> ChatRepository:

    return ChatRepository(db)


def get_chat_service(
    repository: ChatRepository = Depends(
        get_chat_repository
    ),
) -> ChatService:

    return ChatService(repository)


def get_study_content_service(
    retrieval_service: RetrievalService = Depends(
        get_retrieval_service
    ),
) -> StudyContentService:

    return StudyContentService(
        retrieval_service=retrieval_service,
        ollama_client=OllamaClient(),
    )