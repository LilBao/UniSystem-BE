import logging
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, status
from fastapi.responses import FileResponse

from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.core.security import AuthenticatedUser
from app.dependencies import (
    get_layer1_service,
    get_optional_current_user,
    get_submission_service,
)
from app.schemas.artifact_schema import ArtifactCreate, ArtifactResponse
from app.schemas.pipeline_schema import PipelineRunResponse
from app.schemas.submission_schema import (
    SubmissionCreate,
    SubmissionDetailResponse,
    SubmissionListResponse,
    SubmissionResponse,
    SubmissionResubmitRequest,
    SubmissionStatusLiteral,
)
from app.services.common.submission_service import SubmissionService
from app.services.layer1.layer1_service import Layer1Service

router = APIRouter(prefix="/api/v1/submissions", tags=["Submissions"])
scoped_router = APIRouter(prefix="/api/v1", tags=["Submissions"])
logger = logging.getLogger("uvicorn.error")


@router.post("", response_model=SubmissionResponse, status_code=status.HTTP_201_CREATED)
async def create_submission(
    body: SubmissionCreate,
    service: Annotated[SubmissionService, Depends(get_submission_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> SubmissionResponse:
    if (
        current_user is not None
        and not current_user.is_admin
        and body.submitted_by_user_id != current_user.id
    ):
        raise AppError(
            ErrorCode.FORBIDDEN,
            "submitted_by_user_id must match the authenticated user",
        )
    return await service.create_submission(body, idempotency_key)


@router.post(
    "/{submission_id}/artifacts",
    response_model=ArtifactResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_artifact(
    submission_id: UUID,
    body: ArtifactCreate,
    service: Annotated[SubmissionService, Depends(get_submission_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> ArtifactResponse:
    return await service.register_artifact(submission_id, body)


@router.post("/{submission_id}/submit", response_model=PipelineRunResponse)
async def submit_submission(
    submission_id: UUID,
    service: Annotated[Layer1Service, Depends(get_layer1_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> PipelineRunResponse:
    logger.info("Layer 1 request received: submission_id=%s", submission_id)
    return await service.submit(submission_id)


@router.get("/{submission_id}", response_model=SubmissionDetailResponse)
async def get_submission_detail(
    submission_id: UUID,
    service: Annotated[SubmissionService, Depends(get_submission_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> SubmissionDetailResponse:
    return await service.get_submission_detail(submission_id)


@router.get("/{submission_id}/artifacts", response_model=list[ArtifactResponse])
async def list_submission_artifacts(
    submission_id: UUID,
    service: Annotated[SubmissionService, Depends(get_submission_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> list[ArtifactResponse]:
    return await service.list_submission_artifacts(submission_id)


@router.get("/{submission_id}/report-pdf")
async def get_submission_report_pdf(
    submission_id: UUID,
    service: Annotated[SubmissionService, Depends(get_submission_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> FileResponse:
    pdf_path, filename = await service.get_report_pdf_file(submission_id)
    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="{filename}"',
            "Cache-Control": "private, max-age=3600",
        },
    )


@router.post(
    "/{submission_id}/resubmit",
    response_model=SubmissionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def resubmit_submission(
    submission_id: UUID,
    service: Annotated[SubmissionService, Depends(get_submission_service)],
    body: SubmissionResubmitRequest | None = None,
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> SubmissionResponse:
    return await service.resubmit_submission(
        submission_id,
        body or SubmissionResubmitRequest(),
        current_user,
        idempotency_key,
    )


@router.post("/{submission_id}/archive", response_model=SubmissionResponse)
async def archive_submission(
    submission_id: UUID,
    service: Annotated[SubmissionService, Depends(get_submission_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> SubmissionResponse:
    return await service.archive_submission(submission_id, current_user)


@scoped_router.get("/projects/{project_id}/submissions", response_model=SubmissionListResponse)
async def list_project_submissions(
    project_id: UUID,
    service: Annotated[SubmissionService, Depends(get_submission_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
    group_id: UUID | None = None,
    submission_status: Annotated[SubmissionStatusLiteral | None, Query(alias="status")] = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> SubmissionListResponse:
    return await service.list_project_submissions(
        project_id,
        group_id=group_id,
        status=submission_status,
        limit=limit,
        offset=offset,
    )


@scoped_router.get("/groups/{group_id}/submissions", response_model=SubmissionListResponse)
async def list_group_submissions(
    group_id: UUID,
    service: Annotated[SubmissionService, Depends(get_submission_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> SubmissionListResponse:
    return await service.list_group_submissions(
        group_id,
        limit=limit,
        offset=offset,
    )
