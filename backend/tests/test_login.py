from datetime import (
    datetime,
    timedelta,
    timezone,
)

import jwt
import pytest

from jwt.exceptions import (
    ExpiredSignatureError,
    InvalidTokenError,
)

from app.core.config import get_settings

from app.core.jwt import (
    create_access_token,
    decode_access_token,
    ALGORITHM,
    ISSUER,
    AUDIENCE,
)

from app.models import User


REGISTER_URL = "/api/v1/auth/register"

LOGIN_URL = "/api/v1/auth/login"

PASSWORD = "ShopSense Demo Password 2026!"


@pytest.fixture
def registered_user(client):

    response = client.post(
        REGISTER_URL,
        json={
            "name": "Login Test Customer",
            "email": "login@example.com",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 201

    return response.json()


def test_successful_login(
    client,
    registered_user,
):

    response = client.post(
        LOGIN_URL,
        json={
            "email": "login@example.com",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["token_type"] == "bearer"

    assert data["expires_in"] > 0

    assert data["access_token"]

    assert decode_access_token(
        data["access_token"]
    ) == registered_user["id"]


def test_wrong_password(
    client,
    registered_user,
):

    response = client.post(
        LOGIN_URL,
        json={
            "email": "login@example.com",
            "password": "IncorrectPassword",
        },
    )

    assert response.status_code == 401


def test_unknown_email(client):

    response = client.post(
        LOGIN_URL,
        json={
            "email": "unknown@example.com",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 401


def test_case_insensitive_login(
    client,
    registered_user,
):

    response = client.post(
        LOGIN_URL,
        json={
            "email": "LOGIN@EXAMPLE.COM",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 200


def test_disabled_account(
    client,
    registered_user,
    db_session,
):

    user = db_session.get(
        User,
        registered_user["id"],
    )

    user.is_active = False

    db_session.commit()

    response = client.post(
        LOGIN_URL,
        json={
            "email": "login@example.com",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 401


def test_invalid_email_format(client):

    response = client.post(
        LOGIN_URL,
        json={
            "email": "invalid-email",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 422


def test_token_generation():

    token = create_access_token(42)

    assert decode_access_token(token) == 42


def test_unique_tokens():

    first = create_access_token(1)

    second = create_access_token(1)

    assert first != second


def test_invalid_token():

    with pytest.raises(InvalidTokenError):

        decode_access_token("invalid-token")


def test_expired_token():

    settings = get_settings()

    now = datetime.now(timezone.utc)

    payload = {
        "sub": "1",
        "type": "access",
        "iat": now - timedelta(hours=1),
        "exp": now - timedelta(minutes=5),
        "iss": ISSUER,
        "aud": AUDIENCE,
        "jti": "expired-test-token",
    }

    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithm=ALGORITHM,
    )

    with pytest.raises(ExpiredSignatureError):

        decode_access_token(token)


def test_invalid_signature():

    token = create_access_token(1)

    header, payload, signature = token.split(".")

    replacement = "A" if signature[0] != "A" else "B"

    modified_signature = (
        replacement + signature[1:]
    )

    modified_token = (
        f"{header}.{payload}.{modified_signature}"
    )

    with pytest.raises(InvalidTokenError):

        decode_access_token(modified_token)