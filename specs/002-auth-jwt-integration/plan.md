# NextAuth JWT Integration Implementation Plan

## Technical Context

This plan implements the NextAuth JWT integration for an existing Next.js + FastAPI application. The system currently has no authentication, and all endpoints are publicly accessible. The target architecture adds JWT-based authentication using NextAuth on the frontend and FastAPI JWT verification on the backend.

**Current System State:**
- Frontend: Next.js (App Router) with TypeScript, existing UI components, and Axios-based service layer
- Backend: FastAPI with PostgreSQL (Neon) and SQLModel ORM, existing task management API
- No current authentication: All endpoints are publicly accessible

**Target System State:**
- Frontend: Next.js with NextAuth integration, JWT storage, and Axios interceptors
- Backend: FastAPI with JWT verification middleware/dependency, user-based data filtering
- Shared secret: NEXTAUTH_SECRET environment variable for JWT signing/validation

**Known Unknowns:** None at this time - all requirements are clearly specified in the feature specification.

## Constitution Check

Based on the project constitution, this implementation must:
- ✅ Use Next.js 16+ with App Router
- ✅ Use Python FastAPI for backend
- ✅ Use SQLModel ORM for database interactions
- ✅ Use Neon Serverless PostgreSQL
- ✅ Implement NextAuth JWT-based authentication
- ✅ Ensure all endpoints require valid JWT tokens
- ✅ Enforce task ownership and user isolation
- ✅ Use NEXTAUTH_SECRET via environment variable
- ✅ Follow the 6 immutable API endpoints as defined
- ✅ Validate user_id in path matches authenticated user

All requirements from the constitution are satisfied by this implementation plan.

## Gates

**Gate 1: Security Requirements** ✅ PASSED
- JWT-based authentication will be implemented as required
- All endpoints will require valid JWT tokens
- User isolation will be enforced through JWT user_id extraction

**Gate 2: Tech Stack Compliance** ✅ PASSED
- Using Better Auth for frontend authentication
- Using FastAPI for backend JWT verification
- Maintaining SQLModel ORM and Neon PostgreSQL
- Keeping Next.js App Router

**Gate 3: API Contract Compliance** ✅ PASSED
- The 6 immutable API endpoints will remain unchanged
- Only JWT authentication layer will be added
- User_id validation will be enhanced to use JWT instead of URL parameter

**Gate 4: Architecture Alignment** ✅ PASSED
- Following proper separation of concerns
- Maintaining existing architecture patterns
- Adding authentication as a security layer without changing business logic

## Phase 0: Research & Discovery

### research.md

#### Decision: NextAuth JWT Implementation
**Rationale:** NextAuth provides JWT support that can be configured to issue tokens with the required payload (user_id, email, exp, iat) and proper HS256 signing. This aligns with the requirement to use a standard authentication library while meeting JWT specifications.

**Alternatives considered:**
- Custom JWT implementation: Would require more work and potentially introduce security vulnerabilities
- Different auth provider: Would require different integration approach

#### Decision: FastAPI JWT Dependency Approach
**Rationale:** FastAPI's dependency injection system is ideal for JWT verification. We'll create a dependency that extracts and validates the JWT, returning the authenticated user_id for use in route handlers. This provides clean separation and reusability.

**Alternatives considered:**
- Middleware approach: Would work but dependencies provide better integration with FastAPI's type system
- Manual verification in each route: Would lead to code duplication

#### Decision: Axios Interceptor for Token Attachment
**Rationale:** Axios interceptors are the standard way to automatically add headers to requests. This will automatically attach the JWT to all API requests without modifying existing API method signatures.

**Alternatives considered:**
- Manually adding headers to each request: Would require changing all existing API calls
- Custom wrapper functions: Would also require changing existing API calls

#### Decision: Shared Secret Configuration
**Rationale:** Using BETTER_AUTH_SECRET environment variable on both frontend and backend ensures the same secret is used for signing and verification. This satisfies the security requirement for shared secrets.

**Alternatives considered:**
- Different secrets per environment: Already planned per requirements
- Hardcoded secrets: Prohibited by security requirements

## Phase 1: Design & Contracts

### data-model.md

#### User Entity
- **Fields:**
  - `id`: string (unique identifier from Better Auth)
  - `email`: string (user's email address)
  - `created_at`: timestamp
  - `updated_at`: timestamp

#### Task Entity (unchanged from existing)
- **Fields:**
  - `id`: integer (primary key)
  - `title`: string
  - `description`: string (optional)
  - `completed`: boolean
  - `user_id`: string (foreign key to User.id)
  - `created_at`: timestamp
  - `updated_at`: timestamp
- **Relationships:**
  - Belongs to one User
- **Validation:**
  - Title is required
  - User_id must match authenticated user

### API Contracts

Based on the constitution, these are the 6 immutable endpoints that will be enhanced with JWT authentication:

#### GET /api/{user_id}/tasks
- **Request:**
  - Headers: `Authorization: Bearer {JWT_TOKEN}`
  - Parameters: `user_id` (still present for API compatibility, but JWT user_id will be used for authorization)
- **Response:**
  - 200: Array of tasks belonging to authenticated user
  - 401: Unauthorized if JWT is invalid/missing
- **Changes from current:** JWT authentication added, data filtered by JWT user_id instead of URL user_id

#### POST /api/{user_id}/tasks
- **Request:**
  - Headers: `Authorization: Bearer {JWT_TOKEN}`
  - Parameters: `user_id` (still present for API compatibility, but JWT user_id will be used for authorization)
  - Body: `{ "title": string, "description": string }`
- **Response:**
  - 201: Created task object with user_id set to JWT user_id
  - 401: Unauthorized if JWT is invalid/missing
- **Changes from current:** JWT authentication added, user_id from JWT used instead of URL

#### GET /api/{user_id}/tasks/{id}
- **Request:**
  - Headers: `Authorization: Bearer {JWT_TOKEN}`
  - Parameters: `user_id` (for API compatibility), `id` (task id)
- **Response:**
  - 200: Task object if it belongs to authenticated user
  - 401: Unauthorized if JWT is invalid/missing
  - 404: Not found if task doesn't exist or doesn't belong to user
- **Changes from current:** JWT authentication added, ownership validation added

#### PUT /api/{user_id}/tasks/{id}
- **Request:**
  - Headers: `Authorization: Bearer {JWT_TOKEN}`
  - Parameters: `user_id` (for API compatibility), `id` (task id)
  - Body: `{ "title": string, "description": string, "completed": boolean }`
- **Response:**
  - 200: Updated task object if it belongs to authenticated user
  - 401: Unauthorized if JWT is invalid/missing
  - 404: Not found if task doesn't exist or doesn't belong to user
- **Changes from current:** JWT authentication added, ownership validation added

#### DELETE /api/{user_id}/tasks/{id}
- **Request:**
  - Headers: `Authorization: Bearer {JWT_TOKEN}`
  - Parameters: `user_id` (for API compatibility), `id` (task id)
- **Response:**
  - 204: Success if task belonged to authenticated user
  - 401: Unauthorized if JWT is invalid/missing
  - 404: Not found if task doesn't exist or doesn't belong to user
- **Changes from current:** JWT authentication added, ownership validation added

#### PATCH /api/{user_id}/tasks/{id}/complete
- **Request:**
  - Headers: `Authorization: Bearer {JWT_TOKEN}`
  - Parameters: `user_id` (for API compatibility), `id` (task id)
  - Body: `{ "completed": boolean }`
- **Response:**
  - 200: Updated task object if it belongs to authenticated user
  - 401: Unauthorized if JWT is invalid/missing
  - 404: Not found if task doesn't exist or doesn't belong to user
- **Changes from current:** JWT authentication added, ownership validation added

### quickstart.md

# Quick Start Guide: Better Auth JWT Integration

## Prerequisites
- Node.js 18+ for frontend
- Python 3.11+ for backend
- PostgreSQL (Neon) database
- Better Auth compatible environment

## Setup Instructions

### 1. Environment Variables
Create environment files with the shared secret:

**Frontend (.env.local):**
```env
NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:3000
BETTER_AUTH_SECRET=your-super-secret-key-here-that-is-at-least-32-characters-long
```

**Backend (.env):**
```env
BETTER_AUTH_SECRET=your-super-secret-key-here-that-is-at-least-32-characters-long
DATABASE_URL=your-neon-postgres-url
```

### 2. Install Dependencies

**Frontend:**
```bash
npm install @better-auth/react @better-auth/client
```

**Backend:**
```bash
pip install python-jose[cryptography] python-multipart
```

### 3. Run the Applications

**Backend:**
```bash
cd backend
uvicorn src.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm run dev
```

## Key Features
- JWT tokens issued with 7-day expiration
- Automatic token attachment to API requests
- User isolation for task data
- Secure authentication flow

## Testing Authentication
1. Visit `/signup` to create an account
2. Visit `/login` to sign in
3. Access protected routes that require authentication

## Post-Design Constitution Check

After implementing the design, we confirm that all constitutional requirements are met:

✅ **API Contract Compliance**: All 6 immutable endpoints remain unchanged in their structure while gaining JWT authentication
✅ **Authentication Requirements**: JWT-based authentication implemented using Better Auth as required
✅ **Multi-User Isolation**: User data isolation maintained through JWT user_id extraction and validation
✅ **Tech Stack Compliance**: Using mandated technologies (Next.js, FastAPI, SQLModel, Neon PostgreSQL)
✅ **Data Ownership**: All database operations now validate user ownership using JWT user_id
✅ **Security Requirements**: Proper authentication on all endpoints, secure secret management