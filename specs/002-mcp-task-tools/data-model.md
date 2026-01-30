# Data Model: MCP Server and Task Tools

**Feature**: 002-mcp-task-tools
**Date**: 2026-01-21

## Existing Entities (No Modifications)

### Task Entity

**Source**: `backend/src/models/task.py`

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | int | Primary Key, Auto-increment | Unique task identifier |
| user_id | str | Required | Owner's user ID |
| title | str | Required, 1-255 chars | Task title |
| description | str | Optional, max 1000 chars | Task description |
| completed | bool | Default: False | Completion status |
| created_at | datetime | Auto-set on create | Creation timestamp |
| updated_at | datetime | Auto-set on create/update | Last modification timestamp |

**Validation Rules** (from existing model):
- `title`: Min length 1, Max length 255
- `description`: Max length 1000

**State Transitions**:
- `pending` (completed=False) → `completed` (completed=True) via `complete_task` tool
- No transition back from `completed` to `pending` in Phase 1 scope

## MCP Tool Response Models

### TaskToolResponse

Standard response format for single-task operations (add, update, complete, delete).

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| task_id | int | Yes | The task's database ID |
| status | str | Yes | "pending" or "completed" |
| title | str | Yes | The task's title |

**Status Mapping**:
- `completed=False` → status: "pending"
- `completed=True` → status: "completed"

### TaskListResponse

Response format for list operation.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| tasks | list[TaskToolResponse] | Yes | Array of task objects |
| count | int | Yes | Number of tasks returned |

### ErrorResponse

Response format for error scenarios.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| error | str | Yes | Error type identifier |
| message | str | Yes | Human-readable error message |

**Error Types**:
- `validation_error` - Invalid input parameters
- `not_found` - Task doesn't exist or doesn't belong to user
- `database_error` - Database connectivity issue

## MCP Tool Input Schemas

### add_task

| Parameter | Type | Required | Constraints |
|-----------|------|----------|-------------|
| user_id | str | Yes | Non-empty string |
| title | str | Yes | 1-255 characters |
| description | str | No | Max 1000 characters |

### list_tasks

| Parameter | Type | Required | Constraints |
|-----------|------|----------|-------------|
| user_id | str | Yes | Non-empty string |
| status | str | No | One of: "all", "pending", "completed". Default: "all" |

**Status Filter Logic**:
- "all" → No filter on `completed` field
- "pending" → `WHERE completed = False`
- "completed" → `WHERE completed = True`

### update_task

| Parameter | Type | Required | Constraints |
|-----------|------|----------|-------------|
| user_id | str | Yes | Non-empty string |
| task_id | int | Yes | Positive integer |
| title | str | No | 1-255 characters (if provided) |
| description | str | No | Max 1000 characters (if provided) |

**Note**: At least one of `title` or `description` should be provided, but this is not strictly enforced - an update with neither simply returns current state.

### complete_task

| Parameter | Type | Required | Constraints |
|-----------|------|----------|-------------|
| user_id | str | Yes | Non-empty string |
| task_id | int | Yes | Positive integer |

### delete_task

| Parameter | Type | Required | Constraints |
|-----------|------|----------|-------------|
| user_id | str | Yes | Non-empty string |
| task_id | int | Yes | Positive integer |

## Relationships

```
User (external)
  │
  └──< Task (1:many)
         ↑
         │ accessed by
         │
    MCP Tools
```

- Tasks are owned by users (identified by `user_id` string)
- All MCP tool operations require `user_id` to enforce ownership
- No cross-user access is permitted

## Database Queries

### Query Patterns (using existing SQLModel)

```python
# List tasks by user
select(Task).where(Task.user_id == user_id)

# List pending tasks
select(Task).where(Task.user_id == user_id, Task.completed == False)

# List completed tasks
select(Task).where(Task.user_id == user_id, Task.completed == True)

# Get specific task for user
select(Task).where(Task.user_id == user_id, Task.id == task_id)
```

## No Schema Changes Required

Per FR-007 and project constraints:
- Existing Task table structure is sufficient
- No new tables needed
- No foreign key additions
- No index additions
