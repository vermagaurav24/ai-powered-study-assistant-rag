from fastapi import APIRouter

router = APIRouter(
    prefix="/health",
    tags=["Health"],
)


@router.get("")
async def health():
    return {
        "status": "ok",
        "service": "smart-study-assistant",
    }

@router.get("/ready")
async def readiness():
    return {
        "status": "ready",
        "service": "smart-study-assistant",
    }