from uuid import UUID

from sqlalchemy.exc import IntegrityError

from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.core.security import AuthenticatedUser
from app.models.academic_model import GroupMember, ProjectGroup, User
from app.repositories.group_repository import GroupRepository
from app.schemas.group_schema import (
    GroupCreate,
    GroupListResponse,
    GroupMemberAdd,
    GroupMemberResponse,
    GroupMemberUpdate,
    GroupResponse,
    GroupUpdate,
)

MAX_GROUP_MEMBERS = 3


class GroupService:
    def __init__(self, repository: GroupRepository) -> None:
        self.repository = repository

    @staticmethod
    def _to_member_response(member: GroupMember, user: User) -> GroupMemberResponse:
        return GroupMemberResponse(
            group_id=member.group_id,
            project_id=member.project_id,
            user_id=member.user_id,
            role=member.role,
            email=user.email,
            display_name=user.display_name,
            joined_at=member.joined_at,
        )

    def _to_group_response(
        self,
        group: ProjectGroup,
        member_rows: list[tuple[GroupMember, User]],
    ) -> GroupResponse:
        return GroupResponse(
            id=group.id,
            project_id=group.project_id,
            name=group.name,
            status=group.status,
            created_at=group.created_at,
            updated_at=group.updated_at,
            members=[self._to_member_response(member, user) for member, user in member_rows],
        )

    async def _is_course_staff(self, course_id: UUID, user_id: UUID) -> bool:
        membership = await self.repository.get_course_membership(course_id, user_id)
        return membership is not None and membership.role in ("instructor", "ta")

    async def _require_group_manager(
        self,
        group: ProjectGroup,
        current_user: AuthenticatedUser | None,
        *,
        allow_self_user_id: UUID | None = None,
    ) -> None:
        if current_user is None or current_user.is_admin:
            return
        project = await self.repository.get_project(group.project_id)
        if project is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")
        if await self._is_course_staff(project.course_id, current_user.id):
            return
        if allow_self_user_id is not None and current_user.id == allow_self_user_id:
            return
        member = await self.repository.get_member(group.id, current_user.id)
        if member is not None and member.role == "leader":
            return
        raise AppError(ErrorCode.FORBIDDEN, "Insufficient permissions to manage this group")

    async def _validate_user_can_join_project_group(
        self,
        *,
        course_id: UUID,
        project_id: UUID,
        user_id: UUID,
    ) -> User:
        user = await self.repository.get_user(user_id)
        if user is None:
            raise AppError(ErrorCode.NOT_FOUND, f"User {user_id} not found")
        if await self.repository.get_course_membership(course_id, user_id) is None:
            raise AppError(
                ErrorCode.FORBIDDEN,
                f"User {user_id} is not enrolled in the course for this project",
            )
        if await self.repository.get_user_group_in_project(project_id, user_id) is not None:
            raise AppError(
                ErrorCode.CONFLICT,
                f"User {user_id} already belongs to a group in this project",
            )
        return user

    async def create_group(
        self,
        project_id: UUID,
        data: GroupCreate,
        current_user: AuthenticatedUser | None = None,
    ) -> GroupResponse:
        project = await self.repository.get_project(project_id)
        if project is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")
        if project.status == "archived":
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                "Cannot create groups in an archived project",
            )

        if (
            current_user is not None
            and not current_user.is_admin
            and await self.repository.get_course_membership(project.course_id, current_user.id)
            is None
        ):
            raise AppError(ErrorCode.FORBIDDEN, "User is not enrolled in this course")

        group_name = data.name.strip()
        if await self.repository.get_by_name(project_id, group_name) is not None:
            raise AppError(
                ErrorCode.DUPLICATE_RESOURCE,
                "A group with this name already exists in the project",
            )

        leader_id = data.leader_user_id or (
            current_user.id if current_user is not None else None
        )

        # Deduplicate requested initial members while preserving role priority (leader > member)
        initial_members: list[tuple[UUID, str]] = []
        seen_ids: set[UUID] = set()
        if leader_id is not None:
            initial_members.append((leader_id, "leader"))
            seen_ids.add(leader_id)
        for member_id in data.member_user_ids:
            if member_id not in seen_ids:
                initial_members.append((member_id, "member"))
                seen_ids.add(member_id)

        if len(initial_members) > MAX_GROUP_MEMBERS:
            raise AppError(
                ErrorCode.BAD_REQUEST,
                f"Mỗi nhóm đồ án chỉ cho phép tối đa {MAX_GROUP_MEMBERS} sinh viên",
            )

        validated_users: dict[UUID, User] = {}
        for uid, _role in initial_members:
            validated_users[uid] = await self._validate_user_can_join_project_group(
                course_id=project.course_id,
                project_id=project_id,
                user_id=uid,
            )

        try:
            group = await self.repository.create_group(project_id, group_name)
            member_rows: list[tuple[GroupMember, User]] = []
            for uid, role in initial_members:
                member = await self.repository.add_member(group.id, project_id, uid, role)
                member_rows.append((member, validated_users[uid]))
        except IntegrityError as exc:
            raise AppError(ErrorCode.DUPLICATE_RESOURCE, "Group or member conflict") from exc

        return self._to_group_response(group, member_rows)

    async def list_groups(
        self,
        project_id: UUID,
        *,
        status: str | None = None,
    ) -> GroupListResponse:
        if await self.repository.get_project(project_id) is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")
        groups = await self.repository.list_by_project(project_id, status=status)
        members_by_group = await self.repository.list_members_for_groups(
            [group.id for group in groups]
        )
        items = [
            self._to_group_response(group, members_by_group.get(group.id, []))
            for group in groups
        ]
        return GroupListResponse(items=items, total=len(items))

    async def get_group(self, group_id: UUID) -> GroupResponse:
        group = await self.repository.get(group_id)
        if group is None:
            raise AppError(ErrorCode.NOT_FOUND, "Group not found")
        member_rows = await self.repository.list_members(group_id)
        return self._to_group_response(group, member_rows)

    async def update_group(
        self,
        group_id: UUID,
        data: GroupUpdate,
        current_user: AuthenticatedUser | None = None,
    ) -> GroupResponse:
        group = await self.repository.get(group_id)
        if group is None:
            raise AppError(ErrorCode.NOT_FOUND, "Group not found")

        await self._require_group_manager(group, current_user)

        updates = data.model_dump(exclude_unset=True)
        if not updates:
            member_rows = await self.repository.list_members(group_id)
            return self._to_group_response(group, member_rows)

        if "name" in updates and updates["name"] is not None:
            new_name = updates["name"].strip()
            existing = await self.repository.get_by_name(group.project_id, new_name)
            if existing is not None and existing.id != group.id:
                raise AppError(
                    ErrorCode.DUPLICATE_RESOURCE,
                    "A group with this name already exists in the project",
                )
            updates["name"] = new_name

        updated = await self.repository.update_group(group, updates)
        member_rows = await self.repository.list_members(group_id)
        return self._to_group_response(updated, member_rows)

    async def add_member(
        self,
        group_id: UUID,
        data: GroupMemberAdd,
        current_user: AuthenticatedUser | None = None,
    ) -> GroupMemberResponse:
        group = await self.repository.get(group_id)
        if group is None:
            raise AppError(ErrorCode.NOT_FOUND, "Group not found")
        if group.status != "active":
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                f"Cannot add members when group status is '{group.status}'",
            )

        await self._require_group_manager(group, current_user)

        project = await self.repository.get_project(group.project_id)
        if project is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")

        if await self.repository.get_member(group_id, data.user_id) is not None:
            raise AppError(ErrorCode.DUPLICATE_RESOURCE, "User is already in this group")

        current_members = await self.repository.list_members(group_id)
        if len(current_members) >= MAX_GROUP_MEMBERS:
            raise AppError(
                ErrorCode.CONFLICT,
                f"Mỗi nhóm đồ án chỉ cho phép tối đa {MAX_GROUP_MEMBERS} sinh viên",
            )

        user = await self._validate_user_can_join_project_group(
            course_id=project.course_id,
            project_id=group.project_id,
            user_id=data.user_id,
        )

        member = await self.repository.add_member(
            group_id, group.project_id, data.user_id, data.role
        )
        return self._to_member_response(member, user)

    async def update_member_role(
        self,
        group_id: UUID,
        user_id: UUID,
        data: GroupMemberUpdate,
        current_user: AuthenticatedUser | None = None,
    ) -> GroupMemberResponse:
        group = await self.repository.get(group_id)
        if group is None:
            raise AppError(ErrorCode.NOT_FOUND, "Group not found")
        if group.status != "active":
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                f"Cannot modify members when group status is '{group.status}'",
            )

        await self._require_group_manager(group, current_user)

        member = await self.repository.get_member(group_id, user_id)
        if member is None:
            raise AppError(ErrorCode.NOT_FOUND, "Group member not found")

        user = await self.repository.get_user(user_id)
        if user is None:
            raise AppError(ErrorCode.NOT_FOUND, "User not found")

        updated = await self.repository.update_member_role(member, data.role)
        return self._to_member_response(updated, user)

    async def remove_member(
        self,
        group_id: UUID,
        user_id: UUID,
        current_user: AuthenticatedUser | None = None,
    ) -> None:
        group = await self.repository.get(group_id)
        if group is None:
            raise AppError(ErrorCode.NOT_FOUND, "Group not found")
        if group.status != "active":
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                f"Cannot remove members when group status is '{group.status}'",
            )

        await self._require_group_manager(group, current_user, allow_self_user_id=user_id)

        member = await self.repository.get_member(group_id, user_id)
        if member is None:
            raise AppError(ErrorCode.NOT_FOUND, "Group member not found")

        if await self.repository.has_user_submitted_in_group(group_id, user_id):
            raise AppError(
                ErrorCode.CONFLICT,
                "Cannot remove a member who has existing submissions in this group",
            )

        await self.repository.remove_member(member)
