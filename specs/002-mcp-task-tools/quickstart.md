# Quickstart: MCP Server and Task Tools

**Feature**: 002-mcp-task-tools
**Date**: 2026-01-21

## Prerequisites

- Python 3.11+
- Existing backend running (`backend/src/main.py`)
- Neon PostgreSQL database configured
- Environment variables set (`.env` file)

## Installation

Add the MCP SDK dependency:

```bash
cd backend
uv add "mcp[cli]"
# or
pip install "mcp[cli]"
```

## Project Structure

After implementation, the MCP module will be located at:

```
backend/
├── src/
│   ├── main.py           # Existing (will import mcp module)
│   └── ...               # Existing code unchanged
├── mcp/
│   ├── __init__.py       # MCP module exports
│   ├── server.py         # FastMCP server setup
│   └── tools/
│       ├── __init__.py   # Tools module exports
│       ├── add_task.py   # add_task tool
│       ├── list_tasks.py # list_tasks tool
│       ├── update_task.py# update_task tool
│       ├── complete_task.py # complete_task tool
│       └── delete_task.py# delete_task tool
└── pyproject.toml        # Updated with mcp dependency
```

## Running the Server

The MCP server is mounted on the existing FastAPI application:

```bash
cd backend
uv run uvicorn src.main:app --reload
```

The MCP endpoint will be available at: `http://localhost:8000/mcp/mcp`

## Testing MCP Tools

### Using MCP CLI (if available)

```bash
# List available tools
mcp tools http://localhost:8000/mcp/mcp

# Call add_task
mcp call http://localhost:8000/mcp/mcp add_task \
  --user_id "test-user-123" \
  --title "My first task" \
  --description "Created via MCP"
```

### Using curl (Streamable HTTP)

```bash
# Example: Call add_task tool
curl -X POST http://localhost:8000/mcp/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "tools/call",
    "params": {
      "name": "add_task",
      "arguments": {
        "user_id": "test-user-123",
        "title": "My first task",
        "description": "Created via MCP"
      }
    },
    "id": 1
  }'
```

### Using Python

```python
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

async def test_add_task():
    async with streamablehttp_client("http://localhost:8000/mcp/mcp") as client:
        async with ClientSession(*client) as session:
            await session.initialize()

            # Call add_task tool
            result = await session.call_tool(
                "add_task",
                arguments={
                    "user_id": "test-user-123",
                    "title": "My first task",
                    "description": "Created via MCP"
                }
            )
            print(result)
```

## Available Tools

| Tool | Purpose | Required Params |
|------|---------|-----------------|
| `add_task` | Create a new task | user_id, title |
| `list_tasks` | List user's tasks | user_id |
| `update_task` | Modify task title/description | user_id, task_id |
| `complete_task` | Mark task as done | user_id, task_id |
| `delete_task` | Remove a task | user_id, task_id |

## Common Responses

### Success (add_task)
```json
{
  "task_id": 1,
  "status": "pending",
  "title": "My first task"
}
```

### Success (list_tasks)
```json
{
  "tasks": [
    {"task_id": 1, "status": "pending", "title": "My first task"},
    {"task_id": 2, "status": "completed", "title": "Done task"}
  ],
  "count": 2
}
```

### Error (not_found)
```json
{
  "error": "not_found",
  "message": "Task with id 999 not found for user"
}
```

## Verification Checklist

- [ ] MCP server starts without errors
- [ ] `add_task` creates tasks in database
- [ ] `list_tasks` returns user's tasks
- [ ] `update_task` modifies existing tasks
- [ ] `complete_task` marks tasks as completed
- [ ] `delete_task` removes tasks
- [ ] Existing REST API at `/api/` still works
- [ ] Health check at `/health` still works

## Troubleshooting

### "RuntimeError: Task group is not initialized"
- Ensure the MCP app lifespan is passed to FastAPI
- Check that `combine_lifespans()` is used correctly

### "404 Not Found" on /mcp
- The full path is `/mcp/mcp` (mount path + internal path)
- Try `http://localhost:8000/mcp/mcp`

### Database connection errors
- Verify `DATABASE_URL` in `.env`
- Check Neon PostgreSQL is accessible
- Ensure existing database works via REST API first
