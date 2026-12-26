from fastapi import APIRouter, Depends, status

from app.common.responses import ApiResponse
from app.features.auth.dependencies import get_user_service
from app.features.users.schemas import UserCreate, UserResponse
from app.features.users.service import UserService
from app.features.auth.schemas import (
    LoginRequest,
    TokenResponse,
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=ApiResponse[UserResponse],
    status_code=status.HTTP_201_CREATED,
)
async def register(
    data: UserCreate,
    service: UserService = Depends(
        get_user_service
    ),
):
    user = await service.register(data)

    return ApiResponse(
        success=True,
        message="User registered successfully.",
        data=user,
    )


@router.post(
    "/login",
    response_model=TokenResponse,
)
async def login(
    data: LoginRequest,
    service: UserService = Depends(
        get_user_service
    ),
):
    access_token = await service.login(
        email=data.email,
        password=data.password,
    )

    return TokenResponse(
        access_token=access_token,
    )