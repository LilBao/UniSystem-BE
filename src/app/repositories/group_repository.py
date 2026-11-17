from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.academic_model import (
    CourseMembership,
    GroupMember,
    Project,
    ProjectGroup,
    User,
)
from app.models.submission_model import Submission


class GroupRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_project(self, project_id: UUID) -> Project | None:
        return await self.session.get(Project, project_id)

    async def get(self, group_id: UUID) -> ProjectGroup | None:
        return await self.session.get(ProjectGroup, group_id)

    async def get_by_name(self, project_id: UUID, name: str) -> ProjectGroup | None:
        statement = select(ProjectGroup).where(
            ProjectGroup.project_id == project_id,
            func.lower(ProjectGroup.name) == name.strip().lower(),
        )
        return (await self.session.scalars(statement)).one_or_none()

    async def list_by_project(
        self,
        project_id: UUID,
        *,
        status: str | None = None,
    ) -> list[ProjectGroup]:
        statement = (
            select(ProjectGroup)
            .where(ProjectGroup.project_id == project_id)
            .order_by(ProjectGroup.created_at.asc())
        )
        if status is not None:
            statement = statement.where(ProjectGroup.status == status)
        return list((await self.session.scalars(statement)).all())

    async def create_group(self, project_id: UUID, name: str) -> ProjectGroup:
        group = ProjectGroup(project_id=project_id, name=name)
        self.session.add(group)
        await self.session.flush()
        await self.session.refresh(group)
        return group

    async def update_group(self, group: ProjectGroup, values: dict[str, Any]) -> ProjectGroup:
        for key, value in values.items():
            setattr(group, key, value)
        await self.session.flush()
        await self.session.refresh(group)
        return group

    async def get_user(self, user_id: UUID) -> User | None:
        return await self.session.get(User, user_id)

    async def get_course_membership(
        self, course_id: UUID, user_id: UUID
    ) -> CourseMembership | None:
        statement = select(CourseMembership).where(
            CourseMembership.course_id == course_id,
            CourseMembership.user_id == user_id,
        )
        return (await self.session.scalars(statement)).one_or_none()

    async def get_user_group_in_project(
        self, project_id: UUID, user_id: UUID
    ) -> GroupMember | None:
        statement = select(GroupMember).where(
            GroupMember.project_id == project_id,
            GroupMember.user_id == user_id,
        )
        return (await self.session.scalars(statement)).one_or_none()

    async def get_member(self, group_id: UUID, user_id: UUID) -> GroupMember | None:
        statement = select(GroupMember).where(
            GroupMember.group_id == group_id,
            GroupMember.user_id == user_id,
        )
        return (await self.session.scalars(statement)).one_or_none()

    async def list_members(self, group_id: UUID) -> list[tuple[GroupMember, User]]:
        statement = (
            select(GroupMember, User)
            .join(User, User.id == GroupMember.user_id)
            .where(GroupMember.group_id == group_id)
            .order_by(GroupMember.joined_at.asc())
        )
        rows = (await self.session.execute(statement)).all()
        return [(row[0], row[1]) for row in rows]

    async def list_members_for_groups(
        self, group_ids: list[UUID]
    ) -> dict[UUID, list[tuple[GroupMember, User]]]:
        if not group_ids:
            return {}
        statement = (
            select(GroupMember, User)
            .join(User, User.id == GroupMember.user_id)
            .where(GroupMember.group_id.in_(group_ids))
            .order_by(GroupMember.joined_at.asc())
        )
        rows = (await self.session.execute(statement)).all()
        grouped: dict[UUID, list[tuple[GroupMember, User]]] = {gid: [] for gid in group_ids}
        for member, user in rows:
            grouped[member.group_id].append((member, user))
        return grouped

    async def add_member(
        self,
        group_id: UUID,
        project_id: UUID,
        user_id: UUID,
        role: str,
    ) -> GroupMember:
        member = GroupMember(
            group_id=group_id,
            project_id=project_id,
            user_id=user_id,
            role=role,
        )
        self.session.add(member)
        await self.session.flush()
        await self.session.refresh(member)
        return member

    async def update_member_role(self, member: GroupMember, role: str) -> GroupMember:
        member.role = role
        await self.session.flush()
        await self.session.refresh(member)
        return member

    async def remove_member(self, member: GroupMember) -> None:
        await self.session.delete(member)
        await self.session.flush()

    async def has_user_submitted_in_group(self, group_id: UUID, user_id: UUID) -> bool:
        statement = select(Submission.id).where(
            Submission.group_id == group_id,
            Submission.submitted_by_user_id == user_id,
        )
        return await self.session.scalar(statement.limit(1)) is not None
