from typing import Annotated, Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
    Response,
    status,
)

from pydantic import ValidationError

from sqlalchemy.orm import Session

from app.db.database import get_db

from app.repositories.postgres_product_repository import (
    PostgresProductRepository,
)

from app.schemas.product import (
    ProductCreate,
    ProductResponse,
    ProductReplace,
    ProductUpdate,
    PaginatedProductResponse,
)

from app.services.product_service import (
    ProductService,
)

from app.api.dependencies import AdminUser

router = APIRouter(
    prefix="/products",
    tags=["Products"],
)


def get_product_service(
    db: Annotated[Session, Depends(get_db)],
) -> ProductService:

    repository = PostgresProductRepository(db)

    return ProductService(repository)


ProductServiceDep = Annotated[
    ProductService,
    Depends(get_product_service),
]


ProductId = Annotated[
    int,
    Path(gt=0),
]


SortOption = Literal[
    "default",
    "price-asc",
    "price-desc",
    "rating-desc",
    "popular",
]


# GET: Retrieve multiple products using IDs

@router.get(
    "/batch",
    response_model=list[ProductResponse],
    summary="Retrieve multiple products by IDs",
)
def get_products_batch(

    service: ProductServiceDep,

    ids: Annotated[
        list[int],
        Query(
            min_length=1,
            max_length=20,
        ),
    ],

):

    if any(product_id <= 0 for product_id in ids):

        raise HTTPException(
            status_code=422,
            detail="Product IDs must be positive integers",
        )

    return service.get_products_by_ids(ids)

# GET: Retrieve products

@router.get(
    "",
    response_model=PaginatedProductResponse,
    summary="Retrieve, filter and sort products",
)
def get_products(
    service: ProductServiceDep,

    q: Annotated[
        str | None,
        Query(min_length=1, max_length=100),
    ] = None,

    category: Annotated[
        str | None,
        Query(min_length=1, max_length=100),
    ] = None,

    min_price: Annotated[
        int | None,
        Query(ge=0),
    ] = None,

    max_price: Annotated[
        int | None,
        Query(ge=0),
    ] = None,

    min_rating: Annotated[
        float | None,
        Query(ge=0, le=5),
    ] = None,

    min_discount: Annotated[
        int | None,
        Query(ge=0, le=100),
    ] = None,

    sort_by: SortOption = "default",

    limit: Annotated[
        int,
        Query(ge=1, le=100),
    ] = 12,

    offset: Annotated[
        int,
        Query(ge=0),
    ] = 0,
):

    try:

        return service.get_products(
            search=q,
            category=category,
            min_price=min_price,
            max_price=max_price,
            min_rating=min_rating,
            min_discount=min_discount,
            sort_by=sort_by,
            limit=limit,
            offset=offset,
        )

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error
    
# GET: Retrieve one product

@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Retrieve a product by ID",
)
def get_product(
    product_id: ProductId,
    service: ProductServiceDep,
):

    product = service.get_product_by_id(
        product_id
    )

    if product is None:

        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    return product


# POST: Create product

@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a product",
)
def create_product(
    product: ProductCreate,
    service: ProductServiceDep,
    admin: AdminUser,
):

    return service.create_product(product)


# PUT: Replace product

@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Replace product information",
)
def replace_product(
    product_id: ProductId,
    product: ProductReplace,
    service: ProductServiceDep,
    admin: AdminUser,
):

    updated_product = service.replace_product(
        product_id,
        product,
    )

    if updated_product is None:

        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    return updated_product


# PATCH: Partially update product

@router.patch(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Partially update a product",
)
def update_product(
    product_id: ProductId,
    product: ProductUpdate,
    service: ProductServiceDep,
    admin: AdminUser,
):

    try:

        updated_product = service.update_product(
            product_id,
            product,
        )

    except ValidationError as error:

        raise HTTPException(
            status_code=422,
            detail=[
                {
                    "location": list(item["loc"]),
                    "message": item["msg"],
                    "type": item["type"],
                }
                for item in error.errors()
            ],
        ) from error

    if updated_product is None:

        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    return updated_product


# DELETE: Remove product

@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Delete a product",
)
def delete_product(
    product_id: ProductId,
    service: ProductServiceDep,
    admin: AdminUser,
):

    deleted = service.delete_product(
        product_id
    )

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )