---
description: Generate comprehensive tests for API client (unit tests, integration tests, error scenarios)
handoffs:
  - label: Review Tests
    agent: api-client-agent
    prompt: Review test coverage and quality
---

## User Input

```text
$ARGUMENTS
```

Parse arguments to extract:
- API client path to test
- Test framework (jest, vitest, mocha)
- Test type (unit, integration, both)

Defaults:
- Framework: Detect from package.json or use jest
- Type: Both unit and integration tests

## Task

Generate comprehensive test suites for the API client covering success cases, error scenarios, retry logic, and edge cases.

## Test Categories

### 1. Unit Tests (Mocked HTTP)
Test client logic in isolation with mocked HTTP client.

**Test Coverage**:
- Successful requests for each endpoint
- Request construction (URL, headers, body)
- Response parsing and transformation
- Error handling for each error type
- Retry logic and backoff calculation
- Timeout handling
- Authentication header injection
- Configuration validation

**Example Test Structure**:
```typescript
// client.test.ts
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { APIClient } from '../client';
import { APIError, NetworkError, RateLimitError } from '../errors';

describe('APIClient', () => {
  let client: APIClient;
  let mockFetch: vi.Mock;

  beforeEach(() => {
    mockFetch = vi.fn();
    global.fetch = mockFetch;

    client = new APIClient({
      baseUrl: 'https://api.example.com',
      apiKey: 'test-key',
      timeout: 5000,
      maxRetries: 3
    });
  });

  describe('Configuration', () => {
    it('should throw error if API key is missing', () => {
      expect(() => new APIClient({ baseUrl: 'https://api.example.com' }))
        .toThrow('API key is required');
    });

    it('should validate base URL format', () => {
      expect(() => new APIClient({ baseUrl: 'not-a-url', apiKey: 'key' }))
        .toThrow('Invalid base URL');
    });

    it('should use default timeout if not provided', () => {
      const client = new APIClient({ baseUrl: 'https://api.example.com', apiKey: 'key' });
      expect(client['config'].timeout).toBe(30000); // Default 30s
    });
  });

  describe('Successful Requests', () => {
    it('should make GET request with correct headers', async () => {
      const mockResponse = { id: '123', name: 'Test User' };
      mockFetch.mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => mockResponse
      });

      const result = await client.getUser('123');

      expect(mockFetch).toHaveBeenCalledWith(
        'https://api.example.com/users/123',
        expect.objectContaining({
          method: 'GET',
          headers: expect.objectContaining({
            'X-API-Key': 'test-key',
            'Content-Type': 'application/json'
          })
        })
      );
      expect(result).toEqual(mockResponse);
    });

    it('should make POST request with body', async () => {
      const requestData = { name: 'New User', email: 'user@example.com' };
      const mockResponse = { id: '456', ...requestData };

      mockFetch.mockResolvedValueOnce({
        ok: true,
        status: 201,
        json: async () => mockResponse
      });

      const result = await client.createUser(requestData);

      expect(mockFetch).toHaveBeenCalledWith(
        'https://api.example.com/users',
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify(requestData)
        })
      );
      expect(result).toEqual(mockResponse);
    });
  });

  describe('Error Handling', () => {
    it('should throw APIError on 404', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 404,
        json: async () => ({ code: 'NOT_FOUND', message: 'User not found' })
      });

      await expect(client.getUser('999'))
        .rejects.toThrow(APIError);
      await expect(client.getUser('999'))
        .rejects.toThrow('User not found');
    });

    it('should throw NetworkError on connection failure', async () => {
      mockFetch.mockRejectedValueOnce(
        Object.assign(new Error('ECONNREFUSED'), { code: 'ECONNREFUSED' })
      );

      await expect(client.getUser('123'))
        .rejects.toThrow(NetworkError);
    });

    it('should throw RateLimitError on 429', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 429,
        headers: new Map([['Retry-After', '60']]),
        json: async () => ({ code: 'RATE_LIMITED', message: 'Too many requests' })
      });

      await expect(client.getUser('123'))
        .rejects.toThrow(RateLimitError);
    });
  });

  describe('Retry Logic', () => {
    it('should retry on 500 error up to max retries', async () => {
      mockFetch
        .mockResolvedValueOnce({ ok: false, status: 500, json: async () => ({}) })
        .mockResolvedValueOnce({ ok: false, status: 500, json: async () => ({}) })
        .mockResolvedValueOnce({ ok: true, status: 200, json: async () => ({ id: '123' }) });

      const result = await client.getUser('123');

      expect(mockFetch).toHaveBeenCalledTimes(3);
      expect(result).toEqual({ id: '123' });
    });

    it('should not retry on 400 error', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: false,
        status: 400,
        json: async () => ({ code: 'BAD_REQUEST', message: 'Invalid input' })
      });

      await expect(client.getUser('123')).rejects.toThrow();
      expect(mockFetch).toHaveBeenCalledTimes(1); // No retry
    });

    it('should throw after max retries exceeded', async () => {
      mockFetch.mockResolvedValue({
        ok: false,
        status: 500,
        json: async () => ({ code: 'INTERNAL_ERROR' })
      });

      await expect(client.getUser('123')).rejects.toThrow();
      expect(mockFetch).toHaveBeenCalledTimes(4); // Initial + 3 retries
    });

    it('should use exponential backoff', async () => {
      const delays: number[] = [];
      vi.spyOn(global, 'setTimeout').mockImplementation(((fn: any, delay: number) => {
        delays.push(delay);
        fn();
        return 0 as any;
      }) as any);

      mockFetch.mockResolvedValue({
        ok: false,
        status: 500,
        json: async () => ({})
      });

      await expect(client.getUser('123')).rejects.toThrow();

      // Expect delays to increase: ~1s, ~2s, ~4s (with jitter)
      expect(delays[0]).toBeGreaterThanOrEqual(900);
      expect(delays[0]).toBeLessThan(1200);
      expect(delays[1]).toBeGreaterThanOrEqual(1900);
      expect(delays[1]).toBeLessThan(2200);
      expect(delays[2]).toBeGreaterThanOrEqual(3900);
      expect(delays[2]).toBeLessThan(4200);
    });
  });

  describe('Timeout Handling', () => {
    it('should timeout long-running requests', async () => {
      mockFetch.mockImplementation(() =>
        new Promise(resolve => setTimeout(() => resolve({ ok: true }), 10000))
      );

      client = new APIClient({
        baseUrl: 'https://api.example.com',
        apiKey: 'test-key',
        timeout: 100 // 100ms timeout
      });

      await expect(client.getUser('123'))
        .rejects.toThrow('Request timeout');
    });
  });

  describe('Authentication', () => {
    it('should include API key in headers', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({})
      });

      await client.getUser('123');

      expect(mockFetch).toHaveBeenCalledWith(
        expect.any(String),
        expect.objectContaining({
          headers: expect.objectContaining({
            'X-API-Key': 'test-key'
          })
        })
      );
    });

    it('should not log API key', () => {
      const logSpy = vi.spyOn(console, 'log');

      client.getUser('123').catch(() => {});

      const logCalls = logSpy.mock.calls.flat().join(' ');
      expect(logCalls).not.toContain('test-key');
    });
  });
});
```

### 2. Integration Tests (Real HTTP)
Test against actual API (or mock server) to verify end-to-end behavior.

**Setup**:
```typescript
// integration.test.ts
import { describe, it, expect, beforeAll, afterAll } from 'vitest';
import { setupServer } from 'msw/node';
import { http, HttpResponse } from 'msw';
import { APIClient } from '../client';

// Mock Service Worker for integration tests
const server = setupServer(
  http.get('https://api.example.com/users/:id', ({ params }) => {
    if (params.id === '123') {
      return HttpResponse.json({ id: '123', name: 'Test User' });
    }
    return new HttpResponse(null, { status: 404 });
  }),

  http.post('https://api.example.com/users', async ({ request }) => {
    const body = await request.json();
    return HttpResponse.json(
      { id: 'new-id', ...body },
      { status: 201 }
    );
  }),

  http.get('https://api.example.com/flaky', () => {
    // Simulate flaky endpoint (500 -> 200)
    if (Math.random() > 0.5) {
      return new HttpResponse(null, { status: 500 });
    }
    return HttpResponse.json({ status: 'ok' });
  })
);

beforeAll(() => server.listen());
afterAll(() => server.close());

describe('APIClient Integration Tests', () => {
  const client = new APIClient({
    baseUrl: 'https://api.example.com',
    apiKey: process.env.TEST_API_KEY || 'test-key'
  });

  it('should fetch user by ID', async () => {
    const user = await client.getUser('123');
    expect(user).toEqual({ id: '123', name: 'Test User' });
  });

  it('should create new user', async () => {
    const newUser = await client.createUser({
      name: 'John Doe',
      email: 'john@example.com'
    });

    expect(newUser).toHaveProperty('id');
    expect(newUser.name).toBe('John Doe');
  });

  it('should handle 404 gracefully', async () => {
    await expect(client.getUser('nonexistent'))
      .rejects.toThrow('User not found');
  });

  it('should retry flaky endpoints', async () => {
    // May need multiple attempts due to simulated flakiness
    const result = await client.get('/flaky');
    expect(result).toEqual({ status: 'ok' });
  });
});
```

### 3. Error Scenario Tests
Comprehensive error coverage:

```typescript
describe('Error Scenarios', () => {
  it('should handle malformed JSON response', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => {
        throw new SyntaxError('Unexpected token');
      }
    });

    await expect(client.getUser('123'))
      .rejects.toThrow('Invalid JSON response');
  });

  it('should handle empty response body', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: true,
      status: 204,
      json: async () => null
    });

    const result = await client.deleteUser('123');
    expect(result).toBeNull();
  });

  it('should handle network timeout', async () => {
    mockFetch.mockImplementation(() =>
      new Promise((_, reject) =>
        setTimeout(() => reject(new Error('ETIMEDOUT')), 100)
      )
    );

    await expect(client.getUser('123'))
      .rejects.toThrow(NetworkError);
  });
});
```

### 4. Circuit Breaker Tests (if implemented)

```typescript
describe('Circuit Breaker', () => {
  it('should open circuit after threshold failures', async () => {
    mockFetch.mockResolvedValue({
      ok: false,
      status: 500,
      json: async () => ({})
    });

    // Trigger failures to open circuit
    for (let i = 0; i < 5; i++) {
      await client.getUser('123').catch(() => {});
    }

    // Next request should fail immediately
    const start = Date.now();
    await expect(client.getUser('123')).rejects.toThrow('Circuit breaker OPEN');
    const duration = Date.now() - start;

    expect(duration).toBeLessThan(100); // Should fail fast
  });

  it('should transition to half-open after timeout', async () => {
    // Open circuit
    mockFetch.mockResolvedValue({ ok: false, status: 500 });
    for (let i = 0; i < 5; i++) {
      await client.getUser('123').catch(() => {});
    }

    // Wait for timeout
    await new Promise(resolve => setTimeout(resolve, 60000));

    // Should attempt request in half-open state
    mockFetch.mockResolvedValueOnce({ ok: true, status: 200, json: async () => ({}) });
    await client.getUser('123');

    // Verify circuit is closed
    expect(client['circuitBreaker'].getState()).toBe('CLOSED');
  });
});
```

## Test File Structure

Generate tests in this structure:
```
src/clients/{client-name}/__tests__/
  client.test.ts           # Unit tests (mocked)
  integration.test.ts      # Integration tests (MSW or real API)
  errors.test.ts           # Error handling tests
  retry.test.ts            # Retry logic tests
  auth.test.ts             # Authentication tests
  circuit-breaker.test.ts  # Circuit breaker tests (if applicable)
```

## Testing Tools

Install necessary dependencies:
```bash
# Test framework
npm install -D vitest @vitest/ui

# Mocking
npm install -D msw

# Test utilities
npm install -D @testing-library/jest-dom
```

## Coverage Requirements

Aim for:
- **Line coverage**: > 90%
- **Branch coverage**: > 85%
- **Function coverage**: 100%

Critical paths requiring 100% coverage:
- Error handling
- Retry logic
- Authentication
- Configuration validation

## Execution

Use Task tool with subagent_type='api-client-agent':

```
Generate comprehensive tests for the API client at {CLIENT_PATH}.

Test Requirements:
1. Unit tests (mocked HTTP):
   - Configuration validation
   - Successful requests for all endpoints
   - Error handling (4xx, 5xx, network, timeout)
   - Retry logic with exponential backoff
   - Authentication header injection
   - Request/response transformation

2. Integration tests (MSW or real API):
   - End-to-end flows for each endpoint
   - Real retry behavior on flaky endpoints
   - Rate limit handling

3. Error scenario tests:
   - Malformed responses
   - Network failures
   - Timeouts
   - Invalid configuration

4. Circuit breaker tests (if implemented):
   - Circuit opening on failures
   - Half-open transition
   - Circuit closing on success

5. Coverage requirements:
   - Line: >90%, Branch: >85%, Function: 100%

Use {TEST_FRAMEWORK} as the test framework.
Follow patterns from api-client.test skill.
Reference .claude/agents/api-client-agent.md for test best practices.
```

## Output

Report:
1. ✅ Test files generated
2. 📊 Coverage summary (lines, branches, functions)
3. 🧪 Test scenarios covered:
   - {N} unit tests
   - {N} integration tests
   - {N} error scenarios
4. 🚀 Run commands:
   - `npm test` - Run all tests
   - `npm run test:coverage` - Generate coverage report
   - `npm run test:watch` - Watch mode
5. ⚠️ Gaps (if any):
   - Uncovered edge cases
   - Missing integration tests

Create PHR:
- Stage: misc or feature-specific
- Title: "Generate Tests for {CLIENT_NAME}"
- Tests: List all test files created
