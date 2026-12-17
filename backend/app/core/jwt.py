from datetime import datetime, timedelta, timezone

from uuid import uuid4

import jwt

from jwt.exceptions import InvalidTokenError

from app.core.config import get_settings


settings = get_settings()


ALGORITHM = "HS256"

ISSUER = "shopsense-api"

AUDIENCE = "shopsense-client"


def create_access_token(user_id: int) -> str:
    """
    Generate a signed JWT access token.
    """

    now = datetime.now(timezone.utc)

    expires_at = now + timedelta(
        minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "type": "access",
        "iat": now,
        "exp": expires_at,
        "iss": ISSUER,
        "aud": AUDIENCE,
        "jti": str(uuid4()),
    }

    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithm=ALGORITHM,
    )

    return token


def decode_access_token(token: str) -> int:
    """
    Verify a JWT and return the authenticated user ID.
    """

    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithms=[ALGORITHM],
        issuer=ISSUER,
        audience=AUDIENCE,
        options={
            "require": [
                "sub",
                "type",
                "iat",
                "exp",
                "iss",
                "aud",
                "jti",
            ]
        },
    )

    if payload.get("type") != "access":

        raise InvalidTokenError(
            "Invalid token type"
        )

    subject = payload.get("sub")

    if (
        not isinstance(subject, str)
        or not subject.isascii()
        or not subject.isdigit()
        or len(subject) > 19
    ):

        raise InvalidTokenError(
            "Invalid token subject"
        )

    user_id = int(subject)

    if not 1 <= user_id <= 9223372036854775807:

        raise InvalidTokenError(
            "Invalid user ID"
        )

    return user_id