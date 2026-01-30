'use client';

import React from 'react';
import { Button } from '@/components/ui/button';

export default function GlobalError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  React.useEffect(() => {
    // Log the error to an error reporting service
    console.error('Global error:', error);
  }, [error]);

  return (
    <div className="min-h-screen bg-gray-900 text-white flex items-center justify-center p-4">
      <div className="max-w-md w-full bg-gray-800 rounded-xl p-8 border border-gray-700 text-center">
        <div className="mx-auto flex items-center justify-center h-12 w-12 rounded-full bg-red-500/20">
          <svg
            className="h-6 w-6 text-red-500"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
            />
          </svg>
        </div>
        <h2 className="mt-6 text-xl font-bold text-white">Something went wrong!</h2>
        <p className="mt-2 text-gray-400">
          An unexpected error has occurred. Our team has been notified.
        </p>
        <div className="mt-6">
          <Button
            variant="primary"
            onClick={() => reset()}
            className="w-full"
          >
            Try Again
          </Button>
        </div>
        {process.env.NODE_ENV === 'development' && (
          <div className="mt-6 text-left text-sm text-red-400 bg-red-900/20 p-3 rounded">
            <p className="font-mono">{error.message}</p>
          </div>
        )}
      </div>
    </div>
  );
}