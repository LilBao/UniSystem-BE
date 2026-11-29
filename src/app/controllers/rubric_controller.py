from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from app.core.security import AuthenticatedUser
from app.dependencies import get_optional_current_user, get_rubric_service
from app.schemas.rubric_schema import (
    CseDefaultRubricResponse,
    RubricVersionCreate,
    RubricVersionListResponse,
    RubricVersionResponse,
    RubricVersionUpdate,
)
from app.services.common.rubric_service import RubricService

router = APIRouter(prefix="/api/v1", tags=["Rubrics"])


@router.get("/rubrics/cse-default", response_model=CseDefaultRubricResponse)
async def get_cse_default_rubric(
    service: Annotated[RubricService, Depends(get_rubric_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> CseDefaultRubricResponse:
    """Trả về bộ Rubric CSE mặc định (Khoa KH&KT Máy tính)."""
    return service.get_cse_default_template()


@router.get("/projects/{project_id}/rubrics", response_model=RubricVersionListResponse)
async def list_project_rubrics(
    project_id: UUID,
    service: Annotated[RubricService, Depends(get_rubric_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> RubricVersionListResponse:
    """Liệt kê toàn bộ các phiên bản rubric của đề án (kèm bộ đang áp dụng)."""
    return await service.list_project_rubrics(project_id)


@router.get("/projects/{project_id}/rubrics/active", response_model=RubricVersionResponse)
async def get_active_project_rubric(
    project_id: UUID,
    service: Annotated[RubricService, Depends(get_rubric_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> RubricVersionResponse:
    """Lấy phiên bản rubric đang áp dụng (nếu chưa có sẽ tự dùng Rubric CSE chuẩn)."""
    return await service.get_active_rubric(project_id)


@router.post(
    "/projects/{project_id}/rubrics",
    response_model=RubricVersionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_project_rubric(
    project_id: UUID,
    body: RubricVersionCreate,
    service: Annotated[RubricService, Depends(get_rubric_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> RubricVersionResponse:
    """Giảng viên chủ động tạo một bộ rubric mới cho đề án."""
    return await service.create_rubric_version(project_id, body, current_user)


@router.post("/projects/{project_id}/rubrics/apply-cse", response_model=RubricVersionResponse)
async def apply_cse_default_rubric(
    project_id: UUID,
    service: Annotated[RubricService, Depends(get_rubric_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> RubricVersionResponse:
    """Áp dụng bộ Rubric CSE mặc định (Khoa KH&KT Máy tính) làm bộ chấm điểm hiện tại."""
    return await service.apply_cse_default(project_id, current_user)


@router.put("/rubrics/{rubric_version_id}", response_model=RubricVersionResponse)
async def update_rubric_version(
    rubric_version_id: UUID,
    body: RubricVersionUpdate,
    service: Annotated[RubricService, Depends(get_rubric_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> RubricVersionResponse:
    """Cập nhật bộ rubric do giảng viên tạo (nếu chưa bị khóa bởi bài nộp)."""
    return await service.update_rubric_version(rubric_version_id, body, current_user)


@router.post("/rubrics/{rubric_version_id}/activate", response_model=RubricVersionResponse)
async def activate_rubric_version(
    rubric_version_id: UUID,
    service: Annotated[RubricService, Depends(get_rubric_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> RubricVersionResponse:
    """Chọn một phiên bản rubric cụ thể làm bộ đang áp dụng chấm điểm cho đề án."""
    return await service.activate_rubric_version(rubric_version_id, current_user)


@router.delete("/rubrics/{rubric_version_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_rubric_version(
    rubric_version_id: UUID,
    service: Annotated[RubricService, Depends(get_rubric_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> Response:
    """Xóa một phiên bản rubric do giảng viên tạo (nếu chưa có bài nộp sử dụng)."""
    await service.delete_rubric_version(rubric_version_id, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
