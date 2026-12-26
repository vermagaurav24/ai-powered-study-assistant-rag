from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.dependencies import get_db
from app.features.auth.dependencies import (
    get_current_user_id,
)
from app.features.chat.repository import (
    ChatRepository,
)
from app.features.chat.schemas import (
    ChatRequest,
    ChatResponse,
    ChatSource,
    ChatGrounding,
)
from app.features.llm.dependencies import (
    get_rag_service,
)
from app.features.llm.service import (
    RAGService,
)


router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


@router.post(
    "/ask",
    response_model=ChatResponse,
)
async def ask_question(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(
        get_current_user_id
    ),
    service: RAGService = Depends(
        get_rag_service
    ),
) -> ChatResponse:

    chat_repository = ChatRepository(db)

    owner_id = UUID(user_id)

    if request.conversation_id:

        conversation = (
            await chat_repository
            .get_conversation(
                conversation_id=(
                    request.conversation_id
                ),
                user_id=owner_id,
            )
        )

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found.",
            )

    else:

        conversation = (
            await chat_repository
            .create_conversation(
                user_id=owner_id,
                title=None,
            )
        )

    await chat_repository.add_message(
        conversation_id=conversation.id,
        role="user",
        content=request.query,
    )

    messages = (
        await chat_repository.get_messages(
            conversation.id
        )
    )

    conversation_history = [
        {
            "role": message.role,
            "content": message.content,
        }
        for message in messages[:-1]
    ]

    history = [
        (
            message.role,
            message.content,
        )
        for message in messages[:-1]
    ]

    result = await service.answer(
        request=request,
        owner_id=owner_id,
        history=history,
        conversation_history=conversation_history,
    )

    await chat_repository.add_message(
        conversation_id=conversation.id,
        role="assistant",
        content=result.answer,
    )

    sources = [
        ChatSource(
            chunk_id=source.chunk_id,
            parent_id=source.parent_id,
            document_id=source.document_id,
            page_number=source.page_number,
            chunk_index=source.chunk_index,
            score=source.score,
        )
        for source in result.sources
    ]
    
    return ChatResponse(
        conversation_id=conversation.id,
        answer=result.answer,
        rewritten_query=result.rewritten_query,
        sources=sources,
        grounding=ChatGrounding(
            grounded=result.grounding.grounded,
            confidence=result.grounding.confidence,
            unsupported_claims=result.grounding.unsupported_claims,
        ),
    )