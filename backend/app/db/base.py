from app.common.models.base import Base

# Import all database models here
from app.features.users.model import User
from app.features.documents.model import Document
from app.features.chat.model import Conversation, Message


target_metadata = Base.metadata


__all__ = [
    "Base",
    "User",
    "Document",
    "Conversation",
    "Message",
]