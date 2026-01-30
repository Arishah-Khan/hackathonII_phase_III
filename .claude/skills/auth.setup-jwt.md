---
description: Implement JWT authentication with access tokens, refresh tokens, and secure token handling
handoffs:
  - label: Review Security
    agent: auth.review
    prompt: Review the JWT implementation for security vulnerabilities
  - label: Add RBAC
    agent: auth.setup-rbac
    prompt: Add role-based access control to JWT claims
---

## User Input

```text
$ARGUMENTS
```

Parse arguments for:
- Token expiry times (access: 15min, refresh: 7 days)
- Signing algorithm (HS256, RS256)
- Storage strategy (HttpOnly cookies, secure storage)
- Refresh token rotation (yes/no)

## Task

Implement production-grade JWT authentication with access/refresh tokens, secure storage, and token rotation.

## JWT Architecture

### Token Types

**Access Token** (Short-lived: 15 minutes):
```json
{
  "sub": "user_id_123",
  "email": "user@example.com",
  "role": "user",
  "permissions": ["read:posts", "write:own_posts"],
  "iat": 1704312000,
  "exp": 1704312900,
  "iss": "https://api.example.com",
  "aud": "https://app.example.com"
}
```

**Refresh Token** (Long-lived: 7 days):
```json
{
  "sub": "user_id_123",
  "token_id": "uuid_v4",
  "iat": 1704312000,
  "exp": 1704916800,
  "iss": "https://api.example.com"
}
```

## Implementation

### 1. Token Generation

```typescript
// lib/auth/jwt.ts
import jwt from 'jsonwebtoken';
import { randomBytes } from 'crypto';

interface TokenPayload {
  sub: string;
  email: string;
  role: string;
  permissions: string[];
}

export function generateAccessToken(payload: TokenPayload): string {
  return jwt.sign(
    payload,
    process.env.JWT_SECRET!,
    {
      expiresIn: '15m',
      issuer: process.env.JWT_ISSUER,
      audience: process.env.JWT_AUDIENCE,
      algorithm: 'HS256'
    }
  );
}

export function generateRefreshToken(userId: string): string {
  const tokenId = randomBytes(32).toString('hex');

  return jwt.sign(
    {
      sub: userId,
      token_id: tokenId
    },
    process.env.JWT_REFRESH_SECRET!,
    {
      expiresIn: '7d',
      issuer: process.env.JWT_ISSUER,
      algorithm: 'HS256'
    }
  );
}
```

### 2. Token Validation

```typescript
export function verifyAccessToken(token: string): TokenPayload {
  try {
    const decoded = jwt.verify(token, process.env.JWT_SECRET!, {
      issuer: process.env.JWT_ISSUER,
      audience: process.env.JWT_AUDIENCE,
      algorithms: ['HS256']
    }) as TokenPayload;

    return decoded;
  } catch (error) {
    if (error instanceof jwt.TokenExpiredError) {
      throw new Error('Access token expired');
    }
    if (error instanceof jwt.JsonWebTokenError) {
      throw new Error('Invalid access token');
    }
    throw error;
  }
}

export function verifyRefreshToken(token: string) {
  try {
    return jwt.verify(token, process.env.JWT_REFRESH_SECRET!, {
      issuer: process.env.JWT_ISSUER,
      algorithms: ['HS256']
    });
  } catch (error) {
    if (error instanceof jwt.TokenExpiredError) {
      throw new Error('Refresh token expired - please login again');
    }
    throw new Error('Invalid refresh token');
  }
}
```

### 3. Login Endpoint

```typescript
// app/api/auth/login/route.ts
import { NextRequest, NextResponse } from 'next/server';
import { compare } from 'bcrypt';
import { generateAccessToken, generateRefreshToken } from '@/lib/auth/jwt';

export async function POST(request: NextRequest) {
  const { email, password } = await request.json();

  // Fetch user from database
  const user = await db.user.findUnique({ where: { email } });

  if (!user || !(await compare(password, user.passwordHash))) {
    return NextResponse.json(
      { error: 'Invalid credentials' },
      { status: 401 }
    );
  }

  // Generate tokens
  const accessToken = generateAccessToken({
    sub: user.id,
    email: user.email,
    role: user.role,
    permissions: user.permissions
  });

  const refreshToken = generateRefreshToken(user.id);

  // Store refresh token in database for revocation capability
  await db.refreshToken.create({
    data: {
      userId: user.id,
      token: await hashToken(refreshToken),
      expiresAt: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000)
    }
  });

  // Set tokens in HttpOnly cookies
  const response = NextResponse.json({ user: { id: user.id, email: user.email } });

  response.cookies.set('access_token', accessToken, {
    httpOnly: true,
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'strict',
    maxAge: 15 * 60 // 15 minutes
  });

  response.cookies.set('refresh_token', refreshToken, {
    httpOnly: true,
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'strict',
    maxAge: 7 * 24 * 60 * 60, // 7 days
    path: '/api/auth/refresh' // Only sent to refresh endpoint
  });

  return response;
}
```

### 4. Token Refresh with Rotation

```typescript
// app/api/auth/refresh/route.ts
export async function POST(request: NextRequest) {
  const refreshToken = request.cookies.get('refresh_token')?.value;

  if (!refreshToken) {
    return NextResponse.json({ error: 'No refresh token' }, { status: 401 });
  }

  // Verify refresh token
  const decoded = verifyRefreshToken(refreshToken);

  // Check if token exists in database and not revoked
  const storedToken = await db.refreshToken.findFirst({
    where: {
      userId: decoded.sub,
      token: await hashToken(refreshToken),
      revokedAt: null,
      expiresAt: { gt: new Date() }
    }
  });

  if (!storedToken) {
    return NextResponse.json({ error: 'Invalid refresh token' }, { status: 401 });
  }

  // Fetch user
  const user = await db.user.findUnique({ where: { id: decoded.sub } });

  if (!user) {
    return NextResponse.json({ error: 'User not found' }, { status: 401 });
  }

  // Revoke old refresh token (rotation)
  await db.refreshToken.update({
    where: { id: storedToken.id },
    data: { revokedAt: new Date() }
  });

  // Generate new tokens
  const newAccessToken = generateAccessToken({
    sub: user.id,
    email: user.email,
    role: user.role,
    permissions: user.permissions
  });

  const newRefreshToken = generateRefreshToken(user.id);

  // Store new refresh token
  await db.refreshToken.create({
    data: {
      userId: user.id,
      token: await hashToken(newRefreshToken),
      expiresAt: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000)
    }
  });

  const response = NextResponse.json({ success: true });

  response.cookies.set('access_token', newAccessToken, {
    httpOnly: true,
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'strict',
    maxAge: 15 * 60
  });

  response.cookies.set('refresh_token', newRefreshToken, {
    httpOnly: true,
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'strict',
    maxAge: 7 * 24 * 60 * 60,
    path: '/api/auth/refresh'
  });

  return response;
}
```

### 5. Protected Route Middleware

```typescript
// middleware.ts
import { NextRequest, NextResponse } from 'next/server';
import { verifyAccessToken } from '@/lib/auth/jwt';

export function middleware(request: NextRequest) {
  const accessToken = request.cookies.get('access_token')?.value;

  if (!accessToken) {
    return NextResponse.redirect(new URL('/login', request.url));
  }

  try {
    const payload = verifyAccessToken(accessToken);

    // Add user info to request headers for downstream use
    const requestHeaders = new Headers(request.headers);
    requestHeaders.set('x-user-id', payload.sub);
    requestHeaders.set('x-user-role', payload.role);

    return NextResponse.next({
      request: {
        headers: requestHeaders
      }
    });
  } catch (error) {
    // Token expired or invalid, redirect to login
    return NextResponse.redirect(new URL('/login', request.url));
  }
}

export const config = {
  matcher: ['/dashboard/:path*', '/api/protected/:path*']
};
```

### 6. Logout with Token Revocation

```typescript
// app/api/auth/logout/route.ts
export async function POST(request: NextRequest) {
  const refreshToken = request.cookies.get('refresh_token')?.value;

  if (refreshToken) {
    // Revoke refresh token in database
    await db.refreshToken.updateMany({
      where: { token: await hashToken(refreshToken) },
      data: { revokedAt: new Date() }
    });
  }

  const response = NextResponse.json({ success: true });

  // Clear cookies
  response.cookies.delete('access_token');
  response.cookies.delete('refresh_token');

  return response;
}
```

## Security Best Practices

1. **Use RS256 for Multi-Service Architecture**:
   ```typescript
   // Private key signs tokens, public key verifies
   const privateKey = fs.readFileSync('private.pem');
   const publicKey = fs.readFileSync('public.pem');

   jwt.sign(payload, privateKey, { algorithm: 'RS256' });
   jwt.verify(token, publicKey, { algorithms: ['RS256'] });
   ```

2. **Token Revocation Database Schema**:
   ```sql
   CREATE TABLE refresh_tokens (
     id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
     user_id UUID NOT NULL REFERENCES users(id),
     token_hash TEXT NOT NULL,
     created_at TIMESTAMPTZ DEFAULT NOW(),
     expires_at TIMESTAMPTZ NOT NULL,
     revoked_at TIMESTAMPTZ,
     INDEX idx_user_id (user_id),
     INDEX idx_token_hash (token_hash)
   );
   ```

3. **Rate Limiting**:
   ```typescript
   // Limit refresh attempts
   const attempts = await redis.incr(`refresh:${userId}`);
   if (attempts > 5) {
     throw new Error('Too many refresh attempts');
   }
   await redis.expire(`refresh:${userId}`, 60); // 1 minute window
   ```

## Environment Variables

```bash
# JWT Secrets (generate with: openssl rand -hex 32)
JWT_SECRET=your_access_token_secret_min_32_chars
JWT_REFRESH_SECRET=your_refresh_token_secret_min_32_chars

# JWT Configuration
JWT_ISSUER=https://api.example.com
JWT_AUDIENCE=https://app.example.com
JWT_ACCESS_EXPIRY=15m
JWT_REFRESH_EXPIRY=7d
```

## Testing

- [ ] Login generates both tokens
- [ ] Access token has correct claims and expiry
- [ ] Refresh token rotates on refresh
- [ ] Expired access token is rejected
- [ ] Expired refresh token requires re-login
- [ ] Logout revokes refresh token
- [ ] Revoked refresh token cannot be reused
- [ ] Protected routes require valid token
- [ ] Token signature validation works
- [ ] HTTPS enforcement in production

## Execution

Use Task tool with subagent_type='auth-integration-agent':

```
Implement JWT authentication for {APP_TYPE}.

Requirements:
1. Generate access tokens (15min) and refresh tokens (7 days)
2. Use {HS256/RS256} signing algorithm
3. Store tokens in HttpOnly cookies
4. Implement token refresh with rotation
5. Add token revocation in database
6. Create login, refresh, and logout endpoints
7. Add protected route middleware
8. Never expose tokens in logs
9. Use environment variables for secrets
10. Add rate limiting on refresh endpoint

Security checklist:
- HttpOnly + Secure + SameSite cookies
- Token signature validation
- Refresh token rotation
- Database-backed revocation
- HTTPS enforcement

Reference .claude/agents/auth-integration-agent.md for security best practices.
```

Create PHR:
- Stage: misc or feature-specific
- Title: "Implement JWT Authentication"
