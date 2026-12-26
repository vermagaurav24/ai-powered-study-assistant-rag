from fastapi import APIRouter, Depends

from app.features.users.dependencies import get_user_service
from app.features.users.service import UserService
from app.common.responses import ApiResponse
from app.features.auth.dependencies import (
    get_current_user_id,
)

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.get("/exists/{email}")
async def check_email(
    email: str,
    service: UserService = Depends(get_user_service),
):
    exists = await service.email_exists(email)

    return ApiResponse(
        success=True,
        message="Email check completed.",
        data={
            "exists": exists,
        },
    )


@router.get("/me")
async def get_me(
    user_id: str = Depends(
        get_current_user_id
    ),
):
    return {
        "user_id": user_id,
    }