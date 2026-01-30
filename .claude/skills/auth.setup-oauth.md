---
description: Set up OAuth2 authentication integration (Google, GitHub, Microsoft, etc.) with secure token handling
handoffs:
  - label: Review Security
    agent: auth.review
    prompt: Review the OAuth implementation for security vulnerabilities
  - label: Add MFA
    agent: auth.add-mfa
    prompt: Add multi-factor authentication to the OAuth flow
---

## User Input

```text
$ARGUMENTS
```

Parse arguments to extract:
- OAuth provider (Google, GitHub, Microsoft, Facebook, etc.)
- Application type (web app, mobile app, SPA)
- Scopes needed (email, profile, etc.)
- Callback URL

If missing, use AskUserQuestion:
1. Which OAuth provider? (Google / GitHub / Microsoft / Custom)
2. What application type? (Next.js web app / React SPA / Mobile app)
3. Which scopes do you need? (email, profile, openid, etc.)
4. Do you need refresh tokens?

## Task

Launch the auth-integration-agent to implement secure OAuth2 authentication.

## OAuth2 Implementation Patterns

### Authorization Code Flow (Recommended for Web Apps)

**Use when**: Server-side web applications with backend
**Security**: Most secure, client secret protected on server

**Flow**:
1. User clicks "Login with {Provider}"
2. Redirect to provider's authorization endpoint
3. User authorizes application
4. Provider redirects back with authorization code
5. Exchange code for access token (server-side)
6. Store tokens securely
7. Use access token for API calls

**Implementation**:
```typescript
// app/auth/[provider]/route.ts (Next.js App Router)
import { NextRequest, NextResponse } from 'next/server';

export async function GET(
  request: NextRequest,
  { params }: { params: { provider: string } }
) {
  const { provider } = params;

  if (provider === 'google') {
    const authUrl = new URL('https://accounts.google.com/o/oauth2/v2/auth');
    authUrl.searchParams.append('client_id', process.env.GOOGLE_CLIENT_ID!);
    authUrl.searchParams.append('redirect_uri', process.env.GOOGLE_REDIRECT_URI!);
    authUrl.searchParams.append('response_type', 'code');
    authUrl.searchParams.append('scope', 'openid email profile');
    authUrl.searchParams.append('state', generateSecureState()); // CSRF protection

    return NextResponse.redirect(authUrl.toString());
  }

  return NextResponse.json({ error: 'Provider not supported' }, { status: 400 });
}

// app/auth/callback/[provider]/route.ts
export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url);
  const code = searchParams.get('code');
  const state = searchParams.get('state');

  // Verify state to prevent CSRF
  if (!verifyState(state)) {
    return NextResponse.json({ error: 'Invalid state' }, { status: 400 });
  }

  // Exchange code for tokens
  const tokenResponse = await fetch('https://oauth2.googleapis.com/token', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      code: code!,
      client_id: process.env.GOOGLE_CLIENT_ID!,
      client_secret: process.env.GOOGLE_CLIENT_SECRET!,
      redirect_uri: process.env.GOOGLE_REDIRECT_URI!,
      grant_type: 'authorization_code'
    })
  });

  const tokens = await tokenResponse.json();

  // Fetch user info
  const userInfo = await fetch('https://www.googleapis.com/oauth2/v2/userinfo', {
    headers: { Authorization: `Bearer ${tokens.access_token}` }
  }).then(r => r.json());

  // Create session and store tokens securely
  await createUserSession({
    userId: userInfo.id,
    email: userInfo.email,
    accessToken: tokens.access_token,
    refreshToken: tokens.refresh_token,
    expiresAt: Date.now() + tokens.expires_in * 1000
  });

  return NextResponse.redirect('/dashboard');
}
```

### PKCE Flow (for SPAs and Mobile Apps)

**Use when**: Single-page applications or mobile apps (no client secret)
**Security**: Uses code verifier/challenge to prevent interception

**Implementation**:
```typescript
// Generate PKCE parameters
function generatePKCE() {
  const codeVerifier = generateRandomString(128);
  const codeChallenge = base64URLEncode(sha256(codeVerifier));

  return { codeVerifier, codeChallenge };
}

// Client-side: Initiate OAuth flow
async function loginWithGoogle() {
  const { codeVerifier, codeChallenge } = generatePKCE();

  // Store code verifier in sessionStorage
  sessionStorage.setItem('pkce_code_verifier', codeVerifier);

  const authUrl = new URL('https://accounts.google.com/o/oauth2/v2/auth');
  authUrl.searchParams.append('client_id', GOOGLE_CLIENT_ID);
  authUrl.searchParams.append('redirect_uri', window.location.origin + '/callback');
  authUrl.searchParams.append('response_type', 'code');
  authUrl.searchParams.append('scope', 'openid email profile');
  authUrl.searchParams.append('code_challenge', codeChallenge);
  authUrl.searchParams.append('code_challenge_method', 'S256');

  window.location.href = authUrl.toString();
}

// Callback handler
async function handleCallback() {
  const params = new URLSearchParams(window.location.search);
  const code = params.get('code');
  const codeVerifier = sessionStorage.getItem('pkce_code_verifier');

  const response = await fetch('https://oauth2.googleapis.com/token', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
      code: code!,
      client_id: GOOGLE_CLIENT_ID,
      redirect_uri: window.location.origin + '/callback',
      grant_type: 'authorization_code',
      code_verifier: codeVerifier!
    })
  });

  const tokens = await response.json();
  // Store tokens securely (HttpOnly cookies via backend)
}
```

## Provider-Specific Configuration

### Google OAuth2
```bash
# .env
GOOGLE_CLIENT_ID=your_client_id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your_client_secret
GOOGLE_REDIRECT_URI=http://localhost:3000/auth/callback/google

# Scopes
# openid - Required for OIDC
# email - User's email address
# profile - User's basic profile info
```

**Discovery Document**: https://accounts.google.com/.well-known/openid-configuration

### GitHub OAuth
```bash
# .env
GITHUB_CLIENT_ID=your_github_client_id
GITHUB_CLIENT_SECRET=your_github_client_secret
GITHUB_REDIRECT_URI=http://localhost:3000/auth/callback/github

# Scopes
# read:user - Read user profile
# user:email - Access user email addresses
```

### Microsoft (Azure AD)
```bash
# .env
AZURE_CLIENT_ID=your_azure_client_id
AZURE_CLIENT_SECRET=your_azure_client_secret
AZURE_TENANT_ID=your_tenant_id
AZURE_REDIRECT_URI=http://localhost:3000/auth/callback/microsoft

# Scopes
# openid - Required
# email - Email address
# profile - Basic profile
```

## Security Requirements

1. **CSRF Protection**:
   - Generate random state parameter
   - Store in session/cookie
   - Verify on callback

2. **Secure Token Storage**:
   - **Never** store tokens in localStorage
   - Use HttpOnly cookies for web apps
   - Use secure storage (Keychain/Keystore) for mobile apps
   - Encrypt refresh tokens at rest

3. **Token Refresh**:
   ```typescript
   async function refreshAccessToken(refreshToken: string) {
     const response = await fetch('https://oauth2.googleapis.com/token', {
       method: 'POST',
       headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
       body: new URLSearchParams({
         refresh_token: refreshToken,
         client_id: process.env.GOOGLE_CLIENT_ID!,
         client_secret: process.env.GOOGLE_CLIENT_SECRET!,
         grant_type: 'refresh_token'
       })
     });

     const tokens = await response.json();
     return tokens.access_token;
   }
   ```

4. **Logout/Revocation**:
   ```typescript
   async function revokeToken(token: string) {
     await fetch('https://oauth2.googleapis.com/revoke', {
       method: 'POST',
       headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
       body: new URLSearchParams({ token })
     });

     // Clear session
     await clearUserSession();
   }
   ```

## File Structure

```
app/
  auth/
    [provider]/
      route.ts              # Initiate OAuth flow
    callback/
      [provider]/
        route.ts            # Handle OAuth callback
  api/
    auth/
      refresh/
        route.ts            # Token refresh endpoint
      logout/
        route.ts            # Logout and revoke
lib/
  auth/
    oauth.ts                # OAuth utility functions
    session.ts              # Session management
    tokens.ts               # Token handling and encryption
types/
  auth.ts                   # TypeScript types
```

## Testing Checklist

- [ ] Authorization flow redirects correctly
- [ ] State parameter validated (CSRF protection)
- [ ] Tokens exchanged successfully
- [ ] User info fetched correctly
- [ ] Session created with proper expiry
- [ ] Refresh token rotation works
- [ ] Logout revokes tokens
- [ ] Error cases handled (denied access, invalid code)
- [ ] No tokens in URLs or logs
- [ ] HTTPS enforced in production

## Execution

Use Task tool with subagent_type='auth-integration-agent':

```
Implement OAuth2 authentication for {PROVIDER} in a {APP_TYPE} application.

Requirements:
1. Use {FLOW} flow (Authorization Code / PKCE)
2. Request scopes: {SCOPES}
3. Implement secure token storage (HttpOnly cookies)
4. Add CSRF protection with state parameter
5. Implement token refresh logic
6. Add logout with token revocation
7. Handle error cases (denied access, expired tokens)
8. Never log or expose tokens
9. Use environment variables for credentials
10. Add comprehensive error handling

Security checklist:
- HTTPS enforcement
- State parameter validation
- Secure token storage
- Token refresh with rotation
- Proper session management

Reference .claude/agents/auth-integration-agent.md for security best practices.
```

## Output

Report:
1. ✅ OAuth provider configured ({PROVIDER})
2. 🔐 Flow type: {Authorization Code / PKCE}
3. 🔑 Environment variables required
4. 📁 Files created
5. 🧪 Testing instructions
6. ⚠️ Security reminders:
   - Register redirect URI with provider
   - Never commit client secrets
   - Use HTTPS in production
   - Monitor for token leakage

Create PHR:
- Stage: misc or feature-specific
- Title: "Setup {PROVIDER} OAuth"
