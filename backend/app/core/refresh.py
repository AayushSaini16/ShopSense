import hashlib
import secrets

from datetime import (
    datetime,
    timedelta,
    timezone,
)

from app.core.config import get_settings


settings = get_settings()


REFRESH_COOKIE_NAME = "shopsense_refresh"

REFRESH_COOKIE_PATH = "/api/v1/auth"


def generate_refresh_token() -> str:
    """
    Generate a cryptographically secure
    random refresh token.
    """

    return secrets.token_urlsafe(32)


def hash_refresh_token(token: str) -> str:
    """
    Generate a SHA-256 hash of a refresh token.
    """

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def get_refresh_expiration() -> datetime:
    """
    Calculate the absolute session expiration.
    """

    return datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )