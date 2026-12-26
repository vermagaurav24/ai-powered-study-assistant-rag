from uuid import UUID

from fastapi import APIRouter, Depends

from app.features.auth.dependencies import (
    get_current_user_id,
)

from app.features.chat.dependencies import (
    get_chat_service,
    get_study_content_service,
)

from app.features.chat.schemas import (
    CreateConversationRequest,
    ConversationResponse,
    ConversationMessageResponse,
    StudyContentRequest,
    SummaryResponse,
    RevisionNotesResponse,
    FlashcardRequest,
    FlashcardResponse,
    QuizRequest,
    QuizResponse,
)

from app.features.chat.service import (
    ChatService,
)

from app.features.chat.study_service import (
    StudyContentService,
)


router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"],
)


@router.post(
    "",
    response_model=ConversationResponse,
)
async def create_conversation(
    request: CreateConversationRequest,
    user_id: str = Depends(
        get_current_user_id
    ),
    service: ChatService = Depends(
        get_chat_service
    ),
) -> ConversationResponse:

    return await service.create_conversation(
        user_id=UUID(user_id),
        request=request,
    )


@router.post(
    "/summary",
    response_model=SummaryResponse,
)
async def generate_summary(
    request: StudyContentRequest,
    user_id: str = Depends(
        get_current_user_id
    ),
    service: StudyContentService = Depends(
        get_study_content_service
    ),
) -> SummaryResponse:

    summary = await service.generate_summary(
        document_id=request.document_id,
        owner_id=UUID(user_id),
    )

    return SummaryResponse(
        document_id=request.document_id,
        summary=summary,
    )


@router.post(
    "/revision-notes",
    response_model=RevisionNotesResponse,
)
async def generate_revision_notes(
    request: StudyContentRequest,
    user_id: str = Depends(
        get_current_user_id
    ),
    service: StudyContentService = Depends(
        get_study_content_service
    ),
) -> RevisionNotesResponse:

    notes = await service.generate_revision_notes(
        document_id=request.document_id,
        owner_id=UUID(user_id),
    )

    return RevisionNotesResponse(
        document_id=request.document_id,
        notes=notes,
    )

@router.post(
    "/flashcards",
    response_model=FlashcardResponse,
)
async def generate_flashcards(
    request: FlashcardRequest,
    user_id: str = Depends(
        get_current_user_id
    ),
    service: StudyContentService = Depends(
        get_study_content_service
    ),
) -> FlashcardResponse:

    flashcards = await service.generate_flashcards(
        document_id=request.document_id,
        owner_id=UUID(user_id),
        count=request.count,
    )

    return FlashcardResponse(
        document_id=request.document_id,
        flashcards=flashcards,
    )

@router.post(
    "/quiz",
    response_model=QuizResponse,
)
async def generate_quiz(
    request: QuizRequest,
    user_id: str = Depends(
        get_current_user_id
    ),
    service: StudyContentService = Depends(
        get_study_content_service
    ),
) -> QuizResponse:

    questions = await service.generate_quiz(
        document_id=request.document_id,
        owner_id=UUID(user_id),
        count=request.count,
        difficulty=request.difficulty,
    )

    return QuizResponse(
        document_id=request.document_id,
        questions=questions,
    )


@router.get(
    "",
    response_model=list[ConversationResponse],
)
async def get_user_conversations(
    user_id: str = Depends(get_current_user_id),
    service: ChatService = Depends(get_chat_service),
) -> list[ConversationResponse]:

    return await service.get_user_conversations(
        user_id=UUID(user_id),
    )


@router.get(
    "/{conversation_id}/messages",
    response_model=list[ConversationMessageResponse],
)
async def get_conversation_messages(
    conversation_id: UUID,
    user_id: str = Depends(get_current_user_id),
    service: ChatService = Depends(get_chat_service),
) -> list[ConversationMessageResponse]:

    return await service.get_conversation_messages(
        conversation_id=conversation_id,
        user_id=UUID(user_id),
    )
