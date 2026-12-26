from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.api.dependencies.auth import get_current_active_user
from app.models import User, UserRole


def get_current_admin(
    current_user: Annotated[
        User,
        Depends(get_current_active_user),
    ],
) -> User:

    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required.",
        )

    return current_user
