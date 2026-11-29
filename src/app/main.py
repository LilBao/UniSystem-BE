from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.controllers.course_controller import router as course_router
from app.controllers.group_controller import router as group_router
from app.controllers.pipeline1_controller import router as pipeline1_router
from app.controllers.pipeline2_controller import router as pipeline2_router
from app.controllers.pipeline3_controller import router as pipeline3_router
from app.controllers.pipeline4_controller import router as pipeline4_router
from app.controllers.project_controller import router as project_router
from app.controllers.reference_controller import router as reference_router
from app.controllers.rubric_controller import router as rubric_router
from app.controllers.submission_controller import router as submission_router
from app.controllers.submission_controller import scoped_router as submission_scoped_router
from app.controllers.upload_controller import router as upload_router
from app.controllers.user_controller import router as user_router
from app.core.config import get_settings
from app.core.database import ensure_schema_migrations
from app.core.error_codes import ErrorCode, get_error
from app.core.exceptions import AppError
from app.services.common.cache_eviction_service import evict_stale_cache


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    import asyncio

    settings = get_settings()
    await ensure_schema_migrations()
    await asyncio.to_thread(evict_stale_cache, settings)
    yield


_settings = get_settings()
app = FastAPI(title=_settings.app_name, version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(user_router)
app.include_router(course_router)
app.include_router(project_router)
app.include_router(group_router)
app.include_router(rubric_router)
app.include_router(submission_router)
app.include_router(submission_scoped_router)
app.include_router(upload_router)
app.include_router(reference_router)
app.include_router(pipeline1_router)
app.include_router(pipeline2_router)
app.include_router(pipeline3_router)
app.include_router(pipeline4_router)


@app.exception_handler(RequestValidationError)
async def handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
    error = get_error(ErrorCode.VALIDATION_ERROR)
    return JSONResponse(
        status_code=error.http_status,
        content={
            "errorCode": error.error_code,
            "code": ErrorCode.VALIDATION_ERROR.value,
            "message": error.message,
            "details": jsonable_encoder(exc.errors()),
        },
    )


@app.exception_handler(AppError)
async def handle_app_error(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.http_status,
        content={
            "errorCode": exc.error_code,
            "code": exc.code.value,
            "message": exc.message,
        },
    )


@app.exception_handler(NotImplementedError)
async def handle_not_implemented(_: Request, exc: NotImplementedError) -> JSONResponse:
    error = get_error(ErrorCode.NOT_IMPLEMENTED)
    return JSONResponse(
        status_code=error.http_status,
        content={
            "errorCode": error.error_code,
            "code": ErrorCode.NOT_IMPLEMENTED.value,
            "message": str(exc) or error.message,
        },
    )


@app.get("/health", tags=["System"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
