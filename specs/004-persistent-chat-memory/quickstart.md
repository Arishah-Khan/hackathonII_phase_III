# Quickstart: Persistent Stateless Chat Memory

**Feature**: 004-persistent-chat-memory
**Date**: 2026-01-22

## Overview

This guide explains how to implement and use the persistent conversation memory feature.

## Prerequisites

- Python 3.11+
- Existing backend running (FastAPI + SQLModel + Neon PostgreSQL)
- OpenAI Agents SDK configured with MainAgent and TaskAgent

## Quick Implementation

### Step 1: Add Database Models

Create `backend/src/models/conversation.py`:

```python
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class Conversation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

Create `backend/src/models/message.py`:

```python
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class Message(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversation.id", index=True)
    user_id: str = Field(index=True)
    role: str  # "user" or "assistant"
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

### Step 2: Update Database Initialization

In `backend/src/db/database.py`, add imports:

```python
from src.models.conversation import Conversation
from src.models.message import Message
```

### Step 3: Create Conversation Service

Create `backend/src/services/conversation_service.py`:

```python
from sqlmodel import Session, select
from src.models.conversation import Conversation
from src.models.message import Message
from datetime import datetime
from typing import Optional, List, Dict

def get_or_create_conversation(
    session: Session,
    conversation_id: Optional[int],
    user_id: str
) -> Conversation:
    """Get existing conversation or create new one."""
    if conversation_id:
        conversation = session.get(Conversation, conversation_id)
        if conversation and conversation.user_id == user_id:
            return conversation

    # Create new conversation
    conversation = Conversation(user_id=user_id)
    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    return conversation

def get_message_history(
    session: Session,
    conversation_id: int
) -> List[Dict[str, str]]:
    """Load message history formatted for OpenAI Agents SDK."""
    statement = select(Message).where(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at)

    messages = session.exec(statement).all()
    return [{"role": m.role, "content": m.content} for m in messages]

def add_message(
    session: Session,
    conversation_id: int,
    user_id: str,
    role: str,
    content: str
) -> Message:
    """Add a message and update conversation timestamp."""
    message = Message(
        conversation_id=conversation_id,
        user_id=user_id,
        role=role,
        content=content
    )
    session.add(message)

    # Update conversation timestamp
    conversation = session.get(Conversation, conversation_id)
    if conversation:
        conversation.updated_at = datetime.utcnow()

    session.commit()
    session.refresh(message)
    return message
```

### Step 4: Update Chat Endpoint

Modify `backend/src/main.py`:

```python
from src.services.conversation_service import (
    get_or_create_conversation,
    get_message_history,
    add_message
)
from src.db.database import get_db_session

@app.post("/api/{user_id}/chat")
async def chat(request: Request, user_id: str):
    body = await request.json()
    user_message = body.get("message")
    conversation_id = body.get("conversation_id")

    if not user_message:
        return JSONResponse(
            status_code=400,
            content={"detail": "Message is required"}
        )

    try:
        with get_db_session() as session:
            # Get or create conversation
            conversation = get_or_create_conversation(
                session, conversation_id, user_id
            )

            # Load history
            history = get_message_history(session, conversation.id)

            # Add current user message to history
            history.append({"role": "user", "content": user_message})

            # Persist user message
            add_message(session, conversation.id, user_id, "user", user_message)

            # Call agent with history
            result = await Runner.run(
                main_agent,
                history,  # Pass full history instead of single message
                context={"user_id": user_id},
                max_turns=10
            )

            response_text = result.final_output

            # Persist assistant response
            add_message(session, conversation.id, user_id, "assistant", response_text)

            return {
                "conversation_id": conversation.id,
                "response": response_text
            }

    except Exception as e:
        logger.error(f"Chat error: {e}")
        return JSONResponse(
            status_code=500,
            content={"response": "Something went wrong. Please try again."}
        )
```

## Usage

### Start New Conversation

```bash
curl -X POST "http://localhost:8000/api/user_123/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Create a task to buy groceries"}'
```

Response:
```json
{
  "conversation_id": 1,
  "response": "I've created a new task 'Buy groceries' with ID 5."
}
```

### Continue Conversation

```bash
curl -X POST "http://localhost:8000/api/user_123/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Now show my tasks", "conversation_id": 1}'
```

Response:
```json
{
  "conversation_id": 1,
  "response": "Here are your tasks:\n1. Buy groceries (pending)"
}
```

### Handle Refresh

After page refresh, the frontend should:
1. Store `conversation_id` in localStorage/sessionStorage
2. Send it with subsequent requests
3. Optionally fetch history via `/api/{user_id}/conversations/{id}/messages`

## Testing

```bash
# Run unit tests
cd backend
pytest tests/test_conversation.py -v

# Run integration tests
pytest tests/test_chat_persistence.py -v
```

## Troubleshooting

### Conversation Not Persisting

1. Check database connection
2. Verify models are imported in database.py
3. Check for errors in logs

### Agent Not Receiving Context

1. Verify history format: `[{"role": "user", "content": "..."}, ...]`
2. Check history is passed as list, not string
3. Verify conversation_id is valid

### Performance Issues

1. For very long conversations (100+ messages), consider truncating history
2. Add database indexes on `conversation_id` and `created_at`
3. Monitor query times in logs

## Architecture Notes

- **Stateless**: No conversation state stored in RAM; all from DB
- **Idempotent**: Same request with same conversation_id produces consistent behavior
- **Isolated**: Users can only access their own conversations
- **Fault-tolerant**: Invalid conversation_id creates new conversation
