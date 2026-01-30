# Quickstart: AI Agents Implementation

**Feature**: 003-openai-agents
**Date**: 2026-01-21

## Prerequisites

1. **Python 3.11+** installed
2. **Backend running** at `localhost:8000`
3. **MCP server** accessible at `localhost:8001/mcp`
4. **OpenAI API key** configured

## Installation

### 1. Add Dependencies

Add to `backend/pyproject.toml`:

```toml
dependencies = [
    # ... existing dependencies
    "openai-agents>=0.1.0",
]
```

### 2. Install Package

```bash
cd backend
uv sync
# or
pip install openai-agents
```

### 3. Configure Environment

Ensure `.env` has OpenAI API key:

```env
OPENAI_API_KEY=sk-...
```

## Quick Test

### Test Agent Directly (Python REPL)

```python
import asyncio
from ai_agents import run_agent

async def test():
    # Test task creation
    response = await run_agent(
        user_input="Create a task to buy groceries",
        user_id="test-user-123"
    )
    print(response)

asyncio.run(test())
```

Expected output:
```
Task created successfully! Your new task "buy groceries" has been added with ID 1.
```

### Test Bilingual Support

```python
# English
response = await run_agent("Show my tasks", user_id="test-user-123")

# Roman Urdu
response = await run_agent("Meri tasks dikhao", user_id="test-user-123")
```

## Module Usage

### Async Usage

```python
from ai_agents import run_agent

async def handle_chat_message(user_input: str, user_id: str) -> str:
    response = await run_agent(user_input, user_id)
    return response
```

### Sync Usage

```python
from ai_agents import run_agent_sync

def handle_chat_message(user_input: str, user_id: str) -> str:
    response = run_agent_sync(user_input, user_id)
    return response
```

## Supported Operations

| User Says (English) | User Says (Roman Urdu) | Operation |
|---------------------|------------------------|-----------|
| "Create a task to..." | "Task banana hai..." | Create Task |
| "Show my tasks" | "Meri tasks dikhao" | List Tasks |
| "Complete task 5" | "Task 5 complete karo" | Complete Task |
| "Update task 3 title to..." | "Task 3 ki title change karo..." | Update Task |
| "Delete task 7" | "Task 7 delete karo" | Delete Task |

## Error Handling

The agent handles errors gracefully:

```python
# Non-existent task
response = await run_agent("Complete task 999", user_id="test-user")
# Returns: "Task with id 999 was not found. Please check the task ID."

# Ambiguous input
response = await run_agent("task", user_id="test-user")
# Returns: "I'm not sure what you'd like to do. Would you like to create a task, view your tasks, or manage an existing task?"
```

## Architecture Overview

```
User Input
    │
    ▼
MainAgent (Router)
    │
    ▼ handoff
TaskAgent (Executor)
    │
    ▼ MCP tool call
MCP Server (localhost:8001)
    │
    ▼ database
PostgreSQL (Neon)
```

## Troubleshooting

### MCP Connection Failed

```
Error: Unable to connect to MCP server
```

**Solution**: Ensure the backend is running with MCP server:
```bash
cd backend
uv run uvicorn src.main:app --host 0.0.0.0 --port 8001
```

### OpenAI API Error

```
Error: Invalid API key
```

**Solution**: Check `OPENAI_API_KEY` in `.env` file

### Agent Not Responding

**Solution**: Check agent turn limit - simplify request or increase `max_turns` in runner config

## Next Steps

After Phase 2 (agents implementation):
- Phase 3 will add chat API endpoint
- Frontend will connect to chat API
- Full end-to-end testing

## File Structure After Implementation

```
backend/
├── ai_agents/
│   ├── __init__.py       # Module exports
│   ├── main_agent.py     # MainAgent definition
│   ├── task_agent.py     # TaskAgent definition
│   └── runner.py         # Execution runner
├── mcp_server/           # (existing)
├── src/                  # (existing)
└── pyproject.toml        # Updated dependencies
```
