# Data Model: AI Agents Implementation

**Feature**: 003-openai-agents
**Date**: 2026-01-21

## Overview

This feature implements AI agents for the task management chatbot. Agents do not have persistent database entities - they are stateless components that process user messages and interact with the existing MCP tools.

## Agent Entities (Runtime Objects)

### MainAgent

**Purpose**: Orchestrator that routes user requests to specialized agents.

| Attribute | Type | Description |
|-----------|------|-------------|
| name | str | "MainAgent" |
| instructions | str | System prompt defining routing behavior |
| handoffs | list[Agent] | List of agents to delegate to (TaskAgent) |
| model | str | LLM model identifier (e.g., "gpt-4o") |

**Behavior Rules**:
- NEVER responds directly to users
- ALWAYS hands off task-related requests to TaskAgent
- Detects user language (English/Roman Urdu)
- Passes language context to handoff

### TaskAgent

**Purpose**: Executes task operations by calling MCP tools.

| Attribute | Type | Description |
|-----------|------|-------------|
| name | str | "TaskAgent" |
| instructions | str | System prompt for task operations |
| mcp_servers | list[MCPServer] | Connected MCP server instances |
| model | str | LLM model identifier |

**Behavior Rules**:
- Calls exactly ONE MCP tool per user intent
- Generates user-friendly confirmation messages
- Responds in user's detected language
- Handles errors gracefully

## MCP Tool Interfaces (Pre-existing)

These are the tools exposed by the MCP server that TaskAgent will call:

### add_task

```python
def add_task(user_id: str, title: str, description: str | None = None) -> dict:
    """Create a new task for a user."""
    # Returns: {"task_id": int, "status": "pending", "title": str}
    # Or: {"error": str, "message": str}
```

### list_tasks

```python
def list_tasks(user_id: str, status: str = "all") -> dict:
    """Retrieve tasks for a user with optional status filter."""
    # Returns: {"tasks": [{"task_id": int, "status": str, "title": str}, ...], "count": int}
    # Or: {"error": str, "message": str}
```

### update_task

```python
def update_task(
    user_id: str,
    task_id: int,
    title: str | None = None,
    description: str | None = None
) -> dict:
    """Update the title and/or description of an existing task."""
    # Returns: {"task_id": int, "status": str, "title": str}
    # Or: {"error": str, "message": str}
```

### complete_task

```python
def complete_task(user_id: str, task_id: int) -> dict:
    """Mark a task as completed."""
    # Returns: {"task_id": int, "status": "completed", "title": str}
    # Or: {"error": str, "message": str}
```

### delete_task

```python
def delete_task(user_id: str, task_id: int) -> dict:
    """Permanently delete a task."""
    # Returns: {"task_id": int, "status": str, "title": str}
    # Or: {"error": str, "message": str}
```

## Runner Context

**Purpose**: Execution context passed to agent runs.

| Attribute | Type | Description |
|-----------|------|-------------|
| user_id | str | Authenticated user's ID (required for MCP tools) |
| user_input | str | The user's message to process |

## Response Types

### AgentResponse

The final output from agent execution:

| Field | Type | Description |
|-------|------|-------------|
| final_output | str | The response message to show the user |
| tool_calls | list | Record of MCP tools called (for debugging) |

## State Management

**Key Design Decision**: All agents are **stateless**.

- No conversation history stored in agents
- Each invocation is independent
- User context (user_id) provided per-call
- MCP tools handle all data persistence

## Entity Relationships

```
┌──────────────────┐
│   User Input     │
│   + user_id      │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│   MainAgent      │
│   (Routes)       │
└────────┬─────────┘
         │ handoff
         ▼
┌──────────────────┐
│   TaskAgent      │
│   (Executes)     │
└────────┬─────────┘
         │ MCP tool call
         ▼
┌──────────────────┐
│   MCP Server     │
│   (localhost:    │
│    8001/mcp)     │
└────────┬─────────┘
         │ database operations
         ▼
┌──────────────────┐
│   PostgreSQL     │
│   (Neon)         │
└──────────────────┘
```

## Validation Rules

### Input Validation (handled by MCP tools)

| Field | Rule | Error Response |
|-------|------|----------------|
| user_id | Required, non-empty | `{"error": "validation_error", "message": "user_id is required"}` |
| title | 1-255 characters | `{"error": "validation_error", "message": "title must be between 1 and 255 characters"}` |
| description | Max 1000 characters | `{"error": "validation_error", "message": "description must not exceed 1000 characters"}` |
| task_id | Positive integer | `{"error": "validation_error", "message": "task_id must be a positive integer"}` |
| status | "all", "pending", "completed" | `{"error": "validation_error", "message": "Invalid status filter"}` |

### Agent-Level Validation

- Ambiguous input → Request clarification
- Task reference by title → Prompt for task ID
- Long input exceeding limits → Inform user of limits
