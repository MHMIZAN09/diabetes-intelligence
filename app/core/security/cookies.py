from fastapi import Response

from app.core.config import settings


def set_auth_cookies(
    response: Response,
    access_token: str,
    refresh_token: str,
) -> None:
    """
    Set access and refresh tokens as HTTP-only cookies.
    """

    common_options = {
        "secure": settings.JWT_COOKIE_SECURE,
        "samesite": settings.JWT_COOKIE_SAMESITE,
        "domain": settings.JWT_COOKIE_DOMAIN or None,
        "path": "/",
    }

    response.set_cookie(
        key=settings.JWT_ACCESS_COOKIE_NAME,
        value=access_token,
        max_age=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        httponly=True,
        **common_options,
    )

    response.set_cookie(
        key=settings.JWT_REFRESH_COOKIE_NAME,
        value=refresh_token,
        max_age=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        httponly=True,
        **common_options,
    )


def clear_auth_cookies(response: Response) -> None:
    """
    Remove access and refresh token cookies.
    """

    common_options = {
        "secure": settings.JWT_COOKIE_SECURE,
        "samesite": settings.JWT_COOKIE_SAMESITE,
        "domain": settings.JWT_COOKIE_DOMAIN or None,
        "path": "/",
    }

    response.delete_cookie(
        key=settings.JWT_ACCESS_COOKIE_NAME,
        httponly=True,
        **common_options,
    )

    response.delete_cookie(
        key=settings.JWT_REFRESH_COOKIE_NAME,
        httponly=True,
        **common_options,
    )
