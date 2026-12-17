from uuid import uuid4

import pytest

from fastapi.testclient import TestClient

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.database import DATABASE_URL, get_db

from app.main import app

from app.models import Category, Product

from app.seed.seed_products import load_seed_products


# Separate testing database

TEST_DATABASE_NAME = "shopsense_test_db"

TEST_DATABASE_URL = DATABASE_URL.set(
    database=TEST_DATABASE_NAME
)


# Create testing engine

@pytest.fixture(scope="session")
def test_engine():

    if TEST_DATABASE_URL.database != "shopsense_test_db":
        raise RuntimeError(
            "Tests must use shopsense_test_db"
        )

    if TEST_DATABASE_URL == DATABASE_URL:
        raise RuntimeError(
            "Test and development databases must differ"
        )

    engine = create_engine(
        TEST_DATABASE_URL,
        pool_pre_ping=True,
        echo=False,
    )

    try:

        with engine.connect() as connection:

            database_name = connection.scalar(
                text("SELECT current_database()")
            )

            if database_name != TEST_DATABASE_NAME:
                raise RuntimeError(
                    "Connected to incorrect test database"
                )

        yield engine

    finally:
        engine.dispose()


# Create isolated database environment

@pytest.fixture
def db_connection(test_engine):

    with test_engine.connect() as connection:

        transaction = connection.begin()

        try:

            schema_name = f"test_{uuid4().hex}"

            connection.execute(
                text(f'CREATE SCHEMA "{schema_name}"')
            )

            connection.execute(
                text(
                    f'SET LOCAL search_path TO "{schema_name}"'
                )
            )

            Base.metadata.create_all(
                bind=connection,
                checkfirst=False,
            )

            yield connection

        finally:

            if transaction.is_active:
                transaction.rollback()


# Create test session factory

@pytest.fixture
def test_session_factory(db_connection):

    return sessionmaker(
        bind=db_connection,
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )


# Insert sample product data

@pytest.fixture
def seeded_database(test_session_factory):

    products = load_seed_products()

    with test_session_factory.begin() as db:

        category_names = sorted({
            product.category.strip()
            for product in products
        })

        categories = {
            name: Category(name=name)
            for name in category_names
        }

        db.add_all(list(categories.values()))

        db.flush()

        for item in sorted(
            products,
            key=lambda product: product.id,
        ):

            product = Product(
                name=item.name,
                brand=item.brand,
                category=categories[item.category.strip()],
                price=item.price,
                original_price=item.originalPrice,
                description=item.description,
                image=str(item.image),
                initial_rating=item.rating,
                initial_review_count=item.reviews,
                stock=50,
                is_active=True,
            )

            db.add(product)

            db.flush()

            if product.id != item.id:
                raise ValueError(
                    "Test seed IDs must be consecutive "
                    "and start at 1"
                )

    return test_session_factory


# Provide database session to tests

@pytest.fixture
def db_session(seeded_database):

    with seeded_database() as db:

        yield db


# FastAPI testing client

@pytest.fixture
def client(seeded_database):

    def override_get_db():

        with seeded_database() as db:

            try:
                yield db

            except Exception:
                db.rollback()
                raise

    previous_override = app.dependency_overrides.get(
        get_db
    )

    app.dependency_overrides[get_db] = override_get_db

    try:

        with TestClient(app) as test_client:

            yield test_client

    finally:

        if previous_override is None:

            app.dependency_overrides.pop(
                get_db,
                None,
            )

        else:

            app.dependency_overrides[get_db] = (
                previous_override
            )


# Administrator testing client

@pytest.fixture
def admin_client(client, db_session):

    from app.core.jwt import create_access_token

    from app.core.security import hash_password

    from app.models import User


    admin = User(
        name="Test Administrator",
        email="testadmin@example.com",
        password_hash=hash_password(
            "ShopSense Admin Testing Password!"
        ),
        role="admin",
        is_active=True,
    )

    db_session.add(admin)

    db_session.commit()


    access_token = create_access_token(
        admin.id
    )


    client.headers.update({
        "Authorization": f"Bearer {access_token}"
    })


    try:

        yield client

    finally:

        client.headers.pop(
            "Authorization",
            None,
        )