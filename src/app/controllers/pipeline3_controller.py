from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.core.security import AuthenticatedUser
from app.dependencies import get_optional_current_user, get_pipeline3_service
from app.schemas.p3_schema import (
    Pipeline3DetailResult,
    Pipeline3RunRequest,
    VisualGraphResponse,
)
from app.schemas.pipeline_schema import PipelineRunResponse
from app.services.layer2.pipeline3.pipeline3_service import Pipeline3Service

router = APIRouter(prefix="/api/v1/submissions", tags=["Pipeline 3"])


@router.post("/{submission_id}/pipelines/p3", response_model=PipelineRunResponse)
async def run_pipeline3(
    submission_id: UUID,
    service: Annotated[Pipeline3Service, Depends(get_pipeline3_service)],
    body: Pipeline3RunRequest | None = None,
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> PipelineRunResponse:
    """Kích hoạt Pipeline 3: Code-Report Consistency Verification."""
    force_rerun = bool(body.force_rerun) if body is not None else False
    return await service.run(submission_id, force_rerun=force_rerun)


@router.get(
    "/{submission_id}/pipelines/p3/results",
    response_model=Pipeline3DetailResult | None,
)
async def get_pipeline3_results(
    submission_id: UUID,
    service: Annotated[Pipeline3Service, Depends(get_pipeline3_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> Pipeline3DetailResult | None:
    """Lấy chi tiết kết quả đối soát mã nguồn Pipeline 3 (verdicts, highlights, mismatches)."""
    return await service.get_results(submission_id)


@router.get("/{submission_id}/pipelines/p3/graph", response_model=VisualGraphResponse)
async def get_pipeline3_graph(
    submission_id: UUID,
    service: Annotated[Pipeline3Service, Depends(get_pipeline3_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
    filter_mode: Annotated[
        Literal["all", "mismatches_only", "important_only"],
        Query(alias="filter"),
    ] = "all",
    min_importance: Annotated[
        float,
        Query(ge=0.0, le=1.0),
    ] = 0.0,
) -> VisualGraphResponse:
    """Trả về cấu trúc đồ thị trực quan (Visual Graph) phục vụ Frontend React Flow / Cytoscape."""
    return await service.get_visual_graph(
        submission_id=submission_id,
        filter_mode=filter_mode,
        min_importance=min_importance,
    )
