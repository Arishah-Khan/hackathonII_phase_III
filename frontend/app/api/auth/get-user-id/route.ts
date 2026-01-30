import { NextRequest } from 'next/server';
import { auth } from '@/lib/better-auth-instance';

export async function GET(req: NextRequest) {
  try {
    // Get the Better Auth session server-side using the getSession API
    const sessionResult = await auth.api.getSession({
      headers: req.headers,
    });

    if (!sessionResult || !sessionResult.user) {
      return new Response(JSON.stringify({ error: 'Unauthorized' }), {
        status: 401,
        headers: { 'Content-Type': 'application/json' },
      });
    }

    // Extract user ID from the session
    const userId = sessionResult.user.id || null;

    return new Response(JSON.stringify({ user_id: userId }), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    });
  } catch (error) {
    console.error('Error getting user ID:', error);
    return new Response(JSON.stringify({ error: 'Internal server error' }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' },
    });
  }
}
