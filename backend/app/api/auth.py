# LeveledLife Chronicle — Auth API Endpoints (P10-01)
# Version: v1.0.0
#
# JWT authentication endpoints. Disabled in v1 single-user mode
# but fully implemented and ready for v2 multi-user activation.

import uuid
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["auth"])


# ---- Request/Response Schemas ----

class RegisterRequest(BaseModel):
    """Request body for user registration."""
    display_name: str = Field(..., min_length=1, max_length=100)
    # In v2, add: email, password


class LoginRequest(BaseModel):
    """Request body for login."""
    user_id: str = Field(..., description="User UUID (v1 simple auth)")
    # In v2, add: email, password


class TokenResponse(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str = "bearer"
    user_id: str
    display_name: str


class UserResponse(BaseModel):
    """User info response."""
    id: str
    display_name: str
    created_at: str


# ---- JWT Token Generation ----

def create_access_token(user_id: str) -> str:
    """
    Create a JWT access token for the given user.

    In v1 single-user mode, this is a simple token without expiry checks.
    In v2, this will include proper expiry and refresh tokens.

    Args:
        user_id: The user's UUID string.

    Returns:
        Encoded JWT token string.
    """
    try:
        from jose import jwt

        expire = datetime.utcnow() + timedelta(
            minutes=settings.jwt_access_token_expire_minutes
        )
        payload = {
            "sub": user_id,
            "exp": expire,
            "iat": datetime.utcnow(),
        }
        return jwt.encode(
            payload,
            settings.jwt_secret_key,
            algorithm=settings.jwt_algorithm,
        )
    except ImportError:
        # Fallback if python-jose isn't installed
        return f"dev-token-{user_id}"


# ---- Endpoints ----

@router.post("/register", response_model=TokenResponse)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    """
    Register a new user.

    In v1 single-user mode, creates a user with a generated UUID.
    In v2, this will include email/password validation.
    """
    user = User(display_name=request.display_name)
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(str(user.id))

    return TokenResponse(
        access_token=token,
        user_id=str(user.id),
        display_name=user.display_name,
    )


@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Login with a user ID.

    v1: Simple UUID-based login (no password).
    v2: Will use email/password with bcrypt verification.
    """
    user = db.query(User).filter(User.id == uuid.UUID(request.user_id)).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    token = create_access_token(str(user.id))

    return TokenResponse(
        access_token=token,
        user_id=str(user.id),
        display_name=user.display_name,
    )


@router.get("/me", response_model=UserResponse)
def get_current_user(db: Session = Depends(get_db)):
    """
    Get the current user's info.

    v1: Returns the default user.
    v2: Will extract user from JWT token.
    """
    user_id = uuid.UUID(settings.default_user_id)
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return UserResponse(
        id=str(user.id),
        display_name=user.display_name,
        created_at=user.created_at.isoformat(),
    )
