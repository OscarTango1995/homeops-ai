from uuid import UUID

from pydantic import BaseModel


class ChatResponse(BaseModel):
    response: str
    conversation_id: UUID