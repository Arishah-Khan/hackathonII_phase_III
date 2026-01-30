# Agent Context for Better Auth JWT Integration

## Technologies Used
- Better Auth for frontend authentication
- JWT (HS256) for token-based authentication
- Next.js with App Router for frontend
- FastAPI for backend API
- SQLModel ORM for database operations
- Neon PostgreSQL as database
- Axios for HTTP requests
- Python-JOSE for JWT operations in Python

## Architecture Pattern
- Frontend authentication with Better Auth
- JWT token issuance and management
- Backend JWT verification using shared secret
- User isolation through JWT user_id extraction
- Axios interceptors for automatic token attachment

## Security Considerations
- HS256 algorithm for JWT signing
- 7-day token expiration
- Shared BETTER_AUTH_SECRET for signing/verification
- User_id from JWT used for authorization (ignoring URL parameters)
- 401 Unauthorized for invalid/missing tokens

## Integration Points
- Frontend: Better Auth configuration with JWT plugin
- Frontend: Axios interceptor for token attachment
- Backend: FastAPI dependency for JWT verification
- Backend: User_id extraction for data filtering
- Environment: Shared secrets via environment variables

## API Contract
- Immutable endpoints as defined in constitution
- JWT token in Authorization header
- User isolation through authenticated user_id
- No changes to existing API response formats

## Constraints
- Do not modify existing UI (except auth pages)
- Do not change API routes or response schemas
- Do not modify database schemas
- Do not change business logic
- Add only authentication security layer