'use client';

import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useChat } from '@/hooks/use-chat';
import { ChatMessage } from './chat-message';
import { ChatInput } from './chat-input';
import { cn } from '@/lib/utils';

interface ChatWidgetProps {
  className?: string;
}

export function ChatWidget({ className }: ChatWidgetProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [isMinimized, setIsMinimized] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const widgetRef = useRef<HTMLDivElement>(null);

  const {
    messages,
    loading,
    error,
    isTyping,
    sendMessage,
    startNewConversation,
    clearError,
  } = useChat();

  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, isTyping]);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && isOpen) {
        setIsOpen(false);
      }
    };

    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [isOpen]);

  useEffect(() => {
    if (isOpen && widgetRef.current) {
      const firstFocusable = widgetRef.current.querySelector<HTMLElement>(
        'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
      );
      firstFocusable?.focus();
    }
  }, [isOpen]);

  const handleToggle = useCallback(() => {
    if (isMinimized) {
      setIsMinimized(false);
    } else {
      setIsOpen(prev => !prev);
    }
  }, [isMinimized]);

  const handleMinimize = useCallback(() => {
    setIsMinimized(true);
    setIsOpen(false);
  }, []);

  const handleClose = useCallback(() => {
    setIsOpen(false);
    setIsMinimized(false);
  }, []);

  const handleNewConversation = useCallback(() => {
    startNewConversation();
  }, [startNewConversation]);

  const handleRetry = useCallback(() => {
    clearError();
  }, [clearError]);

  const welcomeMessage = messages.length === 0 && !loading && !error;

  return (
    <div className={cn('fixed z-50', className)} style={{ bottom: '20px', right: '20px' }}>
      {/* Floating Chat Button - Clear Circle with Chat Icon */}
      <button
        onClick={handleToggle}
        className={cn(
          'w-14 h-14 sm:w-16 sm:h-16 rounded-full transition-all duration-300',
          'bg-[#5B9BD5] hover:bg-[#4A8AC4]',
          'flex items-center justify-center text-white',
          'shadow-lg hover:shadow-xl',
          'border-4 border-white/90',
          'focus:outline-none focus:ring-4 focus:ring-[#5B9BD5]/30',
          isOpen && !isMinimized ? 'scale-0 opacity-0' : 'scale-100 opacity-100'
        )}
        aria-label="Open chat"
      >
        {/* Chat Bubble Icon */}
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-6 h-6 sm:w-7 sm:h-7">
          <path fillRule="evenodd" d="M4.848 2.771A49.144 49.144 0 0112 2.25c2.43 0 4.817.178 7.152.52 1.978.292 3.348 2.024 3.348 3.97v6.02c0 1.946-1.37 3.678-3.348 3.97a48.901 48.901 0 01-3.476.383.39.39 0 00-.297.17l-2.755 4.133a.75.75 0 01-1.248 0l-2.755-4.133a.39.39 0 00-.297-.17 48.9 48.9 0 01-3.476-.384c-1.978-.29-3.348-2.024-3.348-3.97V6.741c0-1.946 1.37-3.68 3.348-3.97z" clipRule="evenodd" />
        </svg>
      </button>

      {/* Chat Widget Panel */}
      {isOpen && !isMinimized && (
        <div
          ref={widgetRef}
          className={cn(
            'absolute bottom-0 right-0',
            'w-[calc(100vw-40px)] sm:w-[380px] md:w-[400px]',
            'h-[calc(100vh-100px)] sm:h-[500px] md:h-[550px]',
            'max-h-[600px]',
            'flex flex-col',
            'bg-[#0C1821] rounded-2xl shadow-2xl',
            'border-2 border-[#324A5F]'
          )}
          role="dialog"
          aria-label="Chat with FlowTask AI"
        >
          {/* Header */}
          <div className="flex items-center justify-between px-4 py-3 border-b border-[#324A5F] bg-[#1B2A41] rounded-t-2xl">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-full bg-[#5B9BD5] flex items-center justify-center">
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="white" className="w-5 h-5">
                  <path fillRule="evenodd" d="M4.848 2.771A49.144 49.144 0 0112 2.25c2.43 0 4.817.178 7.152.52 1.978.292 3.348 2.024 3.348 3.97v6.02c0 1.946-1.37 3.678-3.348 3.97a48.901 48.901 0 01-3.476.383.39.39 0 00-.297.17l-2.755 4.133a.75.75 0 01-1.248 0l-2.755-4.133a.39.39 0 00-.297-.17 48.9 48.9 0 01-3.476-.384c-1.978-.29-3.348-2.024-3.348-3.97V6.741c0-1.946 1.37-3.68 3.348-3.97z" clipRule="evenodd" />
                </svg>
              </div>
              <div>
                <h3 className="text-white font-bold text-base">FlowTask Assistant</h3>
                <div className="flex items-center gap-1.5">
                  <div className="w-2 h-2 rounded-full bg-[#4ECDC4] animate-pulse" />
                  <span className="text-[#4ECDC4] text-xs font-medium">Online</span>
                </div>
              </div>
            </div>
            <div className="flex items-center gap-1">
              {/* New Conversation Button */}
              <button
                onClick={handleNewConversation}
                className="w-9 h-9 flex items-center justify-center text-[#CCC9DC] hover:text-white bg-[#324A5F]/50 hover:bg-[#324A5F] rounded-lg transition-all"
                aria-label="New conversation"
                title="New conversation"
              >
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-5 h-5">
                  <path fillRule="evenodd" d="M12 3.75a.75.75 0 01.75.75v6.75h6.75a.75.75 0 010 1.5h-6.75v6.75a.75.75 0 01-1.5 0v-6.75H4.5a.75.75 0 010-1.5h6.75V4.5a.75.75 0 01.75-.75z" clipRule="evenodd" />
                </svg>
              </button>
              {/* Minimize Button */}
              <button
                onClick={handleMinimize}
                className="w-9 h-9 flex items-center justify-center text-[#CCC9DC] hover:text-white bg-[#324A5F]/50 hover:bg-[#324A5F] rounded-lg transition-all"
                aria-label="Minimize chat"
              >
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-5 h-5">
                  <path fillRule="evenodd" d="M4.5 12a.75.75 0 01.75-.75h13.5a.75.75 0 010 1.5H5.25A.75.75 0 014.5 12z" clipRule="evenodd" />
                </svg>
              </button>
              {/* Close Button */}
              <button
                onClick={handleClose}
                className="w-9 h-9 flex items-center justify-center text-[#CCC9DC] hover:text-white bg-[#324A5F]/50 hover:bg-[#E57373] rounded-lg transition-all"
                aria-label="Close chat"
              >
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-5 h-5">
                  <path fillRule="evenodd" d="M5.47 5.47a.75.75 0 011.06 0L12 10.94l5.47-5.47a.75.75 0 111.06 1.06L13.06 12l5.47 5.47a.75.75 0 11-1.06 1.06L12 13.06l-5.47 5.47a.75.75 0 01-1.06-1.06L10.94 12 5.47 6.53a.75.75 0 010-1.06z" clipRule="evenodd" />
                </svg>
              </button>
            </div>
          </div>

          {/* Messages Container */}
          <div className="flex-1 overflow-y-auto p-4 space-y-1 bg-[#0C1821]">
            {welcomeMessage && (
              <div className="text-center py-8 px-4">
                <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-[#5B9BD5] flex items-center justify-center">
                  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="white" className="w-8 h-8">
                    <path fillRule="evenodd" d="M4.848 2.771A49.144 49.144 0 0112 2.25c2.43 0 4.817.178 7.152.52 1.978.292 3.348 2.024 3.348 3.97v6.02c0 1.946-1.37 3.678-3.348 3.97a48.901 48.901 0 01-3.476.383.39.39 0 00-.297.17l-2.755 4.133a.75.75 0 01-1.248 0l-2.755-4.133a.39.39 0 00-.297-.17 48.9 48.9 0 01-3.476-.384c-1.978-.29-3.348-2.024-3.348-3.97V6.741c0-1.946 1.37-3.68 3.348-3.97z" clipRule="evenodd" />
                  </svg>
                </div>
                <h4 className="text-white font-bold text-lg mb-2">Hello! I'm FlowTask AI</h4>
                <p className="text-[#CCC9DC]/70 text-sm">
                  I can help you manage your tasks.
                  <br/>Type in English or Roman Urdu!
                </p>
              </div>
            )}

            {loading && messages.length === 0 && (
              <div className="flex justify-center py-8">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full bg-[#5B9BD5] animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-3 h-3 rounded-full bg-[#5B9BD5] animate-bounce" style={{ animationDelay: '150ms' }} />
                  <div className="w-3 h-3 rounded-full bg-[#5B9BD5] animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
              </div>
            )}

            {messages.map((message) => (
              <ChatMessage key={message.id} message={message} />
            ))}

            {isTyping && (
              <div className="flex justify-start mb-3">
                <div className="bg-[#1B2A41] rounded-2xl px-4 py-3">
                  <div className="flex items-center gap-1.5">
                    <div className="w-2 h-2 rounded-full bg-[#5B9BD5] animate-bounce" style={{ animationDelay: '0ms' }} />
                    <div className="w-2 h-2 rounded-full bg-[#5B9BD5] animate-bounce" style={{ animationDelay: '150ms' }} />
                    <div className="w-2 h-2 rounded-full bg-[#5B9BD5] animate-bounce" style={{ animationDelay: '300ms' }} />
                  </div>
                </div>
              </div>
            )}

            {error && (
              <div className="bg-[#E57373]/20 border border-[#E57373]/40 rounded-xl p-4 mb-3">
                <p className="text-[#E57373] text-sm mb-3">{error}</p>
                <button
                  onClick={handleRetry}
                  className="px-4 py-2 bg-[#E57373]/30 hover:bg-[#E57373]/50 text-white rounded-lg text-sm font-medium transition-all"
                >
                  Try Again
                </button>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          <ChatInput
            onSend={sendMessage}
            disabled={loading}
            placeholder="Type your message..."
          />
        </div>
      )}
    </div>
  );
}
