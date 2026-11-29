from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.core.security import AuthenticatedUser
from app.dependencies import (
    get_current_user,
    get_optional_current_user,
    get_user_service,
)
from app.schemas.user_schema import (
    GlobalRoleLiteral,
    UserCreate,
    UserListResponse,
    UserMembershipsResponse,
    UserResponse,
    UserUpdate,
)
from app.services.common.user_service import UserService

router = APIRouter(prefix="/api/v1/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
async def get_me(
    service: Annotated[UserService, Depends(get_user_service)],
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
) -> UserResponse:
    return await service.get_me(current_user)


@router.get("/me/memberships", response_model=UserMembershipsResponse)
async def get_my_memberships(
    service: Annotated[UserService, Depends(get_user_service)],
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
) -> UserMembershipsResponse:
    return await service.get_my_memberships(current_user)


@router.get("", response_model=UserListResponse)
async def list_users(
    service: Annotated[UserService, Depends(get_user_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
    q: Annotated[str | None, Query(max_length=200)] = None,
    global_role: GlobalRoleLiteral | None = None,
    is_active: bool | None = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> UserListResponse:
    return await service.list_users(
        query=q,
        global_role=global_role,
        is_active=is_active,
        limit=limit,
        offset=offset,
    )


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    body: UserCreate,
    service: Annotated[UserService, Depends(get_user_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> UserResponse:
    return await service.create_user(body, current_user)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    service: Annotated[UserService, Depends(get_user_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> UserResponse:
    return await service.get_user(user_id)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    body: UserUpdate,
    service: Annotated[UserService, Depends(get_user_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> UserResponse:
    return await service.update_user(user_id, body, current_user)
