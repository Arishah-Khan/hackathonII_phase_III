'use client';

import React from 'react';
import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { Header } from '@/components/layout/header';
import { Footer } from '@/components/layout/footer';
import { useAuth } from '@/lib/auth';

export default function HomePage() {
  const { isAuthenticated } = useAuth();

  return (
    <div className="min-h-screen text-white relative overflow-hidden bg-[#0C1821]">
      {/* Subtle Background Gradient */}
      <div
        className="absolute inset-0"
        style={{
          background: 'radial-gradient(ellipse 80% 80% at 50% -20%, rgba(91, 155, 213, 0.15), transparent), radial-gradient(ellipse 60% 60% at 100% 100%, rgba(50, 74, 95, 0.2), transparent)',
        }}
      />

      {/* Subtle Floating Orbs */}
      <div className="absolute top-20 left-10 w-72 h-72 bg-[#5B9BD5]/10 rounded-full blur-[100px]" />
      <div className="absolute top-40 right-20 w-96 h-96 bg-[#324A5F]/20 rounded-full blur-[120px]" />
      <div className="absolute bottom-20 left-1/3 w-80 h-80 bg-[#1B2A41]/30 rounded-full blur-[100px]" />

      {/* Grid Pattern Overlay */}
      <div
        className="absolute inset-0 opacity-[0.02]"
        style={{
          backgroundImage: `linear-gradient(rgba(204, 201, 220, 0.3) 1px, transparent 1px), linear-gradient(90deg, rgba(204, 201, 220, 0.3) 1px, transparent 1px)`,
          backgroundSize: '60px 60px',
        }}
      />

      {/* Sparkle Effects */}
      <div className="absolute top-1/4 left-1/4 w-2 h-2 bg-[#CCC9DC] rounded-full animate-ping opacity-50" style={{ animationDuration: '2s' }} />
      <div className="absolute top-1/3 right-1/3 w-1.5 h-1.5 bg-[#5B9BD5] rounded-full animate-ping opacity-50" style={{ animationDuration: '3s', animationDelay: '0.5s' }} />
      <div className="absolute bottom-1/3 left-1/2 w-2 h-2 bg-[#4ECDC4] rounded-full animate-ping opacity-50" style={{ animationDuration: '2.5s', animationDelay: '1s' }} />

      <Header />

      <main className="container mx-auto px-4 py-16 max-w-5xl relative z-10">
        <div className="text-center">
          {/* Badge */}
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-[#1B2A41]/50 border border-[#324A5F] mb-8">
            <span className="w-2 h-2 bg-[#4ECDC4] rounded-full animate-pulse" />
            <span className="text-sm text-[#CCC9DC]">AI-Powered Task Management</span>
          </div>

          {/* Main Heading */}
          <h1 className="text-5xl md:text-7xl font-bold mb-6 leading-tight">
            <span className="text-[#5B9BD5]">
              FlowTask
            </span>
          </h1>

          <p className="text-xl md:text-2xl text-[#CCC9DC]/80 mb-4 font-light">
            Organize. Prioritize. <span className="text-[#4ECDC4] font-medium">Achieve.</span>
          </p>

          <p className="text-lg text-[#CCC9DC]/60 mb-12 max-w-2xl mx-auto">
            Experience the future of productivity with AI-powered task management.
            Smart suggestions, seamless organization, and beautiful design.
          </p>

          {/* CTA Buttons */}
          <div className="flex flex-col sm:flex-row justify-center gap-4 mb-20">
            {isAuthenticated ? (
              <Link href="/dashboard">
                <Button variant="primary" size="lg">
                  Open Dashboard
                </Button>
              </Link>
            ) : (
              <Link href="/signup">
                <Button variant="primary" size="lg">
                  Start Free Today
                </Button>
              </Link>
            )}
            <Link href="/#features">
              <Button variant="secondary" size="lg">
                See Features
              </Button>
            </Link>
          </div>

          {/* Features Section */}
          <div id="features" className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-16">
            {/* Feature 1 */}
            <div className="group p-8 rounded-3xl bg-[#1B2A41]/50 border border-[#324A5F] hover:border-[#5B9BD5]/50 transition-all duration-500 hover:shadow-[0_0_30px_rgba(91,155,213,0.1)]">
              <div className="w-14 h-14 rounded-2xl bg-[#5B9BD5] flex items-center justify-center mb-6 shadow-lg">
                <svg className="w-7 h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
              <h3 className="font-bold text-xl mb-3 text-white">Lightning Fast</h3>
              <p className="text-[#CCC9DC]/60">Create tasks instantly with our AI assistant. Just type naturally and watch magic happen.</p>
            </div>

            {/* Feature 2 */}
            <div className="group p-8 rounded-3xl bg-[#1B2A41]/50 border border-[#324A5F] hover:border-[#5B9BD5]/50 transition-all duration-500 hover:shadow-[0_0_30px_rgba(91,155,213,0.1)]">
              <div className="w-14 h-14 rounded-2xl bg-[#324A5F] flex items-center justify-center mb-6 shadow-lg">
                <svg className="w-7 h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <h3 className="font-bold text-xl mb-3 text-white">Smart Organization</h3>
              <p className="text-[#CCC9DC]/60">Intelligent sorting and filtering keeps your tasks organized without any effort.</p>
            </div>

            {/* Feature 3 */}
            <div className="group p-8 rounded-3xl bg-[#1B2A41]/50 border border-[#324A5F] hover:border-[#5B9BD5]/50 transition-all duration-500 hover:shadow-[0_0_30px_rgba(91,155,213,0.1)]">
              <div className="w-14 h-14 rounded-2xl bg-[#4ECDC4] flex items-center justify-center mb-6 shadow-lg">
                <svg className="w-7 h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                </svg>
              </div>
              <h3 className="font-bold text-xl mb-3 text-white">AI Chat Assistant</h3>
              <p className="text-[#CCC9DC]/60">Talk to your tasks! Our AI understands English & Roman Urdu naturally.</p>
            </div>
          </div>

          {/* Stats Section */}
          <div className="flex flex-wrap justify-center gap-8 md:gap-16 py-12 border-t border-[#324A5F]">
            <div className="text-center">
              <div className="text-4xl font-bold text-[#5B9BD5]">10x</div>
              <div className="text-[#CCC9DC]/50 text-sm mt-1">Faster Task Creation</div>
            </div>
            <div className="text-center">
              <div className="text-4xl font-bold text-[#4ECDC4]">AI</div>
              <div className="text-[#CCC9DC]/50 text-sm mt-1">Powered Assistant</div>
            </div>
            <div className="text-center">
              <div className="text-4xl font-bold text-[#CCC9DC]">24/7</div>
              <div className="text-[#CCC9DC]/50 text-sm mt-1">Always Available</div>
            </div>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
}
