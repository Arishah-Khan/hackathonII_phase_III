'use client';

import React, { useState, useEffect } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import Link from 'next/link';
import { useAuth, signIn } from '@/lib/auth';
import { Header } from '@/components/layout/header';

const LoginPage = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [successMessage, setSuccessMessage] = useState('');
  const router = useRouter();
  const searchParams = useSearchParams();
  const authData = useAuth();

  useEffect(() => {
    if (searchParams.get('registered') === 'true') {
      setSuccessMessage('Account created successfully! Please log in.');
    }
  }, [searchParams]);

  useEffect(() => {
    if (authData.isAuthenticated) {
      router.push('/dashboard');
    }
  }, [authData.isAuthenticated, router]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const response = await signIn({ email, password });

      if (response?.error) {
        const errorMessage = typeof response.error === 'string'
          ? response.error
          : response.error?.message || 'Login failed';
        setError(errorMessage);
      } else {
        router.push('/dashboard');
      }
    } catch (err) {
      setError('An unexpected error occurred during login');
      console.error('Login error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen text-white relative overflow-hidden bg-[#0C1821]">
      {/* Background Effects */}
      <div className="absolute inset-0" style={{
        background: 'radial-gradient(ellipse 80% 80% at 50% -20%, rgba(91, 155, 213, 0.1), transparent)',
      }} />
      <div className="absolute top-20 right-20 w-72 h-72 bg-[#5B9BD5]/10 rounded-full blur-[100px]" />
      <div className="absolute bottom-20 left-20 w-80 h-80 bg-[#324A5F]/20 rounded-full blur-[100px]" />

      <Header />

      <div className="flex items-center justify-center p-4 min-h-[calc(100vh-80px)] relative z-10">
        <div className="w-full max-w-md">
          <div className="p-8 rounded-3xl bg-[#1B2A41]/70 border border-[#324A5F] shadow-2xl">
            <div className="text-center mb-8">
              <div className="w-16 h-16 mx-auto mb-4 rounded-2xl bg-[#5B9BD5] flex items-center justify-center shadow-lg">
                <span className="text-white font-bold text-2xl">F</span>
              </div>
              <h1 className="text-3xl font-bold mb-2 text-[#5B9BD5]">Welcome Back</h1>
              <p className="text-[#CCC9DC]/60">Sign in to continue to FlowTask</p>
            </div>

            {successMessage && (
              <div className="mb-4 p-4 bg-[#4ECDC4]/20 text-[#4ECDC4] rounded-xl border border-[#4ECDC4]/30">
                {successMessage}
              </div>
            )}

            {error && (
              <div className="mb-4 p-4 bg-[#E57373]/20 text-[#E57373] rounded-xl border border-[#E57373]/30">
                {error}
              </div>
            )}

            <form onSubmit={handleSubmit}>
              <div className="mb-5">
                <label htmlFor="email" className="block text-[#CCC9DC]/80 mb-2 text-sm font-medium">
                  Email Address
                </label>
                <input
                  id="email"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full px-4 py-3.5 bg-[#0C1821] text-white rounded-xl border border-[#324A5F] focus:outline-none focus:border-[#5B9BD5] focus:ring-2 focus:ring-[#5B9BD5]/20 transition-all placeholder:text-[#CCC9DC]/30"
                  placeholder="you@example.com"
                  required
                />
              </div>

              <div className="mb-6">
                <label htmlFor="password" className="block text-[#CCC9DC]/80 mb-2 text-sm font-medium">
                  Password
                </label>
                <input
                  id="password"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full px-4 py-3.5 bg-[#0C1821] text-white rounded-xl border border-[#324A5F] focus:outline-none focus:border-[#5B9BD5] focus:ring-2 focus:ring-[#5B9BD5]/20 transition-all placeholder:text-[#CCC9DC]/30"
                  placeholder="••••••••"
                  required
                />
              </div>

              <button
                type="submit"
                disabled={loading}
                className={`w-full py-3.5 px-4 rounded-xl text-white font-semibold transition-all duration-300 ${
                  loading
                    ? 'bg-[#324A5F] cursor-not-allowed opacity-70'
                    : 'bg-[#5B9BD5] hover:bg-[#4A8AC4] shadow-lg hover:shadow-xl'
                }`}
              >
                {loading ? 'Signing in...' : 'Sign In'}
              </button>
            </form>

            <div className="mt-6 text-center">
              <p className="text-[#CCC9DC]/60">
                Don't have an account?{' '}
                <Link href="/signup" className="text-[#5B9BD5] hover:text-[#4A8AC4] font-medium transition-colors">
                  Create one
                </Link>
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;
