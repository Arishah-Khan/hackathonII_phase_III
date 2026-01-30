'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuth, signUp, signOut } from '@/lib/auth';
import { Header } from '@/components/layout/header';

const SignupPage = () => {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const router = useRouter();
  const authData = useAuth();

  useEffect(() => {
    if (authData.isAuthenticated) {
      router.push('/dashboard');
    }
  }, [authData.isAuthenticated, router]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    if (!name.trim()) {
      setError('Please enter your name');
      return;
    }

    if (password !== confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    if (password.length < 8) {
      setError('Password must be at least 8 characters long');
      return;
    }

    setLoading(true);

    try {
      const response = await signUp({ email, password, name: name.trim() });

      if (response?.error) {
        const errorMessage = typeof response.error === 'string'
          ? response.error
          : response.error?.message || 'Signup failed';
        setError(errorMessage);
      } else {
        await signOut();
        router.push('/login?registered=true');
      }
    } catch (err) {
      setError('An unexpected error occurred during signup');
      console.error('Signup error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen text-white relative overflow-hidden bg-[#0C1821]">
      {/* Background Effects */}
      <div className="absolute inset-0" style={{
        background: 'radial-gradient(ellipse 80% 80% at 50% -20%, rgba(78, 205, 196, 0.1), transparent)',
      }} />
      <div className="absolute top-40 left-20 w-72 h-72 bg-[#4ECDC4]/10 rounded-full blur-[100px]" />
      <div className="absolute bottom-20 right-20 w-80 h-80 bg-[#5B9BD5]/10 rounded-full blur-[100px]" />

      <Header />

      <div className="flex items-center justify-center p-4 min-h-[calc(100vh-80px)] relative z-10">
        <div className="w-full max-w-md">
          <div className="p-8 rounded-3xl bg-[#1B2A41]/70 border border-[#324A5F] shadow-2xl">
            <div className="text-center mb-8">
              <div className="w-16 h-16 mx-auto mb-4 rounded-2xl bg-[#4ECDC4] flex items-center justify-center shadow-lg">
                <span className="text-white font-bold text-2xl">F</span>
              </div>
              <h1 className="text-3xl font-bold mb-2 text-[#4ECDC4]">Join FlowTask</h1>
              <p className="text-[#CCC9DC]/60">Start your productivity journey today</p>
            </div>

            {error && (
              <div className="mb-4 p-4 bg-[#E57373]/20 text-[#E57373] rounded-xl border border-[#E57373]/30">
                {error}
              </div>
            )}

            <form onSubmit={handleSubmit}>
              {/* Name Field */}
              <div className="mb-5">
                <label htmlFor="name" className="block text-[#CCC9DC]/80 mb-2 text-sm font-medium">
                  Full Name
                </label>
                <input
                  id="name"
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="w-full px-4 py-3.5 bg-[#0C1821] text-white rounded-xl border border-[#324A5F] focus:outline-none focus:border-[#4ECDC4] focus:ring-2 focus:ring-[#4ECDC4]/20 transition-all placeholder:text-[#CCC9DC]/30"
                  placeholder="Enter your name"
                  required
                />
              </div>

              <div className="mb-5">
                <label htmlFor="email" className="block text-[#CCC9DC]/80 mb-2 text-sm font-medium">
                  Email Address
                </label>
                <input
                  id="email"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full px-4 py-3.5 bg-[#0C1821] text-white rounded-xl border border-[#324A5F] focus:outline-none focus:border-[#4ECDC4] focus:ring-2 focus:ring-[#4ECDC4]/20 transition-all placeholder:text-[#CCC9DC]/30"
                  placeholder="you@example.com"
                  required
                />
              </div>

              <div className="mb-5">
                <label htmlFor="password" className="block text-[#CCC9DC]/80 mb-2 text-sm font-medium">
                  Password
                </label>
                <input
                  id="password"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full px-4 py-3.5 bg-[#0C1821] text-white rounded-xl border border-[#324A5F] focus:outline-none focus:border-[#4ECDC4] focus:ring-2 focus:ring-[#4ECDC4]/20 transition-all placeholder:text-[#CCC9DC]/30"
                  placeholder="Minimum 8 characters"
                  required
                  minLength={8}
                />
              </div>

              <div className="mb-6">
                <label htmlFor="confirmPassword" className="block text-[#CCC9DC]/80 mb-2 text-sm font-medium">
                  Confirm Password
                </label>
                <input
                  id="confirmPassword"
                  type="password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  className="w-full px-4 py-3.5 bg-[#0C1821] text-white rounded-xl border border-[#324A5F] focus:outline-none focus:border-[#4ECDC4] focus:ring-2 focus:ring-[#4ECDC4]/20 transition-all placeholder:text-[#CCC9DC]/30"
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
                    : 'bg-[#4ECDC4] hover:bg-[#3DBDB4] shadow-lg hover:shadow-xl'
                }`}
              >
                {loading ? 'Creating account...' : 'Create Account'}
              </button>
            </form>

            <div className="mt-6 text-center">
              <p className="text-[#CCC9DC]/60">
                Already have an account?{' '}
                <Link href="/login" className="text-[#5B9BD5] hover:text-[#4A8AC4] font-medium transition-colors">
                  Sign in
                </Link>
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SignupPage;
