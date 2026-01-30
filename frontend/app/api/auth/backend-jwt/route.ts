import { NextRequest } from 'next/server';
import { cookies } from 'next/headers';
import { auth } from '@/lib/better-auth.config';
import jwt from 'jsonwebtoken';

export async function POST(req: NextRequest) {
  try {
    // Get the Better Auth session from cookies
    const cookieStore = cookies();
    const sessionToken = cookieStore.get('better-auth.session')?.value;

    if (!sessionToken) {
      return new Response(JSON.stringify({ error: 'Unauthorized' }), {
        status: 401,
        headers: { 'Content-Type': 'application/json' },
      });
    }

    // Verify the session using Better Auth's server-side API
    // For now, we'll use a different approach since $serverAction may not be available
    const sessionResult = await auth.api.getSession({
      headers: { cookie: `better-auth.session=${sessionToken}` }
    });

    if (!sessionResult || !sessionResult.user) {
      return new Response(JSON.stringify({ error: 'Unauthorized' }), {
        status: 401,
        headers: { 'Content-Type': 'application/json' },
      });
    }

    // Extract user information from the session
    const userId = sessionResult.user.id || 'unknown';
    const userEmail = sessionResult.user.email || 'unknown@example.com';

    // Generate a backend-compatible JWT using the same secret as the backend
    const secret = process.env.BETTER_AUTH_SECRET || 'fallback_secret_key_for_dev';

    const payload = {
      id: userId,       // Better Auth typically uses 'id' for user ID
      user_id: userId,  // Also include for backward compatibility
      sub: userId,      // Standard JWT subject
      email: userEmail,
      exp: Math.floor(Date.now() / 1000) + (7 * 24 * 60 * 60), // 7 day expiration
      iat: Math.floor(Date.now() / 1000),  // Issued at time
    };

    const token = jwt.sign(payload, secret, { algorithm: 'HS256' });

    return new Response(JSON.stringify({ token }), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    });
  } catch (error) {
    console.error('Error generating backend JWT:', error);
    return new Response(JSON.stringify({ error: 'Internal server error' }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' },
    });
  }
}