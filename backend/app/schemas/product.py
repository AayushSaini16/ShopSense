from typing import Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


# Base Product Schema

class ProductBase(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str = Field(
        min_length=2,
        max_length=150,
    )

    brand: str = Field(
        min_length=1,
        max_length=100,
    )

    category: str = Field(
        min_length=2,
        max_length=100,
    )

    price: int = Field(gt=0)

    originalPrice: int = Field(gt=0)

    description: str = Field(
        min_length=5,
        max_length=3000,
    )

    image: str = Field(
        min_length=1,
        max_length=2048,
    )


    @model_validator(mode="after")
    def validate_prices(self) -> Self:

        if self.price > self.originalPrice:

            raise ValueError(
                "Selling price cannot exceed original price"
            )

        return self


# POST Request Schema

class ProductCreate(ProductBase):

    pass


# Product Response Schema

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


# PUT Request Schema

class ProductReplace(ProductBase):

    pass


# PATCH Request Schema

class ProductUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    brand: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )

    category: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    price: int | None = Field(
        default=None,
        gt=0,
    )

    originalPrice: int | None = Field(
        default=None,
        gt=0,
    )

    description: str | None = Field(
        default=None,
        min_length=5,
        max_length=3000,
    )

    image: str | None = Field(
        default=None,
        min_length=1,
        max_length=2048,
    )


    @model_validator(mode="after")
    def validate_update(self) -> Self:

        if not self.model_fields_set:

            raise ValueError(
                "Provide at least one field to update"
            )

        for field in self.model_fields_set:

            if getattr(self, field) is None:

                raise ValueError(
                    f"{field} cannot be null"
                )

        return self


# Pagination Response Schema

class PaginatedProductResponse(BaseModel):

    total: int = Field(ge=0)

    limit: int = Field(gt=0)

    offset: int = Field(ge=0)

    has_more: bool

    items: list[ProductResponse]