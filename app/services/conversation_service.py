from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.message import Message
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.message_repository import MessageRepository

HISTORY_WINDOW = 20
TITLE_MAX_LENGTH = 60


class ConversationService:
    def __init__(self, db: Session):
        self.db = db
        self.conversations = ConversationRepository(db)
        self.messages = MessageRepository(db)

    def _make_title(self, first_message: str) -> str:
        title = first_message.strip().replace("\n", " ")
        if len(title) > TITLE_MAX_LENGTH:
            title = title[:TITLE_MAX_LENGTH].rstrip() + "..."
        return title

    def get_owned(self, conversation_id: UUID, user_id: UUID) -> Conversation:
        conversation = self.conversations.get_by_id_for_user(conversation_id, user_id)
        if conversation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found",
            )
        return conversation

    def get_or_create(self, conversation_id: UUID | None, user_id: UUID, first_message: str) -> Conversation:
        if conversation_id is not None:
            return self.get_owned(conversation_id, user_id)

        conversation = Conversation(user_id=user_id, title=self._make_title(first_message))
        try:
            conversation = self.conversations.create(conversation)
            self.db.commit()
            self.db.refresh(conversation)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )
        return conversation

    def list_for_user(self, user_id: UUID) -> list[Conversation]:
        return self.conversations.get_all_by_user(user_id)

    def get_history(self, conversation_id: UUID, user_id: UUID) -> list[Message]:
        self.get_owned(conversation_id, user_id)
        return self.messages.get_all_by_conversation(conversation_id)

    def get_recent_history(self, conversation: Conversation) -> list[Message]:
        return self.messages.get_recent_by_conversation(conversation.id, HISTORY_WINDOW)

    def delete(self, conversation_id: UUID, user_id: UUID) -> None:
        conversation = self.get_owned(conversation_id, user_id)
        try:
            self.conversations.delete(conversation)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )

    def append_turn(self, conversation: Conversation, user_message: str, assistant_response: str) -> None:
        try:
            self.messages.create(Message(conversation_id=conversation.id, role="user", content=user_message))
            self.messages.create(Message(conversation_id=conversation.id, role="assistant", content=assistant_response))
            conversation.updated_at = datetime.now(timezone.utc)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e),
            )