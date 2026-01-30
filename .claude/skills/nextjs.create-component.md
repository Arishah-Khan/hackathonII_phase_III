---
description: Create a new Next.js React component with TypeScript, proper styling, and accessibility
handoffs:
  - label: Review Component
    agent: nextjs.review
    prompt: Review this component for best practices and accessibility
  - label: Optimize Performance
    agent: nextjs.optimize
    prompt: Optimize this component for performance
---

## User Input

```text
$ARGUMENTS
```

Parse arguments for:
- Component name and purpose
- Server or Client Component
- Props and data structure
- Styling approach (Tailwind, CSS Modules)
- Interactivity requirements

If missing, use AskUserQuestion:
1. What is the component name and purpose?
2. Should it be a Server or Client Component?
3. What props does it need?
4. What styling approach? (Tailwind / CSS Modules / styled-components)
5. Does it need interactivity? (state, events, etc.)

## Task

Create a production-ready Next.js component with TypeScript, styling, and accessibility.

## Component Patterns

### 1. Server Component (Default)

**Use when**: No interactivity, data fetching, static content

```typescript
// app/components/UserProfile.tsx
import { Suspense } from 'react';
import Image from 'next/image';
import { getUserById } from '@/lib/api/users';

interface UserProfileProps {
  userId: string;
}

export default async function UserProfile({ userId }: UserProfileProps) {
  // Server-side data fetching
  const user = await getUserById(userId);

  if (!user) {
    return (
      <div className="text-center py-8">
        <p className="text-gray-500">User not found</p>
      </div>
    );
  }

  return (
    <article className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-center gap-4">
        <Image
          src={user.avatar || '/default-avatar.png'}
          alt={`${user.name}'s profile picture`}
          width={64}
          height={64}
          className="rounded-full"
          priority
        />
        <div>
          <h2 className="text-2xl font-bold text-gray-900">{user.name}</h2>
          <p className="text-gray-600">{user.email}</p>
        </div>
      </div>

      {user.bio && (
        <p className="mt-4 text-gray-700">{user.bio}</p>
      )}

      <dl className="mt-6 grid grid-cols-2 gap-4">
        <div>
          <dt className="text-sm font-medium text-gray-500">Joined</dt>
          <dd className="text-sm text-gray-900">
            {new Date(user.createdAt).toLocaleDateString()}
          </dd>
        </div>
        <div>
          <dt className="text-sm font-medium text-gray-500">Posts</dt>
          <dd className="text-sm text-gray-900">{user.postCount}</dd>
        </div>
      </dl>
    </article>
  );
}

// Loading state (automatically used with Suspense)
export function UserProfileSkeleton() {
  return (
    <div className="bg-white rounded-lg shadow-md p-6 animate-pulse">
      <div className="flex items-center gap-4">
        <div className="w-16 h-16 bg-gray-200 rounded-full" />
        <div className="flex-1">
          <div className="h-6 bg-gray-200 rounded w-1/3 mb-2" />
          <div className="h-4 bg-gray-200 rounded w-1/2" />
        </div>
      </div>
    </div>
  );
}
```

### 2. Client Component (Interactive)

**Use when**: User interactions, state, browser APIs

```typescript
// app/components/SearchBar.tsx
'use client';

import { useState, useCallback } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { MagnifyingGlassIcon } from '@heroicons/react/24/outline';

interface SearchBarProps {
  placeholder?: string;
  initialValue?: string;
  onSearch?: (query: string) => void;
}

export default function SearchBar({
  placeholder = 'Search...',
  initialValue = '',
  onSearch
}: SearchBarProps) {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [query, setQuery] = useState(initialValue || searchParams.get('q') || '');

  const handleSearch = useCallback((e: React.FormEvent) => {
    e.preventDefault();

    if (query.trim()) {
      // Update URL with search query
      const params = new URLSearchParams(searchParams);
      params.set('q', query.trim());
      router.push(`/search?${params.toString()}`);

      // Call optional callback
      onSearch?.(query.trim());
    }
  }, [query, router, searchParams, onSearch]);

  return (
    <form
      onSubmit={handleSearch}
      className="relative w-full max-w-md"
      role="search"
    >
      <label htmlFor="search-input" className="sr-only">
        Search
      </label>
      <div className="relative">
        <input
          id="search-input"
          type="search"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder={placeholder}
          className="
            w-full px-4 py-2 pl-10 pr-4
            text-gray-900 placeholder-gray-500
            bg-white border border-gray-300 rounded-lg
            focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent
            transition-colors
          "
          aria-label="Search input"
        />
        <MagnifyingGlassIcon
          className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400"
          aria-hidden="true"
        />
      </div>
      <button
        type="submit"
        className="
          absolute right-2 top-1/2 -translate-y-1/2
          px-4 py-1 bg-blue-600 text-white rounded-md
          hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500
          transition-colors
        "
      >
        Search
      </button>
    </form>
  );
}
```

### 3. Hybrid Pattern (Server + Client)

```typescript
// app/components/PostList.tsx (Server Component)
import { getPosts } from '@/lib/api/posts';
import PostCard from './PostCard'; // Client component

export default async function PostList() {
  const posts = await getPosts(); // Server-side fetch

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {posts.map((post) => (
        <PostCard key={post.id} post={post} />
      ))}
    </div>
  );
}

// app/components/PostCard.tsx (Client Component - interactive)
'use client';

import { useState } from 'react';
import Image from 'next/image';

interface Post {
  id: string;
  title: string;
  excerpt: string;
  imageUrl: string;
}

interface PostCardProps {
  post: Post;
}

export default function PostCard({ post }: PostCardProps) {
  const [isLiked, setIsLiked] = useState(false);

  return (
    <article className="bg-white rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow">
      <Image
        src={post.imageUrl}
        alt={post.title}
        width={400}
        height={300}
        className="w-full h-48 object-cover"
      />
      <div className="p-4">
        <h3 className="text-xl font-semibold mb-2">{post.title}</h3>
        <p className="text-gray-600 mb-4">{post.excerpt}</p>
        <button
          onClick={() => setIsLiked(!isLiked)}
          className={`
            px-4 py-2 rounded-md transition-colors
            ${isLiked
              ? 'bg-red-500 text-white'
              : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }
          `}
          aria-pressed={isLiked}
          aria-label={isLiked ? 'Unlike post' : 'Like post'}
        >
          {isLiked ? '❤️ Liked' : '🤍 Like'}
        </button>
      </div>
    </article>
  );
}
```

### 4. Form Component with Validation

```typescript
// app/components/ContactForm.tsx
'use client';

import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';

const contactSchema = z.object({
  name: z.string().min(2, 'Name must be at least 2 characters'),
  email: z.string().email('Invalid email address'),
  message: z.string().min(10, 'Message must be at least 10 characters')
});

type ContactFormData = z.infer<typeof contactSchema>;

export default function ContactForm() {
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitStatus, setSubmitStatus] = useState<'idle' | 'success' | 'error'>('idle');

  const {
    register,
    handleSubmit,
    formState: { errors },
    reset
  } = useForm<ContactFormData>({
    resolver: zodResolver(contactSchema)
  });

  const onSubmit = async (data: ContactFormData) => {
    setIsSubmitting(true);
    setSubmitStatus('idle');

    try {
      const response = await fetch('/api/contact', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
      });

      if (!response.ok) throw new Error('Failed to send message');

      setSubmitStatus('success');
      reset();
    } catch (error) {
      setSubmitStatus('error');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <form
      onSubmit={handleSubmit(onSubmit)}
      className="max-w-lg mx-auto space-y-6"
      noValidate
    >
      <div>
        <label
          htmlFor="name"
          className="block text-sm font-medium text-gray-700 mb-2"
        >
          Name
        </label>
        <input
          {...register('name')}
          id="name"
          type="text"
          className={`
            w-full px-4 py-2 border rounded-lg
            focus:outline-none focus:ring-2 focus:ring-blue-500
            ${errors.name ? 'border-red-500' : 'border-gray-300'}
          `}
          aria-invalid={errors.name ? 'true' : 'false'}
          aria-describedby={errors.name ? 'name-error' : undefined}
        />
        {errors.name && (
          <p id="name-error" className="mt-1 text-sm text-red-600" role="alert">
            {errors.name.message}
          </p>
        )}
      </div>

      <div>
        <label htmlFor="email" className="block text-sm font-medium text-gray-700 mb-2">
          Email
        </label>
        <input
          {...register('email')}
          id="email"
          type="email"
          className={`
            w-full px-4 py-2 border rounded-lg
            focus:outline-none focus:ring-2 focus:ring-blue-500
            ${errors.email ? 'border-red-500' : 'border-gray-300'}
          `}
          aria-invalid={errors.email ? 'true' : 'false'}
          aria-describedby={errors.email ? 'email-error' : undefined}
        />
        {errors.email && (
          <p id="email-error" className="mt-1 text-sm text-red-600" role="alert">
            {errors.email.message}
          </p>
        )}
      </div>

      <div>
        <label htmlFor="message" className="block text-sm font-medium text-gray-700 mb-2">
          Message
        </label>
        <textarea
          {...register('message')}
          id="message"
          rows={4}
          className={`
            w-full px-4 py-2 border rounded-lg
            focus:outline-none focus:ring-2 focus:ring-blue-500
            ${errors.message ? 'border-red-500' : 'border-gray-300'}
          `}
          aria-invalid={errors.message ? 'true' : 'false'}
          aria-describedby={errors.message ? 'message-error' : undefined}
        />
        {errors.message && (
          <p id="message-error" className="mt-1 text-sm text-red-600" role="alert">
            {errors.message.message}
          </p>
        )}
      </div>

      <button
        type="submit"
        disabled={isSubmitting}
        className="
          w-full px-6 py-3 bg-blue-600 text-white rounded-lg
          hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500
          disabled:opacity-50 disabled:cursor-not-allowed
          transition-colors
        "
      >
        {isSubmitting ? 'Sending...' : 'Send Message'}
      </button>

      {submitStatus === 'success' && (
        <p className="text-green-600 text-center" role="status">
          Message sent successfully!
        </p>
      )}

      {submitStatus === 'error' && (
        <p className="text-red-600 text-center" role="alert">
          Failed to send message. Please try again.
        </p>
      )}
    </form>
  );
}
```

## Accessibility Checklist

- [ ] Semantic HTML elements (`<article>`, `<nav>`, `<button>`)
- [ ] ARIA labels where needed
- [ ] Keyboard navigation support
- [ ] Focus states visible
- [ ] Color contrast meets WCAG AA (4.5:1)
- [ ] Alt text for images
- [ ] Form labels properly associated
- [ ] Error messages announced to screen readers

## Performance Best Practices

- [ ] Use Server Components by default
- [ ] Optimize images with `next/image`
- [ ] Minimize client-side JavaScript
- [ ] Code split with `dynamic()` if needed
- [ ] Avoid unnecessary re-renders (React.memo, useCallback)

## Execution

Use Task tool with subagent_type='nextjs-ui-agent':

```
Create a Next.js component: {COMPONENT_NAME}

Requirements:
1. Purpose: {DESCRIPTION}
2. Type: {Server Component / Client Component}
3. Props: {PROPS_STRUCTURE}
4. Styling: {Tailwind / CSS Modules}
5. Interactivity: {STATE/EVENTS if needed}
6. Accessibility: Full WCAG AA compliance
7. TypeScript: Strict typing
8. Performance: Optimized images, minimal JS
9. Include loading/error states
10. Add JSDoc documentation

Reference .claude/agents/nextjs-ui-agent.md for best practices.
```

Create PHR:
- Stage: misc or feature-specific
- Title: "Create {COMPONENT_NAME} Component"
