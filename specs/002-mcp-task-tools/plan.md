# Implementation Plan: MCP Server and Task Tools

**Branch**: `002-mcp-task-tools` | **Date**: 2026-01-21 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-mcp-task-tools/spec.md`

## Summary

Implement an MCP (Model Context Protocol) server module that exposes 5 task management tools (add_task, list_tasks, update_task, complete_task, delete_task) using the official MCP SDK. The server integrates with the existing FastAPI backend and uses the existing Neon PostgreSQL database via SQLModel. This is Phase 1 - MCP server only, no AI agents.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI (existing), mcp[cli] 1.25.0+, SQLModel (existing)
**Storage**: Neon PostgreSQL (existing, via `src/db/database.py`)
**Testing**: pytest (manual testing via MCP CLI and curl for Phase 1)
**Target Platform**: Linux/Windows server (same as existing backend)
**Project Type**: Web application (backend module addition)
**Performance Goals**: Tool operations complete within 2 seconds (SC-003)
**Constraints**: 50 concurrent tool invocations without degradation (SC-006)
**Scale/Scope**: Same scale as existing backend

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Constitution Rule | Status | Notes |
|-------------------|--------|-------|
| Backend must use Python FastAPI | PASS | MCP server mounts on existing FastAPI app |
| SQLModel ORM is mandatory | PASS | MCP tools use existing SQLModel Task model |
| Neon PostgreSQL only | PASS | Reuses existing database connection |
| Task ownership must be enforced | PASS | All tools require user_id and validate ownership |
| No direct database access without auth validation | PASS | Tools receive trusted user_id from caller |
| 6 defined endpoints are immutable | PASS | MCP adds new `/mcp` path, doesn't modify `/api/*` |
| No cross-user task access | PASS | All queries filter by user_id |
| Spec-Driven Development methodology | PASS | Following /sp.specify → /sp.plan → /sp.tasks flow |

**Constitution Check Result**: PASS - No violations. MCP adds new functionality without breaking existing contracts.

## Project Structure

### Documentation (this feature)

```text
specs/002-mcp-task-tools/
├── spec.md              # Feature specification
├── plan.md              # This file
├── research.md          # Phase 0 research output
├── data-model.md        # Data model documentation
├── quickstart.md        # Getting started guide
├── contracts/
│   └── mcp-tools.yaml   # MCP tools contract definition
├── checklists/
│   └── requirements.md  # Spec quality checklist
└── tasks.md             # Phase 2 output (via /sp.tasks)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── main.py              # Existing - add MCP mount
│   ├── models/
│   │   └── task.py          # Existing - NO CHANGES
│   ├── schemas/
│   │   └── task.py          # Existing - NO CHANGES
│   ├── services/
│   │   └── task_service.py  # Existing - NO CHANGES
│   ├── routers/
│   │   ├── tasks.py         # Existing - NO CHANGES
│   │   └── auth.py          # Existing - NO CHANGES
│   ├── db/
│   │   └── database.py      # Existing - NO CHANGES
│   └── dependencies/
│       └── auth.py          # Existing - NO CHANGES
├── mcp/                     # NEW: MCP module
│   ├── __init__.py          # Module exports
│   ├── server.py            # FastMCP server setup & lifespan
│   └── tools/
│       ├── __init__.py      # Tools registration
│       ├── add_task.py      # add_task tool implementation
│       ├── list_tasks.py    # list_tasks tool implementation
│       ├── update_task.py   # update_task tool implementation
│       ├── complete_task.py # complete_task tool implementation
│       └── delete_task.py   # delete_task tool implementation
└── tests/
    └── mcp/                 # NEW: MCP tests
        ├── __init__.py
        └── test_tools.py    # Tool integration tests
```

**Structure Decision**: Web application pattern with new `backend/mcp/` module added alongside existing `backend/src/`. MCP module is separate to maintain clear boundaries and avoid modifying existing code.

## Architecture Design

### Component Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI Application                     │
│  ┌──────────────────┐  ┌─────────────────────────────────┐ │
│  │  Existing API    │  │       MCP Server Module          │ │
│  │  /api/{user_id}  │  │       /mcp/mcp                  │ │
│  │                  │  │  ┌───────────────────────────┐  │ │
│  │  - tasks router  │  │  │  FastMCP("Task Tools")    │  │ │
│  │  - auth router   │  │  │                           │  │ │
│  │                  │  │  │  @mcp.tool() decorators:  │  │ │
│  │                  │  │  │  - add_task               │  │ │
│  │                  │  │  │  - list_tasks             │  │ │
│  │                  │  │  │  - update_task            │  │ │
│  │                  │  │  │  - complete_task          │  │ │
│  │                  │  │  │  - delete_task            │  │ │
│  │                  │  │  └───────────────────────────┘  │ │
│  └────────┬─────────┘  └─────────────┬───────────────────┘ │
│           │                          │                       │
│           └──────────┬───────────────┘                       │
│                      │                                        │
│           ┌──────────▼──────────┐                            │
│           │   Database Layer    │                            │
│           │  (src/db/database)  │                            │
│           │                     │                            │
│           │  - get_db_session() │                            │
│           │  - SQLModel ORM     │                            │
│           └──────────┬──────────┘                            │
│                      │                                        │
└──────────────────────┼────────────────────────────────────────┘
                       │
              ┌────────▼────────┐
              │  Neon PostgreSQL │
              │    (Task table)  │
              └──────────────────┘
```

### Integration Pattern

1. **MCP Server Creation** (`mcp/server.py`):
   ```python
   from mcp.server.fastmcp import FastMCP

   mcp = FastMCP("Task Tools", stateless_http=True, json_response=True)
   ```

2. **Tool Registration** (`mcp/tools/*.py`):
   ```python
   from mcp.server import mcp

   @mcp.tool()
   async def add_task(user_id: str, title: str, description: str | None = None) -> dict:
       """Create a new task for a user."""
       # Implementation
   ```

3. **FastAPI Integration** (`src/main.py` modification):
   ```python
   from mcp.server import mcp, get_mcp_app

   # Get MCP ASGI app
   mcp_app = get_mcp_app()

   # Combine lifespans
   app = FastAPI(lifespan=combined_lifespan)

   # Mount MCP
   app.mount("/mcp", mcp_app)
   ```

### Data Flow

```
AI Client Request
       │
       ▼
┌──────────────────┐
│ POST /mcp/mcp    │  (Streamable HTTP)
│ JSON-RPC call    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ FastMCP Server   │
│ Route to tool    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Tool Function    │
│ (e.g., add_task) │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ get_db_session() │
│ Context manager  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ SQLModel Query   │
│ Task model       │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Neon PostgreSQL  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Response Dict    │
│ {task_id, status,│
│  title}          │
└──────────────────┘
```

## Key Decisions

| Decision | Rationale | Alternatives Rejected |
|----------|-----------|----------------------|
| Use official `mcp` package | Requirement mandates "Official MCP SDK ONLY" | Standalone `fastmcp` package (not official) |
| Mount at `/mcp` path | Clear separation from existing `/api/` routes | Root mount (would conflict) |
| Separate `mcp/` directory | No modification to existing code as required | Adding to `src/` (violates constraints) |
| Use `get_db_session()` directly | Stateless design, matches existing pattern | Dependency injection (not available in MCP context) |
| Streamable HTTP transport | Production-ready, enables remote access | STDIO (local only), SSE (deprecated) |

## Dependencies

### New Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| mcp[cli] | ^1.25.0 | Official MCP SDK with CLI tools |

### Existing Dependencies (unchanged)

- fastapi
- sqlmodel
- uvicorn
- python-dotenv

## Risk Analysis

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| MCP lifespan conflicts with existing FastAPI lifespan | Medium | High | Use `combine_lifespans()` utility |
| MCP SDK version incompatibility | Low | Medium | Pin to known-working version |
| Database session not properly closed in tools | Medium | High | Use context manager pattern consistently |
| MCP endpoint path confusion (/mcp vs /mcp/mcp) | Medium | Low | Document clearly in quickstart.md |

## ADR Suggestion

📋 Architectural decision detected: **MCP SDK Selection and Integration Pattern**

This is a significant architectural decision because:
1. Introduces new external dependency (MCP SDK)
2. Establishes pattern for AI tool integration
3. Affects how future AI capabilities are added

Document reasoning and tradeoffs? Run `/sp.adr mcp-sdk-integration`

## Files to Create

1. `backend/mcp/__init__.py` - Module initialization
2. `backend/mcp/server.py` - FastMCP server setup
3. `backend/mcp/tools/__init__.py` - Tools package initialization
4. `backend/mcp/tools/add_task.py` - Add task tool
5. `backend/mcp/tools/list_tasks.py` - List tasks tool
6. `backend/mcp/tools/update_task.py` - Update task tool
7. `backend/mcp/tools/complete_task.py` - Complete task tool
8. `backend/mcp/tools/delete_task.py` - Delete task tool
9. `backend/tests/mcp/__init__.py` - Test package
10. `backend/tests/mcp/test_tools.py` - Tool tests

## Files to Modify

1. `backend/src/main.py` - Add MCP server mount (minimal change)
2. `backend/pyproject.toml` - Add mcp[cli] dependency

## Phase 2 Ready

This plan is ready for `/sp.tasks` to generate actionable implementation tasks.

**Next Step**: Run `/sp.tasks` to create tasks.md with implementation checklist.
