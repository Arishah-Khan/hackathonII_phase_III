"""
FastAPI Authentication Dependency for Better Auth JWT-based authentication
Provides a dependency that verifies Better Auth JWT tokens and extracts user information
"""
from typing import Optional
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from ..utils.jwt import decode_jwt_token, verify_and_extract_user_id


security = HTTPBearer()


def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    FastAPI dependency to get the current user's ID from Better Auth JWT token
    Args:
        credentials: HTTP Authorization credentials containing the JWT token
    Returns:
        user_id if token is valid
    Raises:
        HTTPException: If token is invalid, expired, or missing
    """
    token = credentials.credentials

    try:
        user_id = verify_and_extract_user_id(token)

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return user_id

    except HTTPException:
        # Re-raise HTTP exceptions as they are
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_optional_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Optional[str]:
    """
    FastAPI dependency to get the current user's ID from Better Auth JWT token (optional)
    Unlike get_current_user_id, this doesn't raise an exception if the token is invalid
    Args:
        credentials: HTTP Authorization credentials containing the JWT token
    Returns:
        user_id if token is valid, None otherwise
    """
    try:
        token = credentials.credentials
        return verify_and_extract_user_id(token)
    except HTTPException:
        # If there's an HTTP exception (invalid token), return None
        return None
    except Exception:
        # For any other exception, return None
        return None


async def jwt_auth_middleware(request: Request, call_next):
    """
    Middleware to add Better Auth JWT authentication context to requests
    This can be used to attach user information to the request object
    """
    authorization = request.headers.get("Authorization")

    if authorization and authorization.startswith("Bearer "):
        token = authorization[len("Bearer "):]
        try:
            user_id = verify_and_extract_user_id(token)
            request.state.user_id = user_id
        except HTTPException:
            # If token is invalid, we still continue but without user context
            request.state.user_id = None
        except Exception:
            request.state.user_id = None
    else:
        request.state.user_id = None

    response = await call_next(request)
    return response