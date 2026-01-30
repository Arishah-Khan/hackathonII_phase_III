# Research: MCP Server and Task Tools

**Feature**: 002-mcp-task-tools
**Date**: 2026-01-21

## Research Questions

### 1. Which MCP SDK to Use?

**Decision**: Use the official `mcp` package from modelcontextprotocol

**Rationale**:
- The official `mcp` package (v1.25.0) includes FastMCP integrated at `mcp.server.fastmcp`
- Meets the requirement to use "Official MCP SDK ONLY"
- FastMCP 1.0 was incorporated into the official SDK, providing a high-level Pythonic interface
- The standalone `fastmcp` package (v3.0) has additional features but is separate from the official SDK

**Alternatives Considered**:
- Standalone `fastmcp` package - Rejected because it's not the "official" SDK per the requirements
- Custom MCP implementation - Explicitly forbidden in requirements

**Installation**: `pip install "mcp[cli]"` or `uv add "mcp[cli]"`

### 2. How to Integrate MCP with Existing FastAPI?

**Decision**: Use `mcp.http_app()` with combined lifespan management

**Rationale**:
- The MCP SDK provides `http_app(path='/mcp')` method that returns an ASGI app
- Must pass `mcp_app.lifespan` to FastAPI to properly initialize session manager
- Use `combine_lifespans()` utility to merge existing FastAPI lifespan with MCP lifespan
- Mount the MCP app at a specific path (e.g., `/mcp`)

**Pattern**:
```python
from mcp.server.fastmcp import FastMCP
from fastapi import FastAPI

mcp = FastMCP("Task Tools")
mcp_app = mcp.http_app(path='/mcp')

# Combine with existing lifespan
app = FastAPI(lifespan=combined_lifespan)
app.mount("/mcp", mcp_app)
```

**Alternatives Considered**:
- Direct STDIO transport - Rejected because we need HTTP for web integration
- SSE transport - Works but Streamable HTTP is recommended for production

### 3. How to Create MCP Tools?

**Decision**: Use `@mcp.tool()` decorator with type hints and docstrings

**Rationale**:
- FastMCP automatically generates tool schemas from Python type hints
- Docstrings are used for tool descriptions shown to AI clients
- Async functions supported for database operations
- Simple, Pythonic pattern matches project's existing code style

**Pattern**:
```python
@mcp.tool()
async def add_task(user_id: str, title: str, description: str | None = None) -> dict:
    """Create a new task for a user.

    Args:
        user_id: The ID of the user
        title: The task title (required)
        description: Optional task description
    """
    # Implementation using existing database session
    return {"task_id": task.id, "status": "pending", "title": task.title}
```

### 4. How to Handle Database Sessions in MCP Tools?

**Decision**: Use the existing `get_db_session()` context manager directly in each tool

**Rationale**:
- MCP tools must be stateless - no shared state between requests
- The existing `get_db_session()` context manager handles commit/rollback
- Each tool invocation creates its own session scope
- Matches the pattern used in existing TaskService

**Pattern**:
```python
from src.db.database import get_db_session

@mcp.tool()
async def add_task(user_id: str, title: str, description: str | None = None) -> dict:
    with get_db_session() as session:
        task = Task(user_id=user_id, title=title, description=description)
        session.add(task)
        # Context manager handles commit
    return {"task_id": task.id, ...}
```

**Alternatives Considered**:
- FastAPI dependency injection - Not available since MCP tools aren't FastAPI endpoints
- Global session - Violates stateless requirement

### 5. MCP Endpoint Path Configuration

**Decision**: Mount MCP at `/mcp` with internal path `/mcp`, resulting in `/mcp/mcp`

**Rationale**:
- Azure and other MCP documentation shows this double-path pattern
- Keeps MCP clearly separated from existing REST API at `/api/`
- Allows future expansion of MCP capabilities without path conflicts

**Full MCP Endpoint**: `POST /mcp/mcp` (for tool invocations via Streamable HTTP)

### 6. Stateless HTTP Transport Configuration

**Decision**: Use `stateless_http=True` with `json_response=True` for production scalability

**Rationale**:
- Stateless HTTP recommended for production deployments
- JSON responses enable easier debugging and monitoring
- No session state between requests aligns with FR-009

**Pattern**:
```python
mcp = FastMCP("Task Tools", stateless_http=True, json_response=True)
```

## Technology Stack Confirmation

| Component | Choice | Version |
|-----------|--------|---------|
| MCP SDK | mcp (official) | 1.25.0+ |
| Python | Python | 3.11+ |
| Web Framework | FastAPI | existing |
| ORM | SQLModel | existing |
| Database | Neon PostgreSQL | existing |

## Integration Points

1. **MCP Server Module**: New `backend/mcp/` directory
2. **FastAPI Mount Point**: `/mcp` path on existing app
3. **Database Access**: Reuse `src/db/database.py` session management
4. **Task Model**: Reuse `src/models/task.py` without modification

## Key Constraints Verified

- [x] Official MCP SDK only (`mcp` package)
- [x] Stateless design (no in-memory state)
- [x] HTTP transport (Streamable HTTP)
- [x] Reuse existing database infrastructure
- [x] No modifications to existing code files
