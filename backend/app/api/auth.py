from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    status,
)

from fastapi.exceptions import RequestValidationError

from fastapi.routing import APIRoute

from sqlalchemy.orm import Session

from app.db.database import get_db

from app.schemas.user import (
    UserRegister,
    UserResponse,
)

from app.services.auth_service import (
    AuthService,
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
)

from app.schemas.auth import (
    UserLogin,
    TokenResponse,
)

from app.api.dependencies import CurrentUser

from fastapi import Response

from app.core.config import get_settings

from app.core.cookies import set_refresh_cookie


# Prevent sensitive input from appearing
# in authentication validation errors

class AuthRoute(APIRoute):

    def get_route_handler(self):

        original_handler = super().get_route_handler()

        async def safe_handler(request: Request):

            try:

                return await original_handler(request)

            except RequestValidationError as error:

                safe_errors = [
                    {
                        "location": list(item["loc"]),
                        "message": item["msg"],
                        "type": item["type"],
                    }
                    for item in error.errors()
                ]

                raise HTTPException(
                    status_code=422,
                    detail=safe_errors,
                ) from error

        return safe_handler


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
    route_class=AuthRoute,
)


# Dependency injection

def get_auth_service(
    db: Annotated[Session, Depends(get_db)],
) -> AuthService:

    return AuthService(db)


AuthServiceDep = Annotated[
    AuthService,
    Depends(get_auth_service),
]


# Customer registration

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new customer",
)
def register_user(
    user_data: UserRegister,
    service: AuthServiceDep,
):

    try:

        return service.register(user_data)

    except EmailAlreadyRegisteredError as error:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Unable to register with these details.",
        ) from error


# Customer login

@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Authenticate customer and create session",
)
def login_user(
    credentials: UserLogin,
    response: Response,
    service: AuthServiceDep,
):

    try:

        token_response, refresh_token = (
            service.login(credentials)
        )

        settings = get_settings()

        cookie_lifetime = (
            settings.REFRESH_TOKEN_EXPIRE_DAYS
            * 24
            * 60
            * 60
        )

        set_refresh_cookie(
            response=response,
            refresh_token=refresh_token,
            max_age=cookie_lifetime,
        )

        response.headers["Cache-Control"] = "no-store"

        return token_response

    except InvalidCredentialsError as error:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={
                "WWW-Authenticate": "Bearer"
            },
        ) from error

    
# Retrieve currently authenticated customer

@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Retrieve current authenticated customer",
)
def get_my_profile(
    current_user: CurrentUser,
):

    return current_user