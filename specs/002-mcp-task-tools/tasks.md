# Tasks: MCP Server and Task Tools

**Input**: Design documents from `/specs/002-mcp-task-tools/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Manual testing via MCP CLI and curl for Phase 1 (no automated tests required per plan.md)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app (this project)**: `backend/mcp_server/` for new MCP module, `backend/src/` for existing code

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, dependency installation, and MCP module structure

- [x] T001 Add mcp[cli] dependency to backend/pyproject.toml
- [x] T002 Create MCP module directory structure: backend/mcp_server/, backend/mcp_server/tools/
- [x] T003 [P] Create backend/mcp_server/__init__.py with module exports
- [x] T004 [P] Create backend/mcp_server/tools/__init__.py with tools registration placeholder

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: MCP server setup and FastAPI integration that MUST be complete before ANY tool can be implemented

**CRITICAL**: No tool implementation (user stories) can begin until this phase is complete

- [x] T005 Create FastMCP server instance in backend/mcp_server/server.py with stateless_http=True and json_response=True
- [x] T006 Implement get_mcp_app() function in backend/mcp_server/server.py that returns the HTTP app with proper path configuration
- [x] T007 Implement combined_lifespan function in backend/mcp_server/server.py to merge existing FastAPI lifespan with MCP lifespan
- [x] T008 Modify backend/src/main.py to import MCP server and mount at /mcp path (minimal change)
- [x] T009 Verify MCP server starts and responds at /mcp/mcp endpoint (manual test with curl)

**Checkpoint**: Foundation ready - MCP server mounted and accessible, tool implementation can begin

---

## Phase 3: User Story 1 - AI Client Adds a Task (Priority: P1)

**Goal**: Enable AI clients to create new tasks via the `add_task` MCP tool

**Independent Test**: Invoke `add_task` tool via curl/MCP CLI with user_id and title, verify task created in database

### Implementation for User Story 1

- [x] T010 [US1] Create add_task tool in backend/mcp_server/tools/add_task.py with @mcp.tool() decorator
- [x] T011 [US1] Implement add_task function: accept user_id (str), title (str), description (str | None)
- [x] T012 [US1] Add database integration using get_db_session() from src/db/database.py
- [x] T013 [US1] Import and use existing Task model from src/models/task.py
- [x] T014 [US1] Implement input validation: title required (1-255 chars), description optional (max 1000 chars)
- [x] T015 [US1] Return response dict with task_id, status ("pending"), and title
- [x] T016 [US1] Add error handling for validation_error and database_error responses
- [x] T017 [US1] Register add_task tool in backend/mcp_server/tools/__init__.py
- [x] T018 [US1] Manual test: create task via curl, verify in database

**Checkpoint**: add_task tool fully functional - can create tasks via MCP protocol

---

## Phase 4: User Story 2 - AI Client Lists User Tasks (Priority: P1)

**Goal**: Enable AI clients to retrieve and filter tasks via the `list_tasks` MCP tool

**Independent Test**: Create several tasks, invoke `list_tasks` with various status filters, verify correct results

### Implementation for User Story 2

- [x] T019 [US2] Create list_tasks tool in backend/mcp_server/tools/list_tasks.py with @mcp.tool() decorator
- [x] T020 [US2] Implement list_tasks function: accept user_id (str), status (str = "all")
- [x] T021 [US2] Add database query using get_db_session() with user_id filter
- [x] T022 [US2] Implement status filter logic: "all" (no filter), "pending" (completed=False), "completed" (completed=True)
- [x] T023 [US2] Return response dict with tasks array and count
- [x] T024 [US2] Add error handling for validation_error (invalid status) and database_error
- [x] T025 [US2] Register list_tasks tool in backend/mcp_server/tools/__init__.py
- [x] T026 [US2] Manual test: list tasks with all filters, verify correct results

**Checkpoint**: list_tasks tool fully functional - can retrieve and filter tasks via MCP protocol

---

## Phase 5: User Story 3 - AI Client Updates a Task (Priority: P2)

**Goal**: Enable AI clients to modify task title/description via the `update_task` MCP tool

**Independent Test**: Create a task, invoke `update_task` to change title/description, verify database updated

### Implementation for User Story 3

- [x] T027 [US3] Create update_task tool in backend/mcp_server/tools/update_task.py with @mcp.tool() decorator
- [x] T028 [US3] Implement update_task function: accept user_id (str), task_id (int), title (str | None), description (str | None)
- [x] T029 [US3] Add database query to find task by user_id AND task_id (ownership validation)
- [x] T030 [US3] Implement update logic: update title if provided, update description if provided, update updated_at timestamp
- [x] T031 [US3] Return response dict with task_id, status, and title
- [x] T032 [US3] Add error handling for not_found and database_error responses
- [x] T033 [US3] Register update_task tool in backend/mcp_server/tools/__init__.py
- [x] T034 [US3] Manual test: update task, verify changes in database

**Checkpoint**: update_task tool fully functional - can modify tasks via MCP protocol

---

## Phase 6: User Story 4 - AI Client Completes a Task (Priority: P2)

**Goal**: Enable AI clients to mark tasks as completed via the `complete_task` MCP tool

**Independent Test**: Create a pending task, invoke `complete_task`, verify task.completed=True in database

### Implementation for User Story 4

- [x] T035 [US4] Create complete_task tool in backend/mcp_server/tools/complete_task.py with @mcp.tool() decorator
- [x] T036 [US4] Implement complete_task function: accept user_id (str), task_id (int)
- [x] T037 [US4] Add database query to find task by user_id AND task_id (ownership validation)
- [x] T038 [US4] Implement completion logic: set completed=True, update updated_at timestamp (idempotent - already completed stays completed)
- [x] T039 [US4] Return response dict with task_id, status ("completed"), and title
- [x] T040 [US4] Add error handling for not_found and database_error responses
- [x] T041 [US4] Register complete_task tool in backend/mcp_server/tools/__init__.py
- [x] T042 [US4] Manual test: complete task, verify status change in database

**Checkpoint**: complete_task tool fully functional - can mark tasks completed via MCP protocol

---

## Phase 7: User Story 5 - AI Client Deletes a Task (Priority: P3)

**Goal**: Enable AI clients to permanently remove tasks via the `delete_task` MCP tool

**Independent Test**: Create a task, invoke `delete_task`, verify task no longer exists in database

### Implementation for User Story 5

- [x] T043 [US5] Create delete_task tool in backend/mcp_server/tools/delete_task.py with @mcp.tool() decorator
- [x] T044 [US5] Implement delete_task function: accept user_id (str), task_id (int)
- [x] T045 [US5] Add database query to find task by user_id AND task_id (ownership validation)
- [x] T046 [US5] Capture task details (task_id, status, title) before deletion for response
- [x] T047 [US5] Implement deletion logic: session.delete(task) and commit
- [x] T048 [US5] Return response dict with task_id, status (pre-deletion), and title
- [x] T049 [US5] Add error handling for not_found and database_error responses
- [x] T050 [US5] Register delete_task tool in backend/mcp_server/tools/__init__.py
- [x] T051 [US5] Manual test: delete task, verify removal from database

**Checkpoint**: delete_task tool fully functional - can remove tasks via MCP protocol

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Final integration verification and documentation

- [x] T052 Verify all 5 tools are discoverable via MCP tools/list endpoint
- [x] T053 Test error handling: invoke tools with invalid inputs, verify appropriate error responses
- [x] T054 Test edge cases: empty user tasks, non-existent task_id, concurrent requests
- [x] T055 Verify existing REST API at /api/ still works (no regression)
- [x] T056 Verify health check at /health still works
- [x] T057 Run through quickstart.md validation checklist
- [x] T058 Update pyproject.toml description if needed for MCP capability

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - US1 (add_task) and US2 (list_tasks) are both P1 - can run in parallel
  - US3 (update_task) and US4 (complete_task) are both P2 - can run in parallel
  - US5 (delete_task) is P3 - can run after P1/P2 or in parallel if resources allow
- **Polish (Phase 8)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (add_task)**: Can start after Foundational - No dependencies on other stories
- **User Story 2 (list_tasks)**: Can start after Foundational - No dependencies on other stories
- **User Story 3 (update_task)**: Can start after Foundational - Requires tasks to exist (use add_task for setup)
- **User Story 4 (complete_task)**: Can start after Foundational - Requires tasks to exist (use add_task for setup)
- **User Story 5 (delete_task)**: Can start after Foundational - Requires tasks to exist (use add_task for setup)

### Within Each User Story

- Tool file creation first
- Database integration second
- Validation and error handling third
- Registration and manual test last

### Parallel Opportunities

**Phase 1 (Setup)**:
```
T003 (mcp/__init__.py) || T004 (tools/__init__.py)
```

**Phase 3-4 (P1 Stories - can run in parallel)**:
```
User Story 1 (add_task): T010-T018
  ||
User Story 2 (list_tasks): T019-T026
```

**Phase 5-6 (P2 Stories - can run in parallel)**:
```
User Story 3 (update_task): T027-T034
  ||
User Story 4 (complete_task): T035-T042
```

---

## Implementation Strategy

### MVP First (User Stories 1 + 2 Only)

1. Complete Phase 1: Setup (T001-T004)
2. Complete Phase 2: Foundational (T005-T009)
3. Complete Phase 3: User Story 1 - add_task (T010-T018)
4. Complete Phase 4: User Story 2 - list_tasks (T019-T026)
5. **STOP and VALIDATE**: Test add_task + list_tasks independently
6. Deploy/demo MVP - AI clients can create and view tasks

### Incremental Delivery

1. Setup + Foundational → MCP server mounted and accessible
2. Add User Story 1 (add_task) → AI clients can create tasks
3. Add User Story 2 (list_tasks) → AI clients can view tasks (MVP!)
4. Add User Story 3 (update_task) → AI clients can modify tasks
5. Add User Story 4 (complete_task) → AI clients can mark tasks done
6. Add User Story 5 (delete_task) → AI clients can remove tasks
7. Polish → Full validation and documentation

### Suggested MVP Scope

**MVP = Phase 1 + Phase 2 + Phase 3 + Phase 4** (Setup, Foundational, add_task, list_tasks)

This delivers a working MCP server where AI clients can:
- Create new tasks (add_task)
- View existing tasks (list_tasks)

---

## Summary

| Phase | Tasks | Description |
|-------|-------|-------------|
| Phase 1: Setup | T001-T004 | Dependencies and module structure |
| Phase 2: Foundational | T005-T009 | MCP server and FastAPI integration |
| Phase 3: US1 (P1) | T010-T018 | add_task tool |
| Phase 4: US2 (P1) | T019-T026 | list_tasks tool |
| Phase 5: US3 (P2) | T027-T034 | update_task tool |
| Phase 6: US4 (P2) | T035-T042 | complete_task tool |
| Phase 7: US5 (P3) | T043-T051 | delete_task tool |
| Phase 8: Polish | T052-T058 | Integration verification |

**Total Tasks**: 58
**MVP Tasks**: 26 (T001-T026)
**Task Distribution by Story**: US1(9), US2(8), US3(8), US4(8), US5(9)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Manual testing via curl/MCP CLI (no automated tests in Phase 1)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- All tools use existing Task model and database session - no schema changes
