from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session
import uuid

from app.api.dependencies.auth import get_current_active_user
from app.core.config import settings
from app.core.security.cookies import clear_auth_cookies, set_auth_cookies
from app.core.security.jwt import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)
from app.db.session import get_db
from app.models import User
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.services.auth_service import (
    authenticate_user,
    register_user,
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


DatabaseSession = Annotated[Session, Depends(get_db)]


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    payload: RegisterRequest,
    db: DatabaseSession,
) -> UserResponse:
    try:
        return register_user(db=db, payload=payload)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(
    payload: LoginRequest,
    db: DatabaseSession,
    response: Response,
) -> TokenResponse:
    try:
        token_response, access_token, refresh_token = authenticate_user(
            db=db,
            payload=payload,
        )
        set_auth_cookies(
            response=response,
            access_token=access_token,
            refresh_token=refresh_token,
        )
        return token_response
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
            headers={"WWW-Authenticate": "Bearer"},
        ) from error


@router.post("/refresh", response_model=TokenResponse)
def refresh(
    request: Request,
    response: Response,
    db: DatabaseSession,
) -> TokenResponse:
    refresh_token = request.cookies.get(settings.JWT_REFRESH_COOKIE_NAME)
    unauthorized_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing refresh token.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if not refresh_token:
        raise unauthorized_exception

    try:
        payload = decode_refresh_token(refresh_token)
        user_id = uuid.UUID(payload["sub"])
    except (ValueError, KeyError, TypeError):
        raise unauthorized_exception from None

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise unauthorized_exception

    access_token = create_access_token(user.id)
    new_refresh_token = create_refresh_token(user.id)
    set_auth_cookies(
        response=response,
        access_token=access_token,
        refresh_token=new_refresh_token,
    )
    return TokenResponse(access_token=access_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response) -> Response:
    clear_auth_cookies(response)
    return response


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_me(
    current_user: Annotated[
        User,
        Depends(get_current_active_user),
    ],
) -> UserResponse:
    return UserResponse.model_validate(current_user)
