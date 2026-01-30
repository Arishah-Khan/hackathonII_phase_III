---
id: 001
title: MCP Task Tools Specification
stage: spec
date: 2026-01-21
surface: agent
model: claude-opus-4-5-20251101
feature: 002-mcp-task-tools
branch: 002-mcp-task-tools
user: developer
command: /sp.specify
labels: ["mcp", "task-tools", "phase1", "specification"]
links:
  spec: specs/002-mcp-task-tools/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/002-mcp-task-tools/spec.md
  - specs/002-mcp-task-tools/checklists/requirements.md
tests:
  - N/A (spec phase)
---

## Prompt

You are now in **PHASE 1 — MCP SERVER & TOOLS IMPLEMENTATION**.

READ CAREFULLY:
This phase is ONLY about building the MCP server and task tools.
Do NOT implement AI agents.
Do NOT implement chat endpoints.
Do NOT modify existing code.

CONTEXT (RECAP)

- Frontend already exists
- Backend already exists
- Database already exists
- Authentication already exists

This phase must ADD MCP functionality without breaking anything.

MCP SERVER REQUIREMENTS (MANDATORY)

MCP SDK RULE (CRITICAL)
You MUST use the **Official MCP SDK ONLY**.

Official documentation:
https://modelcontextprotocol.io/docs/getting-started

Do NOT:
- Implement a custom MCP-like system
- Fake MCP behavior
- Skip SDK abstractions

MCP SERVER ARCHITECTURE

- MCP server MUST be a separate module
- MCP server MUST be stateless
- MCP server MUST expose tools over HTTP
- MCP server MUST NOT store memory

MCP TOOLS TO IMPLEMENT

Each tool:
- Performs ONE task operation
- Uses SQLModel
- Reads/Writes to EXISTING Neon PostgreSQL DB
- Stores NO state in memory

Required Tools:
1. add_task - Inputs: user_id, title, description (optional); Output: task_id, status, title
2. list_tasks - Inputs: user_id, status (all | pending | completed); Output: list of tasks
3. update_task - Inputs: user_id, task_id, title (optional), description (optional); Output: task_id, status, title
4. complete_task - Inputs: user_id, task_id; Output: task_id, status, title
5. delete_task - Inputs: user_id, task_id; Output: task_id, status, title

DATABASE RULES
- Reuse existing Task table
- Do NOT modify existing schema
- Do NOT add foreign keys or constraints
- Use existing DB session management

EXPECTED OUTPUT STRUCTURE
```
/backend/mcp/
  ├── server.py
  ├── tools/
  │   ├── add_task.py
  │   ├── list_tasks.py
  │   ├── update_task.py
  │   ├── complete_task.py
  │   └── delete_task.py
  └── __init__.py
```

TESTING REQUIREMENTS
- Each MCP tool must be callable independently
- MCP server must run without AI agents
- Tools must correctly update the database

STRICTLY FORBIDDEN IN PHASE 1
- AI Agents SDK
- Chat API
- Frontend changes
- Authentication changes
- In-memory state

## Response snapshot

Created comprehensive specification for MCP Server and Task Tools:

1. **Feature Branch**: `002-mcp-task-tools` created and checked out
2. **Specification File**: `specs/002-mcp-task-tools/spec.md` with:
   - 5 prioritized user stories (P1-P3) covering all tool operations
   - 13 acceptance scenarios in Given/When/Then format
   - 6 edge cases identified
   - 12 functional requirements
   - 6 measurable success criteria
   - Clear assumptions, constraints, and out-of-scope items

3. **Quality Checklist**: `specs/002-mcp-task-tools/checklists/requirements.md` - all items passed

Key research conducted:
- Explored existing backend structure (Task model, database session management, main.py)
- Retrieved MCP SDK documentation from official sources
- Identified FastMCP integration pattern with FastAPI using `streamable_http_app()`

## Outcome

- Impact: Created complete specification for Phase 1 MCP implementation
- Tests: N/A (specification phase)
- Files: 2 files created (spec.md, requirements.md)
- Next prompts: `/sp.plan` to create implementation plan, `/sp.tasks` to generate tasks
- Reflection: Specification is well-bounded and ready for planning; all clarifications resolved

## Evaluation notes (flywheel)

- Failure modes observed: None - specification completed successfully
- Graders run and results (PASS/FAIL): Checklist validation PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Proceed to `/sp.plan` for architecture design
