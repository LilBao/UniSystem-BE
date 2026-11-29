from uuid import UUID

from sqlalchemy.exc import IntegrityError

from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.core.security import AuthenticatedUser, GlobalRole, Permission
from app.repositories.course_repository import CourseRepository
from app.schemas.course_schema import (
    CourseCreate,
    CourseListResponse,
    CourseMemberAdd,
    CourseMemberBatchAdd,
    CourseMemberListResponse,
    CourseMemberResponse,
    CourseMemberUpdate,
    CourseResponse,
    CourseUpdate,
)

_DEFAULT_LOCAL_USER_ID = UUID("00000000-0000-4000-8000-000000000101")

_VALID_COURSE_TRANSITIONS: dict[str, set[str]] = {
    "draft": {"active", "archived"},
    "active": {"archived"},
    "archived": {"active"},
}


class CourseService:
    def __init__(self, repository: CourseRepository) -> None:
        self.repository = repository

    async def _require_course_staff(
        self,
        course_id: UUID,
        current_user: AuthenticatedUser | None,
        *,
        allowed_roles: tuple[str, ...] = ("instructor", "ta"),
    ) -> None:
        if current_user is None or current_user.is_admin:
            return
        membership = await self.repository.get_membership(course_id, current_user.id)
        if membership is None or membership.role not in allowed_roles:
            raise AppError(ErrorCode.FORBIDDEN, "Insufficient course permissions")

    async def create_course(
        self,
        data: CourseCreate,
        current_user: AuthenticatedUser | None = None,
    ) -> CourseResponse:
        if (
            current_user is not None
            and not current_user.is_admin
            and not current_user.has_permission(Permission.COURSE_CREATE)
            and current_user.global_role != GlobalRole.INSTRUCTOR
        ):
            raise AppError(ErrorCode.FORBIDDEN, "Not allowed to create courses")

        creator_id = data.created_by or (
            current_user.id if current_user is not None else _DEFAULT_LOCAL_USER_ID
        )
        if not await self.repository.user_exists(creator_id):
            if current_user is not None and creator_id == current_user.id:
                await self.repository.ensure_shadow_user(
                    user_id=current_user.id,
                    email=current_user.email,
                    display_name=current_user.display_name,
                    global_role=current_user.global_role.value,
                    is_active=current_user.is_active,
                )
            else:
                raise AppError(ErrorCode.NOT_FOUND, "Creator user not found")

        code = data.code.strip()
        term = data.term.strip()
        if await self.repository.get_by_code_and_term(code, term) is not None:
            raise AppError(
                ErrorCode.DUPLICATE_RESOURCE,
                "Course with this code and term already exists",
            )

        try:
            course = await self.repository.create(
                {
                    "code": code,
                    "name": data.name.strip(),
                    "term": term,
                    "status": data.status,
                    "created_by": creator_id,
                }
            )
            await self.repository.add_member(course.id, creator_id, "instructor")
        except IntegrityError as exc:
            raise AppError(ErrorCode.DUPLICATE_RESOURCE, "Course already exists") from exc

        return CourseResponse.model_validate(course, from_attributes=True)

    async def list_courses(
        self,
        *,
        term: str | None = None,
        status: str | None = None,
        member_user_id: UUID | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> CourseListResponse:
        items, total = await self.repository.list_courses(
            term=term,
            status=status,
            member_user_id=member_user_id,
            limit=limit,
            offset=offset,
        )
        return CourseListResponse(
            items=[CourseResponse.model_validate(item, from_attributes=True) for item in items],
            total=total,
            limit=limit,
            offset=offset,
        )

    async def get_course(self, course_id: UUID) -> CourseResponse:
        course = await self.repository.get(course_id)
        if course is None:
            raise AppError(ErrorCode.NOT_FOUND, "Course not found")
        return CourseResponse.model_validate(course, from_attributes=True)

    async def update_course(
        self,
        course_id: UUID,
        data: CourseUpdate,
        current_user: AuthenticatedUser | None = None,
    ) -> CourseResponse:
        course = await self.repository.get(course_id)
        if course is None:
            raise AppError(ErrorCode.NOT_FOUND, "Course not found")

        await self._require_course_staff(course_id, current_user, allowed_roles=("instructor",))

        updates = data.model_dump(exclude_unset=True)
        if not updates:
            return CourseResponse.model_validate(course, from_attributes=True)

        if "status" in updates and updates["status"] is not None:
            new_status = updates["status"]
            if new_status != course.status and new_status not in _VALID_COURSE_TRANSITIONS.get(
                course.status, set()
            ):
                raise AppError(
                    ErrorCode.INVALID_STATE_TRANSITION,
                    f"Cannot transition course from '{course.status}' to '{new_status}'",
                )

        if "name" in updates and updates["name"] is not None:
            updates["name"] = updates["name"].strip()
        if "term" in updates and updates["term"] is not None:
            updates["term"] = updates["term"].strip()

        try:
            updated = await self.repository.update(course, updates)
        except IntegrityError as exc:
            raise AppError(ErrorCode.DUPLICATE_RESOURCE, "Course code/term conflict") from exc
        return CourseResponse.model_validate(updated, from_attributes=True)

    async def list_members(self, course_id: UUID) -> CourseMemberListResponse:
        if await self.repository.get(course_id) is None:
            raise AppError(ErrorCode.NOT_FOUND, "Course not found")
        rows = await self.repository.list_members(course_id)
        items = [
            CourseMemberResponse(
                course_id=membership.course_id,
                user_id=membership.user_id,
                role=membership.role,
                email=user.email,
                display_name=user.display_name,
                created_at=membership.created_at,
            )
            for membership, user in rows
        ]
        return CourseMemberListResponse(items=items, total=len(items))

    async def add_member(
        self,
        course_id: UUID,
        data: CourseMemberAdd,
        current_user: AuthenticatedUser | None = None,
    ) -> CourseMemberResponse:
        if await self.repository.get(course_id) is None:
            raise AppError(ErrorCode.NOT_FOUND, "Course not found")

        await self._require_course_staff(course_id, current_user)

        user = await self.repository.get_user(data.user_id)
        if user is None:
            raise AppError(ErrorCode.NOT_FOUND, "User not found")

        if await self.repository.get_membership(course_id, data.user_id) is not None:
            raise AppError(ErrorCode.DUPLICATE_RESOURCE, "User is already a member of this course")

        membership = await self.repository.add_member(course_id, data.user_id, data.role)
        return CourseMemberResponse(
            course_id=membership.course_id,
            user_id=membership.user_id,
            role=membership.role,
            email=user.email,
            display_name=user.display_name,
            created_at=membership.created_at,
        )

    async def add_members_batch(
        self,
        course_id: UUID,
        data: CourseMemberBatchAdd,
        current_user: AuthenticatedUser | None = None,
    ) -> CourseMemberListResponse:
        if await self.repository.get(course_id) is None:
            raise AppError(ErrorCode.NOT_FOUND, "Course not found")

        await self._require_course_staff(course_id, current_user)

        seen_user_ids: set[UUID] = set()
        results: list[CourseMemberResponse] = []
        for item in data.members:
            if item.user_id in seen_user_ids:
                raise AppError(ErrorCode.BAD_REQUEST, "Duplicate user_id in batch request")
            seen_user_ids.add(item.user_id)

            user = await self.repository.get_user(item.user_id)
            if user is None:
                raise AppError(ErrorCode.NOT_FOUND, f"User {item.user_id} not found")
            if await self.repository.get_membership(course_id, item.user_id) is not None:
                raise AppError(
                    ErrorCode.DUPLICATE_RESOURCE,
                    f"User {item.user_id} is already a member of this course",
                )
            membership = await self.repository.add_member(course_id, item.user_id, item.role)
            results.append(
                CourseMemberResponse(
                    course_id=membership.course_id,
                    user_id=membership.user_id,
                    role=membership.role,
                    email=user.email,
                    display_name=user.display_name,
                    created_at=membership.created_at,
                )
            )
        return CourseMemberListResponse(items=results, total=len(results))

    async def update_member_role(
        self,
        course_id: UUID,
        user_id: UUID,
        data: CourseMemberUpdate,
        current_user: AuthenticatedUser | None = None,
    ) -> CourseMemberResponse:
        if await self.repository.get(course_id) is None:
            raise AppError(ErrorCode.NOT_FOUND, "Course not found")

        await self._require_course_staff(course_id, current_user, allowed_roles=("instructor",))

        membership = await self.repository.get_membership(course_id, user_id)
        if membership is None:
            raise AppError(ErrorCode.NOT_FOUND, "Course membership not found")

        if (
            membership.role == "instructor"
            and data.role != "instructor"
            and await self.repository.count_instructors(course_id) <= 1
        ):
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                "Cannot demote the last instructor of the course",
            )

        user = await self.repository.get_user(user_id)
        if user is None:
            raise AppError(ErrorCode.NOT_FOUND, "User not found")

        updated = await self.repository.update_member_role(membership, data.role)
        return CourseMemberResponse(
            course_id=updated.course_id,
            user_id=updated.user_id,
            role=updated.role,
            email=user.email,
            display_name=user.display_name,
            created_at=updated.created_at,
        )

    async def remove_member(
        self,
        course_id: UUID,
        user_id: UUID,
        current_user: AuthenticatedUser | None = None,
    ) -> None:
        if await self.repository.get(course_id) is None:
            raise AppError(ErrorCode.NOT_FOUND, "Course not found")

        await self._require_course_staff(course_id, current_user)

        membership = await self.repository.get_membership(course_id, user_id)
        if membership is None:
            raise AppError(ErrorCode.NOT_FOUND, "Course membership not found")

        if (
            membership.role == "instructor"
            and await self.repository.count_instructors(course_id) <= 1
        ):
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                "Cannot remove the last instructor of the course",
            )

        await self.repository.remove_member(membership)
