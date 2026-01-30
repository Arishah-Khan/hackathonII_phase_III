import React from 'react';
import { cn } from '@/lib/utils';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'danger' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  loading?: boolean;
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'primary', size = 'md', loading, children, ...props }, ref) => {
    const baseClasses = 'inline-flex items-center justify-center font-semibold transition-all duration-300 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:opacity-50 disabled:pointer-events-none';

    const variantClasses = {
      primary: 'bg-[#5B9BD5] text-white hover:bg-[#4A8AC4] focus:ring-[#5B9BD5] border-0 shadow-lg hover:shadow-xl',
      secondary: 'bg-[#324A5F] text-[#CCC9DC] hover:bg-[#3D5A73] focus:ring-[#324A5F] border border-[#CCC9DC]/20',
      danger: 'bg-[#E57373] text-white hover:bg-[#D46363] focus:ring-[#E57373] border-0 shadow-lg',
      ghost: 'bg-transparent text-[#CCC9DC] hover:bg-[#1B2A41] focus:ring-[#324A5F] border border-transparent hover:border-[#324A5F]'
    };

    const sizeClasses = {
      sm: 'h-10 px-5 text-sm rounded-lg',
      md: 'h-12 px-7 py-2 rounded-lg text-base',
      lg: 'h-14 px-10 text-lg rounded-xl'
    };

    return (
      <button
        className={cn(
          baseClasses,
          variantClasses[variant],
          sizeClasses[size],
          loading && 'opacity-75 cursor-not-allowed',
          className
        )}
        ref={ref}
        {...props}
        disabled={loading || props.disabled}
      >
        {loading && (
          <svg
            className="animate-spin -ml-1 mr-2 h-4 w-4 text-current"
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
            viewBox="0 0 24 24"
          >
            <circle
              className="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
            ></circle>
            <path
              className="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
            ></path>
          </svg>
        )}
        {children}
      </button>
    );
  }
);

Button.displayName = 'Button';

export { Button };
