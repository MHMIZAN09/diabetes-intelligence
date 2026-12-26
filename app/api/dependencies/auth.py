import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security.jwt import decode_access_token
from app.core.config import settings
from app.db.session import get_db
from app.models import User

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_active_user(
    request: Request,
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    db: Annotated[Session, Depends(get_db)],
) -> User:

    unauthorized_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing authentication credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # 1. Cookie first
    token = request.cookies.get(settings.JWT_ACCESS_COOKIE_NAME)

    # 2. Bearer token fallback
    if not token and credentials is not None:
        token = credentials.credentials

    # 3. No token
    if not token:
        raise unauthorized_exception

    try:
        payload = decode_access_token(token)
        user_id = uuid.UUID(payload["sub"])

    except (ValueError, KeyError, TypeError, InvalidTokenError):
        raise unauthorized_exception from None

    user = db.scalar(select(User).where(User.id == user_id))

    if user is None or not user.is_active:
        raise unauthorized_exception

    return user
