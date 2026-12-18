from typing import Annotated

from fastapi import (
    Depends,
    HTTPException,
    status,
)

from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
)

from jwt.exceptions import InvalidTokenError

from sqlalchemy.orm import Session

from app.core.jwt import decode_access_token

from app.db.database import get_db

from app.models import User

from app.repositories.user_repository import (
    UserRepository,
)

from fastapi import Request


# Bearer authentication scheme

bearer_scheme = HTTPBearer(
    scheme_name="Access Token",
    bearerFormat="JWT",
    description="Enter your ShopSense access token",
    auto_error=False,
)


# Authentication exception

def authentication_error() -> HTTPException:

    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={
            "WWW-Authenticate": "Bearer"
        },
    )


# Retrieve authenticated user

def get_current_user(

    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],

    db: Annotated[
        Session,
        Depends(get_db),
    ],

) -> User:

    # Check whether credentials exist

    if credentials is None:

        raise authentication_error()


    # Extract access token

    token = credentials.credentials


    # Verify JWT

    try:

        user_id = decode_access_token(token)

    except InvalidTokenError as error:

        raise authentication_error() from error


    # Retrieve customer from PostgreSQL

    repository = UserRepository(db)

    user = repository.get_by_id(user_id)


    # Verify account status

    if user is None or not user.is_active:

        raise authentication_error()


    return user


# Reusable authenticated user dependency

CurrentUser = Annotated[
    User,
    Depends(get_current_user),
]

# Trusted origins for local development

TRUSTED_ORIGINS = frozenset({
    "http://127.0.0.1:5173",
    "http://localhost:5173",
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "https://shop-sense-omega.vercel.app",
})


def verify_request_origin(
    request: Request,
) -> None:

    origin = request.headers.get("origin")

    if origin not in TRUSTED_ORIGINS:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Untrusted request origin",
        )

# Administrator authorization

def require_admin(
    current_user: CurrentUser,
) -> User:

    if current_user.role != "admin":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required",
        )

    return current_user


# Reusable administrator dependency

AdminUser = Annotated[
    User,
    Depends(require_admin),
]