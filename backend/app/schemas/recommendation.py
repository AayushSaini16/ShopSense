from pydantic import BaseModel, Field

from app.schemas.product import ProductResponse


class SimilarProductsResponse(BaseModel):

    product_id: int = Field(gt=0)

    strategy: str = "content_based"

    count: int = Field(ge=0)

    items: list[ProductResponse]

class PersonalizedProductsResponse(BaseModel):

    strategy: str

    count: int = Field(ge=0)

    items: list[ProductResponse]