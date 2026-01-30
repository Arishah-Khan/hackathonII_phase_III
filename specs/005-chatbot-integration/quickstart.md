# Quickstart: Frontend Chatbot Integration

**Feature**: 005-chatbot-integration
**Date**: 2026-01-24

## Prerequisites

- Backend running on `http://localhost:8000` with Phase 3+4 complete
- Frontend running on `http://localhost:3000`
- User authenticated via Better Auth
- Database accessible with conversation tables created

## Quick Verification

### 1. Backend Health Check

```bash
# Test chat endpoint is responsive
curl -X POST http://localhost:8000/api/test-user/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{"message": "List my tasks"}'
```

Expected: `{"conversation_id": N, "response": "..."}`

### 2. Frontend Auth Check

```typescript
// In browser console on http://localhost:3000/dashboard
const session = window.__BETTER_AUTH_SESSION__;
console.log(session?.user?.id);  // Should show user ID
```

## Development Workflow

### Step 1: Add Dependencies

```bash
cd frontend
npm install react-markdown
```

### Step 2: Create Types

Create `frontend/types/chat.ts` with ChatMessage, ChatRequest, ChatResponse types.

### Step 3: Create Chat Hook

Create `frontend/hooks/use-chat.ts` with:
- sendMessage(content)
- loadConversation(id)
- startNewConversation()

### Step 4: Create Components

1. `components/chat/chat-widget.tsx` - Floating container
2. `components/chat/chat-message.tsx` - Message bubbles
3. `components/chat/chat-input.tsx` - Input field

### Step 5: Integrate into Dashboard

Add `<ChatWidget />` to `app/dashboard/layout.tsx` or `page.tsx`.

## Key Files to Create

```
frontend/
├── types/
│   └── chat.ts           # NEW
├── hooks/
│   └── use-chat.ts       # NEW
└── components/
    └── chat/
        ├── chat-widget.tsx    # NEW
        ├── chat-message.tsx   # NEW
        └── chat-input.tsx     # NEW
```

## Key Files to Modify

```
frontend/
└── app/
    └── dashboard/
        └── page.tsx      # Add ChatWidget import + component
```

## API Endpoints Used

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/{user_id}/chat` | POST | Send message, get response |
| `/api/{user_id}/conversations` | GET | List conversations |
| `/api/{user_id}/conversations/{id}/messages` | GET | Load history |

## Testing Checklist

- [ ] Chat widget opens/closes
- [ ] Messages send successfully
- [ ] AI responses display
- [ ] Conversation persists across refresh
- [ ] Roman Urdu messages work
- [ ] Error states display correctly
- [ ] Loading state shows during API call

## Common Issues

### CORS Errors
Backend must have CORS enabled for frontend origin. Check `main.py` middleware.

### 401 Unauthorized
JWT token not being sent. Check axios interceptor or fetch headers.

### Chat not loading history
Verify conversation_id is being passed and user has access.

## Success Criteria Verification

| Criteria | How to Test |
|----------|-------------|
| SC-001: 90% success rate | Send 10 valid commands, count successes |
| SC-002: <5s response | Time from send to display |
| SC-003: 5+ turns | Have 5-turn conversation, verify context |
| SC-004: Multilingual | Send "Meri tasks dikhao" |
| SC-005: No backend changes | Verify no files modified in backend/ |
| SC-006: Persists on refresh | Send message, refresh, verify history |
| SC-007: Responsive UI | Resize window, verify layout |
