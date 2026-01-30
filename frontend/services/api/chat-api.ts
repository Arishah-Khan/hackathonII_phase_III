import { ChatRequest, ChatResponse, MessagesResponse, ConversationsResponse } from '@/types/chat';
import { getBackendCompatibleJwt, getCurrentUserId } from './api-client';
import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8005';

async function createAuthenticatedClient() {
  console.log('Creating authenticated client...');
  const token = await getBackendCompatibleJwt();
  console.log('JWT Token obtained:', token ? 'Yes (token present)' : 'No (token is null)');

  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  console.log('API Base URL:', API_BASE_URL);
  return axios.create({
    baseURL: API_BASE_URL,
    timeout: 30000, // 30 second timeout for chat (AI responses may take longer)
    headers,
  });
}

export const chatApi = {
  async sendMessage(request: ChatRequest): Promise<ChatResponse> {
    console.log('Sending chat message to backend:', request);
    const client = await createAuthenticatedClient();

    const endpoint = `/api/my/chat`;
    console.log('Making POST request to:', API_BASE_URL + endpoint);
    const response = await client.post(endpoint, request);
    console.log('Response received:', response.data);
    return response.data;
  },

  async getConversations(): Promise<ConversationsResponse> {
    const client = await createAuthenticatedClient();
    const response = await client.get(`/api/my/conversations`);
    return response.data;
  },

  async getConversationMessages(conversationId: number): Promise<MessagesResponse> {
    const client = await createAuthenticatedClient();
    const response = await client.get(`/api/my/conversations/${conversationId}/messages`);
    return response.data;
  },
};
