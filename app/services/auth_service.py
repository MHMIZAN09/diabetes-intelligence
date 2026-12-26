from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security.jwt import create_access_token, create_refresh_token
from app.core.security.password import hash_password, verify_password
from app.models import User, UserRole
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)


def register_user(
    db: Session,
    payload: RegisterRequest,
) -> UserResponse:

    email = str(payload.email).lower()

    existing_user = db.scalar(select(User).where(User.email == email))

    if existing_user:
        raise ValueError("Email is already registered.")

    user = User(
        full_name=payload.full_name.strip(),
        email=email,
        hashed_password=hash_password(payload.password),
        role=UserRole.USER,
        is_active=True,
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)

    except Exception:
        db.rollback()
        raise

    return UserResponse.model_validate(user)


def authenticate_user(
    db: Session,
    payload: LoginRequest,
) -> tuple[TokenResponse, str, str]:

    email = str(payload.email).lower()

    user = db.scalar(select(User).where(User.email == email))

    if not user or not verify_password(
        payload.password,
        user.hashed_password,
    ):
        raise ValueError("Invalid email or password.")

    if not user.is_active:
        raise ValueError("User account is inactive.")

    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    token_response = TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )

    return (
        token_response,
        access_token,
        refresh_token,
    )


def get_current_user(
    db: Session,
    user_id,
) -> UserResponse:

    user = db.scalar(select(User).where(User.id == user_id))

    if not user:
        raise ValueError("User not found.")

    if not user.is_active:
        raise ValueError("User account is inactive.")

    return UserResponse.model_validate(user)
