from uuid import UUID

from app.features.chat.repository import (
    ChatRepository,
)
from app.features.chat.schemas import (
    CreateConversationRequest,
    ConversationResponse,
    ConversationMessageResponse,
)

class ChatService:

    def __init__(
        self,
        repository: ChatRepository,
    ):
        self.repository = repository

    async def create_conversation(
        self,
        user_id: UUID,
        request: CreateConversationRequest,
    ) -> ConversationResponse:

        conversation = (
            await self.repository.create_conversation(
                user_id=user_id,
                title=request.title,
            )
        )

        return ConversationResponse(
            id=conversation.id,
            title=conversation.title,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
        )

    async def get_user_conversations(
        self,
        user_id: UUID,
    ) -> list[ConversationResponse]:

        conversations = (
            await self.repository.get_user_conversations(
                user_id=user_id,
            )
        )

        return [
            ConversationResponse(
                id=conversation.id,
                title=conversation.title,
                created_at=conversation.created_at,
                updated_at=conversation.updated_at,
            )
            for conversation in conversations
        ]

    async def get_conversation_messages(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> list[ConversationMessageResponse]:

        conversation = (
            await self.repository.get_conversation(
                conversation_id=conversation_id,
                user_id=user_id,
            )
        )

        if conversation is None:
            from fastapi import HTTPException

            raise HTTPException(
                status_code=404,
                detail="Conversation not found.",
            )

        messages = await self.repository.get_messages(
            conversation_id=conversation_id,
        )

        return [
            ConversationMessageResponse(
                id=message.id,
                conversation_id=message.conversation_id,
                role=message.role,
                content=message.content,
                created_at=message.created_at,
            )
            for message in messages
        ]





# from uuid import UUID

# from app.features.chat.repository import (
#     ChatRepository,
# )
# from app.features.chat.schemas import (
#     CreateConversationRequest,
#     ConversationResponse,
# )


# class ChatService:

#     def __init__(
#         self,
#         repository: ChatRepository,
#     ):
#         self.repository = repository

#     async def create_conversation(
#         self,
#         user_id: UUID,
#         request: CreateConversationRequest,
#     ) -> ConversationResponse:

#         conversation = (
#             await self.repository
#             .create_conversation(
#                 user_id=user_id,
#                 title=request.title,
#             )
#         )

#         return ConversationResponse(
#             id=conversation.id,
#             title=conversation.title,
#             created_at=conversation.created_at,
#             updated_at=conversation.updated_at,
#         )