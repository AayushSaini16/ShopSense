from sqlalchemy import select, func

from app.models import Product, Category


BASE_URL = "/api/v1/products"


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
def test_product_saved_in_database(
    client,
    db_session,
):

    response = client.post(
        BASE_URL,
        json=sample_product(),
    )

    assert response.status_code == 201

    product_id = response.json()["id"]

    product = db_session.get(
        Product,
        product_id,
    )

    assert product is not None

    assert product.name == "Mechanical Keyboard"

    assert product.price == 4999

    assert product.is_active is True


# Test 21: Verify soft deletion

def test_soft_delete_in_database(
    client,
    db_session,
):
    response = client.delete(
        f"{BASE_URL}/1"
    )

    assert response.status_code == 204

    product = db_session.get(Product, 1)

    assert product is not None
    assert product.is_active is False

    response = client.get(f"{BASE_URL}/1")

    assert response.status_code == 404


# Test 22: Prevent duplicate categories

def test_category_is_reused(
    client,
    db_session,
):
    first_product = sample_product()

    second_product = sample_product()
    second_product["name"] = "Wireless Keyboard"

    first_response = client.post(
        BASE_URL,
        json=first_product,
    )

    second_response = client.post(
        BASE_URL,
        json=second_product,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 201

    statement = (
        select(func.count())
        .select_from(Category)
        .where(Category.name == "Electronics")
    )

    count = db_session.scalar(statement)

    assert count == 1


# Test 23: Failed updates preserve database state

def test_invalid_update_preserves_database(
    client,
    db_session,
):
    response = client.patch(
        f"{BASE_URL}/1",
        json={"price": 999999},
    )

    assert response.status_code == 422

    product = db_session.get(Product, 1)

    assert product is not None
    assert product.price == 4499


# Test 24: Deleted products excluded from listing

def test_deleted_products_excluded_from_listing(
    client,
):
    response = client.delete(
        f"{BASE_URL}/1"
    )

    assert response.status_code == 204

    response = client.get(
        BASE_URL,
        params={"limit": 100},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 11

    product_ids = [
        product["id"]
        for product in data["items"]
    ]

    assert 1 not in product_ids

def test_batch_products_preserve_order(client):

    response = client.get(
        f"{BASE_URL}/batch",
        params={"ids": [5, 2, 8, 1]},
    )

    assert response.status_code == 200

    assert [
        product["id"]
        for product in response.json()
    ] == [5, 2, 8, 1]


def test_batch_products_remove_duplicates(client):

    response = client.get(
        f"{BASE_URL}/batch",
        params={"ids": [5, 2, 5, 1]},
    )

    assert response.status_code == 200

    assert [
        product["id"]
        for product in response.json()
    ] == [5, 2, 1]


def test_batch_products_ignore_missing_ids(client):

    response = client.get(
        f"{BASE_URL}/batch",
        params={"ids": [1, 999999, 2]},
    )

    assert response.status_code == 200

    assert [
        product["id"]
        for product in response.json()
    ] == [1, 2]


def test_batch_products_invalid_id(client):

    response = client.get(
        f"{BASE_URL}/batch",
        params={"ids": [1, -5]},
    )

    assert response.status_code == 422


def test_batch_products_limit(client):

    response = client.get(
        f"{BASE_URL}/batch",
        params={"ids": list(range(1, 22))},
    )

    assert response.status_code == 422


def test_batch_excludes_deleted_products(client):

    deleted = client.delete(
        f"{BASE_URL}/1"
    )

    assert deleted.status_code == 204

    response = client.get(
        f"{BASE_URL}/batch",
        params={"ids": [1, 2]},
    )

    assert response.status_code == 200

    assert [
        product["id"]
        for product in response.json()
    ] == [2]