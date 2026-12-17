from datetime import datetime, timezone

import pytest

from sqlalchemy import select

from app.core.refresh import (
    generate_refresh_token,
    hash_refresh_token,
    get_refresh_expiration,
    REFRESH_COOKIE_NAME,
)

from app.models import RefreshToken


REGISTER_URL = "/api/v1/auth/register"

LOGIN_URL = "/api/v1/auth/login"


PASSWORD = "ShopSense Refresh Test 2026!"


@pytest.fixture
def customer(client):

    response = client.post(
        REGISTER_URL,
        json={
            "name": "Refresh Customer",
            "email": "refresh@example.com",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 201

    return response.json()


def login(client):

    return client.post(
        LOGIN_URL,
        json={
            "email": "refresh@example.com",
            "password": PASSWORD,
        },
    )


def test_refresh_token_generation():

    token = generate_refresh_token()

    assert isinstance(token, str)

    assert len(token) >= 43


def test_refresh_tokens_are_unique():

    first = generate_refresh_token()

    second = generate_refresh_token()

    assert first != second


def test_refresh_hash_length():

    token = generate_refresh_token()

    hashed = hash_refresh_token(token)

    assert len(hashed) == 64

    assert hashed != token


def test_refresh_hash_is_deterministic():

    token = generate_refresh_token()

    assert (
        hash_refresh_token(token)
        == hash_refresh_token(token)
    )


def test_refresh_expiration():

    expiration = get_refresh_expiration()

    assert expiration > datetime.now(timezone.utc)


def test_login_creates_cookie(
    client,
    customer,
):

    response = login(client)

    assert response.status_code == 200

    assert REFRESH_COOKIE_NAME in response.cookies

    cookie_header = response.headers["set-cookie"]

    assert "httponly" in cookie_header.lower()

    assert "samesite=lax" in cookie_header.lower()

    assert "path=/api/v1/auth" in cookie_header.lower()


def test_refresh_token_not_in_json(
    client,
    customer,
):

    response = login(client)

    assert response.status_code == 200

    data = response.json()

    assert "refresh_token" not in data

    assert "access_token" in data

    assert response.headers["cache-control"] == "no-store"


def test_refresh_hash_saved_in_database(
    client,
    customer,
    db_session,
):

    response = login(client)

    assert response.status_code == 200

    raw_token = response.cookies[REFRESH_COOKIE_NAME]

    expected_hash = hash_refresh_token(raw_token)

    statement = select(RefreshToken).where(
        RefreshToken.user_id == customer["id"]
    )

    stored_token = db_session.scalar(statement)

    assert stored_token is not None

    assert stored_token.token_hash == expected_hash

    assert stored_token.token_hash != raw_token

    assert stored_token.revoked_at is None

    assert stored_token.family_id is not None


def test_multiple_logins_create_separate_sessions(
    client,
    customer,
    db_session,
):

    first = login(client)

    second = login(client)

    assert first.status_code == 200

    assert second.status_code == 200

    first_token = first.cookies[REFRESH_COOKIE_NAME]

    second_token = second.cookies[REFRESH_COOKIE_NAME]

    assert first_token != second_token

    statement = select(RefreshToken).where(
        RefreshToken.user_id == customer["id"]
    )

    sessions = db_session.scalars(statement).all()

    assert len(sessions) == 2

    assert sessions[0].family_id != sessions[1].family_id


def test_failed_login_does_not_create_session(
    client,
    customer,
    db_session,
):

    response = client.post(
        LOGIN_URL,
        json={
            "email": "refresh@example.com",
            "password": "Incorrect Password",
        },
    )

    assert response.status_code == 401

    assert REFRESH_COOKIE_NAME not in response.cookies

    sessions = db_session.scalars(
        select(RefreshToken)
    ).all()

    assert len(sessions) == 0