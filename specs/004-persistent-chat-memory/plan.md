# Implementation Plan: Persistent Stateless Chat Memory

**Branch**: `004-persistent-chat-memory` | **Date**: 2026-01-22 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/004-persistent-chat-memory/spec.md`

## Summary

Add persistent conversation memory to the AI chatbot system by:
1. Creating Conversation and Message database models using SQLModel
2. Adding a custom session implementation compatible with OpenAI Agents SDK
3. Updating the chat endpoint to load history, pass to agent via session, and persist responses
4. Maintaining stateless architecture (all state in database, not RAM)

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI (existing), SQLModel (existing), openai-agents (existing)
**Storage**: Neon PostgreSQL (existing via SQLModel)
**Testing**: pytest (existing)
**Target Platform**: Linux server / Docker container
**Project Type**: Web application (backend focus for this feature)
**Performance Goals**: Conversation history restored within 2 seconds
**Constraints**: Stateless backend (no in-RAM state), must not modify existing agents
**Scale/Scope**: Support 5+ concurrent conversations per user, 100+ messages per conversation

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Notes |
|------|--------|-------|
| SQLModel ORM mandatory | ✅ PASS | Using SQLModel for Conversation and Message models |
| Neon PostgreSQL only | ✅ PASS | Using existing database connection |
| JWT authentication required | ✅ PASS | Leveraging existing auth middleware |
| User isolation mandatory | ✅ PASS | Conversations filtered by user_id, ownership validated |
| API contract compliance | ⚠️ EXTENDS | Adding new chat endpoint with persistence; existing task endpoints unchanged |
| No direct DB queries outside SQLModel | ✅ PASS | All queries via SQLModel |
| Spec-driven development | ✅ PASS | Following SDD methodology |

**Constitution Compliance**: The feature ADDS a new capability without modifying the immutable task API contract. The chat endpoint (`POST /api/{user_id}/chat`) is being enhanced, not changed in contract.

## Project Structure

### Documentation (this feature)

```text
specs/004-persistent-chat-memory/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── chat-api.yaml    # OpenAPI spec for chat endpoint
└── tasks.md             # Phase 2 output (from /sp.tasks)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── main.py                    # MODIFY: Update chat endpoint for persistence
│   ├── models/
│   │   ├── task.py                # UNCHANGED
│   │   ├── conversation.py        # NEW: Conversation SQLModel
│   │   └── message.py             # NEW: Message SQLModel
│   ├── schemas/
│   │   ├── task.py                # UNCHANGED
│   │   └── chat.py                # NEW: Chat request/response schemas
│   ├── services/
│   │   └── conversation_service.py # NEW: Conversation CRUD operations
│   └── db/
│       └── database.py            # MODIFY: Import new models for table creation
├── ai_agents/
│   ├── __init__.py                # UNCHANGED
│   ├── config.py                  # UNCHANGED
│   ├── main_agent.py              # UNCHANGED (critical constraint)
│   ├── task_agent.py              # UNCHANGED (critical constraint)
│   └── sessions/
│       └── db_session.py          # NEW: Custom Session implementation for SQLModel
├── mcp_server/
│   └── server.py                  # UNCHANGED
└── tests/
    ├── test_conversation.py       # NEW: Conversation model tests
    ├── test_message.py            # NEW: Message model tests
    └── test_chat_persistence.py   # NEW: Integration tests
```

**Structure Decision**: Using existing `backend/` web application structure. Adding new models, schemas, services, and a custom session implementation. The key addition is `ai_agents/sessions/db_session.py` which implements the SessionABC protocol for database-backed conversation history.

## Complexity Tracking

> No constitution violations requiring justification.

| Decision | Rationale | Alternative Considered |
|----------|-----------|------------------------|
| Custom Session vs SQLAlchemySession | SQLAlchemySession requires async engine; existing setup uses sync SQLModel | Could refactor to async, but violates "only ADD" constraint |
| Manual history loading | Provides fine-grained control over history format | Session parameter could be used but requires engine changes |

## Key Design Decisions

### Decision 1: History Injection Method

**Options Evaluated**:
1. **Session parameter with custom implementation** - Implement SessionABC protocol with SQLModel backend
2. **Manual input list construction** - Load messages from DB, format as input list, pass to Runner.run
3. **SQLAlchemySession with async engine** - Use built-in SQLAlchemySession

**Chosen**: Option 2 - Manual input list construction

**Rationale**:
- Existing codebase uses synchronous SQLModel sessions
- Adding async engine would require modifying database.py (violates constraints)
- Manual approach gives full control over history format
- Can be refactored to Session later without breaking changes

### Decision 2: Message Storage Format

**Options Evaluated**:
1. Store raw OpenAI response items (JSON blob)
2. Store normalized role/content pairs
3. Store both (denormalized for queries, full items for agent)

**Chosen**: Option 2 - Normalized role/content pairs

**Rationale**:
- Simple, queryable structure
- Easy to convert to input list format: `{"role": role, "content": content}`
- Sufficient for conversation context
- Lower storage overhead

### Decision 3: Conversation ID Generation

**Options Evaluated**:
1. Database auto-increment integer
2. UUID
3. User-specific sequential IDs

**Chosen**: Option 1 - Database auto-increment integer

**Rationale**:
- Consistent with existing Task model pattern
- Simple to reference in API calls
- Naturally ordered
- Matches spec requirement for integer conversation_id

## Implementation Approach

### Chat Endpoint Flow (Stateless)

```
1. Receive POST /api/{user_id}/chat with {message, conversation_id?}
   │
2. Validate user authentication (existing middleware)
   │
3. Resolve conversation
   ├─ If conversation_id provided and valid for user → use it
   └─ If missing or invalid → create new conversation
   │
4. Load message history from database
   │ SELECT * FROM message WHERE conversation_id = ? ORDER BY created_at
   │
5. Format history as input list
   │ [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}, ...]
   │
6. Persist user message BEFORE agent call
   │ INSERT INTO message (conversation_id, user_id, role, content)
   │
7. Call agent with history + current message
   │ result = await Runner.run(main_agent, input_list, context={"user_id": user_id})
   │
8. Extract response from result
   │ response = result.final_output
   │
9. Persist assistant message AFTER agent call
   │ INSERT INTO message (conversation_id, user_id, role, content)
   │
10. Return {conversation_id, response}
```

### Input List Format

The OpenAI Agents SDK accepts input as a list of items. For conversation history:

```python
input_list = [
    {"role": "user", "content": "Create a task for groceries"},
    {"role": "assistant", "content": "I've created a task 'groceries' with ID 1."},
    {"role": "user", "content": "Now show my tasks"},  # Current message
]

result = await Runner.run(main_agent, input_list, context={"user_id": user_id})
```

## Dependencies

### External (existing)
- FastAPI >= 0.104.1
- SQLModel >= 0.0.16
- openai-agents >= 0.0.1
- psycopg2-binary >= 2.9.9

### Internal (new)
- `src/models/conversation.py` depends on SQLModel
- `src/models/message.py` depends on SQLModel, Conversation
- `src/services/conversation_service.py` depends on models, database
- `src/main.py` (chat endpoint) depends on conversation_service

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| Long conversation history impacts performance | Monitor query times; consider pagination/truncation in future if needed |
| Agent doesn't receive context correctly | Verify input list format matches SDK expectations in tests |
| Database connection issues | Implement graceful error handling with user-friendly messages |
| Concurrent writes to same conversation | Use database transactions; accept sequential processing |

## Testing Strategy

1. **Unit Tests**
   - Conversation model CRUD
   - Message model CRUD
   - History formatting function

2. **Integration Tests**
   - Create conversation → add messages → retrieve history
   - Invalid conversation_id creates new conversation
   - User isolation (can't access other users' conversations)

3. **End-to-End Tests**
   - Full chat flow with persistence
   - Conversation survives simulated restart (clear any in-memory state)
   - AI responds with context awareness

## Next Steps

1. Run `/sp.tasks` to generate implementation tasks from this plan
2. Implement models first (Conversation, Message)
3. Implement conversation service
4. Update chat endpoint
5. Add tests
6. Create PHR for implementation work
