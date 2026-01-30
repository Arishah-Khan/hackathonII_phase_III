# NextAuth JWT Integration – Implementation Tasks

## Feature Overview
Integration of NextAuth authentication into an existing Next.js + FastAPI application using JWT tokens. This integration adds a stateless security layer **without modifying existing API routes, response formats, database schemas, or business logic**.

---

## Dependencies
- Next.js application with existing UI components
- FastAPI backend with SQLModel ORM and PostgreSQL
- Axios-based service layer for API communication
- Existing task management REST API

---

## Implementation Strategy
1. **MVP Scope**: Secure a single endpoint end-to-end using JWT
2. **Incremental Delivery**: Apply authentication to all endpoints iteratively
3. **Parallel Work**: Frontend and backend can progress independently after setup
4. **Testing**: Each user story must be independently verifiable

---

## Phase 1: Setup and Environment Configuration

- [X] **T001** Create frontend environment file with `BETTER_AUTH_SECRET` in `frontend/.env`
- [X] **T002** Create backend environment file with `BETTER_AUTH_SECRET` in `backend/.env`
- [X] **T003 [P]** Install Better Auth dependencies in frontend
  `npm install @better-auth/react @better-auth/client`
- [X] **T004 [P]** Install JWT verification dependencies in backend

  `pip install python-jose[cryptography] python-multipart`
- [X] **T005 [P]** Verify frontend TypeScript config supports auth modules
- [X] **T006 [P]** Update backend `pyproject.toml` with JWT dependencies

---

## Phase 2: Foundational Components

- [X] **T007** Create JWT utility module in `backend/src/utils/jwt.py` for token decoding & validation
- [X] **T008 [P]** Create FastAPI authentication dependency in `backend/src/dependencies/auth.py`
- [X] **T009 [P]** Enforce `user_id` filtering at **service/query layer** (no schema changes)
- [X] **T010 [P]** Create frontend auth helper for accessing Better Auth session
- [X] **T011 [P]** Create Axios interceptor setup in `frontend/src/lib/api.ts`

---

## Phase 3: [US1] User Registration and Authentication

### User Story Goal
Enable users to sign up and log in via NextAuth, receiving a JWT containing `user_id`, `email`, `exp`, and `iat`.

### Independent Test Criteria
- User can register at `/signup`
- User can log in at `/login`
- JWT is issued with correct claims

### Implementation Tasks

- [X] **T012 [P][US1]** Create signup page at `frontend/src/app/signup/page.tsx`
- [X] **T013 [P][US1]** Create login page at `frontend/src/app/login/page.tsx`
- [X] **T014 [US1]** Configure NextAuth with JWT plugin
- [X] **T015 [P][US1]** Create `useAuth` hook to read NextAuth session state
- [X] **T016 [US1]** Apply dark UI theme (black base, cyan primary, orange secondary, red errors)
- [X] **T017 [US1]** Redirect authenticated users to dashboard
- [X] **T018 [US1]** Show inline validation and auth error messages

---

## Phase 4: [US2] API Client Integration with JWT

### User Story Goal
Automatically attach JWT to all API requests without changing existing service signatures.

### Independent Test Criteria
- Authorization header added automatically
- No API method signature changes
- 401 handled gracefully

### Implementation Tasks

- [X] **T019 [US2]** Add Axios request interceptor to attach JWT
- [X] **T020 [P][US2]** Create centralized auth error handler
- [X] **T021 [US2]** Verify all existing API calls work unchanged
- [X] **T022 [US2]** Handle expired JWT by redirecting user to login
- [X] **T023 [US2]** Redirect to login on backend 401 responses

---

## Phase 5: [US3] Backend JWT Verification

### User Story Goal
Verify JWT tokens in FastAPI and extract `user_id` for authorization.

### Independent Test Criteria
- Missing/invalid JWT → 401
- Valid JWT → request proceeds

### Implementation Tasks

- [X] **T024 [US3]** Verify HS256 signature in JWT utility
- [X] **T025 [US3]** Validate JWT expiration (`exp`)
- [X] **T026 [US3]** Implement FastAPI dependency for authentication
- [X] **T027 [US3]** Standardize 401 Unauthorized responses
- [X] **T028 [US3]** Extract `user_id` from JWT payload
- [X] **T029 [US3]** Attach authenticated user context to request lifecycle

---

## Phase 6: [US4] Authorization Enforcement & Data Isolation

### User Story Goal
Ensure users can only access their own data using JWT-derived identity.

### Independent Test Criteria
- URL `user_id` manipulation has no effect
- Cross-user access impossible
- Routes unchanged

### Implementation Tasks

- [X] **T030 [US4]** Filter all queries using JWT `user_id`
- [X] **T031 [P][US4]** Ignore path `user_id` and internally use JWT `user_id`
- [X] **T032 [P][US4]** Enforce JWT `user_id` on task creation
- [X] **T033 [P][US4]** Validate task ownership on GET by ID
- [X] **T034 [P][US4]** Validate task ownership on UPDATE
- [X] **T035 [P][US4]** Validate task ownership on DELETE
- [X] **T036 [P][US4]** Validate task ownership on PATCH complete
- [X] **T037 [US4]** Centralize ownership checks in service layer
- [X] **T038 [US4]** Preserve all existing response formats

---

## Phase 7: [US5] Protected API Access & Session Handling

### User Story Goal
Provide a stable authenticated experience with JWT expiration awareness.

### Independent Test Criteria
- Authenticated users access APIs normally
- Expired JWT forces re-login
- No refresh tokens used

### Implementation Tasks

- [X] **T039 [US5]** Ensure all endpoints require authentication dependency
- [X] **T040 [US5]** Enforce 7-day JWT expiration consistently
- [X] **T041 [US5]** Handle session expiration cleanly in frontend
- [X] **T042 [US5]** Create frontend auth context/state manager
- [X] **T043 [US5]** Allow frontend to read user info from JWT payload

---

## Phase 8: Polish & Cross-Cutting Concerns

- [X] **T044** Add auth-related backend logging
- [X] **T045 [P]** Update API documentation for JWT requirement
- [X] **T046 [P]** Add basic security headers
- [X] **T047 [P]** Apply rate limiting to auth routes
- [X] **T048** Improve UX for auth edge cases
- [X] **T049 [P]** Add unit & integration tests for auth
- [X] **T050** Perform final security review
- [X] **T051 [P]** Update README with auth setup steps

---

## User Story Priority Order
1. **US1 (P1)** – Authentication foundation  
2. **US3 (P1)** – Backend JWT verification  
3. **US4 (P1)** – Authorization & data isolation  
4. **US2 (P2)** – API client integration  
5. **US5 (P2)** – Session handling & UX polish  

---

## MVP Scope
For initial delivery complete:
- Phase 1 (T001–T006)
- Phase 2 (T007–T011)
- US1 (Authentication)
- US3 (JWT verification)  
for **one protected endpoint**
