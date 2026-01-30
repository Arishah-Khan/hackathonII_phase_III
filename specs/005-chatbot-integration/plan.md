# Implementation Plan: Frontend Chatbot Integration

**Branch**: `005-chatbot-integration` | **Date**: 2026-01-24 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/005-chatbot-integration/spec.md`

## Summary

Integrate a floating chatbot UI widget into the existing Next.js frontend that communicates with the Phase 3 agent endpoint. The implementation:
1. Creates a floating chat widget component with message display and input
2. Adds a custom hook for chat API operations (similar to existing useTaskActions pattern)
3. Persists conversation state via backend API (no frontend state persistence needed)
4. Supports English, Roman Urdu, and mixed-language inputs through the existing agent

**Key Constraint**: No modifications to backend or database - all required functionality exists from Phases 3-4.

## Technical Context

**Language/Version**: TypeScript 5.x with Next.js 14.2.35
**Primary Dependencies**: Next.js (existing), React (existing), Tailwind CSS (existing), axios (existing), react-markdown (NEW)
**Storage**: N/A (frontend only - uses backend API for persistence)
**Testing**: Manual testing (no existing frontend test framework)
**Target Platform**: Desktop web browsers (Chrome, Firefox, Safari, Edge)
**Project Type**: Web application (frontend focus for this feature)
**Performance Goals**: Response display within 5 seconds of submission
**Constraints**: No backend changes, no database changes, no MCP tool changes
**Scale/Scope**: Single-user chat interface, 5+ conversation turns, desktop viewport only

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Notes |
|------|--------|-------|
| Next.js App Router | ✅ PASS | Using existing Next.js 14 app structure |
| Responsive UI | ⚠️ PARTIAL | Desktop only per spec (mobile out of scope) |
| JWT authentication | ✅ PASS | Using existing Better Auth integration |
| User isolation | ✅ PASS | API calls use user_id from session |
| API contract compliance | ✅ PASS | Using existing Phase 3-4 endpoints only |
| No backend changes | ✅ PASS | Frontend-only implementation |
| Spec-driven development | ✅ PASS | Following SDD methodology |

**Constitution Compliance**: The feature ADDS a new UI component without modifying any backend code. All API endpoints used already exist from Phase 3-4.

**Post-Design Re-check**: PASSED - No new API contracts needed, only consuming existing endpoints.

## Project Structure

### Documentation (this feature)

```text
specs/005-chatbot-integration/
├── plan.md              # This file
├── research.md          # Phase 0 output (complete)
├── data-model.md        # Phase 1 output (complete)
├── quickstart.md        # Phase 1 output (complete)
├── contracts/           # Phase 1 output
│   └── chat-frontend-api.yaml  # Frontend-backend contract
└── tasks.md             # Phase 2 output (from /sp.tasks)
```

### Source Code (repository root)

```text
frontend/
├── types/
│   ├── task.ts                    # UNCHANGED
│   └── chat.ts                    # NEW: Chat message and response types
├── hooks/
│   ├── use-task-actions.ts        # UNCHANGED
│   └── use-chat.ts                # NEW: Chat API operations hook
├── components/
│   ├── chat/                      # NEW DIRECTORY
│   │   ├── chat-widget.tsx        # NEW: Floating chat container
│   │   ├── chat-message.tsx       # NEW: Individual message bubble
│   │   └── chat-input.tsx         # NEW: Message input field
│   ├── common/                    # UNCHANGED
│   ├── layout/                    # UNCHANGED
│   ├── task/                      # UNCHANGED
│   └── ui/                        # UNCHANGED
├── app/
│   └── dashboard/
│       └── page.tsx               # MODIFY: Add ChatWidget component
├── lib/
│   └── auth.ts                    # UNCHANGED (used for user_id)
└── package.json                   # MODIFY: Add react-markdown dependency

backend/                           # NO CHANGES
```

**Structure Decision**: Using existing `frontend/` Next.js App Router structure. Adding new `chat/` component directory following established patterns. No backend modifications per spec requirements.

## Key Design Decisions

### Decision 1: Chat UI Component Type

**Options Evaluated**:
1. **New /chat page** - Separate route for chat
2. **Floating widget** - Overlay on dashboard
3. **Integrated panel** - Side panel in dashboard layout

**Chosen**: Option 2 - Floating Widget

**Rationale**:
- Familiar UX pattern (like Intercom, customer support chats)
- Always accessible without navigation
- Minimal impact on existing dashboard layout
- Can be expanded/minimized as needed
- Natural fit for conversational AI

### Decision 2: State Management Approach

**Options Evaluated**:
1. **Local useState only** - Component-level state
2. **React Context** - Shared state across components
3. **Backend as source of truth** - Load from API, minimal local state

**Chosen**: Option 3 - Backend as Source of Truth

**Rationale**:
- Conversation persists across page refresh (spec requirement SC-006)
- Aligns with Phase 4 stateless architecture
- Backend already has history retrieval endpoints
- Simpler frontend code - no complex state management

### Decision 3: Message Formatting

**Options Evaluated**:
1. **Plain text** - Simple string display
2. **Basic markdown** - Parse headings, lists, bold
3. **Full HTML** - Rich text with sanitization

**Chosen**: Option 2 - Basic Markdown

**Rationale**:
- Agent responses include task lists that benefit from formatting
- `react-markdown` is lightweight and secure by default
- Matches user expectations for modern chat interfaces
- No security concerns (library handles sanitization)

### Decision 4: API Communication Pattern

**Options Evaluated**:
1. **REST POST + response** - Current backend pattern
2. **Server-Sent Events** - Stream response chunks
3. **WebSocket** - Full-duplex connection

**Chosen**: Option 1 - REST POST

**Rationale**:
- Backend already implements this pattern
- Spec requires no backend changes
- <5 second target is achievable with REST
- Streaming can be added later as enhancement

## Implementation Approach

### Component Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Dashboard Page                          │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐   │
│  │                    TaskList                          │   │
│  │                    (existing)                        │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                              │
│                                    ┌───────────────────────┐ │
│                                    │     ChatWidget        │ │
│                                    │  ┌─────────────────┐  │ │
│                                    │  │   Chat Header   │  │ │
│                                    │  ├─────────────────┤  │ │
│                                    │  │                 │  │ │
│                                    │  │  Message List   │  │ │
│                                    │  │  (ChatMessage)  │  │ │
│                                    │  │                 │  │ │
│                                    │  ├─────────────────┤  │ │
│                                    │  │   ChatInput     │  │ │
│                                    │  └─────────────────┘  │ │
│                                    └───────────────────────┘ │
│                                                              │
│  [Toggle Button]                                             │
└─────────────────────────────────────────────────────────────┘
```

### Chat Flow

```
1. User clicks chat toggle button
   │
2. ChatWidget opens (or loads last conversation if exists)
   │
3. User types message in ChatInput
   │
4. useChat.sendMessage(content) called
   │  ├─ Show loading/typing indicator
   │  ├─ POST /api/{user_id}/chat with message + conversation_id
   │  └─ Wait for response
   │
5. Response received
   │  ├─ Add user message to local messages array
   │  ├─ Add assistant response to local messages array
   │  └─ Save conversation_id for next request
   │
6. ChatMessage components render new messages
```

### Hook Interface

```typescript
// hooks/use-chat.ts

export function useChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [conversationId, setConversationId] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const sendMessage = async (content: string) => {
    // POST to /api/{user_id}/chat
    // Update local messages with user + assistant messages
  };

  const loadConversation = async (id: number) => {
    // GET /api/{user_id}/conversations/{id}/messages
    // Set messages from response
  };

  const startNewConversation = () => {
    // Clear messages and conversationId
  };

  return { messages, conversationId, loading, error, sendMessage, loadConversation, startNewConversation };
}
```

## Dependencies

### External (to add)
- `react-markdown` ^9.0.0 - Markdown rendering for agent responses

### External (existing)
- Next.js 14.2.35
- React 18.x
- Tailwind CSS 3.x
- axios 1.x
- better-auth 1.4.10

### Internal (new)
- `types/chat.ts` - Type definitions
- `hooks/use-chat.ts` - Chat API hook
- `components/chat/*` - Chat UI components

## Styling Approach

Following existing design system from `frontend/components/ui/`:

| Element | Style Reference | Application |
|---------|-----------------|-------------|
| Widget container | `glass-bg` pattern | backdrop-blur-sm, bg-gray-800/90 |
| User messages | Primary gradient | bg-gradient from green-500 to yellow-500 |
| Assistant messages | Secondary | bg-gray-700/50 |
| Input field | Card pattern | bg-gray-700, border-gray-600 |
| Buttons | Button component | Reuse existing Button |
| Loading | LoadingSpinner | Reuse existing component |

## Risk Mitigation

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| API latency affects UX | Medium | Medium | Show typing indicator during request |
| Widget conflicts with layout | Low | Low | Use fixed positioning with high z-index |
| Message overflow | Low | Low | Auto-scroll to bottom, max-height with overflow |
| Long messages break layout | Low | Medium | Word-wrap, max-width constraints |
| Backend errors | Low | Medium | Display user-friendly error, allow retry |

## Testing Strategy

### Manual Testing Checklist
1. **Widget Interaction**
   - [ ] Toggle button shows/hides chat
   - [ ] Widget can be minimized
   - [ ] Widget maintains position on scroll

2. **Messaging**
   - [ ] User can type and send message
   - [ ] Loading indicator appears during request
   - [ ] Response displays correctly
   - [ ] Messages scroll to bottom

3. **Persistence**
   - [ ] Refresh page, reopen chat - history loads
   - [ ] Close browser, reopen - conversation preserved
   - [ ] Multiple conversations supported

4. **Error Handling**
   - [ ] Network error shows friendly message
   - [ ] Empty message prevented
   - [ ] Long message handled gracefully

5. **Multilingual**
   - [ ] English commands work
   - [ ] Roman Urdu commands work
   - [ ] Mixed language commands work

## Files to Create

| File | Purpose |
|------|---------|
| `frontend/types/chat.ts` | TypeScript interfaces |
| `frontend/hooks/use-chat.ts` | Chat API hook |
| `frontend/components/chat/chat-widget.tsx` | Main container |
| `frontend/components/chat/chat-message.tsx` | Message bubble |
| `frontend/components/chat/chat-input.tsx` | Input field |

## Files to Modify

| File | Change |
|------|--------|
| `frontend/package.json` | Add react-markdown dependency |
| `frontend/app/dashboard/page.tsx` | Import and render ChatWidget |

## Next Steps

1. Run `/sp.tasks` to generate implementation tasks from this plan
2. Install react-markdown dependency
3. Create types file
4. Create hook
5. Create components (input → message → widget)
6. Integrate into dashboard
7. Manual testing
8. Create PHR for implementation work

## ADR Consideration

📋 **Potential Architectural Decision**: The choice of floating widget vs integrated panel affects future extensibility. If the product evolves to need multiple conversation threads or advanced chat features, this decision may need revisiting. Consider documenting with `/sp.adr "chatbot-ui-pattern"` if this becomes a significant decision point.

