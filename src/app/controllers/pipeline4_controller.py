from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from app.core.security import AuthenticatedUser
from app.dependencies import get_optional_current_user, get_pipeline4_service
from app.schemas.p4_schema import (
    InstructorIntegrityNoteRequest,
    InstructorNotesResponse,
    Pipeline4DetailResult,
    Pipeline4RunRequest,
)
from app.schemas.pipeline_schema import PipelineRunResponse
from app.services.layer2.pipeline4.pipeline4_service import Pipeline4Service

router = APIRouter(prefix="/api/v1/submissions", tags=["Pipeline 4"])


@router.post("/{submission_id}/pipelines/p4", response_model=PipelineRunResponse)
async def run_pipeline4(
    submission_id: UUID,
    service: Annotated[Pipeline4Service, Depends(get_pipeline4_service)],
    body: Pipeline4RunRequest | None = None,
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> PipelineRunResponse:
    """Kích hoạt Pipeline 4: Phân tích tín hiệu văn bản AI đa tầng (không chấm điểm)."""
    force_rerun = bool(body.force_rerun) if body is not None else False
    use_llm_audit = bool(body.use_llm_audit) if body is not None else True
    return await service.run(
        submission_id,
        force_rerun=force_rerun,
        use_llm_audit=use_llm_audit,
    )


@router.get(
    "/{submission_id}/pipelines/p4/results",
    response_model=Pipeline4DetailResult | None,
)
async def get_pipeline4_results(
    submission_id: UUID,
    service: Annotated[Pipeline4Service, Depends(get_pipeline4_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> Pipeline4DetailResult | None:
    """Truy vấn kết quả Pipeline 4 chi tiết mới nhất của bài nộp."""
    return await service.get_results(submission_id)


@router.post(
    "/{submission_id}/pipelines/p4/notes",
    response_model=InstructorNotesResponse,
)
async def add_pipeline4_note(
    submission_id: UUID,
    body: InstructorIntegrityNoteRequest,
    service: Annotated[Pipeline4Service, Depends(get_pipeline4_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> InstructorNotesResponse:
    """Lưu ghi chú liêm chính học thuật của giảng viên cho bài nộp."""
    default_author = (
        current_user.email if current_user and current_user.email else "Giảng viên"
    )
    return await service.add_note(submission_id, body, default_author=default_author)


@router.delete(
    "/{submission_id}/pipelines/p4/notes/{note_id}",
    response_model=InstructorNotesResponse,
)
async def delete_pipeline4_note(
    submission_id: UUID,
    note_id: str,
    service: Annotated[Pipeline4Service, Depends(get_pipeline4_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> InstructorNotesResponse:
    """Xóa ghi chú liêm chính học thuật của giảng viên."""
    return await service.delete_note(submission_id, note_id)
