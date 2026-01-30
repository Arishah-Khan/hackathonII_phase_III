import { NextRequest } from 'next/server';
import { auth } from '@/lib/better-auth-instance';
import jwt from 'jsonwebtoken';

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
  } catch (error: any) {
    console.error('Error generating backend JWT:', error);
    console.error('Error details:', {
      message: error?.message,
      name: error?.name,
      stack: error?.stack?.substring(0, 500),
    });
    return new Response(JSON.stringify({
      error: 'Internal server error',
      details: process.env.NODE_ENV === 'development' ? error?.message : undefined
    }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' },
    });
  }
}