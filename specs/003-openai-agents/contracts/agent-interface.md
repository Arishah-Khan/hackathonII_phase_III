# Agent Interface Contract

**Feature**: 003-openai-agents
**Date**: 2026-01-21

## Overview

This document defines the interface contracts for the AI agents module. Since this phase does NOT create API endpoints, these contracts define the internal Python interfaces for agent components.

## Module Structure

```
backend/agents/
├── __init__.py       # Module exports
├── main_agent.py     # MainAgent definition
├── task_agent.py     # TaskAgent definition
└── runner.py         # Agent execution runner
```

## Interface Contracts

### 1. MainAgent Interface

**File**: `backend/agents/main_agent.py`

```python
from agents import Agent

def create_main_agent(task_agent: Agent) -> Agent:
    """
    Create the MainAgent orchestrator.

    Args:
        task_agent: The TaskAgent instance to hand off to

    Returns:
        Agent: Configured MainAgent that routes to TaskAgent

    Contract:
        - MainAgent MUST have handoff to TaskAgent
        - MainAgent MUST NOT have any tools (only handoffs)
        - MainAgent instructions MUST specify never to respond directly
    """
    pass
```

**Instruction Requirements**:
- MUST include: "You are a routing agent. Never respond to users directly."
- MUST include: "Always hand off task-related requests to TaskAgent."
- MUST include: Language detection instructions
- MUST include: Examples of Roman Urdu task requests

### 2. TaskAgent Interface

**File**: `backend/agents/task_agent.py`

```python
from agents import Agent
from agents.mcp import MCPServerStreamableHttp

async def create_task_agent(mcp_server: MCPServerStreamableHttp) -> Agent:
    """
    Create the TaskAgent that handles task operations.

    Args:
        mcp_server: Connected MCP server instance

    Returns:
        Agent: Configured TaskAgent with MCP tools

    Contract:
        - TaskAgent MUST be connected to MCP server
        - TaskAgent MUST call exactly one MCP tool per request
        - TaskAgent MUST respond in user's language
    """
    pass
```

**Instruction Requirements**:
- MUST include: "You handle task management operations."
- MUST include: "Call exactly ONE MCP tool to fulfill the user's request."
- MUST include: Tool selection guidance for each operation type
- MUST include: "Respond in the same language the user used."
- MUST include: Error handling instructions

**Tool Mapping** (in instructions):
| User Intent | MCP Tool |
|-------------|----------|
| Create task | `add_task` |
| List/show tasks | `list_tasks` |
| Update task | `update_task` |
| Complete task | `complete_task` |
| Delete task | `delete_task` |

### 3. Runner Interface

**File**: `backend/agents/runner.py`

```python
from typing import Optional

async def run_agent(
    user_input: str,
    user_id: str,
    mcp_url: str = "http://localhost:8001/mcp"
) -> str:
    """
    Execute the agent workflow for a user message.

    Args:
        user_input: The user's natural language message
        user_id: The authenticated user's ID
        mcp_url: URL of the MCP server (default: localhost:8001)

    Returns:
        str: The agent's response message

    Raises:
        AgentExecutionError: If agent execution fails

    Contract:
        - MUST establish MCP connection before running
        - MUST pass user_id context to agents
        - MUST return final_output from agent run
        - MUST handle errors gracefully (return error message, not exception)
    """
    pass


def run_agent_sync(
    user_input: str,
    user_id: str,
    mcp_url: str = "http://localhost:8001/mcp"
) -> str:
    """
    Synchronous wrapper for run_agent.

    Same contract as run_agent but runs synchronously.
    """
    pass
```

### 4. Module Exports

**File**: `backend/agents/__init__.py`

```python
"""
AI Agents module for task management chatbot.

Usage:
    from agents import run_agent, run_agent_sync

    # Async
    response = await run_agent("Create a task to buy milk", user_id="123")

    # Sync
    response = run_agent_sync("Show my tasks", user_id="123")
"""

from .runner import run_agent, run_agent_sync
from .main_agent import create_main_agent
from .task_agent import create_task_agent

__all__ = [
    "run_agent",
    "run_agent_sync",
    "create_main_agent",
    "create_task_agent",
]
```

## Error Handling Contract

All agent functions MUST handle these error scenarios:

| Error Type | Handling | User Message |
|------------|----------|--------------|
| MCP Connection Failed | Catch exception | "I'm having trouble connecting to the task service. Please try again." |
| MaxTurnsExceeded | Catch exception | "I'm having trouble processing your request. Please try again with a simpler request." |
| MCP Tool Error | Parse error response | Forward MCP error message in user's language |
| Task Not Found | Parse MCP response | "Task [id] was not found. Please check the task ID." |
| Validation Error | Parse MCP response | Forward validation message |

## Context Passing Contract

The `user_id` MUST be available to MCP tool calls. Two approaches:

**Option A: Instruction Injection**
```python
instructions = f"""
...
The current user_id is: {user_id}
Always use this user_id when calling MCP tools.
"""
```

**Option B: Context Parameter** (if SDK supports)
```python
result = await Runner.run(
    agent,
    user_input,
    context={"user_id": user_id}
)
```

The implementation MUST use whichever approach the SDK supports best.

## Non-Functional Requirements

### Stateless Guarantee

```python
# CORRECT: Create agents per-request or use immutable configs
async def run_agent(user_input: str, user_id: str) -> str:
    async with MCPServerStreamableHttp(...) as mcp:
        agent = create_task_agent(mcp)  # Fresh instance
        # ... run

# INCORRECT: Reusing stateful agents
_cached_agent = None  # DON'T DO THIS

def run_agent(user_input: str, user_id: str) -> str:
    global _cached_agent
    if _cached_agent is None:
        _cached_agent = create_task_agent(...)
    # This violates stateless requirement
```

### Timeout Contract

MCP connections MUST have reasonable timeouts:
- Connection timeout: 10 seconds
- Request timeout: 30 seconds

### Logging Contract (Optional)

If logging is implemented:
- Log agent invocation with timestamp
- Log MCP tool calls (tool name, not full args for privacy)
- Log errors with stack traces
- Do NOT log user_id or full user messages in production
