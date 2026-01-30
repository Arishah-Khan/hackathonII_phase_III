'use client';

import React from 'react';
import ReactMarkdown from 'react-markdown';
import { ChatMessage as ChatMessageType } from '@/types/chat';
import { cn } from '@/lib/utils';

interface ChatMessageProps {
  message: ChatMessageType;
  className?: string;
}

export function ChatMessage({ message, className }: ChatMessageProps) {
  const isUser = message.role === 'user';

  const formatTime = (dateString: string) => {
    try {
      const date = new Date(dateString);
      return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    } catch {
      return '';
    }
  };

  return (
    <div
      className={cn(
        'flex w-full mb-3',
        isUser ? 'justify-end' : 'justify-start',
        className
      )}
    >
      <div
        className={cn(
          'max-w-[85%] rounded-2xl px-4 py-3',
          isUser
            ? 'bg-[#5B9BD5] text-white shadow-lg'
            : 'bg-[#1B2A41] text-[#CCC9DC] border border-[#324A5F]'
        )}
      >
        <div
          className={cn(
            'prose prose-sm max-w-none break-words',
            isUser ? 'prose-invert' : 'prose-invert',
            '[&>*:first-child]:mt-0 [&>*:last-child]:mb-0',
            '[&_p]:my-1',
            '[&_ul]:my-1 [&_ol]:my-1',
            '[&_li]:my-0.5',
            '[&_code]:bg-black/30 [&_code]:px-1.5 [&_code]:py-0.5 [&_code]:rounded',
            '[&_pre]:bg-black/40 [&_pre]:p-3 [&_pre]:rounded-lg [&_pre]:my-2'
          )}
        >
          {isUser ? (
            <p className="whitespace-pre-wrap">{message.content}</p>
          ) : (
            <ReactMarkdown>{message.content}</ReactMarkdown>
          )}
        </div>
        <div
          className={cn(
            'text-xs mt-1.5 opacity-60',
            isUser ? 'text-right' : 'text-left'
          )}
        >
          {formatTime(message.created_at)}
        </div>
      </div>
    </div>
  );
}
