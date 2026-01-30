// Chat message type matching backend Message model
export interface ChatMessage {
  id: number;
  role: 'user' | 'assistant';
  content: string;
  created_at: string; // ISO 8601 timestamp
}

// Conversation type for listing purposes
export interface Conversation {
  id: number;
  created_at: string; // ISO 8601 timestamp
  updated_at: string; // ISO 8601 timestamp
}

// Request DTO for chat endpoint
export interface ChatRequest {
  message: string;
  conversation_id?: number;
}

// Response DTO from chat endpoint
export interface ChatResponse {
  conversation_id: number;
  response: string;
}

// Response from GET /api/{user_id}/conversations/{conversation_id}/messages
export interface MessagesResponse {
  messages: ChatMessage[];
}

// Response from GET /api/{user_id}/conversations
export interface ConversationsResponse {
  conversations: Conversation[];
}
