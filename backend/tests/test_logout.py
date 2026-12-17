import pytest

from sqlalchemy import select

from app.models import RefreshToken

from app.core.refresh import (
    REFRESH_COOKIE_NAME,
    REFRESH_COOKIE_PATH,
)


REGISTER_URL = "/api/v1/auth/register"

LOGIN_URL = "/api/v1/auth/login"

REFRESH_URL = "/api/v1/auth/refresh"

LOGOUT_URL = "/api/v1/auth/logout"

LOGOUT_ALL_URL = "/api/v1/auth/logout-all"

SESSIONS_URL = "/api/v1/auth/sessions"


ORIGIN = "http://127.0.0.1:5173"

PASSWORD = "ShopSense Logout Test 2026!"


@pytest.fixture
def customer(client):

    response = client.post(
        REGISTER_URL,
        json={
            "name": "Logout Customer",
            "email": "logout@example.com",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 201

    return response.json()


def login(client):

    response = client.post(
        LOGIN_URL,
        json={
            "email": "logout@example.com",
            "password": PASSWORD,
        },
    )

    assert response.status_code == 200

    return response


def auth_headers(token):

    return {
        "Authorization": f"Bearer {token}",
        "Origin": ORIGIN,
    }


def restore_cookie(client, token):

    client.cookies.clear()

    client.cookies.set(
        REFRESH_COOKIE_NAME,
        token,
        path=REFRESH_COOKIE_PATH,
    )


def test_successful_logout(client, customer):

    login(client)

    response = client.post(
        LOGOUT_URL,
        headers={"Origin": ORIGIN},
    )

    assert response.status_code == 200

    assert response.json()["message"] == (
        "Logged out successfully"
    )


def test_logout_removes_cookie(client, customer):

    login(client)

    response = client.post(
        LOGOUT_URL,
        headers={"Origin": ORIGIN},
    )

    assert response.status_code == 200

    assert REFRESH_COOKIE_NAME not in client.cookies


def test_logout_revokes_database_session(
    client,
    customer,
    db_session,
):

    login(client)

    response = client.post(
        LOGOUT_URL,
        headers={"Origin": ORIGIN},
    )

    assert response.status_code == 200

    token = db_session.scalar(
        select(RefreshToken)
    )

    assert token is not None

    assert token.revoked_at is not None


def test_refresh_after_logout(client, customer):

    login_response = login(client)

    old_token = login_response.cookies[
        REFRESH_COOKIE_NAME
    ]

    client.post(
        LOGOUT_URL,
        headers={"Origin": ORIGIN},
    )

    restore_cookie(client, old_token)

    response = client.post(
        REFRESH_URL,
        headers={"Origin": ORIGIN},
    )

    assert response.status_code == 401


def test_logout_is_idempotent(client, customer):

    login(client)

    first = client.post(
        LOGOUT_URL,
        headers={"Origin": ORIGIN},
    )

    second = client.post(
        LOGOUT_URL,
        headers={"Origin": ORIGIN},
    )

    assert first.status_code == 200

    assert second.status_code == 200


def test_list_active_sessions(client, customer):

    response = login(client)

    access_token = response.json()["access_token"]

    sessions = client.get(
        SESSIONS_URL,
        headers=auth_headers(access_token),
    )

    assert sessions.status_code == 200

    data = sessions.json()

    assert len(data) == 1

    assert "family_id" in data[0]

    assert "expires_at" in data[0]

    assert "token_hash" not in data[0]


def test_multiple_device_sessions(client, customer):

    login(client)

    second = login(client)

    access_token = second.json()["access_token"]

    response = client.get(
        SESSIONS_URL,
        headers=auth_headers(access_token),
    )

    assert response.status_code == 200

    assert len(response.json()) == 2


def test_logout_preserves_other_device(
    client,
    customer,
):

    first = login(client)

    first_token = first.cookies[
        REFRESH_COOKIE_NAME
    ]

    login(client)

    logout = client.post(
        LOGOUT_URL,
        headers={"Origin": ORIGIN},
    )

    assert logout.status_code == 200

    restore_cookie(client, first_token)

    refresh = client.post(
        REFRESH_URL,
        headers={"Origin": ORIGIN},
    )

    assert refresh.status_code == 200


def test_logout_all_devices(
    client,
    customer,
    db_session,
):

    first = login(client)

    second = login(client)

    access_token = second.json()["access_token"]

    response = client.post(
        LOGOUT_ALL_URL,
        headers=auth_headers(access_token),
    )

    assert response.status_code == 200

    tokens = db_session.scalars(
        select(RefreshToken)
    ).all()

    assert len(tokens) == 2

    assert all(
        token.revoked_at is not None
        for token in tokens
    )

    for login_response in [first, second]:

        restore_cookie(
            client,
            login_response.cookies[
                REFRESH_COOKIE_NAME
            ],
        )

        refresh = client.post(
            REFRESH_URL,
            headers={"Origin": ORIGIN},
        )

        assert refresh.status_code == 401


def test_sessions_require_authentication(client):

    response = client.get(SESSIONS_URL)

    assert response.status_code == 401


def test_logout_all_requires_authentication(client):

    response = client.post(
        LOGOUT_ALL_URL,
        headers={"Origin": ORIGIN},
    )

    assert response.status_code == 401


def test_untrusted_logout_origin(client, customer):

    login(client)

    response = client.post(
        LOGOUT_URL,
        headers={
            "Origin": "https://untrusted.example"
        },
    )

    assert response.status_code == 403