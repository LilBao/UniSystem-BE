from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.core.security import AuthenticatedUser
from app.dependencies import get_course_service, get_optional_current_user
from app.schemas.course_schema import (
    CourseCreate,
    CourseListResponse,
    CourseMemberAdd,
    CourseMemberBatchAdd,
    CourseMemberListResponse,
    CourseMemberResponse,
    CourseMemberUpdate,
    CourseResponse,
    CourseStatusLiteral,
    CourseUpdate,
)
from app.services.common.course_service import CourseService

router = APIRouter(prefix="/api/v1/courses", tags=["Courses"])


@router.post("", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
async def create_course(
    body: CourseCreate,
    service: Annotated[CourseService, Depends(get_course_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> CourseResponse:
    return await service.create_course(body, current_user)


@router.get("", response_model=CourseListResponse)
async def list_courses(
    service: Annotated[CourseService, Depends(get_course_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
    term: str | None = None,
    course_status: Annotated[CourseStatusLiteral | None, Query(alias="status")] = None,
    member_user_id: UUID | None = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> CourseListResponse:
    return await service.list_courses(
        term=term,
        status=course_status,
        member_user_id=member_user_id,
        limit=limit,
        offset=offset,
    )


@router.get("/{course_id}", response_model=CourseResponse)
async def get_course(
    course_id: UUID,
    service: Annotated[CourseService, Depends(get_course_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> CourseResponse:
    return await service.get_course(course_id)


@router.patch("/{course_id}", response_model=CourseResponse)
async def update_course(
    course_id: UUID,
    body: CourseUpdate,
    service: Annotated[CourseService, Depends(get_course_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> CourseResponse:
    return await service.update_course(course_id, body, current_user)


@router.get("/{course_id}/members", response_model=CourseMemberListResponse)
async def list_course_members(
    course_id: UUID,
    service: Annotated[CourseService, Depends(get_course_service)],
    _current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> CourseMemberListResponse:
    return await service.list_members(course_id)


@router.post(
    "/{course_id}/members",
    response_model=CourseMemberResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_course_member(
    course_id: UUID,
    body: CourseMemberAdd,
    service: Annotated[CourseService, Depends(get_course_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> CourseMemberResponse:
    return await service.add_member(course_id, body, current_user)


@router.post(
    "/{course_id}/members/batch",
    response_model=CourseMemberListResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_course_members_batch(
    course_id: UUID,
    body: CourseMemberBatchAdd,
    service: Annotated[CourseService, Depends(get_course_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> CourseMemberListResponse:
    return await service.add_members_batch(course_id, body, current_user)


@router.patch("/{course_id}/members/{user_id}", response_model=CourseMemberResponse)
async def update_course_member_role(
    course_id: UUID,
    user_id: UUID,
    body: CourseMemberUpdate,
    service: Annotated[CourseService, Depends(get_course_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> CourseMemberResponse:
    return await service.update_member_role(course_id, user_id, body, current_user)


@router.delete("/{course_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_course_member(
    course_id: UUID,
    user_id: UUID,
    service: Annotated[CourseService, Depends(get_course_service)],
    current_user: Annotated[
        AuthenticatedUser | None,
        Depends(get_optional_current_user),
    ] = None,
) -> Response:
    await service.remove_member(course_id, user_id, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
