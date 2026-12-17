from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    SecretStr,
    field_validator,
)

from datetime import datetime

from uuid import UUID




class UserLogin(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    email: EmailStr = Field(
        max_length=254
    )

    password: SecretStr = Field(
        min_length=1,
        max_length=128,
    )


    @field_validator("email")
    @classmethod

    def normalize_email(
        cls,
        value: str,
    ) -> str:

        return value.lower()


class TokenResponse(BaseModel):

    access_token: str

    token_type: Literal["bearer"] = "bearer"

    expires_in: int = Field(gt=0)


# Active refresh session response

class SessionResponse(BaseModel):

    family_id: UUID

    last_issued_at: datetime

    expires_at: datetime


# Generic message response

class MessageResponse(BaseModel):

    message: str