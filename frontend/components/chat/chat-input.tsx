'use client';

import React, { useState, useCallback, FormEvent, KeyboardEvent } from 'react';
import { cn } from '@/lib/utils';

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
  placeholder?: string;
  className?: string;
}

export function ChatInput({
  onSend,
  disabled = false,
  placeholder = 'Type a message...',
  className,
}: ChatInputProps) {
  const [value, setValue] = useState('');

  const handleSubmit = useCallback((e?: FormEvent) => {
    e?.preventDefault();
    const trimmedValue = value.trim();
    if (trimmedValue && trimmedValue.length <= 1000 && !disabled) {
      onSend(trimmedValue);
      setValue('');
    }
  }, [value, onSend, disabled]);

  const handleKeyDown = useCallback((e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  }, [handleSubmit]);

  const isOverLimit = value.length > 1000;
  const isEmpty = value.trim().length === 0;

  return (
    <form
      onSubmit={handleSubmit}
      className={cn('flex items-end gap-3 p-4 border-t border-[#324A5F] bg-[#1B2A41]', className)}
    >
      <div className="relative flex-1">
        <textarea
          id="chat-message-input"
          name="chat-message"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
          disabled={disabled}
          autoComplete="off"
          rows={1}
          className={cn(
            'w-full resize-none rounded-xl border border-[#324A5F] bg-[#0C1821] px-4 py-3 text-sm text-white',
            'placeholder:text-[#CCC9DC]/40 focus:outline-none focus:border-[#5B9BD5] focus:ring-2 focus:ring-[#5B9BD5]/20',
            'disabled:cursor-not-allowed disabled:opacity-50',
            'min-h-[48px] max-h-[120px]',
            isOverLimit && 'border-[#E57373] focus:ring-[#E57373]/20'
          )}
          style={{
            height: 'auto',
            overflow: 'hidden',
          }}
          onInput={(e) => {
            const target = e.target as HTMLTextAreaElement;
            target.style.height = 'auto';
            target.style.height = `${Math.min(target.scrollHeight, 120)}px`;
          }}
        />
        {isOverLimit && (
          <span className="absolute right-3 bottom-1 text-xs text-red-400">
            {value.length}/1000
          </span>
        )}
      </div>
      <button
        type="submit"
        disabled={disabled || isEmpty || isOverLimit}
        className={cn(
          'h-12 w-12 flex items-center justify-center rounded-xl transition-all duration-300',
          disabled || isEmpty || isOverLimit
            ? 'bg-[#324A5F]/50 text-[#CCC9DC]/30 cursor-not-allowed'
            : 'bg-[#5B9BD5] text-white shadow-lg hover:bg-[#4A8AC4] hover:shadow-xl hover:scale-105'
        )}
      >
        <svg
          xmlns="http://www.w3.org/2000/svg"
          viewBox="0 0 24 24"
          fill="currentColor"
          className="w-5 h-5"
        >
          <path d="M3.478 2.405a.75.75 0 00-.926.94l2.432 7.905H13.5a.75.75 0 010 1.5H4.984l-2.432 7.905a.75.75 0 00.926.94 60.519 60.519 0 0018.445-8.986.75.75 0 000-1.218A60.517 60.517 0 003.478 2.405z" />
        </svg>
      </button>
    </form>
  );
}
