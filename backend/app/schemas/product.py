from typing import Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


class ProductBase(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str = Field(
        min_length=2,
        max_length=150,
        description="Name of the product",
    )

    brand: str = Field(
        min_length=1,
        max_length=100,
        description="Product brand",
    )

    category: str = Field(
        min_length=2,
        max_length=100,
        description="Product category",
    )

    price: int = Field(
        gt=0,
        description="Selling price in whole INR",
    )

    originalPrice: int = Field(
        gt=0,
        description="Original price in whole INR",
    )

    description: str = Field(
        min_length=5,
        max_length=3000,
        description="Product description",
    )

    image: str = Field(
        min_length=1,
        max_length=2048,
        description="Product image location",
    )


    @model_validator(mode="after")
    def validate_prices(self) -> Self:

        if self.price > self.originalPrice:

            raise ValueError(
                "Selling price cannot exceed original price"
            )

        return self


class ProductCreate(ProductBase):

    pass


class ProductResponse(ProductBase):

    id: int = Field(gt=0)

    rating: float = Field(
        default=0.0,
        ge=0,
        le=5,
    )

    reviews: int = Field(
        default=0,
        ge=0,
    )