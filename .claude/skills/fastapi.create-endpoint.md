---
description: Create a new FastAPI endpoint with Pydantic validation, error handling, and proper HTTP methods
handoffs:
  - label: Add Authentication
    agent: fastapi.add-auth
    prompt: Add authentication to this endpoint
  - label: Review Code
    agent: fastapi.review
    prompt: Review this FastAPI endpoint for best practices
---

## User Input

```text
$ARGUMENTS
```

Parse arguments for:
- Endpoint path (e.g., `/api/users/{user_id}`)
- HTTP method (GET, POST, PUT, DELETE, PATCH)
- Request/response data structure
- Authentication required (yes/no)
- Business logic description

If missing, use AskUserQuestion:
1. What is the endpoint path?
2. What HTTP method? (GET / POST / PUT / DELETE)
3. What data does it accept/return?
4. Does it require authentication?
5. What business logic should it perform?

## Task

Create a production-ready FastAPI endpoint with proper validation, error handling, and documentation.

## FastAPI Endpoint Pattern

### 1. Pydantic Models (Request/Response)

```python
# app/models/user.py
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime
from uuid import UUID

class UserCreate(BaseModel):
    """Request model for creating a user"""
    email: EmailStr = Field(..., description="User's email address")
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=8, max_length=128)

    @validator('password')
    def validate_password(cls, v):
        if not any(char.isdigit() for char in v):
            raise ValueError('Password must contain at least one digit')
        if not any(char.isupper() for char in v):
            raise ValueError('Password must contain at least one uppercase letter')
        return v

class UserResponse(BaseModel):
    """Response model for user data"""
    id: UUID
    email: EmailStr
    first_name: str
    last_name: str
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,  # Enable ORM mode
        "json_schema_extra": {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "email": "user@example.com",
                "first_name": "John",
                "last_name": "Doe",
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:00:00Z"
            }
        }
    }

class UserUpdate(BaseModel):
    """Request model for updating a user"""
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, min_length=1, max_length=50)
    email: Optional[EmailStr] = None
```

### 2. Route Implementation

```python
# app/routers/users.py
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.models.user import UserCreate, UserResponse, UserUpdate
from app.database import get_db
from app.services.user_service import UserService
from app.dependencies.auth import get_current_user

router = APIRouter(
    prefix="/api/v1/users",
    tags=["users"],
    responses={404: {"description": "User not found"}}
)

@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
    description="Register a new user account with email and password",
)
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
) -> UserResponse:
    """
    Create a new user:

    - **email**: Valid email address (unique)
    - **first_name**: User's first name
    - **last_name**: User's last name
    - **password**: Strong password (min 8 chars, 1 digit, 1 uppercase)
    """
    service = UserService(db)

    # Check if email exists
    existing_user = await service.get_by_email(user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    try:
        user = await service.create(user_data)
        return UserResponse.model_validate(user)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        # Log error
        logger.error(f"Failed to create user: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user"
        )

@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
)
async def get_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
) -> UserResponse:
    """
    Retrieve a specific user by ID.

    Requires authentication.
    """
    service = UserService(db)
    user = await service.get_by_id(user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )

    return UserResponse.model_validate(user)

@router.get(
    "/",
    response_model=List[UserResponse],
    summary="List users",
)
async def list_users(
    skip: int = Query(0, ge=0, description="Number of users to skip"),
    limit: int = Query(10, ge=1, le=100, description="Max users to return"),
    db: Session = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
) -> List[UserResponse]:
    """
    List users with pagination.

    - **skip**: Offset for pagination (default: 0)
    - **limit**: Max results (1-100, default: 10)
    """
    service = UserService(db)
    users = await service.list(skip=skip, limit=limit)
    return [UserResponse.model_validate(u) for u in users]

@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user",
)
async def update_user(
    user_id: UUID,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
) -> UserResponse:
    """
    Update user information.

    Only updates provided fields (partial update).
    """
    service = UserService(db)

    # Authorization check: users can only update themselves
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this user"
        )

    user = await service.update(user_id, user_data)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )

    return UserResponse.model_validate(user)

@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user",
)
async def delete_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: UserResponse = Depends(get_current_user)
) -> None:
    """
    Delete a user account (soft delete).
    """
    service = UserService(db)

    # Authorization check
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this user"
        )

    success = await service.delete(user_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )
```

### 3. Service Layer (Business Logic)

```python
# app/services/user_service.py
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import Optional, List
from uuid import UUID
from passlib.hash import bcrypt

from app.models.database.user import User
from app.models.user import UserCreate, UserUpdate

class UserService:
    def __init__(self, db: Session):
        self.db = db

    async def create(self, user_data: UserCreate) -> User:
        """Create a new user"""
        # Hash password
        password_hash = bcrypt.hash(user_data.password)

        user = User(
            email=user_data.email,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            password_hash=password_hash
        )

        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        return user

    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        """Get user by ID"""
        stmt = select(User).where(User.id == user_id, User.deleted_at.is_(None))
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        stmt = select(User).where(User.email == email, User.deleted_at.is_(None))
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list(self, skip: int = 0, limit: int = 10) -> List[User]:
        """List users with pagination"""
        stmt = (
            select(User)
            .where(User.deleted_at.is_(None))
            .offset(skip)
            .limit(limit)
            .order_by(User.created_at.desc())
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def update(self, user_id: UUID, user_data: UserUpdate) -> Optional[User]:
        """Update user"""
        user = await self.get_by_id(user_id)
        if not user:
            return None

        # Update only provided fields
        update_data = user_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)

        await self.db.commit()
        await self.db.refresh(user)

        return user

    async def delete(self, user_id: UUID) -> bool:
        """Soft delete user"""
        user = await self.get_by_id(user_id)
        if not user:
            return False

        user.deleted_at = datetime.utcnow()
        await self.db.commit()

        return True
```

### 4. Error Responses

```python
# app/models/errors.py
from pydantic import BaseModel

class ErrorResponse(BaseModel):
    """Standard error response"""
    detail: str
    error_code: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "detail": "User not found",
                "error_code": "USER_NOT_FOUND"
            }
        }
    }

# Custom exception handler
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc), "error_code": "VALIDATION_ERROR"}
    )
```

## Testing

```python
# tests/test_users.py
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_user(client: AsyncClient):
    response = await client.post(
        "/api/v1/users",
        json={
            "email": "test@example.com",
            "first_name": "Test",
            "last_name": "User",
            "password": "SecurePass123"
        }
    )

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data
    assert "password" not in data  # Never return password

@pytest.mark.asyncio
async def test_create_user_duplicate_email(client: AsyncClient):
    # Create first user
    await client.post("/api/v1/users", json={...})

    # Try to create duplicate
    response = await client.post("/api/v1/users", json={...})

    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]
```

## Execution

Use Task tool with subagent_type='fastapi-task-agent':

```
Create a FastAPI endpoint for {PURPOSE}.

Requirements:
1. Path: {ENDPOINT_PATH}
2. HTTP method: {METHOD}
3. Request model: {REQUEST_DATA}
4. Response model: {RESPONSE_DATA}
5. Authentication: {REQUIRED/NOT_REQUIRED}
6. Business logic: {DESCRIPTION}
7. Validation rules: {VALIDATION}
8. Error handling: 400, 404, 500
9. Add proper documentation (docstrings, OpenAPI examples)
10. Implement service layer separation

Reference .claude/agents/fastapi-task-agent.md for best practices.
```

Create PHR:
- Stage: misc or feature-specific
- Title: "Create {METHOD} {ENDPOINT_PATH} Endpoint"
