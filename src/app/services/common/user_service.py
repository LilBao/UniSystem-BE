from uuid import UUID

from sqlalchemy.exc import IntegrityError

from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.core.security import AuthenticatedUser
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import (
    CourseMembershipSummaryResponse,
    GroupMembershipSummaryResponse,
    UserCreate,
    UserListResponse,
    UserMembershipsResponse,
    UserResponse,
    UserUpdate,
)


class UserService:
    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    async def get_me(self, current_user: AuthenticatedUser) -> UserResponse:
        user = await self.repository.upsert_from_auth(
            user_id=current_user.id,
            email=current_user.email,
            display_name=current_user.display_name,
            global_role=current_user.global_role.value,
            is_active=current_user.is_active,
        )
        return UserResponse.model_validate(user, from_attributes=True)

    async def get_my_memberships(
        self, current_user: AuthenticatedUser
    ) -> UserMembershipsResponse:
        user = await self.repository.upsert_from_auth(
            user_id=current_user.id,
            email=current_user.email,
            display_name=current_user.display_name,
            global_role=current_user.global_role.value,
            is_active=current_user.is_active,
        )
        course_rows = await self.repository.list_course_memberships(user.id)
        group_rows = await self.repository.list_group_memberships(user.id)
        return UserMembershipsResponse(
            user=UserResponse.model_validate(user, from_attributes=True),
            course_memberships=[
                CourseMembershipSummaryResponse(
                    course_id=cm.course_id,
                    course_code=course.code,
                    course_name=course.name,
                    term=course.term,
                    role=cm.role,
                    project_id=project.id if project is not None else None,
                    project_title=project.title if project is not None else None,
                )
                for cm, course, project in course_rows
            ],
            group_memberships=[
                GroupMembershipSummaryResponse(
                    group_id=gm.group_id,
                    project_id=gm.project_id,
                    group_name=group.name,
                    role=gm.role,
                )
                for gm, group in group_rows
            ],
        )

    async def get_user(self, user_id: UUID) -> UserResponse:
        user = await self.repository.get(user_id)
        if user is None:
            raise AppError(ErrorCode.NOT_FOUND, "User not found")
        return UserResponse.model_validate(user, from_attributes=True)

    async def list_users(
        self,
        *,
        query: str | None = None,
        global_role: str | None = None,
        is_active: bool | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> UserListResponse:
        items, total = await self.repository.list(
            query=query,
            global_role=global_role,
            is_active=is_active,
            limit=limit,
            offset=offset,
        )
        return UserListResponse(
            items=[UserResponse.model_validate(item, from_attributes=True) for item in items],
            total=total,
            limit=limit,
            offset=offset,
        )

    async def create_user(
        self,
        data: UserCreate,
        current_user: AuthenticatedUser | None = None,
    ) -> UserResponse:
        if (
            current_user is not None
            and not current_user.is_admin
            and data.global_role == "admin"
        ):
            raise AppError(ErrorCode.FORBIDDEN, "Only admins can assign the admin role")

        normalized_email = data.email.strip().lower()
        if await self.repository.get_by_email(normalized_email) is not None:
            raise AppError(ErrorCode.DUPLICATE_RESOURCE, "Email already exists")

        values = data.model_dump(exclude_none=True)
        values["email"] = normalized_email
        values["display_name"] = data.display_name.strip()
        try:
            user = await self.repository.create(values)
        except IntegrityError as exc:
            raise AppError(ErrorCode.DUPLICATE_RESOURCE, "User already exists") from exc
        return UserResponse.model_validate(user, from_attributes=True)

    async def update_user(
        self,
        user_id: UUID,
        data: UserUpdate,
        current_user: AuthenticatedUser | None = None,
    ) -> UserResponse:
        user = await self.repository.get(user_id)
        if user is None:
            raise AppError(ErrorCode.NOT_FOUND, "User not found")

        updates = data.model_dump(exclude_unset=True)
        if not updates:
            return UserResponse.model_validate(user, from_attributes=True)

        if current_user is not None and not current_user.is_admin:
            if current_user.id != user_id:
                raise AppError(ErrorCode.FORBIDDEN, "Cannot update another user")
            if "global_role" in updates or "is_active" in updates:
                raise AppError(
                    ErrorCode.FORBIDDEN,
                    "Only admins can change global_role or is_active",
                )

        if "display_name" in updates and updates["display_name"] is not None:
            updates["display_name"] = updates["display_name"].strip()

        updated = await self.repository.update(user, updates)
        return UserResponse.model_validate(updated, from_attributes=True)
