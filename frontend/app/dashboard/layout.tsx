import React from 'react';
import { Header } from '@/components/layout/header';
import { Navigation } from '@/components/layout/navigation';
import { Footer } from '@/components/layout/footer';

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen text-white relative overflow-hidden bg-[#0C1821]">
      {/* Background Effects */}
      <div className="absolute inset-0" style={{
        background: 'radial-gradient(ellipse 80% 80% at 50% -20%, rgba(91, 155, 213, 0.1), transparent)',
      }} />
      <div className="absolute top-40 right-10 w-96 h-96 bg-[#5B9BD5]/10 rounded-full blur-[120px]" />
      <div className="absolute bottom-40 left-10 w-80 h-80 bg-[#324A5F]/20 rounded-full blur-[100px]" />

      <Header />
      <Navigation />

      <main className="container mx-auto px-4 py-8 max-w-4xl relative z-10">
        {children}
      </main>

      <Footer />
    </div>
  );
}
