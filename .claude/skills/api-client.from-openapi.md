---
description: Generate TypeScript types and API client from OpenAPI/Swagger specification
handoffs:
  - label: Review Generated Client
    agent: api-client.review
    prompt: Review the generated API client
  - label: Add Authentication
    agent: api-client.add-auth
    prompt: Add authentication to the generated client
---

## User Input

```text
$ARGUMENTS
```

Parse arguments to extract:
- Path to OpenAPI spec file (JSON or YAML)
- Or URL to OpenAPI spec
- Output directory (default: src/clients/generated)
- Client name (default: from spec title)

If missing, ask:
1. Where is the OpenAPI spec? (file path or URL)
2. What should the client be named?
3. Where should files be generated?

## Task

Generate a type-safe, production-ready API client from an OpenAPI specification.

## Implementation Strategy

### Step 1: Validate OpenAPI Spec

First, validate the OpenAPI specification:
```bash
# Install validator if needed
npm install -D @apidevtools/swagger-parser

# Validate spec
npx swagger-cli validate path/to/openapi.json
```

Check for:
- OpenAPI version (2.0, 3.0, 3.1)
- All referenced schemas are defined
- Required fields are present
- Response schemas are defined

### Step 2: Generate TypeScript Types

Use `openapi-typescript` for type generation:
```bash
npm install -D openapi-typescript

# Generate types
npx openapi-typescript path/to/openapi.yaml -o src/clients/generated/types.ts
```

This creates TypeScript interfaces for:
- All request bodies
- All response bodies
- All path parameters
- All query parameters
- All headers

**Generated types example**:
```typescript
// Auto-generated from OpenAPI spec
export interface paths {
  '/users/{userId}': {
    get: operations['getUser'];
    put: operations['updateUser'];
    delete: operations['deleteUser'];
  };
  '/users': {
    get: operations['listUsers'];
    post: operations['createUser'];
  };
}

export interface operations {
  getUser: {
    parameters: {
      path: { userId: string };
      query?: { include?: string };
    };
    responses: {
      200: { content: { 'application/json': components['schemas']['User'] } };
      404: { content: { 'application/json': components['schemas']['Error'] } };
    };
  };
  // ... other operations
}

export interface components {
  schemas: {
    User: {
      id: string;
      email: string;
      name: string;
      createdAt: string;
    };
    Error: {
      code: string;
      message: string;
    };
  };
}
```

### Step 3: Generate Client Implementation

Create a type-safe client wrapper using the generated types:

```typescript
import type { paths, components } from './types';

type User = components['schemas']['User'];
type Error = components['schemas']['Error'];

export class GeneratedAPIClient {
  constructor(private config: APIClientConfig) {}

  // Type-safe method for GET /users/{userId}
  async getUser(userId: string, options?: { include?: string }): Promise<User> {
    type Params = paths['/users/{userId}']['get']['parameters'];
    type Response = paths['/users/{userId}']['get']['responses'][200]['content']['application/json'];

    return this.request<Response>('GET', `/users/${userId}`, {
      query: options
    });
  }

  // Type-safe method for POST /users
  async createUser(data: Omit<User, 'id' | 'createdAt'>): Promise<User> {
    type RequestBody = paths['/users']['post']['requestBody']['content']['application/json'];
    type Response = paths['/users']['post']['responses'][201]['content']['application/json'];

    return this.request<Response>('POST', '/users', {
      body: data
    });
  }

  // Generic request method with retry, auth, etc.
  private async request<T>(
    method: string,
    endpoint: string,
    options?: { query?: any; body?: any }
  ): Promise<T> {
    // Implementation with retry, auth, logging...
  }
}
```

### Step 4: Auto-generate Client Methods

For large APIs, use a code generator to create all methods:

```typescript
// generator.ts - Run this to generate client methods
import fs from 'fs';
import type { paths } from './types';

function generateClient(spec: any): string {
  let code = `
import type { paths, components } from './types';

export class GeneratedAPIClient {
  constructor(private config: APIClientConfig) {}
`;

  // Iterate over all paths
  for (const [path, pathItem] of Object.entries(spec.paths)) {
    // Generate method for each operation
    for (const [method, operation] of Object.entries(pathItem)) {
      const methodName = operation.operationId || generateMethodName(method, path);
      const methodCode = generateMethod(methodName, method, path, operation);
      code += methodCode;
    }
  }

  code += `\n  private async request<T>(method: string, endpoint: string, options?: any): Promise<T> {
    // Implementation...
  }
}\n`;

  return code;
}

function generateMethodName(httpMethod: string, path: string): string {
  // GET /users/{id} -> getUser
  // POST /users -> createUser
  // PUT /users/{id} -> updateUser
  // DELETE /users/{id} -> deleteUser
  const pathParts = path.split('/').filter(Boolean);
  const resource = pathParts[pathParts.length - 1].replace(/[{}]/g, '');
  return `${httpMethod.toLowerCase()}${capitalize(resource)}`;
}

function generateMethod(name: string, method: string, path: string, operation: any): string {
  // Generate TypeScript method with proper types from operation schema
  // ...
}
```

### Step 5: Add Error Handling

Map OpenAPI error responses to custom error classes:

```typescript
// Extract error schemas from OpenAPI spec
type ErrorResponse = components['schemas']['Error'];

class APIErrorFromSpec extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
    public details?: any
  ) {
    super(message);
    this.name = 'APIError';
  }

  static fromResponse(response: Response, body: ErrorResponse): APIErrorFromSpec {
    return new APIErrorFromSpec(
      response.status,
      body.code,
      body.message,
      body.details
    );
  }
}
```

### Step 6: Add Runtime Validation (Optional)

Use `zod` or `io-ts` to validate responses match OpenAPI schema:

```bash
npm install zod

# Generate Zod schemas from OpenAPI
npx @asteasolutions/zod-to-openapi path/to/openapi.yaml
```

```typescript
import { z } from 'zod';

const UserSchema = z.object({
  id: z.string(),
  email: z.string().email(),
  name: z.string(),
  createdAt: z.string().datetime()
});

async getUser(userId: string): Promise<User> {
  const response = await this.request('GET', `/users/${userId}`);

  // Runtime validation
  const validated = UserSchema.parse(response);
  return validated;
}
```

## Tools to Use

1. **openapi-typescript**: Generate TypeScript types
   ```bash
   npm install -D openapi-typescript
   npx openapi-typescript spec.yaml -o types.ts
   ```

2. **openapi-typescript-codegen**: Generate full client (alternative)
   ```bash
   npm install -D openapi-typescript-codegen
   npx openapi-typescript-codegen --input spec.yaml --output ./client
   ```

3. **swagger-typescript-api**: Another client generator
   ```bash
   npm install -D swagger-typescript-api
   npx swagger-typescript-api -p spec.yaml -o ./client -n api-client.ts
   ```

## Recommended Approach

**For maximum control**: Use `openapi-typescript` for types, then hand-write client with api-client-agent patterns
**For quick generation**: Use `openapi-typescript-codegen`, then enhance with retry/auth/logging

## Execution

Use Task tool with subagent_type='api-client-agent':

```
Generate a TypeScript API client from OpenAPI spec at {SPEC_PATH}:

1. Validate the OpenAPI specification
2. Generate TypeScript types using openapi-typescript
3. Create client implementation with:
   - Type-safe methods for all operations
   - Error handling mapped to OpenAPI error schemas
   - Retry logic with exponential backoff
   - Authentication (extract from OpenAPI securitySchemes)
   - Request/response logging
   - Runtime validation (optional, if complex)
4. Generate client methods from operations:
   - Use operationId as method name
   - Extract path/query/body parameters from spec
   - Map response types correctly
5. Add tests for generated methods
6. Document usage with examples

Output to: {OUTPUT_DIR}
Client name: {CLIENT_NAME}

Reference:
- .claude/agents/api-client-agent.md for client patterns
- .claude/skills/api-client.from-openapi.md for generation strategy
```

## Output Structure

Generated files:
```
src/clients/{client-name}/
  types.ts                 # Generated from OpenAPI
  client.ts                # Hand-written client wrapper
  errors.ts                # Error classes mapped to OpenAPI errors
  config.ts                # Configuration interface
  index.ts                 # Public exports
  __tests__/
    client.test.ts         # Tests using OpenAPI examples
  README.md                # Usage documentation
```

## Output Report

Report:
1. ✅ Types generated from OpenAPI spec
2. 📝 {N} operations available
3. 🔐 Authentication method (from securitySchemes)
4. 🧪 Tests generated
5. 📚 Usage documentation
6. 🔄 Next steps:
   - Review with `/api-client.review`
   - Add authentication if not auto-detected
   - Customize error handling if needed

Create PHR:
- Stage: misc or feature-specific
- Title: "Generate {CLIENT_NAME} from OpenAPI"
- Files: All generated files
