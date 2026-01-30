"""
Authentication router for generating backend-compatible JWTs
Used by frontend to get JWTs that can be validated by the backend
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
import uuid
from datetime import datetime, timedelta
from jose import jwt
import os
from datetime import datetime, timezone

router = APIRouter()

class UserIdRequest(BaseModel):
    userId: str

class JwtResponse(BaseModel):
    token: str

@router.post("/backend-jwt", response_model=JwtResponse)
async def generate_backend_jwt(request_data: UserIdRequest):
    """
    Generate a backend-compatible JWT based on the user ID from Better Auth.
    This endpoint is called by the frontend to get a JWT that the backend can validate.
    """
    user_id = request_data.userId

    # Validate the user_id format or existence if needed
    if not user_id or len(user_id.strip()) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID"
        )

    # In a real implementation, you might want to verify that the user exists
    # in your user database before issuing a JWT

    # Generate a JWT using the same format as expected by the backend
    # This would involve using the same signing method and claims structure
    secret = os.getenv("BETTER_AUTH_SECRET", "fallback_secret_key_for_dev")

    # Create payload with the claims expected by the backend
    payload = {
        "id": user_id,       # Better Auth typically uses 'id' for user ID
        "user_id": user_id,  # Also include for backward compatibility
        "sub": user_id,      # Standard JWT subject
        "email": f"{user_id}@example.com",  # Could be retrieved from user DB
        "exp": datetime.now(timezone.utc) + timedelta(days=7),  # 7 day expiration
        "iat": datetime.now(timezone.utc),  # Issued at time
        "jti": str(uuid.uuid4())  # JWT ID for potential revocation
    }

    # Encode the JWT with HS256 algorithm
    token = jwt.encode(payload, secret, algorithm="HS256")

    return JwtResponse(token=token)

# Health check endpoint
@router.get("/health")
async def auth_health():
    """
    Health check for the auth service
    """
    return {"status": "ok", "service": "auth"}