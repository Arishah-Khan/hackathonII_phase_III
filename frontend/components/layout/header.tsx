'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { useAuth, signOut } from '@/lib/auth';

export const Header: React.FC = () => {
  const router = useRouter();
  const authData = useAuth();
  const isAuth = authData.isAuthenticated;
  const userName = authData.user?.name || authData.user?.email?.split('@')[0] || 'User';

  const handleSignOut = async () => {
    await signOut();
    router.push('/');
  };

  // Get initials for avatar
  const getInitials = (name: string) => {
    return name
      .split(' ')
      .map(word => word[0])
      .join('')
      .toUpperCase()
      .slice(0, 2);
  };

  return (
    <header className="bg-[#1B2A41]/80 border-b border-[#324A5F] backdrop-blur-xl sticky top-0 z-50">
      <div className="container mx-auto px-4 py-4 flex items-center justify-between">
        <Link href="/" className="flex items-center space-x-3 group">
          <div className="w-11 h-11 rounded-xl bg-[#5B9BD5] flex items-center justify-center shadow-lg group-hover:shadow-xl transition-all">
            <span className="text-white font-bold text-xl">F</span>
          </div>
          <span className="text-2xl font-bold text-[#5B9BD5]">FlowTask</span>
        </Link>

        <div className="flex items-center space-x-4">
          {isAuth ? (
            <div className="flex items-center space-x-4">
              {/* User Profile Section */}
              <div className="flex items-center space-x-3 px-4 py-2 rounded-xl bg-[#0C1821] border border-[#324A5F]">
                {/* Avatar */}
                <div className="w-8 h-8 rounded-full bg-[#4ECDC4] flex items-center justify-center">
                  <span className="text-white font-semibold text-sm">{getInitials(userName)}</span>
                </div>
                {/* Name */}
                <span className="text-[#CCC9DC] font-medium hidden sm:block">
                  {userName}
                </span>
              </div>
              <Button
                variant="ghost"
                className="text-[#CCC9DC] hover:text-white"
                onClick={handleSignOut}
              >
                Sign Out
              </Button>
            </div>
          ) : (
            <div className="flex items-center space-x-3">
              <Link href="/login">
                <Button variant="ghost" size="sm">
                  Login
                </Button>
              </Link>
              <Link href="/signup">
                <Button variant="primary" size="sm">
                  Sign Up
                </Button>
              </Link>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
