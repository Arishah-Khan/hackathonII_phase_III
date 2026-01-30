# Feature Specification: AI Agents Implementation

**Feature Branch**: `003-openai-agents`
**Created**: 2026-01-21
**Status**: Draft
**Input**: User description: "Phase 2 - AI Agents Implementation using OpenAI Agents SDK for task management chatbot with MCP tool integration"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Natural Language Task Creation (Priority: P1)

A user wants to create a new task by sending a natural language message to the chatbot. The user can write in either English or Roman Urdu, and the chatbot understands the intent and creates the task using the appropriate MCP tool.

**Why this priority**: Task creation is the foundational capability that enables users to add items to their task list. Without this, no other task management operations are meaningful.

**Independent Test**: Can be fully tested by sending a "Create a task called X" message and verifying the task appears in the database via the MCP tool response.

**Acceptance Scenarios**:

1. **Given** a user is authenticated, **When** the user sends "Create a task to buy groceries", **Then** the system creates a new task titled "buy groceries" and responds with a confirmation message in English.
2. **Given** a user is authenticated, **When** the user sends "Mujhe ek task banana hai office meeting ke liye", **Then** the system creates a new task titled "office meeting" and responds with a confirmation message in Roman Urdu.
3. **Given** a user is authenticated, **When** the user sends "Add task: Review project proposal with description 'Need to review before Friday'", **Then** the system creates a task with both title and description.

---

### User Story 2 - View Task List (Priority: P1)

A user wants to see their existing tasks by asking the chatbot. The user can request all tasks, only pending tasks, or only completed tasks.

**Why this priority**: Users need visibility into their task list to understand what needs to be done and track progress.

**Independent Test**: Can be fully tested by asking "Show my tasks" after some tasks exist and verifying the returned list matches database contents.

**Acceptance Scenarios**:

1. **Given** a user has 3 tasks (2 pending, 1 completed), **When** the user asks "Show all my tasks", **Then** the system returns all 3 tasks with their status and titles.
2. **Given** a user has tasks, **When** the user asks "Meri pending tasks dikhao", **Then** the system returns only pending tasks with response in Roman Urdu.
3. **Given** a user has no tasks, **When** the user asks "List my tasks", **Then** the system responds with a friendly message indicating no tasks exist.

---

### User Story 3 - Mark Task Complete (Priority: P2)

A user wants to mark a task as completed by referencing it in natural language. The system identifies the correct task and marks it complete.

**Why this priority**: Completion tracking is essential for task management but depends on first having tasks created and visible.

**Independent Test**: Can be fully tested by completing a known task and verifying its status changes to "completed" via MCP tool response.

**Acceptance Scenarios**:

1. **Given** a user has a pending task with ID 5, **When** the user says "Mark task 5 as complete", **Then** the system marks that task complete and confirms the action.
2. **Given** a user has a pending task, **When** the user says "Task 5 complete hogayi hai", **Then** the system marks the task complete with Roman Urdu confirmation.
3. **Given** a user references a non-existent task ID, **When** the user says "Complete task 999", **Then** the system responds with a helpful error message explaining the task was not found.

---

### User Story 4 - Update Task Details (Priority: P2)

A user wants to modify the title or description of an existing task through natural conversation.

**Why this priority**: Task updates allow users to refine their tasks but is secondary to core create/view/complete workflows.

**Independent Test**: Can be fully tested by updating a task's title and verifying the change via subsequent list request.

**Acceptance Scenarios**:

1. **Given** a user has task ID 3 with title "Meeting", **When** the user says "Update task 3 title to 'Team Meeting at 3pm'", **Then** the system updates the title and confirms.
2. **Given** a user has a task, **When** the user says "Task 3 ki description change karo: urgent priority", **Then** the system updates the description with Roman Urdu confirmation.

---

### User Story 5 - Delete Task (Priority: P3)

A user wants to permanently remove a task from their list.

**Why this priority**: Deletion is a destructive operation and less frequently used than other operations.

**Independent Test**: Can be fully tested by deleting a known task and verifying it no longer appears in task list.

**Acceptance Scenarios**:

1. **Given** a user has task ID 7, **When** the user says "Delete task 7", **Then** the system permanently removes the task and confirms deletion.
2. **Given** a user references a non-existent task, **When** the user says "Delete task 999", **Then** the system responds with a helpful error explaining the task was not found.

---

### Edge Cases

- What happens when user sends ambiguous input that could mean multiple operations?
  - The agent requests clarification with suggested options
- How does system handle when user references task by title instead of ID?
  - The agent prompts user to provide the task ID (since title matching is not supported by current MCP tools)
- What happens when MCP server is unavailable?
  - The agent gracefully handles the error and informs the user to try again later
- How does system handle very long task titles or descriptions?
  - The agent validates input length (title: max 255 chars, description: max 1000 chars) and asks user to shorten if exceeded
- What happens when user mixes English and Roman Urdu in same message?
  - The agent processes the intent correctly and responds in the predominant language used

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST implement a MainAgent (orchestrator) that routes user messages to the appropriate specialized agent
- **FR-002**: System MUST implement a TaskAgent that handles all task-related operations by calling MCP tools
- **FR-003**: MainAgent MUST never respond directly to users; it MUST always hand off to TaskAgent for task operations
- **FR-004**: TaskAgent MUST call exactly one MCP tool per user intent
- **FR-005**: All agents MUST be stateless - no conversation history or state stored within agents
- **FR-006**: Agents MUST detect whether user input is in English or Roman Urdu
- **FR-007**: Agents MUST respond in the same language the user used
- **FR-008**: Agents MUST use MCP tools exclusively for all task data operations (create, list, update, complete, delete)
- **FR-009**: Agents MUST NOT access the database directly under any circumstances
- **FR-010**: TaskAgent MUST generate user-friendly confirmation messages after each successful operation
- **FR-011**: TaskAgent MUST handle errors gracefully and provide helpful error messages
- **FR-012**: TaskAgent MUST request clarification when user input is ambiguous
- **FR-013**: System MUST use the OpenAI Agents SDK (Python) for all agent implementation
- **FR-014**: System MUST connect to the MCP server at `http://localhost:8001/mcp` for tool execution
- **FR-015**: System MUST include a runner module to execute agent workflows

### Key Entities

- **MainAgent**: The orchestrator agent responsible for understanding user intent and routing to specialized agents. Never responds directly, always hands off.
- **TaskAgent**: The execution agent that determines which MCP tool to call and generates user responses. Handles all task CRUD operations.
- **Runner**: The execution module that initializes agents, manages MCP server connections, and runs agent loops to completion.
- **MCP Tools** (pre-existing, read-only interface):
  - `add_task`: Creates a new task (requires user_id, title; optional description)
  - `list_tasks`: Retrieves tasks (requires user_id; optional status filter)
  - `update_task`: Updates task title/description (requires user_id, task_id; optional title, description)
  - `complete_task`: Marks task as completed (requires user_id, task_id)
  - `delete_task`: Permanently removes a task (requires user_id, task_id)

## Constraints

- **C-001**: MUST NOT modify existing MCP server code
- **C-002**: MUST NOT modify existing FastAPI backend code
- **C-003**: MUST NOT modify existing frontend code
- **C-004**: MUST NOT create chat API endpoint in this phase
- **C-005**: MUST NOT use direct OpenAI API calls - only use OpenAI Agents SDK
- **C-006**: MUST NOT use custom agent frameworks

## Assumptions

- The MCP server is already implemented and running at `http://localhost:8001/mcp`
- User authentication is handled externally and `user_id` is provided as context to agents
- The OpenAI Agents SDK is compatible with Python 3.11+
- MCP tools handle all input validation and return appropriate error responses
- The system operates in a development environment where localhost connections are acceptable

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of task operations (create, list, update, complete, delete) route through MCP tools with no direct database access
- **SC-002**: MainAgent successfully hands off to TaskAgent for all task-related user intents
- **SC-003**: Agents correctly detect and respond in the user's language (English or Roman Urdu) in 95%+ of cases
- **SC-004**: TaskAgent selects the correct MCP tool for the user's intent in 95%+ of clear requests
- **SC-005**: System provides helpful error messages for all error scenarios (non-existent tasks, validation failures, server errors)
- **SC-006**: All agent implementations follow OpenAI Agents SDK patterns as documented at https://openai.github.io/openai-agents-python/
- **SC-007**: Agent code is organized in `backend/agents/` directory with separate modules for main_agent.py, task_agent.py, runner.py, and __init__.py
- **SC-008**: Agents maintain no internal state between invocations (stateless design verified)
