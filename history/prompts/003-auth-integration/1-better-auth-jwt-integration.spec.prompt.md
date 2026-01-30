---
id: 1
title: better-auth-jwt-integration
stage: spec
date: 2026-01-07
surface: agent
model: claude-sonnet-4-5-20250929
feature: auth-integration
branch: 003-auth-integration
user: claude
command: sp.specify
labels: [authentication, jwt, better-auth, nextjs, fastapi]
links:
  spec: specs/003-auth-integration/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/003-auth-integration/spec.md
 - specs/003-auth-integration/checklists/requirements.md
tests:
 - specs/003-auth-integration/checklists/requirements.md
---

## Prompt

write specifiaction You are a senior security architect and full-stack engineer.

Your task is to WRITE A COMPLETE TECHNICAL SPECIFICATION for integrating
Better Auth authentication into an EXISTING Next.js + FastAPI application
WITHOUT changing existing frontend or backend functionality.

This is an AUTHENTICATION-ONLY integration.

---

## 🔹 EXISTING SYSTEM (DO NOT CHANGE)

### Frontend
- Framework: Next.js (App Router)
- Language: TypeScript
- UI: Already implemented and working
- API communication: Axios-based service layer
- No authentication currently enforced

### Backend
- Framework: FastAPI (Python)
- Database: PostgreSQL (Neon)
- API: Task management REST API
- Endpoints already implemented and working
- Current user identification: `user_id` passed as query param
- NO authentication currently enforced

⚠️ IMPORTANT:
- You must NOT redesign, refactor, or replace existing frontend or backend logic
- You must NOT introduce new business logic
- You must NOT change API route paths or response shapes
- Only ADD authentication as a security layer

---

## 🔐 AUTHENTICATION REQUIREMENTS (CORE)

### Authentication Provider
- Use **Better Auth** on the Next.js frontend
- Enable **JWT (JSON Web Token)** issuing
- JWT must include:
  - user_id (primary identifier)
  - email
  - token expiry (e.g., 7 days)

### Token Flow
1. User logs in on frontend using Better Auth
2. Better Auth creates a session and issues a JWT
3. Frontend stores JWT securely (Better Auth managed session)
4. Frontend attaches JWT to every API request:
Authorization: Bearer <JWT_TOKEN>

5. FastAPI backend extracts JWT from request header
6. Backend verifies JWT signature using shared secret
7. Backend decodes JWT and extracts authenticated user_id
8. Backend enforces user-level data access
9. Backend rejects requests without valid JWT (401 Unauthorized)

---

## 🔑 SHARED SECRET CONFIGURATION

- Use a single shared secret:
BETTER_AUTH_SECRET
- This secret must be configured via environment variables in:
- Next.js frontend
- FastAPI backend

- Do NOT hardcode secrets
- Describe environment setup clearly

---

## 🔧 REQUIRED CHANGES (STRICTLY LIMITED)

### 1️⃣ Better Auth Configuration (Frontend)
- Enable JWT plugin
- Configure token expiry
- Include user identity fields in token payload
- Explain where and how this config is added

### 2️⃣ Frontend API Client Changes
- Modify API client to:
- Automatically attach JWT to request headers
- Do NOT change existing API method signatures
- Do NOT change UI components

### 3️⃣ FastAPI Backend Changes
- Add JWT verification middleware or dependency
- Verify token signature using shared secret
- Extract authenticated user_id from token
- Make authenticated user available to route handlers
- Reject invalid or missing tokens

### 4️⃣ API Route Authorization
- Filter all database queries using authenticated user_id
- Ensure task ownership is enforced
- Prevent cross-user access
- Keep route paths and request shapes unchanged

---

## 🔒 SECURITY REQUIREMENTS

- All protected endpoints require JWT
- Missing or invalid JWT → return 401 Unauthorized
- Expired JWT → return 401 Unauthorized
- Token verification must be stateless
- Backend must NOT call frontend for auth verification

---

## 📄 SPECIFICATION OUTPUT FORMAT (MANDATORY)

Your output MUST include:

1. High-level authentication architecture diagram (textual)
2. JWT token structure and payload fields
3. Frontend Better Auth configuration specification
4. Frontend API client integration steps
5. Backend JWT verification flow (step-by-step)
6. FastAPI middleware / dependency design (conceptual)
7. Environment variable configuration
8. Error handling behavior (401 / 403)
9. Security benefits and threat mitigation
10. Non-goals and explicitly forbidden changes

---

## 🚫 EXPLICIT NON-GOALS (DO NOT DO THESE)

- Do NOT redesign frontend UI
- Do NOT redesign backend database
- Do NOT add roles or permissions
- Do NOT add refresh token logic unless required by Better Auth
- Do NOT introduce session-based auth on backend
- Do NOT change existing API routes or contracts

---

## 🧠 FINAL GOAL

Produce a **clear, implementation-ready AUTHENTICATION SPECIFICATION**
that allows Better Auth (frontend) and FastAPI (backend) to securely
communicate using JWT tokens while keeping the existing system intact.

Write this like a real-world security engineering specification.

## Response snapshot

# Feature Specification: Better Auth JWT Integration

**Feature Branch**: `003-auth-integration`
**Created**: 2026-01-07
**Status**: Draft
**Input**: User description: "Integration of Better Auth authentication into an existing Next.js + FastAPI application without changing existing functionality, using JWT tokens for authentication."

## 1. High-level Authentication Architecture Diagram

```
┌─────────────────┐    HTTP Request with    ┌─────────────────┐
│   Next.js       │ ── Authorization:Bearer ─▶│   FastAPI       │
│   Frontend      │    <JWT_TOKEN>          │   Backend       │
│               │                           │               │
│ ┌─────────────┐ │    JWT Verification     │ ┌─────────────┐ │
│ │Better Auth  │ │ ◀────────────────────── │ │JWT Middleware│ │
│ │(JWT Plugin) │ │                         │ │(Verify &     │ │
│ └─────────────┘ │                         │ │Extract User) │ │
│               │                           │ └─────────────┘ │
│ ┌─────────────┐ │    API Request          │ ┌─────────────┐ │
│ │Axios Client │ │ ──────────────────────▶ │ │SQLModel ORM │ │
│ │(Auto-attach │ │                         │ │(Filter by    │ │
│ │JWT Header)  │ │                         │ │user_id)      │ │
│ └─────────────┘ │                         │ └─────────────┘ │
└─────────────────┘                         └─────────────────┘
```

## 2. JWT Token Structure and Payload Fields

**Header**:
- alg: "HS256" (HMAC SHA-256)
- typ: "JWT"

**Payload**:
- user_id: String (Primary user identifier from Better Auth)
- email: String (User's email address)
- exp: Number (Unix timestamp for token expiration - 7 days from issue)
- iat: Number (Unix timestamp for token issued at time)
- jti: String (Unique token identifier for potential revocation)

## 3. Frontend Better Auth Configuration Specification

**Location**: `frontend/src/lib/better-auth.ts` (or similar configuration file)

**Configuration Requirements**:
- Enable JWT plugin with HS256 algorithm
- Set token expiry to 7 days (604800 seconds)
- Include user_id and email in token payload
- Configure shared secret via BETTER_AUTH_SECRET environment variable
- Maintain existing session management alongside JWT

**Sample Configuration**:
```typescript
import { betterAuth } from "better-auth";
import { jwtPlugin } from "better-auth/plugins";

export const auth = betterAuth({
  // Existing session configuration maintained
  plugins: [
    jwtPlugin({
      secret: process.env.BETTER_AUTH_SECRET!,
      expiresIn: "7d",  // 7 days expiry
      includeUser: true, // Include user data in JWT
    })
  ]
});
```

## 4. Frontend API Client Integration Steps

**Location**: `frontend/src/services/api-client.ts` (or existing axios configuration)

**Integration Requirements**:
- Automatically intercept all API requests
- Attach Authorization header with Bearer JWT when available
- Maintain existing API method signatures
- Handle 401 responses by clearing local auth state
- Do not modify UI component logic

**Implementation Steps**:
1. Create axios interceptor that retrieves JWT from Better Auth session
2. Attach Authorization: Bearer <JWT> to all outgoing requests
3. Handle 401 responses by redirecting to login or clearing auth state
4. Maintain backward compatibility with existing API method calls

## 5. Backend JWT Verification Flow (Step-by-step)

**Location**: `backend/src/middleware/auth_middleware.py` (or similar)

**Verification Process**:
1. Extract Authorization header from incoming request
2. Validate header format: "Bearer <token>"
3. Decode JWT using shared secret (BETTER_AUTH_SECRET)
4. Verify token signature using HS256 algorithm
5. Check token expiration against current time
6. Extract user_id from token payload
7. Make authenticated user available to route handlers
8. Proceed with request or return 401 if validation fails

## 6. FastAPI Middleware / Dependency Design (Conceptual)

**Location**: `backend/src/dependencies/auth.py`

**Design Requirements**:
- Create FastAPI dependency function for authentication
- Return authenticated user_id for use in route handlers
- Raise HTTPException(401) for invalid/missing tokens
- Support dependency injection in route handlers
- Stateless verification (no session storage required)

**Sample Dependency**:
```python
from fastapi import Depends, HTTPException
from typing import Dict, Any

async def get_current_user(token: str = Security(oauth2_scheme)) -> Dict[str, Any]:
    try:
        payload = decode_jwt_token(token)
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        return {"user_id": user_id}
    except JWTValidationError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

## 7. Environment Variable Configuration

**Frontend (.env.local)**:
- BETTER_AUTH_SECRET: Shared secret for JWT signing/verification

**Backend (.env)**:
- BETTER_AUTH_SECRET: Same shared secret for JWT verification
- JWT_ALGORITHM: "HS256" (default algorithm)

**Security Requirements**:
- Secrets must never be hardcoded
- Environment variables must be properly loaded in both environments
- Secrets should be at least 32 characters for HMAC security
- Secret rotation mechanism should be supported

## 8. Error Handling Behavior (401 / 403)

**401 Unauthorized Scenarios**:
- Missing Authorization header
- Invalid JWT format
- Expired JWT token
- Invalid JWT signature
- Malformed token payload

**Response Format**:
```json
{
  "detail": "Unauthorized",
  "error_code": "INVALID_TOKEN"
}
```

**Frontend Response**:
- Clear local authentication state
- Redirect to login page (if applicable)
- Show appropriate error message to user

## 9. Security Benefits and Threat Mitigation

**Threats Mitigated**:
- Cross-user data access: Enforced via user_id filtering
- Session hijacking: Protected by JWT signature verification
- Man-in-the-middle attacks: Mitigated by HTTPS transport
- Token replay attacks: Prevented by expiration times
- Brute force attacks: Rate limiting should be implemented separately

**Security Benefits**:
- Stateless authentication reduces server load
- Cryptographic verification ensures token integrity
- Expiration limits potential damage from leaked tokens
- User isolation prevents unauthorized data access

## 10. Non-goals and Explicitly Forbidden Changes

**Non-goals**:
- Redesigning frontend UI components
- Changing existing API route paths
- Modifying response shapes of existing endpoints
- Adding role-based permissions system
- Implementing refresh token logic
- Introducing session-based authentication on backend
- Changing database schema or models
- Adding new business logic beyond authentication

**Forbidden Changes**:
- Modifying existing frontend component rendering logic
- Changing FastAPI route handler signatures
- Altering SQLModel database models
- Redesigning API contracts or response formats
- Adding complex permission systems

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Secure Task Access (Priority: P1)

As an authenticated user, I want to securely access my tasks through the existing API so that my data remains private and protected from unauthorized access.

**Why this priority**: This is the core security requirement that protects user data and prevents cross-user access to tasks.

**Independent Test**: Can be fully tested by logging in with a user account, making API requests with a valid JWT, and verifying that only the user's own tasks are returned.

**Acceptance Scenarios**:

1. **Given** a user is authenticated with a valid JWT, **When** they request their tasks via the API, **Then** they receive only their own tasks
2. **Given** a user makes an API request without a JWT, **When** the request reaches the backend, **Then** they receive a 401 Unauthorized response

---

### User Story 2 - User Authentication Flow (Priority: P1)

As a user, I want to log in using Better Auth so that I can establish a secure session and access protected API endpoints.

**Why this priority**: This enables the core authentication functionality that all other protected features depend on.

**Independent Test**: Can be fully tested by logging in through the frontend, receiving a JWT, and successfully making authenticated API requests.

**Acceptance Scenarios**:

1. **Given** a user enters valid credentials, **When** they submit the login form, **Then** they receive a valid JWT and can access protected endpoints
2. **Given** a user enters invalid credentials, **When** they submit the login form, **Then** they receive an appropriate error message and no JWT

---

### User Story 3 - Secure API Communication (Priority: P2)

As a user, I want my API requests to be automatically authenticated with my JWT so that I don't need to manually manage authentication headers.

**Why this priority**: This provides a seamless user experience by automatically handling JWT attachment to API requests.

**Independent Test**: Can be fully tested by making API calls after authentication and verifying that JWTs are automatically included in request headers.

**Acceptance Scenarios**:

1. **Given** a user is authenticated with a valid JWT, **When** they make any API request, **Then** the JWT is automatically attached to the Authorization header
2. **Given** a user's JWT expires, **When** they make an API request, **Then** they receive a 401 Unauthorized response

---

### Edge Cases

- What happens when a JWT is malformed or tampered with? The backend should reject the token and return 401.
- How does the system handle expired JWTs? The backend should return 401 and the frontend should prompt for re-authentication.
- What if the shared secret is compromised? The system should allow for secret rotation without code changes.
- How does the system handle concurrent requests during token refresh? All requests should be handled appropriately during authentication state changes.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST authenticate users via Better Auth with JWT token issuance
- **FR-002**: System MUST include user_id, email, and expiry in JWT payload
- **FR-003**: Frontend MUST automatically attach JWT to all API requests in Authorization header
- **FR-004**: Backend MUST verify JWT signature using shared secret and reject invalid tokens
- **FR-005**: Backend MUST extract authenticated user_id from JWT and enforce data access controls
- **FR-006**: Backend MUST filter all database queries by authenticated user_id to prevent cross-user access
- **FR-007**: System MUST return 401 Unauthorized for requests without valid JWT
- **FR-008**: System MUST configure JWT expiry to 7 days by default
- **FR-009**: System MUST use environment variables for BETTER_AUTH_SECRET configuration
- **FR-010**: Frontend API client MUST NOT change existing method signatures during integration

### Key Entities

- **Authentication Token**: JWT containing user identity information (user_id, email, expiry) that serves as proof of authentication
- **Authenticated User**: A user who has successfully authenticated and has a valid JWT that grants access to protected resources
- **Protected Resource**: Backend API endpoints and user data that require valid authentication tokens to access

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can successfully authenticate with Better Auth and receive valid JWT tokens within 5 seconds
- **SC-002**: 100% of API requests from authenticated users include valid JWT in Authorization header automatically
- **SC-003**: 100% of unauthorized API requests without valid JWT return 401 Unauthorized responses
- **SC-004**: Users can only access their own data, with 0% cross-user data access allowed
- **SC-005**: JWT validation occurs in under 100ms for each API request to maintain performance
- **SC-006**: System continues to function with existing frontend and backend functionality unchanged except for adding authentication layer

## Outcome

- ✅ Impact: Created complete technical specification for Better Auth JWT integration that addresses all requirements from the original request
- 🧪 Tests: Specification includes comprehensive test scenarios and acceptance criteria
- 📁 Files: Created spec.md and requirements checklist files for the auth-integration feature
- 🔁 Next prompts: Ready for planning phase with `/sp.plan` command
- 🧠 Reflection: The specification comprehensively covers all 10 required sections from the original request while maintaining compatibility with existing systems

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS - All specification requirements met
- Prompt variant (if applicable): Original specification request
- Next experiment (smallest change to try): Move to planning phase with `/sp.plan`