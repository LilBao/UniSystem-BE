from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from app.dependencies import get_pipeline2_service
from app.schemas.p2_schema import Pipeline2DetailResult
from app.schemas.pipeline_schema import PipelineRunResponse
from app.services.layer2.pipeline2.pipeline2_service import Pipeline2Service

router = APIRouter(prefix="/api/v1/submissions", tags=["Pipeline 2"])


@router.post("/{submission_id}/pipelines/p2", response_model=PipelineRunResponse)
async def run_pipeline2(
    submission_id: UUID,
    service: Annotated[Pipeline2Service, Depends(get_pipeline2_service)],
) -> PipelineRunResponse:
    """Kích hoạt Pipeline 2: Thẩm định trích dẫn tài liệu tham khảo (Citation Verification)."""
    return await service.run(submission_id)


@router.get(
    "/{submission_id}/pipelines/p2/results",
    response_model=Pipeline2DetailResult | None,
)
async def get_pipeline2_results(
    submission_id: UUID,
    service: Annotated[Pipeline2Service, Depends(get_pipeline2_service)],
) -> Pipeline2DetailResult | None:
    """Lấy chi tiết kết quả thẩm định trích dẫn Pipeline 2 (tài liệu tham khảo, đối soát claim, verdict)."""
    return await service.get_results(submission_id)
