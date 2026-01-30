---
description: Add authentication to an existing API client (API key, OAuth2, JWT, Basic Auth)
handoffs:
  - label: Review Implementation
    agent: api-client.review
    prompt: Review the authentication implementation
  - label: Add Tests
    agent: api-client.test
    prompt: Add tests for authentication flows
---

## User Input

```text
$ARGUMENTS
```

Parse arguments to extract:
- API client path
- Authentication method (api-key, oauth2, jwt, basic-auth, bearer-token)
- Additional details (header name, token endpoint, scopes)

If information is missing, use AskUserQuestion:
1. Which authentication method? (API Key / OAuth2 / JWT / Basic Auth / Bearer Token)
2. Where does the API expect auth credentials? (Header name, query param)
3. For OAuth2: Token endpoint? Client ID/Secret in env vars?
4. For JWT: Token refresh endpoint? Token expiry handling?

## Task

Launch the api-client-agent to add robust authentication to the API client.

## Authentication Patterns

### 1. API Key Authentication
**Use when**: API provides a static API key
**Implementation**:
- Store key in environment variable: `{API_NAME}_API_KEY`
- Inject in header: `X-API-Key`, `Authorization: ApiKey {key}`, or custom
- Validate key presence at client initialization
- Never log the API key value

**Example**:
```typescript
private getAuthHeaders(): Record<string, string> {
  if (!this.config.apiKey) {
    throw new AuthenticationError('API key not configured');
  }
  return {
    'X-API-Key': this.config.apiKey
  };
}
```

### 2. Bearer Token Authentication
**Use when**: API expects a bearer token (static or rotated)
**Implementation**:
- Store token in environment variable: `{API_NAME}_BEARER_TOKEN`
- Inject in header: `Authorization: Bearer {token}`
- Support token rotation via configuration
- Log auth failures clearly

**Example**:
```typescript
private getAuthHeaders(): Record<string, string> {
  if (!this.config.bearerToken) {
    throw new AuthenticationError('Bearer token not configured');
  }
  return {
    'Authorization': `Bearer ${this.config.bearerToken}`
  };
}
```

### 3. OAuth2 Authentication
**Use when**: API requires OAuth2 flow (client credentials or authorization code)
**Implementation**:
- Store credentials: `{API_NAME}_CLIENT_ID`, `{API_NAME}_CLIENT_SECRET`
- Implement token acquisition flow
- Cache access token with expiry
- Implement token refresh logic
- Handle token expiry gracefully
- Retry failed requests after token refresh

**Example**:
```typescript
class OAuth2Client {
  private accessToken?: string;
  private tokenExpiry?: Date;

  private async ensureValidToken(): Promise<string> {
    if (this.accessToken && this.tokenExpiry && new Date() < this.tokenExpiry) {
      return this.accessToken;
    }
    return await this.refreshToken();
  }

  private async refreshToken(): Promise<string> {
    const response = await fetch(this.config.tokenEndpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({
        grant_type: 'client_credentials',
        client_id: this.config.clientId,
        client_secret: this.config.clientSecret,
        scope: this.config.scopes.join(' ')
      })
    });

    if (!response.ok) {
      throw new AuthenticationError('Token refresh failed');
    }

    const data = await response.json();
    this.accessToken = data.access_token;
    this.tokenExpiry = new Date(Date.now() + data.expires_in * 1000);
    return this.accessToken;
  }

  private async getAuthHeaders(): Promise<Record<string, string>> {
    const token = await this.ensureValidToken();
    return { 'Authorization': `Bearer ${token}` };
  }
}
```

### 4. JWT Authentication
**Use when**: API uses JWT tokens for authentication
**Implementation**:
- Store secret: `{API_NAME}_JWT_SECRET`
- Generate JWT with proper claims (iss, sub, exp, iat)
- Sign with HS256 or RS256
- Include in Authorization header
- Handle token expiry and refresh

**Example**:
```typescript
import jwt from 'jsonwebtoken';

private generateJWT(): string {
  const payload = {
    iss: this.config.issuer,
    sub: this.config.subject,
    iat: Math.floor(Date.now() / 1000),
    exp: Math.floor(Date.now() / 1000) + 3600 // 1 hour
  };
  return jwt.sign(payload, this.config.jwtSecret, { algorithm: 'HS256' });
}

private getAuthHeaders(): Record<string, string> {
  const token = this.generateJWT();
  return { 'Authorization': `Bearer ${token}` };
}
```

### 5. Basic Authentication
**Use when**: API requires HTTP Basic Auth
**Implementation**:
- Store credentials: `{API_NAME}_USERNAME`, `{API_NAME}_PASSWORD`
- Encode as base64: `Basic {base64(username:password)}`
- Never log credentials

**Example**:
```typescript
private getAuthHeaders(): Record<string, string> {
  if (!this.config.username || !this.config.password) {
    throw new AuthenticationError('Username/password not configured');
  }
  const credentials = Buffer.from(
    `${this.config.username}:${this.config.password}`
  ).toString('base64');
  return { 'Authorization': `Basic ${credentials}` };
}
```

## Implementation Requirements

### 1. Configuration Updates
Update `config.ts` to include authentication configuration:
```typescript
export interface APIClientConfig {
  baseUrl: string;
  timeout?: number;
  maxRetries?: number;

  // Authentication (method-specific)
  apiKey?: string;
  bearerToken?: string;
  clientId?: string;
  clientSecret?: string;
  tokenEndpoint?: string;
  scopes?: string[];
  jwtSecret?: string;
  username?: string;
  password?: string;
}
```

### 2. Error Handling
Add authentication-specific errors:
```typescript
export class AuthenticationError extends APIError {
  constructor(message: string, details?: any) {
    super(message, 401, details);
    this.name = 'AuthenticationError';
  }
}

export class AuthorizationError extends APIError {
  constructor(message: string, details?: any) {
    super(message, 403, details);
    this.name = 'AuthorizationError';
  }
}
```

### 3. Request Interceptor
Modify HTTP request method to inject auth headers:
```typescript
private async request<T>(
  method: string,
  endpoint: string,
  data?: any
): Promise<T> {
  const authHeaders = await this.getAuthHeaders();
  const headers = {
    ...this.config.headers,
    ...authHeaders,
    'Content-Type': 'application/json'
  };

  // ... rest of request logic
}
```

### 4. Token Refresh Retry Logic
For OAuth2/JWT, implement retry on 401:
```typescript
private async requestWithAuthRetry<T>(
  method: string,
  endpoint: string,
  data?: any,
  retryCount = 0
): Promise<T> {
  try {
    return await this.request(method, endpoint, data);
  } catch (error) {
    if (error instanceof AuthenticationError && retryCount === 0) {
      // Refresh token and retry once
      await this.refreshToken();
      return this.requestWithAuthRetry(method, endpoint, data, 1);
    }
    throw error;
  }
}
```

### 5. Environment Variables
Document required environment variables:
```
# API Key
{API_NAME}_API_KEY=your_api_key_here

# Bearer Token
{API_NAME}_BEARER_TOKEN=your_bearer_token

# OAuth2
{API_NAME}_CLIENT_ID=your_client_id
{API_NAME}_CLIENT_SECRET=your_client_secret
{API_NAME}_TOKEN_ENDPOINT=https://api.example.com/oauth/token
{API_NAME}_SCOPES=read,write

# JWT
{API_NAME}_JWT_SECRET=your_jwt_secret

# Basic Auth
{API_NAME}_USERNAME=your_username
{API_NAME}_PASSWORD=your_password
```

### 6. Testing
Add tests for:
- Successful authentication
- Missing credentials (401)
- Invalid credentials (401)
- Insufficient permissions (403)
- Token refresh (OAuth2/JWT)
- Token expiry handling
- Credential validation at init

## Execution

Use Task tool with subagent_type='api-client-agent':

```
Add {AUTH_METHOD} authentication to the API client at {CLIENT_PATH}.

Requirements:
1. Implement {AUTH_METHOD} pattern as described in api-client.add-auth skill
2. Update configuration interface with auth fields
3. Add AuthenticationError and AuthorizationError classes
4. Inject auth headers in all requests
5. Handle token refresh for OAuth2/JWT (if applicable)
6. Validate credentials at client initialization
7. Never log sensitive credentials
8. Use environment variables for secrets
9. Add comprehensive tests for auth flows
10. Document required environment variables

Reference .claude/agents/api-client-agent.md for security best practices.
```

## Output

Report:
1. ✅ Authentication method implemented
2. 🔑 Environment variables required
3. 🧪 Tests added
4. 📝 Configuration example
5. ⚠️ Security reminders:
   - Never commit credentials to git
   - Use .env.example for documentation
   - Rotate credentials regularly
   - Monitor for auth failures

Create PHR:
- Stage: misc or feature-specific
- Title: "Add {AUTH_METHOD} to {CLIENT_NAME}"
