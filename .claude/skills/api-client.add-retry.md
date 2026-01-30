---
description: Add retry logic, exponential backoff, circuit breaker, and resilience patterns to an API client
handoffs:
  - label: Review Implementation
    agent: api-client.review
    prompt: Review retry and resilience implementation
  - label: Add Tests
    agent: api-client.test
    prompt: Add tests for retry scenarios
---

## User Input

```text
$ARGUMENTS
```

Parse arguments to extract:
- API client path
- Retry strategy (exponential-backoff, fixed-delay, fibonacci)
- Max retry attempts
- Circuit breaker threshold (optional)

If missing, use defaults:
- Strategy: exponential backoff with jitter
- Max retries: 3
- Base delay: 1000ms
- Circuit breaker: After 5 consecutive failures

## Task

Launch the api-client-agent to implement production-grade retry and resilience patterns.

## Resilience Patterns

### 1. Exponential Backoff with Jitter
**Purpose**: Prevent thundering herd, gradually back off on failures
**When to use**: Default for all API clients
**Implementation**:
```typescript
interface RetryConfig {
  maxRetries: number;        // Default: 3
  baseDelayMs: number;       // Default: 1000
  maxDelayMs: number;        // Default: 32000
  jitterMs: number;          // Default: 100
  retryableErrors: Set<string>; // Network errors, 5xx, 429
}

async function delay(ms: number): Promise<void> {
  return new Promise(resolve => setTimeout(resolve, ms));
}

function calculateBackoff(attempt: number, config: RetryConfig): number {
  // Exponential: 1s, 2s, 4s, 8s, 16s, 32s
  const exponentialDelay = Math.min(
    config.baseDelayMs * Math.pow(2, attempt),
    config.maxDelayMs
  );

  // Add jitter to prevent synchronized retries
  const jitter = Math.random() * config.jitterMs;

  return exponentialDelay + jitter;
}

async function retryWithBackoff<T>(
  fn: () => Promise<T>,
  config: RetryConfig,
  attempt = 0
): Promise<T> {
  try {
    return await fn();
  } catch (error) {
    const isRetryable = shouldRetry(error, config);
    const hasRetriesLeft = attempt < config.maxRetries;

    if (isRetryable && hasRetriesLeft) {
      const delayMs = calculateBackoff(attempt, config);
      logger.warn(`Retry attempt ${attempt + 1}/${config.maxRetries} after ${delayMs}ms`, {
        error: error.message,
        attempt,
        delayMs
      });

      await delay(delayMs);
      return retryWithBackoff(fn, config, attempt + 1);
    }

    throw error;
  }
}

function shouldRetry(error: any, config: RetryConfig): boolean {
  // Retry network errors
  if (error.code === 'ECONNREFUSED' || error.code === 'ETIMEDOUT') {
    return true;
  }

  // Retry 5xx errors
  if (error.status >= 500 && error.status < 600) {
    return true;
  }

  // Retry 429 (rate limit) if Retry-After header is reasonable
  if (error.status === 429) {
    return true;
  }

  // Do NOT retry 4xx errors (except 429)
  if (error.status >= 400 && error.status < 500) {
    return false;
  }

  return false;
}
```

### 2. Circuit Breaker Pattern
**Purpose**: Prevent cascading failures, fail fast when dependency is down
**When to use**: Critical external dependencies
**Implementation**:
```typescript
enum CircuitState {
  CLOSED = 'CLOSED',     // Normal operation
  OPEN = 'OPEN',         // Failing, reject immediately
  HALF_OPEN = 'HALF_OPEN' // Testing if recovered
}

interface CircuitBreakerConfig {
  failureThreshold: number;      // Open after N failures (default: 5)
  successThreshold: number;      // Close after N successes in half-open (default: 2)
  timeoutMs: number;             // Try half-open after timeout (default: 60000)
}

class CircuitBreaker {
  private state: CircuitState = CircuitState.CLOSED;
  private failureCount = 0;
  private successCount = 0;
  private nextAttempt: Date = new Date();

  constructor(private config: CircuitBreakerConfig) {}

  async execute<T>(fn: () => Promise<T>): Promise<T> {
    if (this.state === CircuitState.OPEN) {
      if (new Date() < this.nextAttempt) {
        throw new Error('Circuit breaker OPEN - dependency unavailable');
      }
      this.state = CircuitState.HALF_OPEN;
      this.successCount = 0;
    }

    try {
      const result = await fn();
      this.onSuccess();
      return result;
    } catch (error) {
      this.onFailure();
      throw error;
    }
  }

  private onSuccess(): void {
    this.failureCount = 0;

    if (this.state === CircuitState.HALF_OPEN) {
      this.successCount++;
      if (this.successCount >= this.config.successThreshold) {
        this.state = CircuitState.CLOSED;
        logger.info('Circuit breaker CLOSED - dependency recovered');
      }
    }
  }

  private onFailure(): void {
    this.failureCount++;
    this.successCount = 0;

    if (this.failureCount >= this.config.failureThreshold) {
      this.state = CircuitState.OPEN;
      this.nextAttempt = new Date(Date.now() + this.config.timeoutMs);
      logger.error('Circuit breaker OPEN - dependency failing', {
        failureCount: this.failureCount,
        retryAfter: this.nextAttempt
      });
    }
  }

  getState(): CircuitState {
    return this.state;
  }
}
```

### 3. Rate Limit Handling (429)
**Purpose**: Respect API rate limits, avoid bans
**Implementation**:
```typescript
async function handleRateLimit(response: Response): Promise<void> {
  if (response.status !== 429) return;

  const retryAfter = response.headers.get('Retry-After');

  if (retryAfter) {
    // Retry-After can be seconds or HTTP date
    const delayMs = isNaN(Number(retryAfter))
      ? new Date(retryAfter).getTime() - Date.now()
      : Number(retryAfter) * 1000;

    // Cap at reasonable limit (e.g., 5 minutes)
    const cappedDelay = Math.min(delayMs, 5 * 60 * 1000);

    logger.warn(`Rate limited, waiting ${cappedDelay}ms`, {
      retryAfter,
      cappedDelay
    });

    await delay(cappedDelay);
  } else {
    // Default backoff if no Retry-After header
    await delay(60000); // 1 minute
  }
}
```

### 4. Timeout Handling
**Purpose**: Prevent hanging requests, fail fast
**Implementation**:
```typescript
async function withTimeout<T>(
  promise: Promise<T>,
  timeoutMs: number,
  errorMessage = 'Request timeout'
): Promise<T> {
  let timeoutHandle: NodeJS.Timeout;

  const timeoutPromise = new Promise<never>((_, reject) => {
    timeoutHandle = setTimeout(() => {
      reject(new Error(errorMessage));
    }, timeoutMs);
  });

  try {
    return await Promise.race([promise, timeoutPromise]);
  } finally {
    clearTimeout(timeoutHandle);
  }
}

// Usage in client
async request<T>(method: string, endpoint: string): Promise<T> {
  const fetchPromise = fetch(url, options);
  return withTimeout(fetchPromise, this.config.timeout, 'API request timeout');
}
```

## Complete Integration Example

```typescript
export class ResilientAPIClient {
  private retryConfig: RetryConfig;
  private circuitBreaker: CircuitBreaker;

  constructor(config: APIClientConfig) {
    this.retryConfig = {
      maxRetries: config.maxRetries ?? 3,
      baseDelayMs: config.baseDelayMs ?? 1000,
      maxDelayMs: config.maxDelayMs ?? 32000,
      jitterMs: config.jitterMs ?? 100,
      retryableErrors: new Set(['ECONNREFUSED', 'ETIMEDOUT', 'ENOTFOUND'])
    };

    this.circuitBreaker = new CircuitBreaker({
      failureThreshold: config.circuitBreakerThreshold ?? 5,
      successThreshold: 2,
      timeoutMs: 60000
    });
  }

  async request<T>(method: string, endpoint: string, data?: any): Promise<T> {
    const makeRequest = async () => {
      const response = await withTimeout(
        fetch(this.buildUrl(endpoint), {
          method,
          headers: await this.getHeaders(),
          body: data ? JSON.stringify(data) : undefined
        }),
        this.config.timeout
      );

      if (response.status === 429) {
        await handleRateLimit(response);
        throw new RateLimitError('Rate limit exceeded');
      }

      if (!response.ok) {
        throw await this.createError(response);
      }

      return response.json();
    };

    // Apply circuit breaker -> retry with backoff
    return this.circuitBreaker.execute(() =>
      retryWithBackoff(makeRequest, this.retryConfig)
    );
  }
}
```

## Testing Requirements

Add tests for:
1. **Retry scenarios**:
   - Network timeout triggers retry
   - 500 error triggers retry
   - 429 triggers retry with delay
   - 400 error does NOT trigger retry
   - Max retries exceeded throws error
   - Successful retry after failure

2. **Exponential backoff**:
   - Delay increases: 1s, 2s, 4s
   - Jitter is applied
   - Max delay cap respected

3. **Circuit breaker**:
   - Opens after N failures
   - Rejects immediately when open
   - Transitions to half-open after timeout
   - Closes after N successes in half-open
   - Returns to open if half-open fails

4. **Timeout**:
   - Request times out after configured duration
   - Timeout error is properly typed
   - Cleanup happens after timeout

## Execution

Use Task tool with subagent_type='api-client-agent':

```
Add resilience patterns to the API client at {CLIENT_PATH}:

1. Implement exponential backoff with jitter (max {MAX_RETRIES} retries)
2. Add circuit breaker pattern (threshold: {THRESHOLD} failures)
3. Handle rate limiting (429) with Retry-After header
4. Add request timeout with configurable duration
5. Define retryable vs non-retryable errors
6. Add comprehensive logging for retry attempts
7. Write tests for all resilience scenarios
8. Document configuration options

Follow patterns from api-client.add-retry skill.
Reference .claude/agents/api-client-agent.md for best practices.
```

## Output

Report:
1. ✅ Resilience patterns implemented
2. 🔄 Retry configuration options
3. 🛡️ Circuit breaker thresholds
4. 🧪 Test coverage summary
5. 📊 Observability hooks added
6. ⚙️ Configuration example

Create PHR:
- Stage: misc or feature-specific
- Title: "Add Resilience to {CLIENT_NAME}"
