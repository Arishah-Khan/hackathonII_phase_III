from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime, timezone


class Message(SQLModel, table=True):
    """Message model representing a single chat message in a conversation."""
    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversation.id", index=True)
    user_id: str = Field(index=True)
    role: str  # "user" or "assistant"
    content: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
