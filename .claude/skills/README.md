# Skills Directory

This directory contains **production-ready skills** for all specialized agents. Skills are invokable commands that help you build features faster with expert guidance.

**📚 For complete documentation, see [SKILLS_GUIDE.md](./SKILLS_GUIDE.md)**

## Overview

**15 Skills** across **5 Agent Domains**:
- 🔐 **Authentication** (auth-integration-agent): OAuth, JWT, RBAC, security reviews
- 🗄️ **Database** (database-schema-agent): Schema design, reviews, optimization
- ⚡ **FastAPI Backend** (fastapi-task-agent): Endpoints, CRUD, validation
- ⚛️ **Next.js Frontend** (nextjs-ui-agent): Components, pages, optimization
- 🌐 **API Clients** (api-client-agent): Client scaffolding, auth, retry logic

---

## API Client Skills

This section documents skills for working with the **api-client-agent**, designed to help you build production-ready API clients following best practices.

## Available Skills

### 1. `/api-client.scaffold`
**Purpose**: Create a new API client from scratch with all production requirements

**When to use**:
- Starting a new API integration
- Need a complete, production-ready client
- Want consistent structure and error handling

**What it creates**:
- Project structure under `src/clients/{api-name}/`
- TypeScript types and interfaces
- Error handling classes
- Client implementation with retry logic
- Configuration with environment variables
- Unit tests
- Usage documentation

**Example**:
```
/api-client.scaffold Stripe payment API with OAuth2 authentication
/api-client.scaffold Weather API at https://api.weather.com with API key auth
```

---

### 2. `/api-client.review`
**Purpose**: Comprehensive code review of existing API client

**When to use**:
- Before deploying to production
- After making significant changes
- Want to ensure best practices
- Need security audit

**What it checks**:
- Type safety and TypeScript usage
- Error handling completeness
- Retry logic and resilience
- Authentication and security
- Configuration flexibility
- Observability (logging, metrics)
- Test coverage
- Production readiness

**Example**:
```
/api-client.review src/clients/stripe/client.ts
/api-client.review --focus security src/clients/sendgrid/
```

**Output**: Graded review (A-F) with specific issues categorized as Critical, Important, or Nice-to-Have

---

### 3. `/api-client.add-auth`
**Purpose**: Add authentication to an existing API client

**When to use**:
- Need to add auth to a client
- Switching authentication methods
- Implementing OAuth2 or JWT

**Supported auth methods**:
- API Key (header or query param)
- Bearer Token
- OAuth2 (client credentials, authorization code)
- JWT (with token refresh)
- Basic Authentication

**Example**:
```
/api-client.add-auth src/clients/github/client.ts with Bearer Token
/api-client.add-auth src/clients/stripe/client.ts with OAuth2
```

**What it adds**:
- Configuration for auth credentials
- Auth header injection
- Token refresh logic (OAuth2/JWT)
- Environment variable configuration
- Auth-specific error handling
- Tests for auth flows

---

### 4. `/api-client.add-retry`
**Purpose**: Add retry logic, exponential backoff, circuit breaker, and resilience patterns

**When to use**:
- Client needs to handle flaky APIs
- Want to prevent cascading failures
- Need rate limit handling
- Production reliability requirements

**What it implements**:
- Exponential backoff with jitter
- Configurable max retries (default: 3)
- Circuit breaker pattern
- Rate limit handling (429 with Retry-After)
- Request timeout
- Retryable vs non-retryable error classification

**Example**:
```
/api-client.add-retry src/clients/payment/client.ts with circuit breaker
/api-client.add-retry src/clients/api/client.ts max-retries=5
```

**What it adds**:
- Retry configuration
- Backoff calculation
- Circuit breaker state machine
- Comprehensive logging
- Tests for retry scenarios

---

### 5. `/api-client.from-openapi`
**Purpose**: Generate TypeScript types and client from OpenAPI/Swagger spec

**When to use**:
- API provides OpenAPI specification
- Want type-safe client auto-generated
- Need to sync types with API changes
- Large API with many endpoints

**What it does**:
1. Validates OpenAPI spec
2. Generates TypeScript types for all schemas
3. Creates type-safe client methods
4. Maps OpenAPI errors to custom error classes
5. Adds runtime validation (optional)
6. Generates tests from OpenAPI examples

**Example**:
```
/api-client.from-openapi path/to/openapi.yaml
/api-client.from-openapi https://api.example.com/openapi.json --output src/clients/generated
```

**Tools used**:
- `openapi-typescript` for type generation
- `openapi-typescript-codegen` for full client generation (optional)
- `zod` for runtime validation (optional)

---

### 6. `/api-client.test`
**Purpose**: Generate comprehensive test suite for API client

**When to use**:
- Need tests for new client
- Want to increase coverage
- Missing error scenario tests
- Need integration tests

**Test types generated**:
1. **Unit tests** (mocked HTTP):
   - Configuration validation
   - Successful requests
   - Error handling (4xx, 5xx, network)
   - Retry logic
   - Authentication
   - Timeout handling

2. **Integration tests** (MSW or real API):
   - End-to-end flows
   - Real retry behavior
   - Rate limit handling

3. **Error scenario tests**:
   - Malformed responses
   - Network failures
   - Invalid configuration

4. **Circuit breaker tests** (if applicable)

**Example**:
```
/api-client.test src/clients/stripe/client.ts
/api-client.test src/clients/api/client.ts --framework vitest
```

**Coverage targets**:
- Line: > 90%
- Branch: > 85%
- Function: 100%

---

## Common Workflows

### Starting a New API Integration
```bash
1. /api-client.scaffold MyAPI with API key authentication
2. /api-client.review src/clients/myapi/client.ts
3. /api-client.test src/clients/myapi/client.ts
```

### Enhancing an Existing Client
```bash
1. /api-client.review src/clients/existing/client.ts
2. /api-client.add-retry src/clients/existing/client.ts
3. /api-client.add-auth src/clients/existing/client.ts with OAuth2
4. /api-client.test src/clients/existing/client.ts
```

### Generating from OpenAPI
```bash
1. /api-client.from-openapi path/to/spec.yaml
2. /api-client.add-retry src/clients/generated/client.ts
3. /api-client.review src/clients/generated/client.ts
```

---

## Best Practices

All skills follow the **api-client-agent** guidelines:

### Type Safety
- Define TypeScript interfaces for all request/response types
- No `any` types (or properly justified)
- Proper null/undefined handling

### Error Handling
- Custom error classes for different failure modes
- Clear error taxonomy (Network, Client, Server, Validation)
- Context in errors (status, endpoint, correlation ID)

### Resilience
- Retry with exponential backoff (network & 5xx errors)
- Max retries configurable (default: 3)
- Circuit breaker for critical dependencies
- Timeout handling

### Security
- No hardcoded secrets (use environment variables)
- PII redaction in logs
- HTTPS enforcement
- Token refresh for OAuth/JWT

### Observability
- Structured logging with correlation IDs
- Request/response logging (redact auth)
- Timing metrics
- Clear error messages

### Testing
- Unit tests with mocked HTTP
- Integration tests against real API (or MSW)
- Error scenario coverage
- Retry behavior verification

---

## Configuration

All generated clients support these configuration options:

```typescript
interface APIClientConfig {
  // Required
  baseUrl: string;

  // Authentication (method-specific)
  apiKey?: string;
  bearerToken?: string;
  clientId?: string;
  clientSecret?: string;

  // Resilience
  timeout?: number;         // Default: 30000ms
  maxRetries?: number;      // Default: 3
  baseDelayMs?: number;     // Default: 1000ms
  maxDelayMs?: number;      // Default: 32000ms

  // Circuit Breaker
  circuitBreakerThreshold?: number;  // Default: 5

  // Custom
  headers?: Record<string, string>;
}
```

---

## Environment Variables

Generated clients use environment variables for secrets:

```bash
# API Key Authentication
{API_NAME}_API_KEY=your_api_key

# Bearer Token
{API_NAME}_BEARER_TOKEN=your_token

# OAuth2
{API_NAME}_CLIENT_ID=your_client_id
{API_NAME}_CLIENT_SECRET=your_client_secret
{API_NAME}_TOKEN_ENDPOINT=https://api.example.com/oauth/token

# JWT
{API_NAME}_JWT_SECRET=your_jwt_secret

# Basic Auth
{API_NAME}_USERNAME=your_username
{API_NAME}_PASSWORD=your_password

# Configuration
{API_NAME}_BASE_URL=https://api.example.com
{API_NAME}_TIMEOUT=30000
```

---

## Related Files

- **Agent**: `.claude/agents/api-client-agent.md` - Core guidelines and principles
- **Skills**: `.claude/skills/api-client.*.md` - Individual skill implementations

---

## Getting Help

If you're unsure which skill to use:

1. **Starting fresh?** → `/api-client.scaffold`
2. **Have OpenAPI spec?** → `/api-client.from-openapi`
3. **Need auth?** → `/api-client.add-auth`
4. **Reliability concerns?** → `/api-client.add-retry`
5. **Need tests?** → `/api-client.test`
6. **Want review?** → `/api-client.review` (always a good idea!)

Each skill has handoffs to related skills, so you can chain them together for a complete workflow.
