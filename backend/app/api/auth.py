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
    InvalidRefreshTokenError,
)

from app.schemas.auth import (
    UserLogin,
    TokenResponse,
)

from app.api.dependencies import CurrentUser

from fastapi import Response

from app.core.config import get_settings

from app.core.cookies import set_refresh_cookie


from fastapi.responses import JSONResponse

from app.core.refresh import REFRESH_COOKIE_NAME

from app.core.cookies import clear_refresh_cookie

from app.api.dependencies import verify_request_origin

from app.schemas.auth import (
    SessionResponse,
    MessageResponse,
)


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


# Refresh access token and rotate refresh token

@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Renew access token using refresh cookie",
    dependencies=[
        Depends(verify_request_origin)
    ],
)
def refresh_access_token(
    request: Request,
    response: Response,
    service: AuthServiceDep,
):

    raw_token = request.cookies.get(
        REFRESH_COOKIE_NAME
    )

    if not raw_token:

        raise HTTPException(
            status_code=401,
            detail="Authentication required",
        )


    try:

        (
            token_response,
            new_refresh_token,
            remaining_seconds,
        ) = service.refresh(raw_token)


        # Replace existing cookie

        set_refresh_cookie(
            response=response,
            refresh_token=new_refresh_token,
            max_age=remaining_seconds,
        )

        response.headers["Cache-Control"] = "no-store"

        return token_response


    except InvalidRefreshTokenError:

        error_response = JSONResponse(
            status_code=401,
            content={
                "detail": "Invalid or expired session"
            },
            headers={
                "Cache-Control": "no-store"
            },
        )

        clear_refresh_cookie(error_response)

        return error_response


# Logout from current device

@router.post(
    "/logout",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Logout from current device",
    dependencies=[
        Depends(verify_request_origin)
    ],
)
def logout_user(
    request: Request,
    response: Response,
    service: AuthServiceDep,
):

    raw_token = request.cookies.get(
        REFRESH_COOKIE_NAME
    )

    service.logout(raw_token)

    clear_refresh_cookie(response)

    response.headers["Cache-Control"] = "no-store"

    return MessageResponse(
        message="Logged out successfully"
    )


# Logout from all devices

@router.post(
    "/logout-all",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Revoke all customer refresh sessions",
    dependencies=[
        Depends(verify_request_origin)
    ],
)
def logout_all_devices(
    response: Response,
    current_user: CurrentUser,
    service: AuthServiceDep,
):

    service.logout_all(current_user.id)

    clear_refresh_cookie(response)

    response.headers["Cache-Control"] = "no-store"

    return MessageResponse(
        message="All refresh sessions revoked successfully"
    )


# Retrieve active sessions

@router.get(
    "/sessions",
    response_model=list[SessionResponse],
    status_code=status.HTTP_200_OK,
    summary="Retrieve active customer refresh sessions",
)
def get_active_sessions(
    response: Response,
    current_user: CurrentUser,
    service: AuthServiceDep,
):

    response.headers["Cache-Control"] = "no-store"

    return service.get_active_sessions(
        current_user.id
    )