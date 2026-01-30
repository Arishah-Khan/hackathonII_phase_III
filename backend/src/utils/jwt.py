"""
JWT Utility Module for Better Auth Integration
Handles JWT token decoding, validation, and verification
"""
import os
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from fastapi import HTTPException, status
from jose import jwt
from jose.exceptions import JWTError, ExpiredSignatureError


def decode_jwt_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Decode and validate a JWT token issued by Better Auth
    Args:
        token: JWT token string (without 'Bearer ' prefix)
    Returns:
        Decoded token payload if valid, None if invalid
    """
    secret = os.getenv("BETTER_AUTH_SECRET") or os.getenv("NEXTAUTH_SECRET")
    if not secret:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Server configuration error: Missing BETTER_AUTH_SECRET"
        )

    try:
        # Decode the token with verification
        # The jose.jwt.decode function handles signature verification and expiration
        payload = jwt.decode(
            token,
            secret,
            algorithms=["HS256"]
        )

        return payload

    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )


def verify_and_extract_user_id(token: str) -> Optional[str]:
    """
    Verify JWT token and extract user_id
    Args:
        token: JWT token string (without 'Bearer ' prefix)
    Returns:
        user_id if token is valid, None if invalid
    """
    try:
        payload = decode_jwt_token(token)

        # Better Auth typically stores user ID in 'id' field
        # but we'll also check for 'user_id' for backward compatibility
        user_id = payload.get("id") or payload.get("user_id")

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token does not contain user identifier"
            )

        return str(user_id)  # Ensure user_id is a string
    except HTTPException:
        # Re-raise HTTP exceptions as they are
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unable to extract user information from token"
        )


def is_token_valid(token: str) -> bool:
    """
    Check if a JWT token is valid
    Args:
        token: JWT token string (without 'Bearer ' prefix)
    Returns:
        True if valid, False otherwise
    """
    try:
        decode_jwt_token(token)
        return True
    except HTTPException:
        return False
    except Exception:
        return False