from fastapi import FastAPI
from fastapi import Request
from fastapi.responses import JSONResponse

from app.api.v1.health import router as health_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.api.v1.db_check import router as db_router
from app.features.users.routes import router as user_router
from app.features.auth.routes import router as auth_router

from app.core.exceptions import AppException
from app.features.documents.routes import (
    router as documents_router,
)
from app.features.retrieval.routes import (
    router as retrieval_router,
)
from app.features.llm.routes import (
    router as llm_router,
)
from app.features.chat.routes import (
    router as conversation_router,
)

from app.features.evaluation.routes import (
    router as evaluation_router,
)
from fastapi.exceptions import RequestValidationError

from app.core.middleware import (
    request_logging_middleware,
)
from fastapi.middleware.cors import CORSMiddleware
from app.core.exception_handlers import (
    validation_exception_handler,
    general_exception_handler,
)


configure_logging()

settings = get_settings()

app = FastAPI(
    title="Smart Study Assistant API",
    description=(
        "AI-powered document processing, "
        "hybrid RAG, study generation, "
        "and evaluation API."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        # "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.middleware("http")(
    request_logging_middleware
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,
)

app.add_exception_handler(
    Exception,
    general_exception_handler,
)

app.include_router(health_router)
app.include_router(documents_router)
app.include_router(db_router)
app.include_router(user_router)
app.include_router(auth_router)
app.include_router(retrieval_router)
app.include_router(llm_router)
app.include_router(conversation_router)
app.include_router(evaluation_router)

@app.exception_handler(AppException)
async def app_exception_handler(
    request: Request,
    exc: AppException,
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.message,
        },
    )

@app.get("/")
def root():
    return {
        "message": settings.app_name
    }