# Data Model: Persistent Stateless Chat Memory

**Feature**: 004-persistent-chat-memory
**Date**: 2026-01-22

## Entity Relationship Diagram

```
┌─────────────────────────────────────────┐
│              Conversation               │
├─────────────────────────────────────────┤
│ id: Integer (PK, auto-increment)        │
│ user_id: String (indexed)               │
│ created_at: DateTime                    │
│ updated_at: DateTime                    │
└─────────────────────────────────────────┘
                    │
                    │ 1:N
                    ▼
┌─────────────────────────────────────────┐
│               Message                   │
├─────────────────────────────────────────┤
│ id: Integer (PK, auto-increment)        │
│ conversation_id: Integer (FK, indexed)  │
│ user_id: String (indexed)               │
│ role: String ("user" | "assistant")     │
│ content: Text                           │
│ created_at: DateTime (indexed)          │
└─────────────────────────────────────────┘
```

## Entities

### Conversation

Represents a chat session between a user and the AI assistant.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | Integer | PK, auto-increment | Unique conversation identifier |
| user_id | String | NOT NULL, indexed | Owner of the conversation |
| created_at | DateTime | NOT NULL, default=now | When conversation was started |
| updated_at | DateTime | NOT NULL, default=now | When conversation was last active |

**Indexes**:
- Primary key on `id`
- Index on `user_id` for listing user's conversations

**Validation Rules**:
- `user_id` must be a non-empty string
- `created_at` defaults to current UTC timestamp
- `updated_at` is updated on each new message

### Message

Represents a single message in a conversation (user input or assistant response).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | Integer | PK, auto-increment | Unique message identifier |
| conversation_id | Integer | FK → Conversation.id, indexed | Parent conversation |
| user_id | String | NOT NULL, indexed | User who owns this message |
| role | String | NOT NULL, enum("user", "assistant") | Message sender role |
| content | Text | NOT NULL | Message text content |
| created_at | DateTime | NOT NULL, default=now | When message was created |

**Indexes**:
- Primary key on `id`
- Index on `conversation_id` for loading history
- Composite index on `(conversation_id, created_at)` for ordered retrieval

**Validation Rules**:
- `role` must be one of: "user", "assistant"
- `content` must be non-empty string
- `conversation_id` must reference existing Conversation

**Foreign Key**:
- `conversation_id` references `Conversation(id)` with ON DELETE CASCADE

## SQLModel Implementation

### Conversation Model

```python
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class ConversationBase(SQLModel):
    user_id: str = Field(index=True)

class Conversation(ConversationBase, table=True):
    """Conversation model representing a chat session."""
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

### Message Model

```python
from sqlmodel import SQLModel, Field
from typing import Optional, Literal
from datetime import datetime

class MessageBase(SQLModel):
    conversation_id: int = Field(foreign_key="conversation.id", index=True)
    user_id: str = Field(index=True)
    role: str = Field(...)  # "user" or "assistant"
    content: str = Field(...)

class Message(MessageBase, table=True):
    """Message model representing a single chat message."""
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

## State Transitions

### Conversation States

```
[New Request without conversation_id]
         │
         ▼
    ┌─────────┐
    │ CREATED │ ← New conversation created
    └────┬────┘
         │
         ▼
    ┌─────────┐
    │ ACTIVE  │ ← Messages being exchanged
    └────┬────┘
         │
         │ (No explicit close; just becomes inactive)
         ▼
    ┌──────────┐
    │ INACTIVE │ ← No recent activity (for future cleanup)
    └──────────┘
```

Note: No explicit state column needed for MVP. Conversations are implicitly active/inactive based on `updated_at`.

### Message Flow

```
1. User sends message
   └─> Message(role="user") created

2. Agent processes
   └─> (no DB change during processing)

3. Agent responds
   └─> Message(role="assistant") created

4. Conversation.updated_at refreshed
```

## Data Access Patterns

### Pattern 1: Load Conversation History

```sql
SELECT role, content
FROM message
WHERE conversation_id = ?
ORDER BY created_at ASC;
```

**Usage**: Before each agent call, load all messages to construct input list.

### Pattern 2: Get or Create Conversation

```sql
-- Check if exists and belongs to user
SELECT id FROM conversation
WHERE id = ? AND user_id = ?;

-- If not found, create new
INSERT INTO conversation (user_id, created_at, updated_at)
VALUES (?, NOW(), NOW())
RETURNING id;
```

**Usage**: At start of each chat request.

### Pattern 3: List User Conversations

```sql
SELECT id, created_at, updated_at
FROM conversation
WHERE user_id = ?
ORDER BY updated_at DESC;
```

**Usage**: For future conversation list endpoint.

### Pattern 4: Add Message

```sql
INSERT INTO message (conversation_id, user_id, role, content, created_at)
VALUES (?, ?, ?, ?, NOW());

UPDATE conversation
SET updated_at = NOW()
WHERE id = ?;
```

**Usage**: After receiving user message and after receiving agent response.

## Migration Strategy

Since this is a new feature with new tables:

1. Tables will be auto-created by SQLModel's `metadata.create_all()`
2. No migration of existing data needed
3. Existing Task table remains unchanged

## Storage Estimates

Assuming:
- Average message: 200 characters = 200 bytes
- Average conversation: 20 messages
- Active users: 1000
- Conversations per user: 10

**Per conversation**: 20 messages × 200 bytes = 4 KB
**Per user**: 10 conversations × 4 KB = 40 KB
**Total**: 1000 users × 40 KB = 40 MB

This is well within Neon PostgreSQL free tier limits.
