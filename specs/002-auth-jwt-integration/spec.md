# NextAuth JWT Integration Specification

## 1. Overview

### 1.1 Purpose
This specification defines the integration of NextAuth authentication into an existing Next.js + FastAPI application using JWT tokens. The integration adds a security layer without modifying existing functionality, maintaining all current API routes, data models, and business logic.

### 1.2 Scope
- Implement NextAuth with JWT token issuance on the Next.js frontend
- Configure JWT verification on the FastAPI backend
- Secure all existing API endpoints with JWT-based authentication
- Maintain existing UI, routes, and database schemas unchanged
- Implement secure token flow between frontend and backend

### 1.3 Success Criteria
- Users can register and authenticate via NextAuth
- JWT tokens are issued with proper HS256 signing
- All existing API endpoints are secured with JWT verification
- Existing functionality remains unchanged
- Cross-user data access is prevented through proper authorization
- Authentication follows security best practices

## 2. System Architecture

### 2.1 Current System State
- **Frontend**: Next.js (App Router) with TypeScript, existing UI components, and Axios-based service layer
- **Backend**: FastAPI with PostgreSQL (Neon) and SQLModel ORM, existing task management API
- **No current authentication**: All endpoints are publicly accessible

### 2.2 Target Architecture
- **Frontend**: Next.js with NextAuth integration, JWT storage, and Axios interceptors
- **Backend**: FastAPI with JWT verification middleware/dependency, user-based data filtering
- **Shared secret**: NEXTAUTH_SECRET environment variable for JWT signing/validation

## 3. Technical Requirements

### 3.1 JWT Specifications
- **Algorithm**: HS256 (HMAC with SHA-256)
- **Payload claims**:
  - `user_id`: Primary identifier (string)
  - `email`: User's email address (string)
  - `exp`: Expiration timestamp (numeric date, 7 days)
  - `iat`: Issued-at timestamp (numeric date)
- **Token lifetime**: 7 days from issuance
- **Signing secret**: Shared NEXTAUTH_SECRET variable

### 3.2 Token Flow Requirements
1. User authenticates via NextAuth on frontend
2. NextAuth issues signed JWT with user information
3. JWT stored and managed by NextAuth (frontend)
4. Frontend attaches JWT to all API requests via Authorization header
5. Backend extracts and verifies JWT from Authorization header
6. Backend validates signature and expiration
7. Backend extracts user_id for data filtering
8. Requests processed with user-specific data access

### 3.3 Security Requirements
- JWT tokens must be verified using the same secret on both sides
- Expired tokens must be rejected with 401 Unauthorized
- User ID from JWT must be the sole authority for data access
- URL/query-based user identifiers must be ignored for authorization
- Secrets must not be hardcoded, only in environment variables

## 4. Frontend Implementation Requirements

### 4.1 NextAuth Configuration
- Integrate NextAuth with JWT plugin enabled
- Configure JWT to include user_id and email in payload
- Set token expiration to 7 days
- Store and manage JWT tokens using NextAuth's built-in mechanisms
- Location: Next.js configuration file (likely middleware.ts or a dedicated auth config)

### 4.2 API Client Integration
- Implement Axios interceptor to attach JWT to all requests
- Format: `Authorization: Bearer <JWT_TOKEN>`
- Automatic token attachment without changing existing API method signatures
- Handle token absence appropriately (redirect to login)

### 4.3 Authentication UI
- Login page at `/login`
- Signup page at `/signup`
- Dark theme with pure black base, cyan primary actions, orange secondary actions/hover, red for errors
- Responsive design for mobile and desktop
- Success redirects to dashboard
- Error handling with inline messages

## 5. Backend Implementation Requirements

### 5.1 JWT Verification
- Implement FastAPI dependency for JWT verification
- Verify HS256 signature using BETTER_AUTH_SECRET
- Validate token expiration
- Extract user_id from token payload
- Return 401 Unauthorized for invalid/missing tokens

### 5.2 Authorization Enforcement
- Filter all database queries using JWT-extracted user_id
- Prevent cross-user data access
- Ignore any user_id passed in URL/query parameters for authorization
- Maintain all existing API route paths and response formats

### 5.3 Error Handling
- Return HTTP 401 Unauthorized for invalid/missing JWT
- Provide appropriate error messages for authentication failures
- Maintain existing error response formats where possible

## 6. Environment Configuration

### 6.1 Shared Secrets
- Single shared secret: `NEXTAUTH_SECRET`
- Minimum length: 32 characters
- Must match exactly between frontend and backend
- Configured via environment variables:
  - Frontend: `.env.local` file
  - Backend: `.env` file
- Different secrets per environment (development, staging, production)

## 7. User Scenarios

### 7.1 New User Registration
1. User navigates to `/signup` page
2. User enters registration details
3. NextAuth processes registration and creates account
4. NextAuth issues JWT containing user information
5. User is redirected to dashboard
6. Subsequent API calls include JWT in Authorization header

### 7.2 Existing User Login
1. User navigates to `/login` page
2. User enters login credentials
3. NextAuth authenticates user
4. NextAuth issues JWT containing user information
5. User is redirected to dashboard
6. Subsequent API calls include JWT in Authorization header

### 7.3 Protected API Access
1. User performs action requiring backend API call
2. Axios interceptor automatically adds JWT to request
3. Backend verifies JWT signature and validity
4. Backend extracts user_id from JWT
5. Backend filters data based on extracted user_id
6. Request processed with user-specific data access

### 7.4 Session Expiration
1. JWT token expires after 7 days
2. Backend rejects subsequent requests with 401 Unauthorized
3. Frontend handles 401 response (redirects to login)
4. User must re-authenticate to continue

## 8. Functional Requirements

### 8.1 Authentication Requirements
- **REQ-AUTH-001**: System must support user registration via NextAuth
- **REQ-AUTH-002**: System must support user login via NextAuth
- **REQ-AUTH-003**: NextAuth must issue JWT tokens with HS256 signing
- **REQ-AUTH-004**: JWT tokens must contain user_id, email, exp, and iat claims
- **REQ-AUTH-005**: JWT tokens must expire after 7 days

### 8.2 Authorization Requirements
- **REQ-AUTH-006**: All API endpoints must verify JWT presence and validity
- **REQ-AUTH-007**: Backend must extract user_id from JWT for data filtering
- **REQ-AUTH-008**: Backend must ignore URL/query user_id for authorization
- **REQ-AUTH-009**: System must prevent cross-user data access
- **REQ-AUTH-010**: Invalid/missing JWT must result in 401 Unauthorized

### 8.3 Integration Requirements
- **REQ-AUTH-011**: Frontend must automatically attach JWT to all API requests
- **REQ-AUTH-012**: Axios interceptor must handle JWT attachment
- **REQ-AUTH-013**: Existing API routes must remain unchanged
- **REQ-AUTH-014**: Existing response formats must remain unchanged
- **REQ-AUTH-015**: Existing database schemas must remain unchanged

### 8.4 Security Requirements
- **REQ-AUTH-016**: Secrets must be stored in environment variables only
- **REQ-AUTH-017**: Shared secret must be minimum 32 characters
- **REQ-AUTH-018**: Frontend and backend secrets must match exactly
- **REQ-AUTH-019**: Expired tokens must be rejected
- **REQ-AUTH-020**: JWT signature must be verified before processing requests

## 9. Non-Functional Requirements

### 9.1 Performance
- Authentication overhead should not significantly impact API response times
- JWT verification should be efficient and not create bottlenecks

### 9.2 Security
- All authentication flows must use HTTPS in production
- JWT tokens should be stored securely in browser
- Secrets must not be exposed in client-side code

### 9.3 Compatibility
- Integration must maintain backward compatibility with existing functionality
- No breaking changes to existing API contracts
- No changes to existing database schemas

## 10. Constraints and Limitations

### 10.1 Forbidden Changes
- Do not redesign existing UI components (except auth pages)
- Do not change existing API routes or response schemas
- Do not modify backend business logic
- Do not change database schema or models
- Do not introduce new permissions or roles
- Do not replace existing logic

### 10.2 Technology Constraints
- Use NextAuth for frontend authentication
- Use JWT with HS256 algorithm
- Maintain existing Next.js and FastAPI frameworks
- Keep existing PostgreSQL database and SQLModel ORM

## 11. Assumptions

- NextAuth supports JWT plugin with configurable payload
- NextAuth can be integrated with Next.js App Router
- Existing API endpoints follow patterns that can be secured with user_id filtering
- Frontend already has Axios integrated for API communication
- Development environment supports environment variable configuration
- Users understand the need to re-authenticate after 7-day token expiration

## 12. Risks and Mitigations

### 12.1 Security Risks
- **Risk**: JWT token interception
  - **Mitigation**: Require HTTPS in production, secure token storage
- **Risk**: Weak secret generation
  - **Mitigation**: Enforce minimum 32-character secrets with sufficient entropy

### 12.2 Usability Risks
- **Risk**: User confusion with 7-day token expiration
  - **Mitigation**: Clear messaging about re-authentication requirements
- **Risk**: Existing functionality broken by auth integration
  - **Mitigation**: Thorough testing of existing features after integration

## 13. Acceptance Criteria

### 13.1 Authentication Flow
- [X] Users can successfully register via NextAuth
- [X] Users can successfully login via NextAuth
- [X] JWT tokens are correctly issued upon authentication
- [X] JWT contains required claims (user_id, email, exp, iat)

### 13.2 API Protection
- [X] All existing API endpoints require valid JWT
- [X] Invalid/missing JWT results in 401 Unauthorized
- [X] Valid JWT allows access to user-specific data
- [X] Cross-user data access is prevented

### 13.3 Integration Quality
- [X] Existing API routes remain unchanged
- [X] Existing response formats remain unchanged
- [X] Existing database schemas remain unchanged
- [X] All existing functionality continues to work
- [X] Frontend UI remains unchanged (except auth pages)