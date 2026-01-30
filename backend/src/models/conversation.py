from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime, timezone


class Conversation(SQLModel, table=True):
    """Conversation model representing a chat session between a user and the AI assistant."""
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
