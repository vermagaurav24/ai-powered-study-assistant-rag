from fastapi import APIRouter, Depends
from uuid import UUID

from app.features.auth.dependencies import (
    get_current_user_id,
)
from app.features.retrieval.dependencies import (
    get_retrieval_service,
)
from app.features.retrieval.schemas import (
    RetrievalRequest,
    RetrievalResponse,
)
from app.features.retrieval.service import (
    RetrievalService,
)


router = APIRouter(
    prefix="/retrieval",
    tags=["Retrieval"],
)


@router.post(
    "/search",
    response_model=RetrievalResponse,
)
async def search_documents(
    request: RetrievalRequest,
    user_id: str = Depends(
        get_current_user_id
    ),
    service: RetrievalService = Depends(
        get_retrieval_service
    ),
) -> RetrievalResponse:

    return await service.search(
        request=request,
        owner_id=UUID(user_id),
    )