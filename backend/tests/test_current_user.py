from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.core.config import get_settings

from app.core.jwt import (
    ALGORITHM,
    AUDIENCE,
    ISSUER,
    create_access_token,
)

from app.models import User


REGISTER_URL = "/api/v1/auth/register"

LOGIN_URL = "/api/v1/auth/login"

PROFILE_URL = "/api/v1/auth/me"


PASSWORD = "ShopSense Profile Test 2026!"


@pytest.fixture
def authenticated_customer(client):

    registration = client.post(
        REGISTER_URL,
        json={
            "name": "Profile Customer",
            "email": "profile@example.com",
            "password": PASSWORD,
        },
    )

    assert registration.status_code == 201

    login = client.post(
        LOGIN_URL,
        json={
            "email": "profile@example.com",
            "password": PASSWORD,
        },
    )

    assert login.status_code == 200

    return {
        "user": registration.json(),
        "token": login.json()["access_token"],
    }


def auth_headers(token):

    return {
        "Authorization": f"Bearer {token}"
    }


# Valid authentication

def test_get_current_user(
    client,
    authenticated_customer,
):

    token = authenticated_customer["token"]

    response = client.get(
        PROFILE_URL,
        headers=auth_headers(token),
    )

    assert response.status_code == 200

    data = response.json()

    assert data["email"] == "profile@example.com"

    assert data["role"] == "customer"

    assert (
        data["id"]
        == authenticated_customer["user"]["id"]
    )


# Missing token

def test_profile_without_token(client):

    response = client.get(PROFILE_URL)

    assert response.status_code == 401

    assert (
        response.headers["www-authenticate"]
        == "Bearer"
    )


# Invalid token

def test_profile_invalid_token(client):

    response = client.get(
        PROFILE_URL,
        headers=auth_headers("invalid-token"),
    )

    assert response.status_code == 401


# Incorrect authentication scheme

def test_invalid_authentication_scheme(client):

    response = client.get(
        PROFILE_URL,
        headers={
            "Authorization": "Basic invalid"
        },
    )

    assert response.status_code == 401


# Expired token

def test_profile_expired_token(
    client,
    authenticated_customer,
):

    settings = get_settings()

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(
            authenticated_customer["user"]["id"]
        ),
        "type": "access",
        "iat": now - timedelta(hours=1),
        "exp": now - timedelta(minutes=5),
        "iss": ISSUER,
        "aud": AUDIENCE,
        "jti": "expired-profile-test",
    }

    expired_token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithm=ALGORITHM,
    )

    response = client.get(
        PROFILE_URL,
        headers=auth_headers(expired_token),
    )

    assert response.status_code == 401


# Valid token belonging to nonexistent user

def test_nonexistent_customer(client):

    token = create_access_token(999999)

    response = client.get(
        PROFILE_URL,
        headers=auth_headers(token),
    )

    assert response.status_code == 401


# Account disabled after successful login

def test_disabled_customer_after_login(
    client,
    authenticated_customer,
    db_session,
):

    user_id = authenticated_customer["user"]["id"]

    token = authenticated_customer["token"]

    user = db_session.get(User, user_id)

    user.is_active = False

    db_session.commit()

    response = client.get(
        PROFILE_URL,
        headers=auth_headers(token),
    )

    assert response.status_code == 401


# Sensitive information excluded

def test_profile_excludes_password(
    client,
    authenticated_customer,
):

    token = authenticated_customer["token"]

    response = client.get(
        PROFILE_URL,
        headers=auth_headers(token),
    )

    assert response.status_code == 200

    data = response.json()

    assert "password" not in data

    assert "password_hash" not in data

    assert PASSWORD not in response.text