from datetime import datetime, timedelta, timezone

import pytest

from sqlalchemy import select

from app.models import RefreshToken, User

from app.core.refresh import (
    REFRESH_COOKIE_NAME,
    REFRESH_COOKIE_PATH,
    hash_refresh_token,
)


REGISTER_URL = "/api/v1/auth/register"

LOGIN_URL = "/api/v1/auth/login"

REFRESH_URL = "/api/v1/auth/refresh"


ORIGIN_HEADERS = {
    "Origin": "http://127.0.0.1:5173"
}


PASSWORD = "ShopSense Rotation Test 2026!"


@pytest.fixture
def logged_in_customer(client):

    registration = client.post(
        REGISTER_URL,
        json={
            "name": "Rotation Customer",
            "email": "rotation@example.com",
            "password": PASSWORD,
        },
    )

    assert registration.status_code == 201

    login = client.post(
        LOGIN_URL,
        json={
            "email": "rotation@example.com",
            "password": PASSWORD,
        },
    )

    assert login.status_code == 200

    return {
        "user_id": registration.json()["id"],
        "access_token": login.json()["access_token"],
        "refresh_token": login.cookies[
            REFRESH_COOKIE_NAME
        ],
    }


def refresh(client):

    return client.post(
        REFRESH_URL,
        headers=ORIGIN_HEADERS,
    )


def replace_cookie(client, token):

    client.cookies.clear()

    client.cookies.set(
        REFRESH_COOKIE_NAME,
        token,
        path=REFRESH_COOKIE_PATH,
    )


def test_refresh_success(
    client,
    logged_in_customer,
):

    response = refresh(client)

    assert response.status_code == 200

    assert "access_token" in response.json()

    assert response.json()["token_type"] == "bearer"


def test_new_access_token_generated(
    client,
    logged_in_customer,
):

    response = refresh(client)

    assert response.status_code == 200

    assert (
        response.json()["access_token"]
        != logged_in_customer["access_token"]
    )


def test_refresh_cookie_rotated(
    client,
    logged_in_customer,
):

    response = refresh(client)

    assert response.status_code == 200

    new_token = response.cookies[
        REFRESH_COOKIE_NAME
    ]

    assert new_token != logged_in_customer[
        "refresh_token"
    ]


def test_old_token_revoked(
    client,
    logged_in_customer,
    db_session,
):

    response = refresh(client)

    assert response.status_code == 200

    old_hash = hash_refresh_token(
        logged_in_customer["refresh_token"]
    )

    statement = select(RefreshToken).where(
        RefreshToken.token_hash == old_hash
    )

    old_token = db_session.scalar(statement)

    assert old_token is not None

    assert old_token.revoked_at is not None

    assert old_token.replaced_by_id is not None


def test_rotation_preserves_family_and_expiry(
    client,
    logged_in_customer,
    db_session,
):

    response = refresh(client)

    assert response.status_code == 200

    tokens = db_session.scalars(
        select(RefreshToken)
        .order_by(RefreshToken.id)
    ).all()

    assert len(tokens) == 2

    assert tokens[0].family_id == tokens[1].family_id

    assert tokens[0].expires_at == tokens[1].expires_at

    assert tokens[1].revoked_at is None


def test_missing_refresh_cookie(client):

    response = refresh(client)

    assert response.status_code == 401


def test_invalid_refresh_cookie(client):

    replace_cookie(
        client,
        "invalid-refresh-token",
    )

    response = refresh(client)

    assert response.status_code == 401


def test_reused_token_revokes_family(
    client,
    logged_in_customer,
    db_session,
):

    original_token = logged_in_customer[
        "refresh_token"
    ]

    first_refresh = refresh(client)

    assert first_refresh.status_code == 200

    replacement = first_refresh.cookies[
        REFRESH_COOKIE_NAME
    ]

    replace_cookie(client, original_token)

    replay_response = refresh(client)

    assert replay_response.status_code == 401

    replace_cookie(client, replacement)

    second_response = refresh(client)

    assert second_response.status_code == 401

    tokens = db_session.scalars(
        select(RefreshToken)
    ).all()

    assert len(tokens) == 2

    assert all(
        token.revoked_at is not None
        for token in tokens
    )


def test_expired_refresh_token(
    client,
    logged_in_customer,
    db_session,
):

    token = db_session.scalar(
        select(RefreshToken)
    )

    now = datetime.now(timezone.utc)

    token.created_at = now - timedelta(days=10)

    token.expires_at = now - timedelta(days=1)

    db_session.commit()

    response = refresh(client)

    assert response.status_code == 401


def test_inactive_user_cannot_refresh(
    client,
    logged_in_customer,
    db_session,
):

    user = db_session.get(
        User,
        logged_in_customer["user_id"],
    )

    user.is_active = False

    db_session.commit()

    response = refresh(client)

    assert response.status_code == 401


def test_untrusted_origin_rejected(
    client,
    logged_in_customer,
):

    response = client.post(
        REFRESH_URL,
        headers={
            "Origin": "https://untrusted.example"
        },
    )

    assert response.status_code == 403


def test_missing_origin_rejected(
    client,
    logged_in_customer,
):

    response = client.post(
        REFRESH_URL
    )

    assert response.status_code == 403