import React from 'react';
import LoadingSpinner from '@/components/common/loading-spinner';

interface ApiLoadingProps {
  loading: boolean;
  children: React.ReactNode;
  overlay?: boolean;
}

const ApiLoading: React.FC<ApiLoadingProps> = ({
  loading,
  children,
  overlay = false
}) => {
  if (loading) {
    if (overlay) {
      return (
        <div className="relative">
          {children}
          <div className="absolute inset-0 bg-black/50 flex items-center justify-center rounded-lg">
            <LoadingSpinner size="md" />
          </div>
        </div>
      );
    }
    return (
      <div className="flex justify-center items-center h-32">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return <>{children}</>;
};

export default ApiLoading;