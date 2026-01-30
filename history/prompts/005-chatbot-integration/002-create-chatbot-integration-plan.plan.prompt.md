---
id: 002
title: Create Chatbot Integration Plan
stage: plan
date: 2026-01-24
surface: agent
model: claude-opus-4-5-20251101
feature: 005-chatbot-integration
branch: 005-chatbot-integration
user: developer
command: /sp.plan
labels: ["chatbot", "frontend", "planning", "implementation-plan"]
links:
  spec: specs/005-chatbot-integration/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/005-chatbot-integration/plan.md
  - specs/005-chatbot-integration/research.md
  - specs/005-chatbot-integration/data-model.md
  - specs/005-chatbot-integration/quickstart.md
  - specs/005-chatbot-integration/contracts/chat-frontend-api.yaml
tests:
  - N/A (planning phase)
---

## Prompt

/sp.plan

Execute the implementation planning workflow for feature 005-chatbot-integration (Frontend Chatbot Integration).

## Response snapshot

Created comprehensive implementation plan for Frontend Chatbot Integration:

**Branch**: `005-chatbot-integration`
**Plan File**: `specs/005-chatbot-integration/plan.md`

**Artifacts Generated**:
1. **research.md** - Evaluated options for UI pattern, state management, communication pattern, styling
2. **data-model.md** - Frontend TypeScript types (ChatMessage, ChatRequest, ChatResponse, etc.)
3. **quickstart.md** - Developer guide for implementation
4. **contracts/chat-frontend-api.yaml** - OpenAPI contract for frontend-backend communication

**Key Design Decisions**:
1. Floating chat widget (vs page or panel) - familiar UX, minimal layout impact
2. Backend as source of truth for state - enables persistence across refresh
3. Basic markdown rendering - better formatting for task lists
4. REST POST communication - no backend changes needed

**Constitution Check**: All gates PASSED
- No backend modifications required
- Using existing Phase 3-4 endpoints only
- Following SDD methodology

**Files to Create**:
- `frontend/types/chat.ts` - TypeScript interfaces
- `frontend/hooks/use-chat.ts` - Chat API hook
- `frontend/components/chat/chat-widget.tsx` - Main container
- `frontend/components/chat/chat-message.tsx` - Message bubble
- `frontend/components/chat/chat-input.tsx` - Input field

**Files to Modify**:
- `frontend/package.json` - Add react-markdown
- `frontend/app/dashboard/page.tsx` - Integrate ChatWidget

**Dependencies Added**:
- react-markdown ^9.0.0

## Outcome

- ✅ Impact: Created complete implementation plan with 4 supporting artifacts
- 🧪 Tests: N/A (planning phase - manual testing checklist defined)
- 📁 Files: 5 files created (plan.md, research.md, data-model.md, quickstart.md, chat-frontend-api.yaml)
- 🔁 Next prompts: /sp.tasks to generate implementation tasks
- 🧠 Reflection: Frontend-only feature simplifies planning - no database changes needed

## Evaluation notes (flywheel)

- Failure modes observed: None - clear spec with existing backend support
- Graders run and results (PASS/FAIL): PASS - all constitution gates verified
- Prompt variant (if applicable): Standard /sp.plan flow
- Next experiment (smallest change to try): Proceed to /sp.tasks for task generation
