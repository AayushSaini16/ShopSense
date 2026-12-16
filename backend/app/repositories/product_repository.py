import json

from itertools import count
from pathlib import Path
from threading import Lock

from app.schemas.product import (
    ProductCreate,
    ProductResponse,
)


DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "seed"
    / "products.json"
)


def load_products() -> list[ProductResponse]:

    with DATA_FILE.open(
        "r",
        encoding="utf-8",
    ) as file:

        raw_products = json.load(file)

    if not isinstance(raw_products, list):
        raise ValueError(
            "Product seed data must be a list"
        )

    return [
        ProductResponse.model_validate(product)
        for product in raw_products
    ]


class ProductRepository:

    def __init__(self):

        initial_products = load_products()

        self._products = {
            product.id: product
            for product in initial_products
        }

        if len(self._products) != len(initial_products):

            raise ValueError(
                "Duplicate product IDs in seed data"
            )

        self._next_id = count(
            max(self._products, default=0) + 1
        )

        self._lock = Lock()


    def get_all(self) -> list[ProductResponse]:

        with self._lock:

            return list(self._products.values())


    def get_by_id(
        self,
        product_id: int,
    ) -> ProductResponse | None:

        with self._lock:

            return self._products.get(product_id)


    def create(
        self,
        product: ProductCreate,
    ) -> ProductResponse:

        with self._lock:

            new_product = ProductResponse(
                id=next(self._next_id),
                **product.model_dump(),
            )

            self._products[new_product.id] = new_product

            return new_product


product_repository = ProductRepository()