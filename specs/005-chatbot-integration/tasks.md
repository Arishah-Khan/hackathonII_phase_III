# Tasks: Frontend Chatbot Integration

**Input**: Design documents from `/specs/005-chatbot-integration/`
**Prerequisites**: plan.md (complete), spec.md (complete), research.md (complete), data-model.md (complete), contracts/ (complete)

**Tests**: Manual testing only (no frontend test framework configured). No automated test tasks included.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story. Note that User Stories 1-3 (all P1) share the same underlying infrastructure, so they are implemented together as the core MVP. User Stories 4-5 (P2) enhance the core functionality.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `frontend/` for Next.js frontend
- All paths are relative to repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency installation

- [X] T001 Install react-markdown dependency in frontend/package.json
- [X] T002 [P] Create frontend/components/chat/ directory structure
- [X] T003 [P] Create frontend/types/chat.ts with ChatMessage, ChatRequest, ChatResponse, Conversation, MessagesResponse, ConversationsResponse interfaces per data-model.md

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core hook and utilities that ALL user stories depend on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 Create frontend/hooks/use-chat.ts with useChat hook implementing:
  - State: messages, conversationId, loading, error
  - Actions: sendMessage(content), loadConversation(id), startNewConversation()
  - Use axios for API calls to /api/{user_id}/chat endpoint
  - Use useAuth hook for user_id retrieval
- [X] T005 [P] Create frontend/components/chat/chat-input.tsx with:
  - Text input field with placeholder "Type a message..."
  - Send button using existing Button component
  - Form submission handling with Enter key
  - Input validation (non-empty, max 1000 chars)
  - Disabled state during loading
  - Tailwind styling matching existing design system (bg-gray-700, border-gray-600)
- [X] T006 [P] Create frontend/components/chat/chat-message.tsx with:
  - Props: message (ChatMessage type)
  - Differentiate user vs assistant messages
  - User messages: gradient background (green-500 to yellow-500), right-aligned
  - Assistant messages: gray-700/50 background, left-aligned
  - Use react-markdown for content rendering
  - Timestamp display (optional)
  - Proper word-wrap and max-width constraints

**Checkpoint**: Foundation ready - widget assembly can now begin

---

## Phase 3: User Stories 1-3 - Core Chat Widget (Priority: P1) 🎯 MVP

**Goal**: Enable users to create, list, and complete tasks via natural language chatbot

**Note**: User Stories 1-3 are bundled as MVP because they all require the same chat widget UI. The backend agent already handles the NLP and task operations - frontend just needs to send messages and display responses.

**Independent Test**:
- Open chatbot, type "Create a task to buy groceries", verify confirmation message appears
- Type "Show my tasks", verify task list displays
- Type "Complete task [ID]", verify completion confirmation

### Implementation for Core Chat Widget

- [X] T007 Create frontend/components/chat/chat-widget.tsx with:
  - Floating container with fixed positioning (bottom-right)
  - Toggle button to open/close chat
  - Chat header with title "Task Assistant" and close/minimize buttons
  - Message list container with scroll (max-height, overflow-y-auto)
  - Integration of ChatMessage components for message rendering
  - Integration of ChatInput component at bottom
  - Auto-scroll to bottom on new messages
  - Loading indicator (typing dots) during API request
  - Error message display with retry option
  - Glass-morphism styling (backdrop-blur-sm, bg-gray-800/90)
  - High z-index (z-50) to stay above other content
- [X] T008 [US1-3] Add loading state UI in frontend/components/chat/chat-widget.tsx:
  - Show animated typing indicator while waiting for response
  - Disable input during loading
  - Display "Thinking..." or similar indicator
- [X] T009 [US1-3] Add error handling UI in frontend/components/chat/chat-widget.tsx:
  - Display user-friendly error message on API failure
  - Add "Try Again" button to retry last message
  - Clear error state on successful message send
- [X] T010 [US1-3] Integrate ChatWidget into frontend/app/dashboard/page.tsx:
  - Import ChatWidget component
  - Add ChatWidget to dashboard page (outside ErrorBoundary wrapper)
  - Position after existing content

**Checkpoint**: Core MVP complete - users can create, list, and complete tasks via chatbot

---

## Phase 4: User Story 4 - Multi-turn Conversation Context (Priority: P2)

**Goal**: Enable conversation persistence across page refreshes and browser sessions

**Independent Test**:
- Send a message to create conversation
- Refresh the page
- Reopen chatbot and verify previous messages are loaded

### Implementation for Conversation Persistence

- [X] T011 [US4] Enhance frontend/hooks/use-chat.ts with conversation persistence:
  - Store conversationId in localStorage when set
  - Load conversationId from localStorage on hook initialization
  - Add loadLatestConversation() function to fetch last conversation on widget open
  - Call GET /api/{user_id}/conversations to list conversations
  - Call GET /api/{user_id}/conversations/{id}/messages to load history
- [X] T012 [US4] Update frontend/components/chat/chat-widget.tsx to load history on open:
  - On widget open, check for stored conversationId
  - If exists, call loadConversation() to restore messages
  - Show loading state while fetching history
  - Handle case where conversation no longer exists (start fresh)
- [X] T013 [US4] Add "New Conversation" button to chat-widget.tsx header:
  - Button to clear current conversation and start fresh
  - Call startNewConversation() from useChat hook
  - Clear localStorage conversationId
  - Clear messages array

**Checkpoint**: Users can continue conversations across page refreshes

---

## Phase 5: User Story 5 - Multilingual Support (Priority: P2)

**Goal**: Ensure UI properly displays Roman Urdu and mixed-language responses

**Note**: The backend agent already handles Roman Urdu/mixed-language NLP. Frontend just needs to ensure proper text rendering.

**Independent Test**:
- Type "Meri pending tasks dikhao" in chatbot
- Verify response displays correctly without encoding issues
- Type mixed English/Urdu message, verify response is readable

### Implementation for Multilingual Display

- [X] T014 [US5] Verify text encoding in frontend/components/chat/chat-message.tsx:
  - Ensure proper UTF-8 rendering for Roman Urdu characters
  - Test with sample Roman Urdu text (e.g., "آپ کا task بن گیا")
  - Verify react-markdown handles non-Latin scripts correctly
- [X] T015 [US5] Update input placeholder in frontend/components/chat/chat-input.tsx:
  - Change placeholder to "Type a message... / پیغام لکھیں..." (bilingual hint)
  - Ensure input accepts RTL/LTR mixed text
- [X] T016 [US5] Add welcome message logic in frontend/components/chat/chat-widget.tsx:
  - Display initial welcome message when conversation is empty
  - Bilingual welcome: "Hi! I can help you manage tasks. You can type in English or Roman Urdu."

**Checkpoint**: Multilingual support verified and enhanced

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: UX improvements and validation

- [X] T017 [P] Add keyboard accessibility to frontend/components/chat/chat-widget.tsx:
  - Escape key closes widget
  - Focus management when opening/closing
  - Tab navigation through interactive elements
- [X] T018 [P] Add responsive positioning for desktop viewports in chat-widget.tsx:
  - Ensure widget stays visible on smaller desktop screens
  - Adjust position if overlapping critical UI elements
- [ ] T019 Run quickstart.md validation checklist:
  - Widget opens/closes correctly
  - Messages send and display
  - History persists across refresh
  - English commands work
  - Roman Urdu commands work
  - Error states display appropriately
- [X] T020 Final code review and cleanup:
  - Remove any console.log statements
  - Verify all TypeScript types are properly used
  - Ensure consistent styling with existing components

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 (types created, dependency installed)
- **User Stories 1-3 (Phase 3)**: Depends on Phase 2 (hook and sub-components ready)
- **User Story 4 (Phase 4)**: Depends on Phase 3 (widget exists to enhance)
- **User Story 5 (Phase 5)**: Depends on Phase 3 (components exist to verify/enhance)
- **Polish (Phase 6)**: Depends on all user stories complete

### Task Dependencies Within Phases

**Phase 1 (Setup)**:
- T001 → T002, T003 (install dependency first)
- T002, T003 can run in parallel

**Phase 2 (Foundational)**:
- T003 (types) must complete before T004, T005, T006
- T004, T005, T006 can run in parallel

**Phase 3 (Core Widget)**:
- T004, T005, T006 must complete before T007
- T007 → T008 → T009 → T010 (sequential build-up)

**Phase 4 & 5**: Can run in parallel after Phase 3

### Parallel Opportunities

```bash
# Phase 1 parallel tasks:
Task: T002 "Create frontend/components/chat/ directory"
Task: T003 "Create frontend/types/chat.ts"

# Phase 2 parallel tasks (after T003):
Task: T004 "Create frontend/hooks/use-chat.ts"
Task: T005 "Create frontend/components/chat/chat-input.tsx"
Task: T006 "Create frontend/components/chat/chat-message.tsx"

# Phase 4 and 5 can run in parallel after Phase 3

# Phase 6 parallel tasks:
Task: T017 "Add keyboard accessibility"
Task: T018 "Add responsive positioning"
```

---

## Implementation Strategy

### MVP First (User Stories 1-3)

1. Complete Phase 1: Setup (T001-T003)
2. Complete Phase 2: Foundational (T004-T006)
3. Complete Phase 3: Core Widget (T007-T010)
4. **STOP and VALIDATE**: Test task creation, listing, and completion via chatbot
5. Deploy/demo if ready - this is the functional MVP

### Incremental Delivery

1. Setup + Foundational → Infrastructure ready
2. User Stories 1-3 → Test all CRUD operations → Deploy (MVP!)
3. User Story 4 → Test conversation persistence → Deploy
4. User Story 5 → Test multilingual support → Deploy
5. Polish → Final validation → Production ready

### Single Developer Strategy

1. T001 → T002, T003 (parallel)
2. T004, T005, T006 (parallel)
3. T007 → T008 → T009 → T010 (sequential)
4. T011 → T012 → T013 (sequential)
5. T014 → T015 → T016 (sequential)
6. T017, T018 (parallel) → T019 → T020

---

## Summary

| Phase | Tasks | Purpose |
|-------|-------|---------|
| 1. Setup | T001-T003 | Dependencies and types |
| 2. Foundational | T004-T006 | Hook and sub-components |
| 3. Core MVP (US1-3) | T007-T010 | Complete chat widget |
| 4. US4 Persistence | T011-T013 | Conversation history |
| 5. US5 Multilingual | T014-T016 | Language support |
| 6. Polish | T017-T020 | Accessibility and validation |

**Total Tasks**: 20
**Files to Create**: 5 (types/chat.ts, hooks/use-chat.ts, chat-input.tsx, chat-message.tsx, chat-widget.tsx)
**Files to Modify**: 2 (package.json, dashboard/page.tsx)
**MVP Scope**: Phases 1-3 (Tasks T001-T010) = 10 tasks
**Parallel Opportunities**: 6 task groups identified

---

## Notes

- [P] tasks = different files, no dependencies on incomplete tasks
- [Story] label maps task to specific user story for traceability
- No automated tests - manual testing per quickstart.md checklist
- Backend is complete - this is frontend-only implementation
- All styling uses existing Tailwind + glass-morphism patterns
- Commit after each task or logical group
