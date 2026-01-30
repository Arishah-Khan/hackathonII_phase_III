# Implementation Plan: AI Agents Implementation

**Branch**: `003-openai-agents` | **Date**: 2026-01-21 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-openai-agents/spec.md`

## Summary

Implement AI agents using the OpenAI Agents SDK for a task management chatbot. The system consists of two agents: MainAgent (orchestrator/router) and TaskAgent (executor). MainAgent routes user requests to TaskAgent, which calls MCP tools to perform task CRUD operations. Agents support bilingual input/output (English and Roman Urdu) and are completely stateless.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: OpenAI Agents SDK (`openai-agents`), FastMCP (existing), SQLModel (existing)
**Storage**: N/A (agents are stateless; MCP tools handle persistence via existing PostgreSQL)
**Testing**: pytest with async support (`pytest-asyncio`)
**Target Platform**: Linux/Windows server (localhost development)
**Project Type**: Web application backend extension
**Performance Goals**: Agent response within 5 seconds for simple operations
**Constraints**: No direct database access, MCP-only interface, stateless design
**Scale/Scope**: Single user per request, 5 MCP tools exposed

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Notes |
|------|--------|-------|
| Backend must use Python FastAPI | PASS | Agents extend existing FastAPI backend |
| SQLModel ORM mandatory | PASS | MCP tools use SQLModel; agents don't access DB |
| No direct database access without auth | PASS | Agents use MCP tools only; MCP validates user_id |
| RESTful principles | PASS | Stateless agent design aligns with REST |
| Spec-Driven Development | PASS | Following SDD with spec → plan → tasks |
| No hardcoding secrets | PASS | OpenAI key via environment variable |

**Post-Design Re-check**: All gates pass. No violations requiring justification.

## Project Structure

### Documentation (this feature)

```text
specs/003-openai-agents/
├── plan.md              # This file
├── spec.md              # Feature specification
├── research.md          # Phase 0 research findings
├── data-model.md        # Agent entity definitions
├── quickstart.md        # Implementation quickstart guide
├── contracts/           # Interface contracts
│   └── agent-interface.md
└── tasks.md             # Phase 2 output (created by /sp.tasks)
```

### Source Code (repository root)

```text
backend/
├── agents/                   # NEW: AI Agents module
│   ├── __init__.py          # Module exports
│   ├── main_agent.py        # MainAgent (orchestrator)
│   ├── task_agent.py        # TaskAgent (executor)
│   └── runner.py            # Agent execution runner
├── mcp_server/              # EXISTING: MCP server (DO NOT MODIFY)
│   ├── server.py
│   └── tools/
├── src/                     # EXISTING: FastAPI app (DO NOT MODIFY)
│   ├── main.py
│   ├── models/
│   ├── routers/
│   └── ...
├── tests/                   # Test files
│   └── agents/              # NEW: Agent tests
│       ├── test_main_agent.py
│       ├── test_task_agent.py
│       └── test_runner.py
└── pyproject.toml           # MODIFY: Add openai-agents dependency
```

**Structure Decision**: Web application backend extension. New `agents/` module added to existing backend without modifying MCP server or FastAPI routes.

## Component Design

### 1. MainAgent Component

**File**: `backend/ai_agents/main_agent.py`

**Responsibilities**:
- Parse user input to understand intent
- Detect language (English vs Roman Urdu)
- Route ALL task requests to TaskAgent via handoff
- Never respond directly to users

**Key Design Decisions**:
- Uses SDK `Agent` class with `handoffs` parameter
- Instructions crafted to prevent direct responses
- No tools configured (routing only)

**Instruction Template** (abbreviated):
```
You are a routing agent for a task management chatbot.

CRITICAL RULES:
1. You MUST NEVER respond to users directly
2. You MUST ALWAYS hand off task-related requests to TaskAgent
3. Detect the user's language and pass context

Language Detection:
- English: Hand off with English context
- Roman Urdu (Urdu in Latin script): Hand off with Roman Urdu context

Examples of Roman Urdu:
- "Mujhe task banana hai" → Task creation request
- "Meri tasks dikhao" → Task listing request
...
```

### 2. TaskAgent Component

**File**: `backend/ai_agents/task_agent.py`

**Responsibilities**:
- Receive handoff from MainAgent
- Determine correct MCP tool for user's intent
- Call exactly ONE MCP tool
- Format user-friendly response in detected language

**Key Design Decisions**:
- Connected to MCP server via `MCPServerStreamableHttp`
- Instructions include tool selection logic
- Response language matches user input

**Tool Selection Matrix** (in instructions):
| Intent Keywords | MCP Tool | Required Params |
|-----------------|----------|-----------------|
| create, add, new, banana | `add_task` | title, optional description |
| show, list, view, dikhao | `list_tasks` | optional status filter |
| update, change, edit, modify | `update_task` | task_id, new values |
| complete, done, finish, complete | `complete_task` | task_id |
| delete, remove, hata | `delete_task` | task_id |

### 3. Runner Component

**File**: `backend/ai_agents/runner.py`

**Responsibilities**:
- Establish MCP server connection
- Configure agent instances with user context
- Execute agent loop to completion
- Handle errors and return responses

**Key Design Decisions**:
- Async-first design with sync wrapper
- User_id injected into agent instructions per-request
- Connection timeout: 10s, request timeout: 30s
- Error messages returned (not raised) for user-facing errors

**Execution Flow**:
```
1. Connect to MCP server
2. Create TaskAgent with MCP connection
3. Create MainAgent with TaskAgent handoff
4. Inject user_id into instructions
5. Run agent with Runner.run()
6. Return final_output
```

### 4. Module Initialization

**File**: `backend/ai_agents/__init__.py`

**Exports**:
- `run_agent`: Async agent execution
- `run_agent_sync`: Sync wrapper
- `create_main_agent`: MainAgent factory
- `create_task_agent`: TaskAgent factory

## Dependencies

### New Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `openai-agents` | >=0.1.0 | OpenAI Agents SDK |

### Existing Dependencies (no changes)

- `fastapi` - Web framework
- `mcp[cli]` - MCP server implementation
- `sqlmodel` - ORM (used by MCP tools)
- `python-dotenv` - Environment variables

## Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Yes | OpenAI API key for agent LLM |
| `MCP_SERVER_URL` | No | MCP server URL (default: `http://localhost:8001/mcp`) |

### Agent Configuration

| Setting | Value | Rationale |
|---------|-------|-----------|
| Model | `gpt-4o` or latest | Best language understanding |
| Max Turns | 10 | Prevent infinite loops |
| Connection Timeout | 10s | Fast failure on connection issues |
| Request Timeout | 30s | Allow time for DB operations |

## Error Handling Strategy

| Error Type | Detection | Response |
|------------|-----------|----------|
| MCP Connection | `ConnectionError` | "Unable to connect to task service. Please try again." |
| Max Turns | `MaxTurnsExceeded` | "Request too complex. Please simplify." |
| Task Not Found | MCP returns `{"error": "not_found"}` | "Task [id] not found. Check the ID." |
| Validation Error | MCP returns `{"error": "validation_error"}` | Forward MCP message |
| Ambiguous Input | Agent can't determine intent | "What would you like to do? Create, view, or manage a task?" |

## Testing Strategy

### Unit Tests

| Test File | Coverage |
|-----------|----------|
| `test_main_agent.py` | MainAgent creation, instruction validation |
| `test_task_agent.py` | TaskAgent creation, MCP connection |
| `test_runner.py` | Runner execution, error handling |

### Integration Tests

| Scenario | Test |
|----------|------|
| Create task | Send "Create task X" → Verify task created via MCP |
| List tasks | Send "Show tasks" → Verify task list returned |
| Complete task | Send "Complete task N" → Verify status changed |
| Roman Urdu | Send "Meri tasks dikhao" → Verify Roman Urdu response |
| Error handling | Send "Complete task 999" → Verify error message |

### Test Fixtures

- Mock MCP server for unit tests
- Real MCP server for integration tests (requires test database)

## Implementation Order

1. **Setup**: Add `openai-agents` to dependencies
2. **TaskAgent**: Implement first (core functionality)
3. **MainAgent**: Implement with TaskAgent handoff
4. **Runner**: Implement execution wrapper
5. **Module Init**: Export functions
6. **Tests**: Unit tests then integration tests

## Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| SDK version incompatibility | High | Pin version, test thoroughly |
| MCP transport issues | Medium | Extensive connection error handling |
| Language detection inaccuracy | Medium | Clear instructions with examples |
| OpenAI API costs | Low | Efficient prompts, caching where possible |

## ADR Suggestions

Based on this plan, the following architectural decisions should be documented:

1. **ADR: Agent Framework Selection** - Why OpenAI Agents SDK over alternatives (LangChain, custom)
2. **ADR: Stateless Agent Design** - Why agents maintain no state between invocations

Run `/sp.adr` to create these ADRs if needed.

## Success Validation

Before marking Phase 2 complete:

- [ ] All 4 agent module files created
- [ ] `openai-agents` added to dependencies
- [ ] Unit tests pass
- [ ] Integration tests pass (if MCP server available)
- [ ] English task creation works
- [ ] Roman Urdu task listing works
- [ ] Error scenarios handled gracefully
- [ ] No direct database access in agent code

## Next Steps

After this plan is approved:
1. Run `/sp.tasks` to generate implementation tasks
2. Implement tasks in order
3. Run tests to validate
4. Phase 3 will add chat API endpoint
