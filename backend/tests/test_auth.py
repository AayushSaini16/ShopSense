from sqlalchemy import select, func

from app.models import User

from app.core.security import verify_password


REGISTER_URL = "/api/v1/auth/register"


def sample_user():

    return {
        "name": "Test Customer",
        "email": "customer@example.com",
        "password": "ShopSense Demo Password 2026!",
    }


def test_register_customer(client):

    response = client.post(
        REGISTER_URL,
        json=sample_user(),
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Test Customer"
    assert data["role"] == "customer"
    assert data["is_active"] is True


def test_registration_hides_password(client):

    response = client.post(
        REGISTER_URL,
        json=sample_user(),
    )

    assert response.status_code == 201

    data = response.json()

    assert "password" not in data
    assert "password_hash" not in data


def test_password_is_hashed(client, db_session):

    payload = sample_user()

    response = client.post(
        REGISTER_URL,
        json=payload,
    )

    assert response.status_code == 201

    user = db_session.get(
        User,
        response.json()["id"],
    )

    assert user is not None

    assert user.password_hash != payload["password"]

    assert verify_password(
        payload["password"],
        user.password_hash,
    )


def test_duplicate_registration(client, db_session):

    first = client.post(
        REGISTER_URL,
        json=sample_user(),
    )

    second = client.post(
        REGISTER_URL,
        json=sample_user(),
    )

    assert first.status_code == 201

    assert second.status_code == 409

    count = db_session.scalar(
        select(func.count()).select_from(User)
    )

    assert count == 1


def test_case_insensitive_email(client):

    first = client.post(
        REGISTER_URL,
        json=sample_user(),
    )

    assert first.status_code == 201

    payload = sample_user()

    payload["email"] = "CUSTOMER@EXAMPLE.COM"

    response = client.post(
        REGISTER_URL,
        json=payload,
    )

    assert response.status_code == 409


def test_invalid_email(client):

    payload = sample_user()

    payload["email"] = "invalid-email"

    response = client.post(
        REGISTER_URL,
        json=payload,
    )

    assert response.status_code == 422


def test_short_password(client):

    payload = sample_user()

    payload["password"] = "short123"

    response = client.post(
        REGISTER_URL,
        json=payload,
    )

    assert response.status_code == 422

    assert payload["password"] not in response.text


def test_prevent_admin_registration(client):

    payload = sample_user()

    payload["role"] = "admin"

    response = client.post(
        REGISTER_URL,
        json=payload,
    )

    assert response.status_code == 422


def test_empty_name(client):

    payload = sample_user()

    payload["name"] = "     "

    response = client.post(
        REGISTER_URL,
        json=payload,
    )

    assert response.status_code == 422


def test_email_normalization(client):

    payload = sample_user()

    payload["email"] = "NEWUSER@EXAMPLE.COM"

    response = client.post(
        REGISTER_URL,
        json=payload,
    )

    assert response.status_code == 201

    assert (
        response.json()["email"]
        == "newuser@example.com"
    )
    