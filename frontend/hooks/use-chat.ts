'use client';

import { useState, useCallback } from 'react';
import { ChatMessage, ChatRequest } from '@/types/chat';
import { chatApi } from '@/services/api/chat-api';

interface UseChatResult {
  messages: ChatMessage[];
  conversationId: number | null;
  loading: boolean;
  error: string | null;
  isTyping: boolean;
  sendMessage: (content: string) => Promise<void>;
  loadConversation: (conversationId: number) => Promise<void>;
  loadLatestConversation: () => Promise<void>;
  startNewConversation: () => void;
  clearError: () => void;
}

export function useChat(): UseChatResult {
  // Start fresh on every page load - no persistence
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [conversationId, setConversationId] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isTyping, setIsTyping] = useState(false);

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  const sendMessage = useCallback(async (content: string) => {
    const trimmedContent = content.trim();
    if (!trimmedContent || trimmedContent.length > 1000) {
      setError(trimmedContent.length > 1000 ? 'Message is too long' : 'Please enter a message');
      return;
    }

    setLoading(true);
    setIsTyping(true);
    setError(null);

    // Optimistically add user message
    const tempUserMessage: ChatMessage = {
      id: Date.now(), // Temporary ID
      role: 'user',
      content: trimmedContent,
      created_at: new Date().toISOString(),
    };
    setMessages(prev => [...prev, tempUserMessage]);

    try {
      const request: ChatRequest = {
        message: trimmedContent,
        conversation_id: conversationId ?? undefined,
      };

      const response = await chatApi.sendMessage(request);

      // Update conversationId if this was a new conversation
      if (!conversationId) {
        setConversationId(response.conversation_id);
      }

      // Add assistant response
      const assistantMessage: ChatMessage = {
        id: Date.now() + 1, // Temporary ID
        role: 'assistant',
        content: response.response,
        created_at: new Date().toISOString(),
      };
      setMessages(prev => [...prev, assistantMessage]);
    } catch (err: any) {
      // Remove optimistic user message on error
      setMessages(prev => prev.filter(m => m.id !== tempUserMessage.id));
      console.error('Chat API Error:', err);
      console.error('Error response:', err?.response?.data);
      console.error('Error status:', err?.response?.status);
      const errorMessage = err?.response?.data?.detail || err?.message || 'Failed to send message. Please try again.';
      setError(errorMessage);
    } finally {
      setLoading(false);
      setIsTyping(false);
    }
  }, [conversationId]);

  const loadConversation = useCallback(async (id: number) => {
    setLoading(true);
    setError(null);

    try {
      const response = await chatApi.getConversationMessages(id);
      setMessages(response.messages);
      setConversationId(id);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to load conversation history.';
      setError(errorMessage);
      setMessages([]);
      setConversationId(null);
    } finally {
      setLoading(false);
    }
  }, []);

  const loadLatestConversation = useCallback(async () => {
    // Start fresh - don't load any history
    setMessages([]);
    setConversationId(null);
  }, []);

  const startNewConversation = useCallback(() => {
    setMessages([]);
    setConversationId(null);
    setError(null);
  }, []);

  return {
    messages,
    conversationId,
    loading,
    error,
    isTyping,
    sendMessage,
    loadConversation,
    loadLatestConversation,
    startNewConversation,
    clearError,
  };
}
