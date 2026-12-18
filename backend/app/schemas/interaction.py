from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class InteractionCreate(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    product_id: int = Field(
        gt=0,
        le=9223372036854775807,
    )

    interaction_type: Literal[
        "view",
        "wishlist",
        "cart",
    ]


class InteractionResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int

    product_id: int

    interaction_type: str

    created_at: datetime