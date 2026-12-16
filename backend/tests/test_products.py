import pytest

from fastapi.testclient import TestClient

from app.main import app

from app.api.products import get_product_service

from app.repositories.product_repository import (
    ProductRepository,
)

from app.services.product_service import (
    ProductService,
)


BASE_URL = "/api/v1/products"


@pytest.fixture
def client():

    repository = ProductRepository()

    service = ProductService(repository)

    app.dependency_overrides[
        get_product_service
    ] = lambda: service

    try:

        with TestClient(app) as test_client:

            yield test_client

    finally:

        app.dependency_overrides.pop(
            get_product_service,
            None,
        )


def sample_product():

    return {
        "name": "Mechanical Keyboard",
        "brand": "Logitech",
        "category": "Electronics",
        "price": 4999,
        "originalPrice": 6999,
        "description": "Mechanical keyboard for programming.",
        "image": "https://example.com/keyboard.jpg",
    }


def test_get_all_products(client):

    response = client.get(BASE_URL)

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 12
    assert len(data["items"]) == 12
    assert data["has_more"] is False


def test_get_single_product(client):

    response = client.get(f"{BASE_URL}/1")

    assert response.status_code == 200

    assert response.json()["id"] == 1


def test_product_not_found(client):

    response = client.get(f"{BASE_URL}/9999")

    assert response.status_code == 404


def test_invalid_product_id(client):

    response = client.get(f"{BASE_URL}/abc")

    assert response.status_code == 422


def test_search_products(client):

    response = client.get(
        BASE_URL,
        params={"q": "apple"},
    )

    assert response.status_code == 200

    assert response.json()["total"] == 4


def test_category_filter(client):

    response = client.get(
        BASE_URL,
        params={"category": "Audio"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2

    assert all(
        product["category"] == "Audio"
        for product in data["items"]
    )


def test_invalid_price_range(client):

    response = client.get(
        BASE_URL,
        params={
            "min_price": 10000,
            "max_price": 5000,
        },
    )

    assert response.status_code == 400


def test_create_product(client):

    response = client.post(
        BASE_URL,
        json=sample_product(),
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] == 13
    assert data["rating"] == 0
    assert data["reviews"] == 0

    saved = client.get(
        f"{BASE_URL}/{data['id']}"
    )

    assert saved.status_code == 200


def test_negative_product_price(client):

    product = sample_product()

    product["price"] = -100

    response = client.post(
        BASE_URL,
        json=product,
    )

    assert response.status_code == 422


def test_replace_product(client):

    response = client.put(
        f"{BASE_URL}/1",
        json=sample_product(),
    )

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "Mechanical Keyboard"
    assert data["id"] == 1
    assert data["rating"] == 4.5
    assert data["reviews"] == 1240


def test_partial_update(client):

    response = client.patch(
        f"{BASE_URL}/1",
        json={"price": 3999},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["price"] == 3999

    assert data["brand"] == "Nike"


def test_invalid_partial_update(client):

    response = client.patch(
        f"{BASE_URL}/1",
        json={"price": 99999},
    )

    assert response.status_code == 422

    original = client.get(f"{BASE_URL}/1")

    assert original.json()["price"] == 4499


def test_empty_patch(client):

    response = client.patch(
        f"{BASE_URL}/1",
        json={},
    )

    assert response.status_code == 422


def test_delete_product(client):

    response = client.delete(
        f"{BASE_URL}/1"
    )

    assert response.status_code == 204

    assert response.content == b""

    response = client.get(f"{BASE_URL}/1")

    assert response.status_code == 404


def test_delete_missing_product(client):

    response = client.delete(
        f"{BASE_URL}/9999"
    )

    assert response.status_code == 404


def test_pagination(client):

    response = client.get(
        BASE_URL,
        params={
            "limit": 4,
            "offset": 4,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 4
    assert data["total"] == 12
    assert data["has_more"] is True

    assert [
        product["id"]
        for product in data["items"]
    ] == [5, 6, 7, 8]


def test_price_sorting(client):

    response = client.get(
        BASE_URL,
        params={"sort_by": "price-asc"},
    )

    assert response.status_code == 200

    products = response.json()["items"]

    prices = [
        product["price"]
        for product in products
    ]

    assert prices == sorted(prices)


def test_invalid_sort_option(client):

    response = client.get(
        BASE_URL,
        params={"sort_by": "invalid"},
    )

    assert response.status_code == 422


def test_invalid_page_size(client):

    response = client.get(
        BASE_URL,
        params={"limit": 1000},
    )

    assert response.status_code == 422