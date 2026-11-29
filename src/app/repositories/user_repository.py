import builtins
from typing import Any
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.academic_model import (
    Course,
    CourseMembership,
    GroupMember,
    Project,
    ProjectGroup,
    User,
)


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, user_id: UUID) -> User | None:
        return await self.session.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(func.lower(User.email) == email.strip().lower())
        return (await self.session.scalars(statement)).one_or_none()

    async def list(
        self,
        *,
        query: str | None = None,
        global_role: str | None = None,
        is_active: bool | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[User], int]:
        filters: list[Any] = []
        if query and query.strip():
            pattern = f"%{query.strip()}%"
            filters.append(
                or_(
                    User.email.ilike(pattern),
                    User.display_name.ilike(pattern),
                )
            )
        if global_role is not None:
            filters.append(User.global_role == global_role)
        if is_active is not None:
            filters.append(User.is_active == is_active)

        count_stmt = select(func.count()).select_from(User)
        list_stmt = select(User).order_by(User.created_at.desc()).limit(limit).offset(offset)
        for cond in filters:
            count_stmt = count_stmt.where(cond)
            list_stmt = list_stmt.where(cond)

        total = int((await self.session.scalar(count_stmt)) or 0)
        items = list((await self.session.scalars(list_stmt)).all())
        return items, total

    async def create(self, values: dict[str, Any]) -> User:
        user = User(**values)
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def update(self, user: User, values: dict[str, Any]) -> User:
        for key, value in values.items():
            setattr(user, key, value)
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def upsert_from_auth(
        self,
        *,
        user_id: UUID,
        email: str,
        display_name: str,
        global_role: str,
        is_active: bool = True,
    ) -> User:
        """Ensure an authenticated user from UniSystem-Auth exists as a local shadow user."""
        normalized_email = email.strip().lower()
        clean_name = display_name.strip() or normalized_email
        existing = await self.get(user_id)
        if existing is not None:
            changed = False
            if normalized_email and existing.email != normalized_email:
                other = await self.get_by_email(normalized_email)
                if other is None or other.id == existing.id:
                    existing.email = normalized_email
                    changed = True
            if existing.display_name != clean_name:
                existing.display_name = clean_name
                changed = True
            if existing.global_role != global_role:
                existing.global_role = global_role
                changed = True
            if existing.is_active != is_active:
                existing.is_active = is_active
                changed = True
            if changed:
                await self.session.flush()
                await self.session.refresh(existing)
            return existing

        by_email = await self.get_by_email(normalized_email) if normalized_email else None
        if by_email is not None:
            return by_email

        return await self.create(
            {
                "id": user_id,
                "email": normalized_email or f"{user_id}@auth.local",
                "display_name": clean_name,
                "global_role": global_role,
                "is_active": is_active,
            }
        )

    async def list_course_memberships(
        self, user_id: UUID
    ) -> builtins.list[tuple[CourseMembership, Course, Project | None]]:
        statement = (
            select(CourseMembership, Course, Project)
            .join(Course, Course.id == CourseMembership.course_id)
            .outerjoin(Project, Project.course_id == Course.id)
            .where(CourseMembership.user_id == user_id)
            .order_by(Course.created_at.desc())
        )
        rows = (await self.session.execute(statement)).all()
        return [(row[0], row[1], row[2]) for row in rows]

    async def list_group_memberships(
        self, user_id: UUID
    ) -> builtins.list[tuple[GroupMember, ProjectGroup]]:
        statement = (
            select(GroupMember, ProjectGroup)
            .join(ProjectGroup, ProjectGroup.id == GroupMember.group_id)
            .where(GroupMember.user_id == user_id)
            .order_by(GroupMember.joined_at.desc())
        )
        rows = (await self.session.execute(statement)).all()
        return [(row[0], row[1]) for row in rows]
