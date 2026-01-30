# Research: Persistent Stateless Chat Memory

**Feature**: 004-persistent-chat-memory
**Date**: 2026-01-22
**Status**: Complete

## Research Questions

### Q1: How does OpenAI Agents SDK accept conversation history?

**Findings**:

The `Runner.run()` method accepts two input formats:
1. **String** - treated as a single user message
2. **List of TResponseInputItem** - full conversation history

The list format allows passing prior conversation context:
```python
input_list = [
    {"role": "user", "content": "First message"},
    {"role": "assistant", "content": "First response"},
    {"role": "user", "content": "Follow-up message"},
]
result = await Runner.run(agent, input_list, context=context)
```

**Decision**: Use list input format to pass conversation history
**Rationale**: Allows full conversation context without modifying agents
**Alternatives Considered**:
- Session parameter (requires async engine changes)
- previous_response_id (requires storing response IDs, server-managed state)

**Sources**:
- [Running Agents - OpenAI Agents SDK](https://openai.github.io/openai-agents-python/running_agents/)
- [Runner API Reference](https://openai.github.io/openai-agents-python/ref/run/)

---

### Q2: What is the TResponseInputItem format?

**Findings**:

Input items follow the OpenAI Responses API format. For conversation history:
- User messages: `{"role": "user", "content": "..."}`
- Assistant messages: `{"role": "assistant", "content": "..."}`

The SDK's `to_input_list()` method on RunResult returns items in this format, confirming it as the expected input structure.

**Decision**: Store messages as role/content pairs and format as list of dicts
**Rationale**: Simple, queryable, directly maps to expected input format
**Alternatives Considered**:
- Store raw SDK output items (complex, JSON blobs)
- Store as serialized input list (loses queryability)

**Sources**:
- [Results - OpenAI Agents SDK](https://openai.github.io/openai-agents-python/results/)
- [Items Reference](https://openai.github.io/openai-agents-python/ref/items/)

---

### Q3: Does the SDK have built-in database session support?

**Findings**:

Yes, the SDK provides several session implementations:
1. **SQLiteSession** - lightweight, file or in-memory
2. **SQLAlchemySession** - production databases (PostgreSQL, MySQL, etc.)
3. **Custom sessions** - implement SessionABC protocol

SQLAlchemySession usage:
```python
from agents.extensions.memory import SQLAlchemySession

session = SQLAlchemySession.from_url(
    "user_123",
    url="postgresql+asyncpg://user:pass@localhost/db",
    create_tables=True
)
```

**Important constraint**: SQLAlchemySession requires **async engine** (`asyncpg`), but our codebase uses synchronous SQLModel sessions.

**Decision**: Use manual input list construction (not Session parameter)
**Rationale**:
- Existing codebase uses sync SQLModel sessions
- Refactoring to async would violate "only ADD" constraint
- Manual approach provides equivalent functionality
**Alternatives Considered**:
- Add SQLAlchemySession with new async engine (violates constraints)
- Implement custom SessionABC (still needs async, complex)

**Sources**:
- [Sessions - OpenAI Agents SDK](https://openai.github.io/openai-agents-python/sessions/)
- [SQLAlchemy Sessions](https://openai.github.io/openai-agents-python/sessions/sqlalchemy_session/)

---

### Q4: How should we handle conversation ownership validation?

**Findings**:

Current codebase pattern (from Task model and auth middleware):
- User ID comes from JWT token via middleware
- Path parameter `user_id` is validated against authenticated user
- All queries filter by `user_id`

**Decision**: Follow existing pattern
- Store `user_id` on both Conversation and Message models
- Validate conversation belongs to user before loading history
- Create new conversation if ID invalid or belongs to different user

**Rationale**: Consistent with existing security model
**Sources**: Existing codebase (src/dependencies/auth.py, src/models/task.py)

---

### Q5: What is the best storage format for messages?

**Findings**:

Options analyzed:
1. **Normalized**: Separate columns for role, content, timestamps
2. **JSON blob**: Store full SDK response items as JSON
3. **Hybrid**: Both normalized fields and JSON blob

Performance considerations:
- Normalized: Fast queries, easy filtering, indexable
- JSON: Preserves all SDK metadata, but requires parsing

**Decision**: Normalized storage (role, content as TEXT, timestamps)
**Rationale**:
- Sufficient for conversation context reconstruction
- Easy to query and filter
- No complex JSON parsing needed
- Can always add JSON column later if full metadata needed

**Alternatives Considered**:
- JSON blob (complex queries, parsing overhead)
- Hybrid (unnecessary complexity for MVP)

---

### Q6: How to handle errors gracefully?

**Findings**:

Error scenarios and handling:
1. **Invalid conversation_id**: Create new conversation (graceful fallback)
2. **Database unavailable**: Return 503 with user-friendly message
3. **Agent error**: Return polite error (existing pattern in main.py)
4. **Empty message**: Return 400 validation error

**Decision**: Follow existing error patterns with additional conversation-specific handling
**Rationale**: Consistent UX, graceful degradation

---

## Summary of Technical Decisions

| Question | Decision | Confidence |
|----------|----------|------------|
| History input method | List of input items | High |
| Item format | `{"role": str, "content": str}` | High |
| Session usage | Manual loading (not Session param) | High |
| Storage format | Normalized columns | High |
| ID generation | Auto-increment integer | High |
| Ownership validation | Filter by user_id, create new if invalid | High |

## Open Questions (None)

All technical questions have been resolved. Ready for Phase 1 design.
