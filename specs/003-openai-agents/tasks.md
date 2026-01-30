# Tasks: AI Agents Implementation

**Input**: Design documents from `/specs/003-openai-agents/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/

**Tests**: Tests are included as this is a core feature with specific acceptance criteria.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/ai_agents/` for agent module, `backend/tests/test_agents/` for tests
- All paths relative to repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency setup

- [X] T001 Add `openai-agents` dependency to backend/pyproject.toml
- [X] T002 Create agents module directory structure at backend/ai_agents/
- [X] T003 [P] Create backend/ai_agents/__init__.py with module docstring and placeholder exports
- [X] T004 [P] Create backend/tests/test_agents/ directory for agent tests
- [X] T005 Verify `uv sync` or `pip install` installs openai-agents successfully

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core agent infrastructure that MUST be complete before ANY user story can be implemented

**CRITICAL**: No user story work can begin until this phase is complete

- [X] T006 Implement TaskAgent in backend/ai_agents/task_agent.py with MCP server connection
- [X] T007 Implement MainAgent in backend/ai_agents/main_agent.py with TaskAgent handoff
- [X] T008 Implement runner module in backend/ai_agents/runner.py with run_agent and run_agent_sync
- [X] T009 Update backend/ai_agents/__init__.py to export all public functions (run_agent, run_agent_sync, create_main_agent, create_task_agent)
- [X] T010 Add OPENAI_API_KEY to .env.example with documentation
- [X] T011 [P] Create unit test file backend/tests/test_agents/test_task_agent.py with agent creation tests
- [X] T012 [P] Create unit test file backend/tests/test_agents/test_main_agent.py with handoff tests
- [X] T013 [P] Create unit test file backend/tests/test_agents/test_runner.py with execution tests

**Checkpoint**: Foundation ready - TaskAgent, MainAgent, and Runner are implemented. User story validation can now begin.

---

## Phase 3: User Story 1 - Natural Language Task Creation (Priority: P1)

**Goal**: Users can create tasks by sending natural language messages in English or Roman Urdu

**Independent Test**: Send "Create a task to buy groceries" and verify task is created via MCP response

### Implementation for User Story 1

- [X] T014 [US1] Add task creation instructions to TaskAgent in backend/ai_agents/task_agent.py - include add_task tool selection logic
- [X] T015 [US1] Add Roman Urdu task creation examples to MainAgent instructions in backend/ai_agents/main_agent.py (e.g., "Mujhe task banana hai")
- [X] T016 [US1] Add English confirmation message templates to TaskAgent instructions for task creation
- [X] T017 [US1] Add Roman Urdu confirmation message templates to TaskAgent instructions for task creation
- [X] T018 [US1] Test task creation with English input: "Create a task to buy groceries" - verify MCP add_task is called
- [X] T019 [US1] Test task creation with Roman Urdu input: "Mujhe ek task banana hai office meeting ke liye" - verify response in Roman Urdu
- [X] T020 [US1] Test task creation with description: "Add task: Review project with description 'Need to review before Friday'"

**Checkpoint**: User Story 1 complete - task creation works in both languages

---

## Phase 4: User Story 2 - View Task List (Priority: P1)

**Goal**: Users can view their tasks by asking in natural language, with optional status filtering

**Independent Test**: Send "Show my tasks" after tasks exist and verify list is returned

### Implementation for User Story 2

- [X] T021 [US2] Add task listing instructions to TaskAgent in backend/ai_agents/task_agent.py - include list_tasks tool selection logic
- [X] T022 [US2] Add Roman Urdu listing examples to MainAgent instructions (e.g., "Meri tasks dikhao", "Meri pending tasks dikhao")
- [X] T023 [US2] Add English response formatting for task lists to TaskAgent instructions
- [X] T024 [US2] Add Roman Urdu response formatting for task lists to TaskAgent instructions
- [X] T025 [US2] Add "no tasks" friendly message templates in both languages
- [X] T026 [US2] Test listing all tasks: "Show all my tasks" - verify list_tasks called with status="all"
- [X] T027 [US2] Test listing pending tasks in Roman Urdu: "Meri pending tasks dikhao" - verify status filter and response language
- [X] T028 [US2] Test listing when no tasks exist: verify friendly "no tasks" message

**Checkpoint**: User Story 2 complete - task listing works with status filters in both languages

---

## Phase 5: User Story 3 - Mark Task Complete (Priority: P2)

**Goal**: Users can mark tasks as completed by referencing task ID

**Independent Test**: Send "Mark task 5 as complete" and verify task status changes

### Implementation for User Story 3

- [X] T029 [US3] Add task completion instructions to TaskAgent in backend/ai_agents/task_agent.py - include complete_task tool selection logic
- [X] T030 [US3] Add Roman Urdu completion examples to MainAgent instructions (e.g., "Task 5 complete karo", "Task complete hogayi")
- [X] T031 [US3] Add English confirmation message templates for task completion
- [X] T032 [US3] Add Roman Urdu confirmation message templates for task completion
- [X] T033 [US3] Add error handling for non-existent task IDs in TaskAgent instructions
- [X] T034 [US3] Test completing task: "Mark task 5 as complete" - verify complete_task called
- [X] T035 [US3] Test completing task in Roman Urdu: "Task 5 complete hogayi hai" - verify response in Roman Urdu
- [X] T036 [US3] Test completing non-existent task: "Complete task 999" - verify error message

**Checkpoint**: User Story 3 complete - task completion works with error handling

---

## Phase 6: User Story 4 - Update Task Details (Priority: P2)

**Goal**: Users can update task title or description through natural conversation

**Independent Test**: Send "Update task 3 title to 'Team Meeting'" and verify change

### Implementation for User Story 4

- [X] T037 [US4] Add task update instructions to TaskAgent in backend/ai_agents/task_agent.py - include update_task tool selection logic
- [X] T038 [US4] Add Roman Urdu update examples to MainAgent instructions (e.g., "Task 3 ki title change karo")
- [X] T039 [US4] Add English confirmation message templates for task updates
- [X] T040 [US4] Add Roman Urdu confirmation message templates for task updates
- [X] T041 [US4] Test updating title: "Update task 3 title to 'Team Meeting at 3pm'" - verify update_task called
- [X] T042 [US4] Test updating description in Roman Urdu: "Task 3 ki description change karo: urgent priority"

**Checkpoint**: User Story 4 complete - task updates work in both languages

---

## Phase 7: User Story 5 - Delete Task (Priority: P3)

**Goal**: Users can permanently delete tasks

**Independent Test**: Send "Delete task 7" and verify task is removed

### Implementation for User Story 5

- [X] T043 [US5] Add task deletion instructions to TaskAgent in backend/ai_agents/task_agent.py - include delete_task tool selection logic
- [X] T044 [US5] Add Roman Urdu deletion examples to MainAgent instructions (e.g., "Task 7 delete karo", "Task hata do")
- [X] T045 [US5] Add English confirmation message templates for task deletion
- [X] T046 [US5] Add Roman Urdu confirmation message templates for task deletion
- [X] T047 [US5] Add error handling for deleting non-existent tasks
- [X] T048 [US5] Test deleting task: "Delete task 7" - verify delete_task called
- [X] T049 [US5] Test deleting non-existent task: "Delete task 999" - verify error message

**Checkpoint**: User Story 5 complete - task deletion works with error handling

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Error handling, edge cases, and final validation

- [X] T050 Add ambiguous input handling to TaskAgent - request clarification with suggested options
- [X] T051 Add input length validation to TaskAgent (title: 255 chars, description: 1000 chars)
- [X] T052 Add MCP connection error handling to runner.py - return user-friendly message
- [X] T053 Add MaxTurnsExceeded handling to runner.py - return "request too complex" message
- [X] T054 [P] Add mixed English/Roman Urdu handling to TaskAgent instructions
- [X] T055 [P] Verify stateless design - no conversation history stored in agents
- [X] T056 Run full integration test: create task → list tasks → complete task → delete task
- [X] T057 Validate against quickstart.md scenarios
- [X] T058 Update .env.example with all required environment variables

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - US1 (P1) and US2 (P1) can proceed in parallel after Foundational
  - US3 (P2), US4 (P2), US5 (P3) can proceed after Foundational
- **Polish (Phase 8)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - Creates tasks (foundation for others)
- **User Story 2 (P1)**: Can start after Foundational - Lists tasks (independent of US1)
- **User Story 3 (P2)**: Can start after Foundational - Completes tasks (can test with tasks from US1)
- **User Story 4 (P2)**: Can start after Foundational - Updates tasks (can test with tasks from US1)
- **User Story 5 (P3)**: Can start after Foundational - Deletes tasks (can test with tasks from US1)

### Within Each User Story

- Instructions before templates
- English templates before Roman Urdu templates
- Implementation before testing
- Story complete before moving to next priority

### Parallel Opportunities

- T003, T004 can run in parallel (different directories)
- T011, T012, T013 can run in parallel (different test files)
- US1 and US2 can proceed in parallel (both P1, different MCP tools)
- US3, US4, US5 can proceed in parallel after Foundational (different operations)
- T054, T055 can run in parallel (different concerns)

---

## Parallel Example: Foundational Phase

```bash
# Launch all unit test file creation in parallel:
Task: "Create unit test file backend/tests/test_agents/test_task_agent.py"
Task: "Create unit test file backend/tests/test_agents/test_main_agent.py"
Task: "Create unit test file backend/tests/test_agents/test_runner.py"
```

## Parallel Example: User Stories P1

```bash
# After Foundational phase, launch both P1 stories:
Task: "[US1] Add task creation instructions to TaskAgent"
Task: "[US2] Add task listing instructions to TaskAgent"
```

---

## Implementation Strategy

### MVP First (User Stories 1 + 2 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Task Creation)
4. Complete Phase 4: User Story 2 (Task Listing)
5. **STOP and VALIDATE**: Test both stories independently
6. Deploy/demo if ready - users can create and view tasks

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → **MVP: Create tasks!**
3. Add User Story 2 → Test independently → **Add: View tasks!**
4. Add User Story 3 → Test independently → **Add: Complete tasks!**
5. Add User Story 4 → Test independently → **Add: Update tasks!**
6. Add User Story 5 → Test independently → **Add: Delete tasks!**
7. Polish phase → Production ready

### Success Validation Checklist

Before marking Phase 2 complete:

- [ ] All 4 agent module files exist (\_\_init\_\_.py, main_agent.py, task_agent.py, runner.py)
- [ ] `openai-agents` added to pyproject.toml
- [ ] English task creation works
- [ ] Roman Urdu task listing works
- [ ] Error scenarios return helpful messages
- [ ] No direct database access in agent code
- [ ] Agents are stateless (verified)

---

## Summary

| Phase | Tasks | Purpose |
|-------|-------|---------|
| Setup | T001-T005 (5) | Dependencies and structure |
| Foundational | T006-T013 (8) | Core agents and tests |
| US1 - Create | T014-T020 (7) | Task creation |
| US2 - List | T021-T028 (8) | Task listing |
| US3 - Complete | T029-T036 (8) | Task completion |
| US4 - Update | T037-T042 (6) | Task updates |
| US5 - Delete | T043-T049 (7) | Task deletion |
| Polish | T050-T058 (9) | Error handling & validation |
| **Total** | **58 tasks** | |

### Tasks by User Story

| Story | Priority | Tasks | Independent Test |
|-------|----------|-------|------------------|
| US1 | P1 | 7 | "Create a task to buy groceries" |
| US2 | P1 | 8 | "Show my tasks" |
| US3 | P2 | 8 | "Mark task 5 as complete" |
| US4 | P2 | 6 | "Update task 3 title" |
| US5 | P3 | 7 | "Delete task 7" |

### Suggested MVP Scope

**Minimum**: Phase 1 + Phase 2 + Phase 3 (US1) = 20 tasks
**Recommended MVP**: Phase 1 + Phase 2 + Phase 3 + Phase 4 (US1 + US2) = 28 tasks

Users can create and view tasks - the core loop is complete.

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- **Constraint**: Do NOT modify MCP server, FastAPI backend, or frontend code
