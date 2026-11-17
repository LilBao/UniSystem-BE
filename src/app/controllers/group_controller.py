from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.core.security import AuthenticatedUser
from app.dependencies import get_group_service, get_optional_current_user
from app.schemas.group_schema import (
    GroupCreate,
    GroupListResponse,
    GroupMemberAdd,
    GroupMemberResponse,
    GroupMemberUpdate,
    GroupResponse,
    GroupStatusLiteral,
    GroupUpdate,
)
from app.services.common.group_service import GroupService

router = APIRouter(prefix="/api/v1", tags=["Groups"])


@router.post(
    "/projects/{project_id}/groups",
    response_model=GroupResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_group(
    project_id: UUID,
    body: GroupCreate,
    service: Annotated[GroupService, Depends(get_group_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> GroupResponse:
    return await service.create_group(project_id, body, current_user)


@router.get("/projects/{project_id}/groups", response_model=GroupListResponse)
async def list_groups(
    project_id: UUID,
    service: Annotated[GroupService, Depends(get_group_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
    group_status: Annotated[GroupStatusLiteral | None, Query(alias="status")] = None,
) -> GroupListResponse:
    return await service.list_groups(project_id, status=group_status)


@router.get("/groups/{group_id}", response_model=GroupResponse)
async def get_group(
    group_id: UUID,
    service: Annotated[GroupService, Depends(get_group_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> GroupResponse:
    return await service.get_group(group_id)


@router.patch("/groups/{group_id}", response_model=GroupResponse)
async def update_group(
    group_id: UUID,
    body: GroupUpdate,
    service: Annotated[GroupService, Depends(get_group_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> GroupResponse:
    return await service.update_group(group_id, body, current_user)


@router.post(
    "/groups/{group_id}/members",
    response_model=GroupMemberResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_group_member(
    group_id: UUID,
    body: GroupMemberAdd,
    service: Annotated[GroupService, Depends(get_group_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> GroupMemberResponse:
    return await service.add_member(group_id, body, current_user)


@router.patch("/groups/{group_id}/members/{user_id}", response_model=GroupMemberResponse)
async def update_group_member_role(
    group_id: UUID,
    user_id: UUID,
    body: GroupMemberUpdate,
    service: Annotated[GroupService, Depends(get_group_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> GroupMemberResponse:
    return await service.update_member_role(group_id, user_id, body, current_user)


@router.delete("/groups/{group_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_group_member(
    group_id: UUID,
    user_id: UUID,
    service: Annotated[GroupService, Depends(get_group_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> Response:
    await service.remove_member(group_id, user_id, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
