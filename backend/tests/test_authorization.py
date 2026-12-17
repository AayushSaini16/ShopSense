import pytest

from app.core.jwt import create_access_token

from app.core.security import hash_password

from app.models import User


PRODUCT_URL = "/api/v1/products"


def sample_product():

    return {
        "name": "Authorization Test Product",
        "brand": "ShopSense",
        "category": "Electronics",
        "price": 1999,
        "originalPrice": 2499,
        "description": "Product for authorization testing.",
        "image": "https://example.com/product.jpg",
    }


@pytest.fixture
def customer_headers(db_session):

    customer = User(
        name="Test Customer",
        email="rbac@example.com",
        password_hash=hash_password(
            "ShopSense Customer Test Password!"
        ),
        role="customer",
        is_active=True,
    )

    db_session.add(customer)

    db_session.commit()

    token = create_access_token(customer.id)

    return {
        "Authorization": f"Bearer {token}"
    }


# Public product browsing

def test_guest_can_view_products(client):

    response = client.get(PRODUCT_URL)

    assert response.status_code == 200


def test_guest_can_view_single_product(client):

    response = client.get(
        f"{PRODUCT_URL}/1"
    )

    assert response.status_code == 200


# Guest restrictions

@pytest.mark.parametrize(
    "method,path",
    [
        ("POST", ""),
        ("PUT", "/1"),
        ("PATCH", "/1"),
        ("DELETE", "/1"),
    ],
)
def test_guest_cannot_modify_products(
    client,
    method,
    path,
):

    payload = (
        {} if method == "DELETE"
        else {"json": sample_product()}
    )

    response = client.request(
        method,
        PRODUCT_URL + path,
        **payload,
    )

    assert response.status_code == 401


# Customer restrictions

@pytest.mark.parametrize(
    "method,path",
    [
        ("POST", ""),
        ("PUT", "/1"),
        ("PATCH", "/1"),
        ("DELETE", "/1"),
    ],
)
def test_customer_cannot_modify_products(
    client,
    customer_headers,
    method,
    path,
):

    payload = (
        {} if method == "DELETE"
        else {"json": sample_product()}
    )

    response = client.request(
        method,
        PRODUCT_URL + path,
        headers=customer_headers,
        **payload,
    )

    assert response.status_code == 403

    assert response.json()["detail"] == (
        "Administrator access required"
    )


# Administrator permissions

def test_admin_can_create_product(admin_client):

    response = admin_client.post(
        PRODUCT_URL,
        json=sample_product(),
    )

    assert response.status_code == 201


def test_admin_can_replace_product(admin_client):

    response = admin_client.put(
        f"{PRODUCT_URL}/1",
        json=sample_product(),
    )

    assert response.status_code == 200


def test_admin_can_update_product(admin_client):

    response = admin_client.patch(
        f"{PRODUCT_URL}/1",
        json={"price": 2999},
    )

    assert response.status_code == 200

    assert response.json()["price"] == 2999


def test_admin_can_delete_product(admin_client):

    response = admin_client.delete(
        f"{PRODUCT_URL}/1"
    )

    assert response.status_code == 204


# Verify administrator permission removal

def test_revoked_admin_permissions(
    admin_client,
    db_session,
):

    from sqlalchemy import select

    admin = db_session.scalar(
        select(User).where(
            User.email == "testadmin@example.com"
        )
    )

    admin.role = "customer"

    db_session.commit()

    response = admin_client.post(
        PRODUCT_URL,
        json=sample_product(),
    )

    assert response.status_code == 403