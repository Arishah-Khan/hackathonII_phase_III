# Data Model: Frontend Chatbot Integration

**Feature**: 005-chatbot-integration
**Date**: 2026-01-24
**Status**: Complete

## Overview

This document defines the frontend TypeScript types and interfaces for the chatbot integration. No backend model changes are required (using existing Conversation and Message models from Phase 4).

---

## Frontend Types

### Message Type

```typescript
// types/chat.ts

export interface ChatMessage {
  id: number;
  role: 'user' | 'assistant';
  content: string;
  created_at: string;  // ISO 8601 timestamp
}
```

**Usage**: Represents a single message in the conversation, matching the backend Message model.

---

### Conversation Type

```typescript
// types/chat.ts

export interface Conversation {
  id: number;
  created_at: string;  // ISO 8601 timestamp
  updated_at: string;  // ISO 8601 timestamp
}
```

**Usage**: Represents a conversation session for listing purposes.

---

### Chat Request/Response Types

```typescript
// types/chat.ts

export interface ChatRequest {
  message: string;
  conversation_id?: number;
}

export interface ChatResponse {
  conversation_id: number;
  response: string;
}
```

**Usage**: Request and response DTOs for the chat endpoint.

---

### Messages List Response

```typescript
// types/chat.ts

export interface MessagesResponse {
  messages: ChatMessage[];
}
```

**Usage**: Response from GET /api/{user_id}/conversations/{conversation_id}/messages

---

### Conversations List Response

```typescript
// types/chat.ts

export interface ConversationsResponse {
  conversations: Conversation[];
}
```

**Usage**: Response from GET /api/{user_id}/conversations

---

## Chat Hook Interface

```typescript
// hooks/use-chat.ts

export interface UseChatResult {
  // State
  messages: ChatMessage[];
  conversationId: number | null;
  loading: boolean;
  error: string | null;

  // Actions
  sendMessage: (content: string) => Promise<void>;
  loadConversation: (conversationId: number) => Promise<void>;
  startNewConversation: () => void;

  // Helpers
  isTyping: boolean;  // True while waiting for AI response
}
```

---

## State Shape

### Local Component State

```typescript
interface ChatWidgetState {
  isOpen: boolean;              // Widget visibility
  isMinimized: boolean;         // Minimized to icon only
  messages: ChatMessage[];      // Current conversation messages
  conversationId: number | null; // Current conversation ID
  inputValue: string;           // Current input text
  isLoading: boolean;           // API request in progress
  error: string | null;         // Last error message
}
```

---

## Backend API Alignment

### Endpoint: POST /api/{user_id}/chat

**Request Body**:
```json
{
  "message": "Create a task to buy groceries",
  "conversation_id": 123  // Optional
}
```

**Response**:
```json
{
  "conversation_id": 123,
  "response": "I've created a new task 'buy groceries' with ID 5."
}
```

---

### Endpoint: GET /api/{user_id}/conversations

**Response**:
```json
{
  "conversations": [
    {
      "id": 123,
      "created_at": "2026-01-24T10:00:00Z",
      "updated_at": "2026-01-24T10:30:00Z"
    }
  ]
}
```

---

### Endpoint: GET /api/{user_id}/conversations/{conversation_id}/messages

**Response**:
```json
{
  "messages": [
    {
      "id": 1,
      "role": "user",
      "content": "Create a task to buy groceries",
      "created_at": "2026-01-24T10:00:00Z"
    },
    {
      "id": 2,
      "role": "assistant",
      "content": "I've created a new task 'buy groceries' with ID 5.",
      "created_at": "2026-01-24T10:00:01Z"
    }
  ]
}
```

---

## Validation Rules

### User Input (Message Content)

| Field | Rule | Error Message |
|-------|------|---------------|
| content | Required, non-empty | "Please enter a message" |
| content | Max 1000 characters | "Message is too long" |
| content | Trimmed whitespace | (silent trim) |

### Empty/Whitespace Check

```typescript
const isValidMessage = (content: string): boolean => {
  return content.trim().length > 0 && content.length <= 1000;
};
```

---

## Entity Relationships

```
┌─────────────────┐         ┌─────────────────┐
│      User       │         │   Conversation  │
│   (existing)    │◄───────►│   (existing)    │
│                 │   1:N   │                 │
└─────────────────┘         └────────┬────────┘
                                     │
                                     │ 1:N
                                     ▼
                            ┌─────────────────┐
                            │     Message     │
                            │   (existing)    │
                            │                 │
                            └─────────────────┘
```

**Note**: All entities exist in the backend from Phase 4. Frontend only needs types for API responses.

---

## No New Backend Models Required

The spec explicitly states:
- **FR-011**: Existing backend API structure MUST remain unchanged
- **FR-012**: Existing database schema MUST remain unchanged
- **FR-013**: Existing MCP tools MUST remain unchanged

All required backend functionality is already implemented in Phase 4.
