---
description: Scaffold a new production-ready API client with TypeScript, error handling, retry logic, and authentication
handoffs:
  - label: Review API Client
    agent: api-client.review
    prompt: Review the generated API client for best practices
  - label: Add Tests
    agent: api-client.test
    prompt: Generate comprehensive tests for the API client
---

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding.

## Outline

The user has requested scaffolding a new API client. Parse the arguments to extract:
- API name/service (e.g., "Stripe", "SendGrid", "Weather API")
- Base URL or API endpoint
- Authentication method (if specified: API key, OAuth2, JWT, Basic Auth)
- Key endpoints to implement (if specified)

If critical information is missing, use AskUserQuestion to gather:
1. What service/API are you integrating with?
2. What authentication method does it use?
3. Which endpoints do you need initially?
4. What's the base URL?

## Task

Launch the api-client-agent to create a complete, production-ready API client following these requirements:

### 1. Project Structure
Create the following file structure:
```
src/
  clients/
    <api-name>/
      index.ts              # Main client export
      client.ts             # Core client implementation
      types.ts              # TypeScript interfaces
      errors.ts             # Custom error classes
      config.ts             # Configuration interface
      __tests__/
        client.test.ts      # Unit tests
```

### 2. Core Components

#### TypeScript Types (types.ts)
- Define interfaces for all request/response objects
- Include error response shapes
- Define configuration interface with:
  - baseUrl: string
  - timeout?: number
  - maxRetries?: number
  - apiKey?: string (or other auth credentials)
  - headers?: Record<string, string>

#### Error Handling (errors.ts)
Create custom error classes for:
- `NetworkError` - Connection failures, timeouts
- `APIError` - Server errors (4xx, 5xx)
- `ValidationError` - Response schema mismatches
- `AuthenticationError` - Auth failures (401, 403)
- `RateLimitError` - Rate limit exceeded (429)

Each error should include:
- Original status code
- Request context (method, endpoint)
- Response body
- Timestamp
- Correlation ID

#### Client Implementation (client.ts)
Implement:
- Constructor accepting configuration
- Private method for making HTTP requests with:
  - Automatic retry with exponential backoff (network & 5xx errors)
  - Request/response logging with PII redaction
  - Timeout handling
  - Error transformation
  - Correlation ID generation
- Public methods for each API endpoint
- Authentication header injection

#### Configuration (config.ts)
- Validate configuration at initialization
- Load sensitive values from environment variables
- Provide sensible defaults (timeout: 30s, maxRetries: 3)

### 3. Implementation Guidelines

**Use axios or native fetch** based on project dependencies
**Implement retry logic**:
- Max 3 retries by default
- Exponential backoff: 1s, 2s, 4s
- Only retry: network errors, 5xx errors, 429 with Retry-After
- Do NOT retry: 4xx errors (except 429)

**Logging**:
- Log all requests at DEBUG level (method, URL, headers - redact auth)
- Log responses at DEBUG level (status, duration)
- Log errors at ERROR level (full context)
- Include correlation IDs for tracing

**Environment Variables**:
```
<API_NAME>_API_KEY=
<API_NAME>_BASE_URL=
<API_NAME>_TIMEOUT=30000
```

### 4. Testing Requirements

Create tests for:
- Successful requests
- Network errors (timeout, connection refused)
- Server errors (500, 503)
- Client errors (400, 404, 429)
- Authentication failures
- Retry behavior
- Configuration validation

### 5. Documentation

Include in client.ts JSDoc:
- Class overview
- Configuration options
- Usage example
- Error handling strategy
- Example with error handling

## Execution

Use the Task tool with subagent_type='api-client-agent' with this prompt:

```
Create a production-ready API client for {API_NAME} with the following requirements:

API Details:
- Service: {API_NAME}
- Base URL: {BASE_URL}
- Authentication: {AUTH_METHOD}
- Initial endpoints: {ENDPOINTS}

Follow the api-client.scaffold skill requirements:
1. Create project structure under src/clients/{api-name}/
2. Implement TypeScript types with strict typing
3. Create custom error hierarchy (NetworkError, APIError, ValidationError, AuthenticationError, RateLimitError)
4. Implement client with retry logic (exponential backoff, max 3 retries)
5. Add comprehensive logging with correlation IDs
6. Use environment variables for sensitive config
7. Write unit tests covering success, errors, retries
8. Include JSDoc with usage examples

Reference the api-client-agent guidelines at .claude/agents/api-client-agent.md for best practices.
```

After completion, create a PHR documenting:
- Stage: misc or feature-specific if part of a feature
- Title: "Scaffold {API_NAME} API Client"
- Prompt: User's full request
- Response: Summary of created files and next steps

## Output

Report to user:
1. ✅ Files created with line count
2. 📝 Configuration instructions (environment variables)
3. 🧪 Test coverage summary
4. 📚 Usage example
5. ⚠️ Security reminders (never commit .env, rotate keys)
6. 🔄 Suggested next steps:
   - Review with `/api-client.review`
   - Add integration tests
   - Add more endpoints as needed
