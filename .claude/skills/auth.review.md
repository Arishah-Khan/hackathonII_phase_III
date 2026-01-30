---
description: Comprehensive security review of authentication/authorization implementation
handoffs:
  - label: Fix Issues
    agent: auth-integration-agent
    prompt: Fix the security issues identified in the review
---

## User Input

```text
$ARGUMENTS
```

Parse arguments for:
- Path to auth code files
- Specific focus area (OAuth, JWT, sessions, RBAC)
- Security level required (standard, high-security, compliance)

## Task

Perform comprehensive security audit of authentication/authorization implementation against industry standards and OWASP guidelines.

## Security Review Checklist

### 1. Credential Storage & Hashing

**Review Points**:
- [ ] Passwords NEVER stored in plaintext
- [ ] Using strong hashing algorithm (bcrypt, Argon2, scrypt)
- [ ] Proper salt generated per password
- [ ] Hash rounds/work factor adequate (bcrypt: 10-12, Argon2: memory=64MB, time=3)
- [ ] No custom crypto implementations

**Code Review**:
```typescript
// ❌ CRITICAL: Plaintext password
await db.user.create({ password: userInput.password });

// ❌ CRITICAL: Weak hashing
const hash = md5(password); // MD5 is broken

// ❌ HIGH: No salt
const hash = sha256(password);

// ✅ GOOD: bcrypt with proper rounds
import bcrypt from 'bcrypt';
const hash = await bcrypt.hash(password, 12);

// ✅ BETTER: Argon2 (recommended)
import argon2 from 'argon2';
const hash = await argon2.hash(password, {
  type: argon2.argon2id,
  memoryCost: 65536,  // 64MB
  timeCost: 3,
  parallelism: 4
});
```

### 2. Token Security (JWT/Session)

**JWT Review**:
- [ ] Tokens signed with strong secret (min 32 bytes)
- [ ] Algorithm specified (`HS256`, `RS256`) - not `none`
- [ ] Signature verified on every request
- [ ] `exp` (expiry) claim present and validated
- [ ] `iss` (issuer) and `aud` (audience) validated
- [ ] No sensitive data in payload (remember: JWT is base64, not encrypted)
- [ ] Tokens not stored in localStorage (use HttpOnly cookies)

```typescript
// ❌ CRITICAL: No signature verification
const payload = JSON.parse(atob(token.split('.')[1]));

// ❌ CRITICAL: Algorithm not specified
jwt.verify(token, secret); // Vulnerable to "none" algorithm attack

// ❌ HIGH: Sensitive data in JWT
jwt.sign({ userId: user.id, password: user.password }, secret); // Never!

// ❌ HIGH: Token in localStorage
localStorage.setItem('token', jwt); // Vulnerable to XSS

// ✅ GOOD: Proper verification
jwt.verify(token, secret, {
  algorithms: ['HS256'],
  issuer: 'https://api.example.com',
  audience: 'https://app.example.com'
});

// ✅ GOOD: HttpOnly cookie
response.cookies.set('access_token', jwt, {
  httpOnly: true,
  secure: true,
  sameSite: 'strict'
});
```

**Session Review**:
- [ ] Session IDs cryptographically random (min 128 bits)
- [ ] Session stored server-side (not client-side only)
- [ ] Session timeout implemented
- [ ] Session invalidated on logout
- [ ] Session fixation prevented (regenerate ID on login)
- [ ] Secure cookie flags (`HttpOnly`, `Secure`, `SameSite`)

### 3. OAuth2 Security

- [ ] PKCE used for SPAs and mobile apps
- [ ] `state` parameter used (CSRF protection)
- [ ] `state` validated on callback
- [ ] Redirect URI validated against whitelist
- [ ] Authorization code exchanged on server-side (not client)
- [ ] Client secret never exposed to client
- [ ] Tokens stored securely (HttpOnly cookies or secure storage)
- [ ] Token refresh properly implemented

```typescript
// ❌ CRITICAL: No state parameter (CSRF vulnerability)
const authUrl = `https://oauth.provider.com/auth?client_id=${clientId}`;

// ❌ CRITICAL: Client secret in frontend
const tokenResponse = await fetch(tokenEndpoint, {
  body: JSON.stringify({ client_secret: CLIENT_SECRET }) // Exposed!
});

// ❌ HIGH: No redirect URI validation
const redirectUri = req.query.redirect_uri; // Arbitrary redirect!

// ✅ GOOD: Proper OAuth flow
const state = crypto.randomBytes(32).toString('hex');
session.set('oauth_state', state);

const authUrl = new URL('https://oauth.provider.com/auth');
authUrl.searchParams.set('state', state);
authUrl.searchParams.set('redirect_uri', ALLOWED_REDIRECT_URI);
```

### 4. Authorization & Access Control

**RBAC/Permissions**:
- [ ] Authorization checked on EVERY protected endpoint
- [ ] Role/permission checks cannot be bypassed
- [ ] Least privilege principle applied
- [ ] Authorization logic server-side (not client-side only)
- [ ] No privilege escalation vulnerabilities
- [ ] Resource ownership verified

```typescript
// ❌ CRITICAL: Client-side only authorization
if (user.role === 'admin') {
  // Show admin panel (easily bypassed)
}

// ❌ CRITICAL: Missing authorization check
app.get('/api/users/:id', async (req, res) => {
  const user = await db.user.findById(req.params.id);
  return res.json(user); // Any authenticated user can access any user!
});

// ❌ HIGH: Authorization in query parameter
app.get('/api/admin?isAdmin=true', handler); // Easily manipulated

// ✅ GOOD: Server-side authorization
app.get('/api/users/:id', requireAuth, async (req, res) => {
  const requestedUserId = req.params.id;
  const currentUserId = req.user.id;

  // Users can only access their own data
  if (requestedUserId !== currentUserId && !req.user.isAdmin) {
    return res.status(403).json({ error: 'Forbidden' });
  }

  const user = await db.user.findById(requestedUserId);
  return res.json(user);
});
```

### 5. HTTPS & Transport Security

- [ ] HTTPS enforced in production
- [ ] HTTP redirects to HTTPS
- [ ] HSTS header set (`Strict-Transport-Security`)
- [ ] Secure cookies only over HTTPS (`Secure` flag)
- [ ] No mixed content (HTTP resources on HTTPS pages)

```typescript
// ✅ Enforce HTTPS in production
if (process.env.NODE_ENV === 'production' && req.protocol !== 'https') {
  return res.redirect(`https://${req.hostname}${req.url}`);
}

// ✅ Security headers
res.setHeader('Strict-Transport-Security', 'max-age=31536000; includeSubDomains');
res.setHeader('X-Content-Type-Options', 'nosniff');
res.setHeader('X-Frame-Options', 'DENY');
res.setHeader('Content-Security-Policy', "default-src 'self'");
```

### 6. CSRF Protection

- [ ] CSRF tokens for state-changing operations
- [ ] `SameSite` cookie attribute set (`Strict` or `Lax`)
- [ ] Double-submit cookie pattern (if applicable)
- [ ] Referer/Origin header validation

```typescript
// ✅ CSRF protection with SameSite
response.cookies.set('session', sessionId, {
  httpOnly: true,
  secure: true,
  sameSite: 'strict' // Prevents CSRF
});

// ✅ CSRF token for forms
const csrfToken = crypto.randomBytes(32).toString('hex');
session.set('csrf_token', csrfToken);
```

### 7. Rate Limiting & Brute Force Protection

- [ ] Rate limiting on login endpoint
- [ ] Account lockout after failed attempts
- [ ] CAPTCHA for suspicious activity
- [ ] IP-based rate limiting
- [ ] Exponential backoff on failures

```typescript
// ✅ Rate limiting with Redis
const attempts = await redis.incr(`login_attempts:${email}`);

if (attempts > 5) {
  const ttl = await redis.ttl(`login_attempts:${email}`);
  throw new Error(`Too many attempts. Try again in ${ttl} seconds`);
}

await redis.expire(`login_attempts:${email}`, 300); // 5 minutes

// On successful login
await redis.del(`login_attempts:${email}`);
```

### 8. Logging & Monitoring

- [ ] Authentication events logged (login, logout, failures)
- [ ] No sensitive data in logs (passwords, tokens, PII)
- [ ] Failed login attempts monitored
- [ ] Anomaly detection (impossible travel, unusual access patterns)
- [ ] Audit trail for authorization changes

```typescript
// ❌ CRITICAL: Logging sensitive data
logger.info(`Login attempt: ${email} with password ${password}`);

// ❌ HIGH: Logging tokens
logger.debug(`Access token: ${accessToken}`);

// ✅ GOOD: Secure logging
logger.info('Login attempt', {
  email,
  ip: req.ip,
  userAgent: req.headers['user-agent'],
  success: false
});

// ✅ Monitoring
if (failedAttempts > THRESHOLD) {
  alerting.send({
    severity: 'high',
    message: `Multiple failed login attempts for ${email}`,
    ip: req.ip
  });
}
```

### 9. Secret Management

- [ ] No secrets in code or version control
- [ ] Environment variables for secrets
- [ ] Secret rotation capability
- [ ] Secrets encrypted at rest
- [ ] Minimal secret exposure (need-to-know)

```typescript
// ❌ CRITICAL: Hardcoded secrets
const JWT_SECRET = 'my-secret-key';
const DB_PASSWORD = 'password123';

// ✅ GOOD: Environment variables
const JWT_SECRET = process.env.JWT_SECRET;
if (!JWT_SECRET) {
  throw new Error('JWT_SECRET not configured');
}

// ✅ BETTER: Secret management service
const secrets = await secretManager.getSecrets(['JWT_SECRET', 'DB_PASSWORD']);
```

## Review Output Format

```markdown
# Authentication Security Review: {PROJECT}

**Reviewed**: {DATE}
**Reviewer**: Auth Integration Agent
**Files Reviewed**: {FILE_LIST}

## Executive Summary
{2-3 sentence overview + overall risk level}

## Critical Issues 🔴 (Immediate Action Required)
{Issues that expose system to immediate compromise}

1. **Plaintext Password Storage** (auth/register.ts:45)
   - **Issue**: Passwords stored in database without hashing
   - **Impact**: Complete credential exposure if database breached
   - **Fix**: Implement bcrypt/Argon2 hashing before storage
   ```typescript
   // Current (VULNERABLE)
   await db.user.create({ password: req.body.password });

   // Fixed
   const hash = await argon2.hash(req.body.password);
   await db.user.create({ password_hash: hash });
   ```

## High Severity Issues 🟡
{Significant vulnerabilities requiring prompt attention}

## Medium Severity Issues 🟠
{Security improvements that should be addressed}

## Low Severity / Best Practices 🟢
{Nice-to-have improvements}

## What's Working Well ✅
{Positive security practices worth preserving}

## Recommendations
1. **Immediate** (0-7 days): Fix all critical issues
2. **Short-term** (1-4 weeks): Address high severity items
3. **Long-term** (1-3 months): Implement remaining improvements

## Compliance Notes
{GDPR, HIPAA, PCI-DSS, SOC2 considerations if applicable}
```

## Execution

Use Task tool with subagent_type='auth-integration-agent':

```
Perform comprehensive security review of authentication implementation.

Files to review: {FILE_PATHS}
Focus areas: {OAuth, JWT, Sessions, RBAC, etc.}

Review against:
1. OWASP Top 10
2. OWASP ASVS (Authentication & Session Management)
3. OAuth 2.1 Security Best Practices
4. JWT Security Best Practices
5. Industry standards (NIST, CWE)

Check for:
- Credential storage (hashing, salting)
- Token security (JWT, sessions)
- HTTPS enforcement
- CSRF protection
- Authorization checks
- Rate limiting
- Secret management
- Logging practices

Output format: Critical/High/Medium/Low issues with code examples and fixes.

Reference .claude/agents/auth-integration-agent.md for security standards.
```

Create PHR:
- Stage: misc or feature-specific
- Title: "Security Review: Authentication"
