# Tasks: Persistent Stateless Chat Memory

**Input**: Design documents from `/specs/004-persistent-chat-memory/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Tests are included as integration tests are important for verifying conversation persistence.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/` for backend code
- Existing structure from plan.md is used

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create new files and directories needed for the feature

- [X] T001 Create directory structure: `backend/src/services/` and `backend/src/schemas/` if not exists
- [X] T002 [P] Create empty `backend/src/models/__init__.py` if not exists

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core database models that ALL user stories depend on

**CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 [P] Create Conversation model in `backend/src/models/conversation.py` with id, user_id, created_at, updated_at fields per data-model.md
- [X] T004 [P] Create Message model in `backend/src/models/message.py` with id, conversation_id, user_id, role, content, created_at fields per data-model.md
- [X] T005 Update `backend/src/db/database.py` to import Conversation and Message models for table creation
- [X] T006 [P] Create ChatRequest and ChatResponse schemas in `backend/src/schemas/chat.py` per contracts/chat-api.yaml
- [X] T007 Create conversation_service.py in `backend/src/services/conversation_service.py` with get_or_create_conversation, get_message_history, add_message functions per plan.md

**Checkpoint**: Foundation ready - Conversation and Message tables exist, service layer is ready

---

## Phase 3: User Story 1 & 2 - Continue Conversation After Refresh / Backend Restart (Priority: P1)

**Goal**: Users can send messages with conversation_id, history is loaded from DB, response includes conversation_id. Conversations persist across page refresh and backend restart.

**Independent Test**: Start a conversation, refresh the page, send another message, verify AI responds with awareness of previous context.

**Note**: US1 and US2 share the same core implementation (persistence) so they are combined.

### Implementation for User Story 1 & 2

- [X] T008 [US1] Update chat endpoint in `backend/src/main.py` to accept optional conversation_id from request body
- [X] T009 [US1] Add conversation resolution logic: get existing conversation if valid for user, else create new
- [X] T010 [US1] Add message history loading before agent call using conversation_service.get_message_history()
- [X] T011 [US1] Add user message persistence BEFORE agent call using conversation_service.add_message()
- [X] T012 [US1] Update Runner.run() call to pass history as input list instead of single message string
- [X] T013 [US1] Add assistant response persistence AFTER agent call using conversation_service.add_message()
- [X] T014 [US1] Update chat response to include conversation_id in return value
- [X] T015 [US1] Add error handling for database failures with user-friendly error messages

### Integration Test for User Story 1 & 2

- [X] T016 [US1] Create integration test in `backend/tests/test_chat_persistence.py` verifying: new conversation creation, message persistence, history loading, conversation_id in response

**Checkpoint**: User Story 1 & 2 complete - conversations persist across refresh and restart

---

## Phase 4: User Story 3 - Multiple Conversations Per User (Priority: P2)

**Goal**: Users can have multiple separate conversations, each with its own isolated history.

**Independent Test**: Create two conversations, add messages to each, verify they maintain independent histories.

### Implementation for User Story 3

- [X] T017 [US3] Verify conversation isolation in get_or_create_conversation by user_id validation (already in T009)
- [X] T018 [US3] Add test in `backend/tests/test_chat_persistence.py` for multiple conversations: create conv A, create conv B, send messages to each, verify isolation

**Checkpoint**: User Story 3 complete - users can maintain multiple independent conversations

---

## Phase 5: User Story 4 - Start New Conversation (Priority: P2)

**Goal**: Users can start fresh conversations by omitting conversation_id.

**Independent Test**: Have existing conversations, start new one without conversation_id, verify AI has no prior context.

### Implementation for User Story 4

- [X] T019 [US4] Verify new conversation creation when conversation_id is None or missing (already in T009)
- [X] T020 [US4] Add test in `backend/tests/test_chat_persistence.py` for: request without conversation_id creates new conversation, new conversation has no history

**Checkpoint**: User Story 4 complete - users can start fresh conversations

---

## Phase 6: User Story 5 - Retrieve Conversation History (Priority: P3)

**Goal**: Users can list their past conversations and retrieve message history for a specific conversation.

**Independent Test**: Create multiple conversations, list them, retrieve messages for one.

### Implementation for User Story 5

- [X] T021 [P] [US5] Add GET /api/{user_id}/conversations endpoint in `backend/src/main.py` per contracts/chat-api.yaml
- [X] T022 [P] [US5] Add list_conversations function in `backend/src/services/conversation_service.py`
- [X] T023 [US5] Add GET /api/{user_id}/conversations/{conversation_id}/messages endpoint in `backend/src/main.py` per contracts/chat-api.yaml
- [X] T024 [US5] Add get_conversation_messages function in `backend/src/services/conversation_service.py`
- [X] T025 [US5] Add ConversationList and MessageList schemas to `backend/src/schemas/chat.py`
- [X] T026 [US5] Add tests in `backend/tests/test_chat_persistence.py` for: list conversations returns all user conversations, get messages returns chronological history

**Checkpoint**: User Story 5 complete - users can browse conversation history

---

## Phase 7: Edge Cases & Error Handling

**Purpose**: Handle edge cases from spec.md

- [X] T027 Add validation for empty message in chat endpoint with 400 error in `backend/src/main.py`
- [X] T028 Add handling for invalid conversation_id (create new conversation instead of error) - verify in T009
- [X] T029 Add test for edge cases in `backend/tests/test_chat_persistence.py`: empty message rejection, invalid conversation_id creates new

**Checkpoint**: All edge cases handled gracefully

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Final cleanup and documentation

- [X] T030 [P] Verify all existing task CRUD functionality still works (regression test)
- [X] T031 [P] Add logging for conversation operations in conversation_service.py
- [X] T032 Run full test suite and fix any failures
- [ ] T033 Verify quickstart.md scenarios work end-to-end

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
- **Edge Cases (Phase 7)**: Depends on Phase 3 (core chat flow)
- **Polish (Phase 8)**: Depends on all prior phases

### User Story Dependencies

- **User Story 1 & 2 (P1)**: Can start after Foundational - Core persistence implementation
- **User Story 3 (P2)**: Depends on US1/2 being complete (uses same code, just validates isolation)
- **User Story 4 (P2)**: Depends on US1/2 being complete (uses same code, just validates creation)
- **User Story 5 (P3)**: Can start after Foundational - Independent endpoints, but logically after core chat works

### Within Each Phase

- Tasks marked [P] can run in parallel
- Models before services (T003, T004 before T007)
- Service before endpoint (T007 before T008-T015)
- Implementation before tests

### Parallel Opportunities

**Phase 2 (Foundational)**:
```
Parallel: T003 (Conversation model), T004 (Message model), T006 (Schemas)
Then: T005 (DB import), T007 (Service)
```

**Phase 6 (US5)**:
```
Parallel: T021 (list endpoint), T022 (list service), T025 (schemas)
Then: T023 (messages endpoint), T024 (messages service)
```

---

## Implementation Strategy

### MVP First (User Story 1 & 2 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (models, schemas, service)
3. Complete Phase 3: User Story 1 & 2 (chat endpoint with persistence)
4. **STOP and VALIDATE**: Test conversation persistence manually
5. Deploy/demo if ready - core value delivered

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add US1 & US2 → Test → Deploy (MVP - conversations persist!)
3. Add US3 & US4 → Test → Deploy (multiple conversations, new conversation)
4. Add US5 → Test → Deploy (browse history)
5. Edge Cases + Polish → Production ready

---

## Summary

| Phase | Tasks | Parallel Tasks |
|-------|-------|----------------|
| Setup | 2 | 1 |
| Foundational | 5 | 3 |
| US1 & US2 (P1) | 9 | 0 (sequential flow) |
| US3 (P2) | 2 | 0 |
| US4 (P2) | 2 | 0 |
| US5 (P3) | 6 | 3 |
| Edge Cases | 3 | 0 |
| Polish | 4 | 2 |
| **Total** | **33** | **9** |

### MVP Scope (Recommended)

For hackathon MVP, complete through Phase 3 (US1 & US2):
- **Tasks**: T001-T016 (16 tasks)
- **Deliverable**: Working persistent chat with conversation_id

### Independent Test Criteria

| Story | Test |
|-------|------|
| US1 & US2 | Send message → Refresh page → Send another → AI has context |
| US3 | Create conv A, conv B → Messages stay isolated |
| US4 | No conversation_id → New conversation created → No history |
| US5 | List conversations → Shows all → Get messages → Chronological |
