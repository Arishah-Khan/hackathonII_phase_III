---
description: Review an existing API client implementation for production readiness, security, and best practices
handoffs:
  - label: Add Missing Features
    agent: api-client-agent
    prompt: Implement the identified improvements
  - label: Generate Tests
    agent: api-client.test
    prompt: Add tests for uncovered scenarios
---

## User Input

```text
$ARGUMENTS
```

The user has requested a review of an API client. Parse arguments to extract:
- Path to the API client file(s)
- Specific concerns (security, performance, error handling)

If no path is provided, search for API client files using Glob: `**/*client*.ts`, `**/clients/**/*.ts`

## Task

Launch the api-client-agent to perform a comprehensive code review using the review checklist.

## Review Checklist

The agent will evaluate the API client against these criteria:

### 1. Type Safety
- [ ] All request/response types defined with TypeScript interfaces
- [ ] No usage of `any` type (or properly justified)
- [ ] Enums for constants (status codes, endpoints)
- [ ] Proper null/undefined handling
- [ ] Generic types for reusable patterns

### 2. Error Handling
- [ ] Custom error classes for different failure modes
- [ ] Error hierarchy covers: Network, Client (4xx), Server (5xx), Validation
- [ ] Each error includes context (status, endpoint, timestamp, correlation ID)
- [ ] Errors are properly typed and catchable
- [ ] Rate limit errors (429) handled separately
- [ ] Authentication errors (401, 403) surfaced clearly

### 3. Retry & Resilience
- [ ] Retry logic implemented with exponential backoff
- [ ] Max retry attempts configurable (default: 3)
- [ ] Retry only on appropriate errors (network, 5xx, 429)
- [ ] No retry on 4xx errors (except 429)
- [ ] Jitter added to prevent thundering herd
- [ ] Circuit breaker considered for critical dependencies
- [ ] Timeout configured (connection and request level)

### 4. Authentication & Security
- [ ] No hardcoded API keys, tokens, or secrets
- [ ] Credentials loaded from environment variables
- [ ] Token refresh logic for OAuth/JWT (if applicable)
- [ ] Authentication errors handled with user feedback
- [ ] Sensitive data not logged (tokens, PII, passwords)
- [ ] HTTPS enforced for all requests
- [ ] Rate limiting respected (client-side throttling if needed)

### 5. Configuration
- [ ] Configuration validated at initialization
- [ ] Base URL configurable (support dev/staging/prod)
- [ ] Timeout values configurable
- [ ] Retry policies configurable
- [ ] Default headers configurable
- [ ] Request/response interceptors support
- [ ] Fail fast on invalid configuration

### 6. Observability
- [ ] Structured logging at appropriate levels
- [ ] Request logging includes: method, URL, headers (redacted auth)
- [ ] Response logging includes: status, duration
- [ ] Error logging includes full context
- [ ] Correlation IDs generated for distributed tracing
- [ ] Timing metrics captured (latency, retries, failures)
- [ ] PII redaction in logs

### 7. Testing
- [ ] Unit tests with mocked HTTP client
- [ ] Tests cover successful requests
- [ ] Tests cover network failures
- [ ] Tests cover 4xx errors
- [ ] Tests cover 5xx errors
- [ ] Tests verify retry behavior
- [ ] Tests verify timeout handling
- [ ] Tests verify authentication flows
- [ ] Integration tests (if applicable)

### 8. Code Quality
- [ ] Single Responsibility: one client per service
- [ ] Dependency injection for HTTP client
- [ ] Immutable configuration
- [ ] No global state
- [ ] Clear method names
- [ ] JSDoc comments for public API
- [ ] Usage examples in documentation
- [ ] Follows project coding standards

### 9. Production Readiness
- [ ] Environment variables documented
- [ ] Error messages are actionable
- [ ] Graceful degradation strategy defined
- [ ] Monitoring/alerting hooks (if needed)
- [ ] Runbook entries for common issues
- [ ] Breaking changes communicated

## Execution

Use the Task tool with subagent_type='api-client-agent':

```
Review the API client at {CLIENT_PATH} for production readiness.

Perform a comprehensive review using the api-client.review checklist covering:
1. Type safety and TypeScript usage
2. Error handling taxonomy and completeness
3. Retry logic and resilience patterns
4. Authentication and security practices
5. Configuration flexibility
6. Observability (logging, metrics, tracing)
7. Test coverage and quality
8. Code quality and maintainability
9. Production readiness

For each failing checklist item:
- Quote the problematic code with line numbers
- Explain the issue and potential impact
- Provide a specific fix with code example
- Rate severity: 🔴 Critical, 🟡 Important, 🟢 Nice-to-have

Reference the api-client-agent guidelines at .claude/agents/api-client-agent.md for best practices.
```

## Output Format

The review should produce:

```markdown
# API Client Review: {CLIENT_NAME}

**Reviewed**: {DATE}
**Files**: {FILE_PATHS}
**Overall Grade**: {A/B/C/D/F}

## Summary
{2-3 sentence overview of code quality}

## Critical Issues (🔴)
{Issues that must be fixed before production}

## Important Issues (🟡)
{Issues that should be addressed soon}

## Nice-to-Have Improvements (🟢)
{Optional enhancements for better quality}

## What's Working Well
{Positive aspects worth preserving}

## Recommendations
1. {Priority 1 - Critical fix}
2. {Priority 2 - Important improvement}
3. {Priority 3 - Future enhancement}

## Next Steps
- [ ] {Actionable item 1}
- [ ] {Actionable item 2}
- [ ] {Actionable item 3}
```

After completion, create a PHR:
- Stage: misc or feature-specific
- Title: "Review {CLIENT_NAME} API Client"
- Files: All reviewed files
- Outcome: Pass/Fail with grade
