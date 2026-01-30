# Feature Specification: MCP Server and Task Tools

**Feature Branch**: `002-mcp-task-tools`
**Created**: 2026-01-21
**Status**: Draft
**Input**: User description: "Phase 1 - MCP Server and Task Tools Implementation - Build MCP server module with 5 task management tools (add, list, update, complete, delete) using the official MCP SDK, integrated with existing FastAPI backend and Neon PostgreSQL database."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - AI Client Adds a Task (Priority: P1)

An AI client connected to the MCP server needs to create a new task for a specific user. The client invokes the `add_task` tool with the user's ID, a title, and an optional description. The task is persisted to the existing database and the client receives confirmation with the task details.

**Why this priority**: Task creation is the foundational operation. Without the ability to add tasks, no other task operations are meaningful. This establishes the core MCP-to-database integration pattern.

**Independent Test**: Can be fully tested by invoking the `add_task` tool via MCP protocol and verifying the task appears in the database with correct attributes.

**Acceptance Scenarios**:

1. **Given** a valid user_id and title, **When** the `add_task` tool is invoked, **Then** a new task is created in the database with status "pending" and the response contains task_id, status, and title.
2. **Given** a valid user_id, title, and optional description, **When** the `add_task` tool is invoked, **Then** the task is created with the description stored correctly.
3. **Given** an empty title, **When** the `add_task` tool is invoked, **Then** an appropriate error response is returned indicating title is required.

---

### User Story 2 - AI Client Lists User Tasks (Priority: P1)

An AI client needs to retrieve all tasks or filter tasks by status for a specific user. The client invokes the `list_tasks` tool with the user's ID and an optional status filter. The response contains the list of matching tasks.

**Why this priority**: Listing tasks is essential for AI agents to understand the current state of a user's task list before making decisions about which tasks to modify or complete.

**Independent Test**: Can be fully tested by creating several tasks with different statuses, then invoking `list_tasks` with various filter options and verifying the correct subset is returned.

**Acceptance Scenarios**:

1. **Given** a user_id with existing tasks, **When** `list_tasks` is invoked with status="all", **Then** all tasks for that user are returned.
2. **Given** a user_id with mixed task statuses, **When** `list_tasks` is invoked with status="pending", **Then** only non-completed tasks are returned.
3. **Given** a user_id with mixed task statuses, **When** `list_tasks` is invoked with status="completed", **Then** only completed tasks are returned.
4. **Given** a user_id with no tasks, **When** `list_tasks` is invoked, **Then** an empty list is returned.

---

### User Story 3 - AI Client Updates a Task (Priority: P2)

An AI client needs to modify the title or description of an existing task. The client invokes the `update_task` tool with user_id, task_id, and the fields to update. The modified task details are returned.

**Why this priority**: Updating tasks allows AI agents to refine task information based on user feedback or context changes. This is secondary to creation and listing.

**Independent Test**: Can be fully tested by creating a task, invoking `update_task` to change its title/description, and verifying the database reflects the changes.

**Acceptance Scenarios**:

1. **Given** an existing task, **When** `update_task` is invoked with a new title, **Then** the task's title is updated and the response contains the updated task details.
2. **Given** an existing task, **When** `update_task` is invoked with a new description, **Then** the task's description is updated accordingly.
3. **Given** a non-existent task_id for the user, **When** `update_task` is invoked, **Then** an appropriate error response is returned indicating task not found.

---

### User Story 4 - AI Client Completes a Task (Priority: P2)

An AI client needs to mark a task as completed. The client invokes the `complete_task` tool with user_id and task_id. The task's completion status is updated in the database.

**Why this priority**: Marking tasks complete is a core workflow action but depends on tasks existing first.

**Independent Test**: Can be fully tested by creating a task, invoking `complete_task`, and verifying the task's completed status changes to true in the database.

**Acceptance Scenarios**:

1. **Given** an existing pending task, **When** `complete_task` is invoked, **Then** the task's completed status becomes true and the response confirms the completion.
2. **Given** an already completed task, **When** `complete_task` is invoked, **Then** the task remains completed (idempotent operation).
3. **Given** a non-existent task_id for the user, **When** `complete_task` is invoked, **Then** an appropriate error response is returned.

---

### User Story 5 - AI Client Deletes a Task (Priority: P3)

An AI client needs to remove a task permanently. The client invokes the `delete_task` tool with user_id and task_id. The task is removed from the database.

**Why this priority**: Deletion is the least common operation and has the highest risk of data loss if misused. Prioritized lower to ensure core CRUD operations are stable first.

**Independent Test**: Can be fully tested by creating a task, invoking `delete_task`, and verifying the task no longer exists in the database.

**Acceptance Scenarios**:

1. **Given** an existing task, **When** `delete_task` is invoked, **Then** the task is permanently removed and the response confirms deletion.
2. **Given** a non-existent task_id for the user, **When** `delete_task` is invoked, **Then** an appropriate error response is returned.

---

### Edge Cases

- What happens when a tool is invoked with a user_id that has no tasks? (Return empty list or appropriate "no tasks" message)
- What happens when database connectivity fails during a tool operation? (Return clear error indicating database unavailability)
- What happens when the MCP server receives malformed input? (Return validation error with clear message)
- What happens when multiple concurrent requests try to modify the same task? (Database handles concurrency; last write wins)
- What happens when title exceeds maximum length (255 chars)? (Return validation error)
- What happens when description exceeds maximum length (1000 chars)? (Return validation error)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST expose an MCP server endpoint that accepts tool invocations over HTTP transport
- **FR-002**: System MUST implement the `add_task` tool that creates a new task with user_id, title, and optional description
- **FR-003**: System MUST implement the `list_tasks` tool that retrieves tasks filtered by user_id and optional status (all, pending, completed)
- **FR-004**: System MUST implement the `update_task` tool that modifies title and/or description of an existing task
- **FR-005**: System MUST implement the `complete_task` tool that marks a task as completed
- **FR-006**: System MUST implement the `delete_task` tool that permanently removes a task
- **FR-007**: All MCP tools MUST use the existing Task table and database session management without modifications
- **FR-008**: All MCP tools MUST validate that the task belongs to the specified user_id before performing operations
- **FR-009**: The MCP server MUST be stateless and NOT store any in-memory state between requests
- **FR-010**: The MCP server MUST be implemented as a separate module that can be mounted on the existing FastAPI application
- **FR-011**: Each tool MUST return structured responses containing task_id, status, and title at minimum
- **FR-012**: Tools MUST return appropriate error responses for invalid inputs and not-found scenarios

### Key Entities

- **Task**: Existing entity representing a user's task. Key attributes: id (primary key), user_id (string), title (string, 1-255 chars), description (optional string, max 1000 chars), completed (boolean), created_at (datetime), updated_at (datetime)
- **MCP Tool Response**: Standard response format for all tools containing task_id, status (pending/completed), and title

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All 5 MCP tools (add, list, update, complete, delete) are independently callable and return correct responses
- **SC-002**: MCP server successfully mounts on existing FastAPI application without affecting current API functionality
- **SC-003**: Tool operations correctly persist changes to the Neon PostgreSQL database within 2 seconds
- **SC-004**: 100% of valid tool requests complete successfully without server errors
- **SC-005**: Invalid requests return appropriate error messages that clearly indicate the problem
- **SC-006**: MCP server can handle 50 concurrent tool invocations without degradation

## Assumptions

- The existing Task model schema (id, user_id, title, description, completed, created_at, updated_at) meets all needs and will not be modified
- The existing database session management (get_session, get_db_session) will be reused for MCP tool operations
- User authentication/authorization is handled externally; MCP tools receive a trusted user_id
- The MCP SDK's Python package (`mcp` or `fastmcp`) will be added as a dependency
- The `status` filter in `list_tasks` maps to the `completed` boolean field: "pending" = completed=False, "completed" = completed=True, "all" = no filter

## Constraints

- Phase 1 ONLY includes MCP server and tools - NO AI agents, chat endpoints, or frontend changes
- Must use the official MCP SDK - no custom MCP-like implementations
- Must NOT modify existing code files (main.py, models, schemas, services, routers)
- Must NOT add foreign keys or change database schema
- Must NOT implement in-memory state storage

## Out of Scope

- AI Agents SDK integration
- Chat API endpoints
- Frontend modifications
- Authentication/authorization changes
- Existing code modifications
- New database migrations or schema changes
