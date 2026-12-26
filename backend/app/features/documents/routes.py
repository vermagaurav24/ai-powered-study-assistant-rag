from uuid import UUID
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)

from app.common.responses import ApiResponse
from app.features.auth.dependencies import (
    get_current_user_id,
)
from app.features.documents.dependencies import (
    get_document_service,
)
from app.features.documents.schemas import (
    DocumentResponse,
)
from app.features.documents.service import (
    DocumentService,
)
from app.workers.connection import (
    get_document_queue,
)


MAX_FILE_SIZE = 20 * 1024 * 1024

ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    "text/plain",
}

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


@router.post(
    "/upload",
    response_model=ApiResponse[DocumentResponse],
    status_code=status.HTTP_202_ACCEPTED,
)
async def upload_document(
    file: UploadFile = File(...),
    subject: str | None = Form(None),
    chapter: str | None = Form(None),
    author: str | None = Form(None),
    tags: str | None = Form(None),
    user_id: str = Depends(
        get_current_user_id
    ),
    service: DocumentService = Depends(
        get_document_service
    ),
):

    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type.",
        )

    file_bytes = await file.read()

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 20 MB limit.",
        )

    safe_filename = Path(file.filename or "uploaded_file").name

    parsed_tags = None

    if tags:
        parsed_tags = [
            tag.strip()
            for tag in tags.split(",")
            if tag.strip()
        ]

    document = await service.upload(
        file=file,
        filename=safe_filename,
        owner_id=user_id,
        subject=subject,
        chapter=chapter,
        author=author,
        tags=parsed_tags,
        file_bytes=file_bytes,
    )

    document_queue = get_document_queue()

    document_queue.enqueue(
        "app.workers.jobs.process_document_job",
        str(document.id),
    )

    return ApiResponse(
        success=True,
        message=(
            "Document uploaded and "
            "processing started."
        ),
        data=document,
    )


@router.get(
    "",
    response_model=list[DocumentResponse],
)
async def list_documents(
    user_id: str = Depends(
        get_current_user_id
    ),
    service: DocumentService = Depends(
        get_document_service
    ),
) -> list[DocumentResponse]:

    documents = await service.list_documents(
        user_id=UUID(user_id)
    )

    return [
        DocumentResponse.model_validate(
            document
        )
        for document in documents
    ]

@router.get(
    "/{document_id}/status",
)
async def get_document_status(
    document_id: UUID,
    user_id: str = Depends(
        get_current_user_id
    ),
    service: DocumentService = Depends(
        get_document_service
    ),
):
    document = await service.get_document(
        document_id=document_id,
        user_id=UUID(user_id),
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    return {
        "document_id": document.id,
        "status": document.status,
        "processing_error": (
            document.processing_error
        ),
    }


@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
)
async def get_document(
    document_id: UUID,
    user_id: str = Depends(
        get_current_user_id
    ),
    service: DocumentService = Depends(
        get_document_service
    ),
) -> DocumentResponse:

    document = await service.get_document(
        document_id=document_id,
        user_id=UUID(user_id),
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    return DocumentResponse.model_validate(
        document
    )


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_document(
    document_id: UUID,
    user_id: str = Depends(
        get_current_user_id
    ),
    service: DocumentService = Depends(
        get_document_service
    ),
) -> None:

    deleted = await service.delete_document(
        document_id=document_id,
        user_id=UUID(user_id),
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

@router.post("/{document_id}/retry")
async def retry_document(
    document_id: UUID,
    user_id: str = Depends(
        get_current_user_id
    ),
    service: DocumentService = Depends(
        get_document_service
    ),
):
    document = await service.get_document(
        document_id=document_id,
        user_id=UUID(user_id),
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    if document.processing_status != "failed":
        raise HTTPException(
            status_code=400,
            detail="Only failed documents can be retried.",
        )

    document_queue = get_document_queue()

    job = document_queue.enqueue(
        "app.workers.jobs.process_document_job",
        str(document.id),
    )

    return {
        "document_id": document_id,
        "status": "queued",
        "job_id": job.id,
    }




# @router.get(
#     "/{document_id}/status",
# )
# async def get_document_status(
#     document_id: UUID,
#     user_id: str = Depends(
#         get_current_user_id
#     ),
#     service: DocumentService = Depends(
#         get_document_service
#     ),
# ):
#     document = await service.get_document(
#         document_id=document_id,
#         user_id=UUID(user_id),
#     )

#     if document is None:
#         raise HTTPException(
#             status_code=404,
#             detail="Document not found.",
#         )

#     return {
#         "document_id": document.id,
#         "status": document.status,
#         "processing_error": (
#             document.processing_error
#         ),
#     }




# import queue

# from fastapi import APIRouter, Depends, File, Form, UploadFile, status
# from uuid import UUID

# from fastapi import HTTPException

# from app.common.responses import ApiResponse
# from app.features.auth.dependencies import get_current_user_id
# from app.features.documents.dependencies import get_document_service
# from app.features.documents.schemas import DocumentResponse
# from app.features.documents.service import DocumentService

# from rq import Queue

# from app.workers.connection import (
#     get_document_queue,
# )


# router = APIRouter(
#     prefix="/documents",
#     tags=["Documents"],
# )


# @router.post(
#     "/upload",
#     response_model=ApiResponse[DocumentResponse],
#     status_code=status.HTTP_202_ACCEPTED,
# )
# async def upload_document(
#     file: UploadFile = File(...),
#     subject: str | None = Form(None),
#     chapter: str | None = Form(None),
#     author: str | None = Form(None),
#     tags: str | None = Form(None),
#     user_id: str = Depends(
#         get_current_user_id
#     ),
#     service: DocumentService = Depends(
#         get_document_service
#     ),
# ):
#     parsed_tags = None

#     if tags:
#         parsed_tags = [
#             tag.strip()
#             for tag in tags.split(",")
#             if tag.strip()
#         ]

#     document = await service.upload(
#         file=file,
#         owner_id=user_id,
#         subject=subject,
#         chapter=chapter,
#         author=author,
#         tags=parsed_tags,
#     )

#     queue = get_document_queue()

#     job = queue.enqueue(
#         "app.workers.jobs.process_document_job",
#         str(document.id),
#     )

#     return ApiResponse(
#         success=True,
#         message="Document uploaded and processing started.",
#         data=document,
#     )


# @router.get(
#     "/{document_id}",
#     response_model=ApiResponse[DocumentResponse],
# )
# async def get_document(
#     document_id: UUID,
#     user_id: str = Depends(
#         get_current_user_id
#     ),
#     service: DocumentService = Depends(
#         get_document_service
#     ),
# ):
#     document = await service.get_document(
#         document_id
#     )

#     if document is None:
#         raise HTTPException(
#             status_code=404,
#             detail="Document not found.",
#         )

#     if str(document.owner_id) != user_id:
#         raise HTTPException(
#             status_code=403,
#             detail="You do not have access to this document.",
#         )

#     return ApiResponse(
#         success=True,
#         message="Document retrieved successfully.",
#         data=document,
#     )