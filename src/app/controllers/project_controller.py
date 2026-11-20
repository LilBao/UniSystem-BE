from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.core.security import AuthenticatedUser
from app.dependencies import get_optional_current_user, get_project_service
from app.schemas.project_schema import (
    ProjectCreate,
    ProjectResponse,
    ProjectStatusUpdate,
    ProjectUpdate,
)
from app.services.common.project_service import ProjectService

router = APIRouter(prefix="/api/v1", tags=["Projects"])


@router.post(
    "/courses/{course_id}/project",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_project(
    course_id: UUID,
    body: ProjectCreate,
    service: Annotated[ProjectService, Depends(get_project_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> ProjectResponse:
    return await service.create_project(course_id, body, current_user)


@router.get("/courses/{course_id}/project", response_model=ProjectResponse)
async def get_project_by_course(
    course_id: UUID,
    service: Annotated[ProjectService, Depends(get_project_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> ProjectResponse:
    return await service.get_project_by_course(course_id)


@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: UUID,
    service: Annotated[ProjectService, Depends(get_project_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> ProjectResponse:
    return await service.get_project(project_id)


@router.patch("/projects/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: UUID,
    body: ProjectUpdate,
    service: Annotated[ProjectService, Depends(get_project_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> ProjectResponse:
    return await service.update_project(project_id, body, current_user)


@router.patch("/projects/{project_id}/status", response_model=ProjectResponse)
async def update_project_status(
    project_id: UUID,
    body: ProjectStatusUpdate,
    service: Annotated[ProjectService, Depends(get_project_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> ProjectResponse:
    return await service.update_project_status(project_id, body, current_user)
