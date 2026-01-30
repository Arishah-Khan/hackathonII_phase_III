from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ChatRequest(BaseModel):
    """Schema for chat request with optional conversation_id."""
    message: str = Field(min_length=1)
    conversation_id: Optional[int] = None


class ChatResponse(BaseModel):
    """Schema for chat response including conversation_id."""
    conversation_id: int
    response: str


class ConversationSummary(BaseModel):
    """Schema for conversation summary in list responses."""
    id: int
    created_at: datetime
    updated_at: datetime


class ConversationList(BaseModel):
    """Schema for list of conversations response."""
    conversations: List[ConversationSummary]


class MessageItem(BaseModel):
    """Schema for individual message in list responses."""
    id: int
    role: str
    content: str
    created_at: datetime


class MessageList(BaseModel):
    """Schema for list of messages response."""
    messages: List[MessageItem]
