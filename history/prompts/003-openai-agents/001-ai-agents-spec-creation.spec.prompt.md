---
id: 001
title: AI Agents Spec Creation
stage: spec
date: 2026-01-21
surface: agent
model: claude-opus-4-5
feature: 003-openai-agents
branch: 003-openai-agents
user: developer
command: /sp.specify
labels: ["agents", "openai-sdk", "mcp", "specification"]
links:
  spec: specs/003-openai-agents/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-openai-agents/spec.md
  - specs/003-openai-agents/checklists/requirements.md
tests:
  - N/A (spec phase)
---

## Prompt

You are now working in **PHASE 2 — AI AGENTS IMPLEMENTATION**
using **SpecKit Plus** conventions.

IMPORTANT — READ CAREFULLY:
This phase is ONLY about implementing the AI agent logic using the **OpenAI Agents SDK**.
Do NOT modify existing frontend code.
Do NOT modify existing backend code.
Do NOT implement the chat endpoint yet.
Do NOT modify MCP server – it is already implemented.

CONTEXT (RECAP)

The following are already fully implemented:

- Next.js Frontend (UI)
- FastAPI Backend
- BetterAuth Authentication
- Database: Neon PostgreSQL + SQLModel
- MCP Server with tools using **Official MCP SDK**

Your job in this phase is to implement the **AI agent layer**.

AGENT FRAMEWORK — MUST USE

You MUST implement AI agents using the **OpenAI Agents SDK (Python)** and follow its official documentation:
https://openai.github.io/openai-agents-python/

DO NOT:
- Use direct OpenAI API calls
- Use custom frameworks
- Store any state inside agents
- Bypass MCP tools

AGENT ARCHITECTURE

1. MainAgent (Orchestrator / Router)
- Purpose: route user intent to the correct sub-agent
- MUST NEVER respond to user directly
- MUST ALWAYS handoff to TaskAgent
- Must support both English and Roman Urdu

2. TaskAgent (Executor)
- Purpose: decision-maker on which MCP tool(s) to call
- Must call only one MCP tool per user intent
- Generate friendly user confirmation messages

TaskAgent must handle:
- task creation
- task listing
- task deletion
- task completion
- task update

AGENT ↔ MCP RULES (NON-NEGOTIABLE)

- AI agents MUST use MCP tools for ALL task operations
- AI agents MUST NOT access the database directly
- MCP tools are the ONLY interface allowed to read/write tasks
- Agents maintain NO memory (stateless)

LANGUAGE DETECTION

Agents must:
- Detect English vs Roman Urdu
- Provide responses in the same language the user used
- Use language detection logic within agent instructions

ERROR HANDLING

Agent must:
- Gracefully deal with non-existent tasks
- Request clarification on ambiguous inputs
- Provide helpful error messages
- Never crash

MCP TOOL USAGE

MCP server is available at: http://localhost:8001/mcp

Directory structure:
/backend/agents/
├── main_agent.py
├── task_agent.py
├── runner.py
└── init.py

STRICTLY FORBIDDEN

- Modify MCP server
- Create chat API in this phase
- Modify existing frontend code
- Modify existing backend code
- Agent accessing DB without MCP

SUCCESS CRITERIA

Phase 2 is complete if ALL are true:
- Agent logic is implemented using **OpenAI Agents SDK (Python)**
- Agent instructions use this documentation link: https://openai.github.io/openai-agents-python/
- MainAgent ONLY routes, never responds
- TaskAgent calls MCP tools correctly
- No direct database access anywhere
- Agents are stateless

STOP & WAIT FOR PHASE 3 INSTRUCTIONS

## Response snapshot

Created comprehensive specification for AI Agents Implementation (Phase 2):

1. **Feature branch created**: `003-openai-agents`
2. **Spec file created**: `specs/003-openai-agents/spec.md`
3. **Quality checklist created**: `specs/003-openai-agents/checklists/requirements.md`

Key specification highlights:
- 5 prioritized user stories covering all task CRUD operations
- Bilingual support (English + Roman Urdu)
- 15 functional requirements defining agent behavior
- 8 measurable success criteria
- 6 explicit constraints (no modifications to existing code)
- Edge cases documented
- MCP tools integration requirements specified

All checklist items passed validation.

## Outcome

- Impact: Specification document created for Phase 2 AI Agents implementation
- Tests: N/A (spec phase - no tests run)
- Files: 2 files created (spec.md, requirements.md checklist)
- Next prompts: `/sp.clarify` or `/sp.plan` to proceed to planning phase
- Reflection: Spec follows OpenAI Agents SDK patterns with clear handoff architecture (MainAgent -> TaskAgent)

## Evaluation notes (flywheel)

- Failure modes observed: None - spec completed successfully
- Graders run and results (PASS/FAIL): Manual checklist validation - PASS
- Prompt variant (if applicable): Standard /sp.specify flow
- Next experiment (smallest change to try): Proceed to planning phase with /sp.plan
