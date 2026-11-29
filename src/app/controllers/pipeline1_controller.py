import logging
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from app.core.security import AuthenticatedUser
from app.dependencies import get_optional_current_user, get_pipeline1_service
from app.schemas.p1_schema import (
    DefenseQuestionCreateRequest,
    DefenseQuestionsResponse,
    GenerateDefenseQuestionsRequest,
    Pipeline1Config,
    Pipeline1DetailResult,
)
from app.schemas.pipeline_schema import PipelineRunResponse
from app.services.layer2.pipeline1.pipeline1_service import Pipeline1Service

logger = logging.getLogger("uvicorn.error")

router = APIRouter(prefix="/api/v1/submissions", tags=["Pipeline 1"])


@router.post("/{submission_id}/pipelines/p1", response_model=PipelineRunResponse)
async def run_pipeline1(
    submission_id: UUID,
    service: Annotated[Pipeline1Service, Depends(get_pipeline1_service)],
    config: Pipeline1Config | None = None,
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> PipelineRunResponse:
    """Kích hoạt chạy Pipeline 1: Tóm tắt & Đánh giá theo Rubric (G-EVAL CoT / Baseline)."""
    logger.info("Pipeline 1 request received: submission_id=%s, config=%s", submission_id, config)
    return await service.run(submission_id, config=config)


@router.get(
    "/{submission_id}/pipelines/p1/results",
    response_model=Pipeline1DetailResult | None,
)
async def get_pipeline1_results(
    submission_id: UUID,
    service: Annotated[Pipeline1Service, Depends(get_pipeline1_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> Pipeline1DetailResult | None:
    """Lấy chi tiết kết quả đánh giá Rubric (điểm tiêu chí, phương sai, giải trình, tóm tắt)."""
    return await service.get_results(submission_id)


@router.post(
    "/{submission_id}/pipelines/p1/defense-questions",
    response_model=DefenseQuestionsResponse,
)
async def generate_more_defense_questions(
    submission_id: UUID,
    service: Annotated[Pipeline1Service, Depends(get_pipeline1_service)],
    body: GenerateDefenseQuestionsRequest | None = None,
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> DefenseQuestionsResponse:
    """Sinh nhanh thêm câu hỏi phản biện bằng AI (1 lượt LLM) và lưu vào DB."""
    req = body or GenerateDefenseQuestionsRequest()
    return await service.generate_more_defense_questions(submission_id, req)


@router.post(
    "/{submission_id}/pipelines/p1/defense-questions/manual",
    response_model=DefenseQuestionsResponse,
)
async def add_manual_defense_question(
    submission_id: UUID,
    body: DefenseQuestionCreateRequest,
    service: Annotated[Pipeline1Service, Depends(get_pipeline1_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> DefenseQuestionsResponse:
    """Giảng viên tự thêm câu hỏi phản biện vào danh sách vấn đáp."""
    return await service.add_manual_defense_question(submission_id, body)


@router.delete(
    "/{submission_id}/pipelines/p1/defense-questions/{question_index}",
    response_model=DefenseQuestionsResponse,
)
async def delete_defense_question(
    submission_id: UUID,
    question_index: int,
    service: Annotated[Pipeline1Service, Depends(get_pipeline1_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> DefenseQuestionsResponse:
    """Xóa một câu hỏi phản biện theo chỉ mục."""
    return await service.delete_defense_question(submission_id, question_index)
