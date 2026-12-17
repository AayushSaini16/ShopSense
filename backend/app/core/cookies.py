from fastapi import Response

from app.core.config import get_settings

from app.core.refresh import (
    REFRESH_COOKIE_NAME,
    REFRESH_COOKIE_PATH,
)


settings = get_settings()


def set_refresh_cookie(
    response: Response,
    refresh_token: str,
    max_age: int,
) -> None:
    """
    Store the refresh token inside an HttpOnly cookie.
    """

    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=refresh_token,
        httponly=True,
        secure=settings.REFRESH_COOKIE_SECURE,
        samesite="lax",
        max_age=max_age,
        path=REFRESH_COOKIE_PATH,
    )


def clear_refresh_cookie(
    response: Response,
) -> None:
    """
    Remove the refresh cookie during logout.
    """

    response.delete_cookie(
        key=REFRESH_COOKIE_NAME,
        path=REFRESH_COOKIE_PATH,
        httponly=True,
        secure=settings.REFRESH_COOKIE_SECURE,
        samesite="lax",
    )