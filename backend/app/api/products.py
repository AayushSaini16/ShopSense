from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
    status,
)

from app.repositories.product_repository import (
    product_repository,
)

from app.schemas.product import (
    ProductCreate,
    ProductResponse,
)

from app.services.product_service import (
    ProductService,
)


router = APIRouter(
    prefix="/products",
    tags=["Products"],
)


def get_product_service() -> ProductService:

    return ProductService(product_repository)


ProductServiceDep = Annotated[
    ProductService,
    Depends(get_product_service),
]


# Get all products

@router.get(
    "",
    response_model=list[ProductResponse],
    summary="Retrieve all products",
)
def get_products(

    service: ProductServiceDep,

    q: Annotated[
        str | None,
        Query(
            min_length=1,
            max_length=100,
        ),
    ] = None,

    category: Annotated[
        str | None,
        Query(
            min_length=1,
            max_length=100,
        ),
    ] = None,

    min_price: Annotated[
        int | None,
        Query(ge=0),
    ] = None,

    max_price: Annotated[
        int | None,
        Query(ge=0),
    ] = None,

):

    try:

        return service.get_products(
            search=q,
            category=category,
            min_price=min_price,
            max_price=max_price,
        )

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error


# Get product by ID

@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Retrieve a product by ID",
)
def get_product(

    product_id: Annotated[
        int,
        Path(gt=0),
    ],

    service: ProductServiceDep,

):

    product = service.get_product_by_id(
        product_id
    )

    if product is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    return product


# Create a product

@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new product",
)
def create_product(

    product: ProductCreate,

    service: ProductServiceDep,

):

    return service.create_product(product)