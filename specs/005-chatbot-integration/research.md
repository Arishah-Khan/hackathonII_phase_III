# Research: Frontend Chatbot Integration

**Feature**: 005-chatbot-integration
**Date**: 2026-01-24
**Status**: Complete

## Executive Summary

This research evaluates approaches for integrating a chatbot UI component into the existing Next.js frontend that communicates with the Phase 3 agent endpoint. The backend is already complete with all necessary endpoints.

---

## Research Task 1: Chatbot UI Component Approach

### Question
How should the chatbot UI be implemented in the Next.js frontend?

### Options Evaluated

| Option | Description | Pros | Cons |
|--------|-------------|------|------|
| A. New Chat Page | Create `/chat` route with full-page chat interface | Dedicated UX, full screen for conversation | Extra navigation, not integrated with dashboard |
| B. Floating Chat Widget | Persistent chat bubble/window on dashboard | Always accessible, familiar pattern | May overlap content, requires positioning logic |
| C. Integrated Chat Panel | Side panel or bottom section of dashboard | Unified experience, see tasks while chatting | Layout changes, responsive complexity |

### Decision: **Option B - Floating Chat Widget**

### Rationale
- Familiar UX pattern (like Intercom, Drift, etc.)
- Can be used anywhere in the app without navigation
- Minimal impact on existing dashboard layout
- Natural fit for conversational AI interaction
- Easy to show/hide based on user preference

---

## Research Task 2: Frontend-Backend Communication Pattern

### Question
How should the frontend communicate with the chat endpoint?

### Options Evaluated

| Option | Description | Pros | Cons |
|--------|-------------|------|------|
| A. REST POST (current) | POST to `/api/{user_id}/chat` and wait for response | Simple, existing pattern | Blocking, no streaming |
| B. Server-Sent Events (SSE) | Stream response as it's generated | Real-time feel | Requires backend changes (out of scope) |
| C. WebSocket | Full-duplex connection | Real-time, bidirectional | Complex, overkill for request-response |

### Decision: **Option A - REST POST**

### Rationale
- Backend already implemented with this pattern
- Spec requires "no backend changes"
- Response time target is <5 seconds (acceptable for REST)
- Can add streaming later as enhancement
- Consistent with existing task API calls

---

## Research Task 3: State Management for Chat

### Question
How should conversation state be managed in the frontend?

### Options Evaluated

| Option | Description | Pros | Cons |
|--------|-------------|------|------|
| A. Local useState | React state within chat component | Simple, no dependencies | Lost on remount, no persistence |
| B. React Context | Shared state via Context API | Persists across components | More boilerplate |
| C. Backend as Source of Truth | Load from DB, keep minimal local state | Stateless frontend, survives refresh | Extra API call on mount |

### Decision: **Option C - Backend as Source of Truth**

### Rationale
- Aligns with Phase 4 persistent memory design
- Conversation survives page refresh (spec requirement SC-006)
- Minimal frontend state (just current messages for display)
- Backend already has endpoints for history retrieval
- Consistent with existing stateless architecture

---

## Research Task 4: Message Display and Formatting

### Question
How should chat messages be displayed and formatted?

### Options Evaluated

| Option | Description | Pros | Cons |
|--------|-------------|------|------|
| A. Plain Text | Display messages as plain text | Simple, fast | No formatting for lists/tasks |
| B. Basic Markdown | Parse basic markdown (bold, lists) | Better readability for task lists | Need markdown library |
| C. Full Rich Text | HTML rendering with sanitization | Maximum flexibility | Security concerns, complexity |

### Decision: **Option B - Basic Markdown**

### Rationale
- Agent responses include task lists that benefit from formatting
- Libraries like `react-markdown` are lightweight and secure
- Matches common chatbot UX expectations
- Sanitization handled by library

---

## Research Task 5: User ID Retrieval for API Calls

### Question
How should the frontend obtain the user_id for API calls?

### Analysis of Existing Code

From `frontend/lib/auth.ts`:
```typescript
export function useAuth() {
  const session = useSession();
  return {
    user: session.data?.user ?? null,
    isAuthenticated: !!session.data?.user,
    // ...
  };
}
```

The `session.data?.user` object contains the user information from Better Auth.

### Decision: Use `session.data?.user.id` from Better Auth session

### Rationale
- Consistent with existing auth pattern
- Already available in useAuth hook
- Backend validates JWT anyway for authorization
- No additional API calls needed

---

## Research Task 6: Loading and Error States

### Question
What loading/error patterns should be used?

### Analysis of Existing Patterns

From `frontend/app/dashboard/page.tsx`:
- Uses `LoadingSpinner` component during loading
- Uses `ErrorMessage` component for errors
- ErrorBoundary wrapper for crash handling

### Decision: Reuse existing patterns

### Implementation:
- Show loading spinner/dots during API call
- Display error message on failure
- Wrap chat in ErrorBoundary

---

## Research Task 7: Styling Approach

### Question
How should the chat widget be styled?

### Analysis of Existing Design System

From `frontend/components/ui/button.tsx`:
- Uses Tailwind CSS with custom classes
- Glass-morphism effects (backdrop-blur)
- Gradient colors (green-500/yellow-500 for primary)
- Dark theme with gray-800 backgrounds
- Rounded corners (rounded-xl)

### Decision: Follow existing design system

### Implementation:
- Chat container: glass-bg (backdrop-blur-sm, bg-gray-800/70)
- Messages: bubbles with user/assistant differentiation
- User messages: gradient (green to yellow)
- Assistant messages: gray-700/50 background
- Input: dark input with border-gray-600
- Buttons: reuse existing Button component

---

## Key Findings Summary

| Component | Decision | Existing Pattern to Reuse |
|-----------|----------|---------------------------|
| UI Component | Floating chat widget | N/A (new component) |
| Communication | REST POST | useTaskActions pattern |
| State | Backend as source of truth | API-driven state |
| Formatting | Basic markdown | N/A (add react-markdown) |
| User ID | Better Auth session | useAuth hook |
| Loading/Error | Existing patterns | LoadingSpinner, ErrorMessage |
| Styling | Tailwind + glass-morphism | Button, Card patterns |

---

## Dependencies to Add

### Required NPM Package
```json
{
  "react-markdown": "^9.0.0"
}
```

### Existing Dependencies (already available)
- axios (for API calls)
- tailwindcss (for styling)
- better-auth (for user session)

---

## Implementation Artifacts Needed

1. **New Components**
   - `components/chat/chat-widget.tsx` - Floating chat container
   - `components/chat/chat-message.tsx` - Individual message bubble
   - `components/chat/chat-input.tsx` - Message input field

2. **New Hook**
   - `hooks/use-chat.ts` - Chat API operations (similar to use-task-actions)

3. **New Types**
   - `types/chat.ts` - Message and conversation types

4. **Modified Files**
   - `app/dashboard/page.tsx` - Add ChatWidget to layout
   - `app/dashboard/layout.tsx` - Alternative: add to layout for all dashboard pages

---

## Risks Identified

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| API latency affects UX | Medium | Medium | Show typing indicator, optimistic UI |
| Markdown parsing XSS | Low | High | Use react-markdown with default sanitization |
| Widget conflicts with existing UI | Low | Low | Use z-index and fixed positioning |
| Mobile responsiveness issues | Medium | Low | Out of scope (desktop only in spec) |

---

## Next Steps

1. Create data-model.md with frontend types
2. Create API contract documentation
3. Generate implementation tasks
