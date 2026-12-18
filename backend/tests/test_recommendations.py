import pytest

from sqlalchemy import select, func

from app.core.jwt import create_access_token
from app.core.security import hash_password

from app.models import (
    User,
    Product,
    UserInteraction,
)

from app.repositories.interaction_repository import (
    InteractionRepository,
)

from app.services.recommendation_service import (
    build_tfidf_matrix,
)


INTERACTION_URL = "/api/v1/interactions"

PERSONALIZED_URL = (
    "/api/v1/recommendations/personalized"
)

SIMILAR_URL = (
    "/api/v1/recommendations/similar"
)


# ==========================================
# Test fixtures
# ==========================================


@pytest.fixture
def customer(db_session):

    user = User(
        name="Test Customer",
        email="customer@example.com",
        password_hash=hash_password(
            "ShopSense Testing Password!"
        ),
        role="customer",
        is_active=True,
    )

    db_session.add(user)

    db_session.commit()

    return user


@pytest.fixture
def second_customer(db_session):

    user = User(
        name="Second Customer",
        email="secondcustomer@example.com",
        password_hash=hash_password(
            "Second Testing Password!"
        ),
        role="customer",
        is_active=True,
    )

    db_session.add(user)

    db_session.commit()

    return user


@pytest.fixture
def auth_headers(customer):

    token = create_access_token(customer.id)

    return {
        "Authorization": f"Bearer {token}"
    }


@pytest.fixture
def second_auth_headers(second_customer):

    token = create_access_token(
        second_customer.id
    )

    return {
        "Authorization": f"Bearer {token}"
    }


# ==========================================
# Similar product recommendation tests
# ==========================================


def test_similar_products(client):

    response = client.get(
        f"{SIMILAR_URL}/1",
        params={"limit": 4},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["product_id"] == 1

    assert data["strategy"] == "content_based"

    assert data["count"] == len(data["items"])

    assert data["count"] <= 4


def test_similar_products_exclude_current(client):

    response = client.get(
        f"{SIMILAR_URL}/1"
    )

    assert response.status_code == 200

    products = response.json()["items"]

    product_ids = [
        product["id"]
        for product in products
    ]

    assert 1 not in product_ids


def test_similar_products_no_duplicates(client):

    response = client.get(
        f"{SIMILAR_URL}/1",
        params={"limit": 10},
    )

    assert response.status_code == 200

    products = response.json()["items"]

    product_ids = [
        product["id"]
        for product in products
    ]

    assert len(product_ids) == len(
        set(product_ids)
    )


def test_similar_product_not_found(client):

    response = client.get(
        f"{SIMILAR_URL}/999999"
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "product_id",
    [0, -1, -100],
)
def test_invalid_similar_product_id(
    client,
    product_id,
):

    response = client.get(
        f"{SIMILAR_URL}/{product_id}"
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "limit",
    [0, -1, 21, 100],
)
def test_invalid_similar_limit(
    client,
    limit,
):

    response = client.get(
        f"{SIMILAR_URL}/1",
        params={"limit": limit},
    )

    assert response.status_code == 422


def test_inactive_product_not_found(
    client,
    db_session,
):

    product = db_session.get(Product, 1)

    product.is_active = False

    db_session.commit()

    response = client.get(
        f"{SIMILAR_URL}/1"
    )

    assert response.status_code == 404


def test_inactive_product_not_recommended(
    client,
    db_session,
):

    product = db_session.get(Product, 12)

    product.is_active = False

    db_session.commit()

    response = client.get(
        f"{SIMILAR_URL}/1",
        params={"limit": 20},
    )

    assert response.status_code == 200

    product_ids = [
        item["id"]
        for item in response.json()["items"]
    ]

    assert 12 not in product_ids


def test_identical_product_recommended(
    client,
    db_session,
):

    source = db_session.get(Product, 1)

    target = db_session.get(Product, 2)

    target.name = source.name

    target.brand = source.brand

    target.description = source.description

    target.category_id = source.category_id

    db_session.commit()

    response = client.get(
        f"{SIMILAR_URL}/1",
        params={"limit": 1},
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert len(items) == 1

    assert items[0]["id"] == 2


def test_single_product_catalogue(
    client,
    db_session,
):

    products = db_session.scalars(
        select(Product).where(Product.id != 1)
    ).all()

    for product in products:

        product.is_active = False

    db_session.commit()

    response = client.get(
        f"{SIMILAR_URL}/1"
    )

    assert response.status_code == 200

    assert response.json()["items"] == []

    assert response.json()["count"] == 0


# ==========================================
# Authentication tests
# ==========================================


def test_interaction_requires_authentication(
    client,
):

    response = client.post(
        INTERACTION_URL,
        json={
            "product_id": 1,
            "interaction_type": "view",
        },
    )

    assert response.status_code == 401


def test_personalized_requires_authentication(
    client,
):

    response = client.get(
        PERSONALIZED_URL
    )

    assert response.status_code == 401


def test_invalid_access_token(client):

    response = client.get(
        PERSONALIZED_URL,
        headers={
            "Authorization": "Bearer invalid-token"
        },
    )

    assert response.status_code == 401


# ==========================================
# Interaction tracking tests
# ==========================================


@pytest.mark.parametrize(
    "interaction_type",
    ["view", "wishlist", "cart"],
)
def test_record_interaction(
    client,
    auth_headers,
    interaction_type,
):

    response = client.post(
        INTERACTION_URL,
        headers=auth_headers,
        json={
            "product_id": 1,
            "interaction_type": interaction_type,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["product_id"] == 1

    assert data["interaction_type"] == (
        interaction_type
    )

    assert data["id"] > 0

    assert "created_at" in data


def test_interaction_saved_in_database(
    client,
    auth_headers,
    customer,
    db_session,
):

    response = client.post(
        INTERACTION_URL,
        headers=auth_headers,
        json={
            "product_id": 1,
            "interaction_type": "cart",
        },
    )

    assert response.status_code == 200

    interaction = db_session.scalar(
        select(UserInteraction).where(
            UserInteraction.user_id
            == customer.id,

            UserInteraction.product_id == 1,

            UserInteraction.interaction_type
            == "cart",
        )
    )

    assert interaction is not None


def test_duplicate_interaction_prevention(
    client,
    auth_headers,
    db_session,
):

    payload = {
        "product_id": 1,
        "interaction_type": "view",
    }

    first = client.post(
        INTERACTION_URL,
        headers=auth_headers,
        json=payload,
    )

    second = client.post(
        INTERACTION_URL,
        headers=auth_headers,
        json=payload,
    )

    assert first.status_code == 200

    assert second.status_code == 200

    assert first.json()["id"] == second.json()["id"]

    count = db_session.scalar(
        select(func.count()).select_from(
            UserInteraction
        )
    )

    assert count == 1


def test_multiple_interaction_types(
    client,
    auth_headers,
    db_session,
):

    for action in ["view", "wishlist", "cart"]:

        response = client.post(
            INTERACTION_URL,
            headers=auth_headers,
            json={
                "product_id": 1,
                "interaction_type": action,
            },
        )

        assert response.status_code == 200

    count = db_session.scalar(
        select(func.count()).select_from(
            UserInteraction
        )
    )

    assert count == 3


@pytest.mark.parametrize(
    "interaction_type",
    ["purchase", "random", "", "VIEW"],
)
def test_invalid_interaction_type(
    client,
    auth_headers,
    interaction_type,
):

    response = client.post(
        INTERACTION_URL,
        headers=auth_headers,
        json={
            "product_id": 1,
            "interaction_type": interaction_type,
        },
    )

    assert response.status_code == 422


def test_interaction_missing_product(
    client,
    auth_headers,
):

    response = client.post(
        INTERACTION_URL,
        headers=auth_headers,
        json={
            "product_id": 999999,
            "interaction_type": "view",
        },
    )

    assert response.status_code == 404


def test_interaction_inactive_product(
    client,
    auth_headers,
    db_session,
):

    product = db_session.get(Product, 1)

    product.is_active = False

    db_session.commit()

    response = client.post(
        INTERACTION_URL,
        headers=auth_headers,
        json={
            "product_id": 1,
            "interaction_type": "view",
        },
    )

    assert response.status_code == 404


def test_interaction_rejects_user_id(
    client,
    auth_headers,
):

    response = client.post(
        INTERACTION_URL,
        headers=auth_headers,
        json={
            "product_id": 1,
            "interaction_type": "view",
            "user_id": 999,
        },
    )

    assert response.status_code == 422


# ==========================================
# Personalized recommendation tests
# ==========================================


def test_new_customer_popularity_fallback(
    client,
    auth_headers,
):

    response = client.get(
        PERSONALIZED_URL,
        headers=auth_headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["strategy"] == "popularity"

    assert len(data["items"]) > 0

    assert data["count"] == len(data["items"])


def test_personalized_recommendations(
    client,
    auth_headers,
):

    interaction = client.post(
        INTERACTION_URL,
        headers=auth_headers,
        json={
            "product_id": 1,
            "interaction_type": "cart",
        },
    )

    assert interaction.status_code == 200

    response = client.get(
        PERSONALIZED_URL,
        headers=auth_headers,
        params={"limit": 4},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["strategy"] in {
        "weighted_content_based",
        "popularity_fallback",
    }

    assert data["count"] <= 4

    assert data["count"] == len(data["items"])


def test_weighted_recommendation_ranking(
    client,
    auth_headers,
    db_session,
):

    # Create two clearly different product groups

    products = db_session.scalars(
        select(Product).order_by(Product.id)
    ).all()

    for product in products:

        if product.id in (1, 2):

            product.name = "Running Shoes"

            product.brand = "Athletic"

            product.description = (
                "Running shoes for marathon training"
            )

            product.category_id = products[0].category_id

        elif product.id in (3, 4):

            product.name = "Gaming Laptop"

            product.brand = "Computer"

            product.description = (
                "Gaming laptop graphics processor"
            )

            product.category_id = products[2].category_id

        else:

            product.is_active = False

    db_session.commit()

    for product_id, action in [
        (1, "cart"),
        (3, "view"),
    ]:

        response = client.post(
            INTERACTION_URL,
            headers=auth_headers,
            json={
                "product_id": product_id,
                "interaction_type": action,
            },
        )

        assert response.status_code == 200

    response = client.get(
        PERSONALIZED_URL,
        headers=auth_headers,
        params={"limit": 2},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["strategy"] == (
        "weighted_content_based"
    )

    assert data["items"][0]["id"] == 2

    assert data["items"][1]["id"] == 4


def test_personalized_excludes_history(
    client,
    auth_headers,
):

    for product_id in [1, 2, 3]:

        response = client.post(
            INTERACTION_URL,
            headers=auth_headers,
            json={
                "product_id": product_id,
                "interaction_type": "view",
            },
        )

        assert response.status_code == 200

    response = client.get(
        PERSONALIZED_URL,
        headers=auth_headers,
    )

    assert response.status_code == 200

    recommended_ids = {
        product["id"]
        for product in response.json()["items"]
    }

    assert recommended_ids.isdisjoint(
        {1, 2, 3}
    )


@pytest.mark.parametrize(
    "limit",
    [0, -1, 21, 100],
)
def test_invalid_personalized_limit(
    client,
    auth_headers,
    limit,
):

    response = client.get(
        PERSONALIZED_URL,
        headers=auth_headers,
        params={"limit": limit},
    )

    assert response.status_code == 422


def test_customer_data_isolation(
    client,
    auth_headers,
    second_auth_headers,
):

    interaction = client.post(
        INTERACTION_URL,
        headers=auth_headers,
        json={
            "product_id": 1,
            "interaction_type": "cart",
        },
    )

    assert interaction.status_code == 200

    first_customer = client.get(
        PERSONALIZED_URL,
        headers=auth_headers,
    )

    second_customer = client.get(
        PERSONALIZED_URL,
        headers=second_auth_headers,
    )

    assert first_customer.status_code == 200

    assert second_customer.status_code == 200

    assert first_customer.json()["strategy"] in {
        "weighted_content_based",
        "popularity_fallback",
    }

    assert second_customer.json()["strategy"] == (
        "popularity"
    )


# ==========================================
# Interaction weight tests
# ==========================================


@pytest.mark.parametrize(
    "action, expected_weight",
    [
        ("view", 1),
        ("wishlist", 3),
        ("cart", 5),
    ],
)
def test_interaction_weights(
    db_session,
    customer,
    action,
    expected_weight,
):

    repository = InteractionRepository(
        db_session
    )

    repository.record_interaction(
        user_id=customer.id,
        product_id=1,
        interaction_type=action,
    )

    preferences = repository.get_user_preferences(
        customer.id
    )

    assert len(preferences) == 1

    assert preferences[0].weight == (
        expected_weight
    )


def test_strongest_interaction_selected(
    db_session,
    customer,
):

    repository = InteractionRepository(
        db_session
    )

    for action in ["view", "wishlist", "cart"]:

        repository.record_interaction(
            user_id=customer.id,
            product_id=1,
            interaction_type=action,
        )

    preferences = repository.get_user_preferences(
        customer.id
    )

    assert len(preferences) == 1

    assert preferences[0].product_id == 1

    assert preferences[0].weight == 5


# ==========================================
# TF-IDF caching tests
# ==========================================


def test_tfidf_cache_reuse():

    build_tfidf_matrix.cache_clear()

    descriptions = (
        "wireless headphones",
        "bluetooth headphones",
        "running shoes",
    )

    first_matrix = build_tfidf_matrix(
        descriptions
    )

    second_matrix = build_tfidf_matrix(
        descriptions
    )

    assert first_matrix is second_matrix

    cache_info = build_tfidf_matrix.cache_info()

    assert cache_info.hits == 1

    assert cache_info.misses == 1

    build_tfidf_matrix.cache_clear()


def test_tfidf_cache_invalidation():

    build_tfidf_matrix.cache_clear()

    original = (
        "wireless headphones",
        "running shoes",
    )

    updated = (
        "wireless headphones",
        "running shoes",
        "gaming laptop",
    )

    first_matrix = build_tfidf_matrix(original)

    second_matrix = build_tfidf_matrix(updated)

    assert first_matrix is not second_matrix

    assert second_matrix.shape[0] == 3

    cache_info = build_tfidf_matrix.cache_info()

    assert cache_info.misses == 2

    build_tfidf_matrix.cache_clear()