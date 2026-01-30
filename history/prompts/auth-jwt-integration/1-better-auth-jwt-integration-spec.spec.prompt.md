---
id: 1
title: better-auth-jwt-integration-spec
stage: spec
date: 2026-01-08
surface: agent
model: claude-sonnet-4-5-20250929
feature: auth-jwt-integration
branch: 002-auth-jwt-integration
user: claude
command: sp.specify
labels: ["authentication", "jwt", "security", "better-auth", "specification"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - specs/002-auth-jwt-integration/spec.md
  - specs/002-auth-jwt-integration/checklists/requirements.md
tests: []
---

# PHR: better-auth-jwt-integration-spec

## Prompt Text

```
write specification for You are a senior security architect and full-stack engineer.

Your task is to WRITE A COMPLETE, IMPLEMENTATION-READY TECHNICAL SPECIFICATION
for integrating Better Auth authentication into an EXISTING Next.js + FastAPI
application using JWT tokens.

⚠️ THIS IS AN AUTHENTICATION-ONLY INTEGRATION.
⚠️ EXISTING FRONTEND AND BACKEND FUNCTIONALITY MUST REMAIN UNCHANGED.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔹 EXISTING SYSTEM (DO NOT CHANGE)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Frontend:
- Framework: Next.js (App Router)
- Language: TypeScript
- UI: Already implemented and working
- API communication: Axios-based service layer
- No authentication currently enforced

Backend:
- Framework: FastAPI (Python)
- Database: PostgreSQL (Neon)
- ORM: SQLModel
- API: Task management REST API
- Endpoints already implemented and working
- Current routes include user_id in path or query
- NO authentication currently enforced

🚫 STRICT RULES:
- Do NOT redesign UI (except auth pages)
- Do NOT change API routes or response shapes
- Do NOT change backend business logic
- Do NOT change database schema or models
- Do NOT introduce new permissions or roles
- Do NOT replace existing logic
- ONLY ADD an authentication security layer

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔐 AUTHENTICATION REQUIREMENTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Authentication Provider:
- Use Better Auth on the Next.js frontend
- Enable JWT (JSON Web Token) issuing

JWT Requirements:
- Algorithm: HS256
- Payload MUST include:
  - user_id (primary identifier)
  - email
  - exp (expiry – 7 days)
  - iat (issued at)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔄 TOKEN FLOW (MANDATORY)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. User signs up or logs in on frontend via Better Auth
2. Better Auth authenticates the user
3. Better Auth issues a signed JWT using a shared secret
4. JWT is stored and managed by Better Auth (frontend only)
5. Frontend attaches JWT to every API request:
   Authorization: Bearer <JWT_TOKEN>

6. FastAPI backend receives request
7. Backend extracts JWT from Authorization header
8. Backend verifies JWT signature using shared secret
9. Backend validates token expiry
10. Backend extracts authenticated user_id from JWT
11. Backend USES user_id FROM JWT for all data filtering
12. Backend RETURNS 401 if token is missing or invalid

⚠️ IMPORTANT:
- Backend MUST IGNORE any user_id coming from URL/query for authorization
- JWT user_id is the SINGLE source of truth
- API routes and shapes MUST remain unchanged

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔑 SHARED SECRET CONFIGURATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

- Use ONE shared secret:
  BETTER_AUTH_SECRET

- This secret MUST be configured via environment variables in:
  - Next.js frontend (.env.local)
  - FastAPI backend (.env)

Rules:
- Secret MUST NOT be hardcoded
- Minimum length: 32 characters
- Frontend and backend secrets MUST MATCH EXACTLY
- Different secrets per environment (dev/staging/prod)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔧 REQUIRED CHANGES (LIMITED)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1️⃣ Frontend – Better Auth Configuration
- Enable JWT plugin
- Configure 7-day expiry
- Include user_id and email in JWT payload
- Keep existing frontend logic intact
- Explain where configuration lives

2️⃣ Frontend – API Client
- Add Axios interceptor
- Automatically attach JWT to all requests
- Do NOT change existing API method signatures
- Do NOT change UI components

3️⃣ Backend – JWT Verification
- Add FastAPI dependency or middleware
- Verify JWT signature using BETTER_AUTH_SECRET
- Enforce HS256 algorithm
- Validate expiry (exp)
- Extract user_id from token
- Make authenticated user available to routes
- Reject invalid or missing tokens with 401

4️⃣ Backend – Authorization Enforcement
- Filter ALL database queries using JWT user_id
- Prevent cross-user access
- Keep routes and response formats unchanged

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚫 EXPLICIT NON-GOALS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

- Do NOT redesign frontend UI (except login/signup)
- Do NOT change API paths or schemas
- Do NOT modify backend DB models
- Do NOT add roles or permissions
- Do NOT add refresh token logic on backend
- Do NOT add session-based auth on backend
- Do NOT call frontend from backend for auth
- Do NOT introduce new business logic

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🖥 AUTHENTICATION UI (FRONTEND ONLY)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Pages:
- /login
- /signup

Design:
- Dark theme (pure black base)
- Cyan: primary actions
- Orange: secondary actions / hover
- Red: errors
- Modern, premium, minimal
- Responsive (mobile + desktop)

Behavior:
- On success → redirect to dashboard
- JWT handled internally by Better Auth
- On error → show inline message

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📄 SPEC OUTPUT MUST INCLUDE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. High-level authentication architecture diagram (text)
2. JWT structure and payload
3. Frontend Better Auth configuration
4. Frontend Axios JWT integration
5. Backend JWT verification flow (step-by-step)
6. FastAPI auth dependency design
7. Environment variable setup
8. Error handling (401 behavior)
9. Security benefits & threat mitigation
10. Non-goals and forbidden changes

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 FINAL GOAL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Produce a CLEAR, REAL-WORLD, SECURITY-CORRECT AUTHENTICATION SPECIFICATION
that allows Better Auth (frontend) and FastAPI (backend) to securely
communicate using JWT tokens WITHOUT changing the existing system.

Write this like a production-grade security engineering document.
```

## Response Text

Complete technical specification for Better Auth JWT integration, including:
- System architecture overview
- JWT specifications and token flow requirements
- Frontend implementation requirements (Better Auth config, API client integration, auth UI)
- Backend implementation requirements (JWT verification, authorization enforcement)
- Environment configuration requirements
- User scenarios for registration, login, API access, and session expiration
- Detailed functional requirements covering authentication, authorization, integration, and security aspects
- Non-functional requirements for performance, security, and compatibility
- Constraints, limitations, assumptions, risks, and mitigations
- Acceptance criteria for authentication flow, API protection, and integration quality