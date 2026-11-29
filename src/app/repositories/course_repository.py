from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.academic_model import Course, CourseMembership, User


class CourseRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, course_id: UUID) -> Course | None:
        return await self.session.get(Course, course_id)

    async def get_by_code_and_term(self, code: str, term: str) -> Course | None:
        statement = select(Course).where(
            func.lower(Course.code) == code.strip().lower(),
            func.lower(Course.term) == term.strip().lower(),
        )
        return (await self.session.scalars(statement)).one_or_none()

    async def user_exists(self, user_id: UUID) -> bool:
        statement = select(User.id).where(User.id == user_id)
        return await self.session.scalar(statement) is not None

    async def list_courses(
        self,
        *,
        term: str | None = None,
        status: str | None = None,
        member_user_id: UUID | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Course], int]:
        count_stmt = select(func.count()).select_from(Course)
        list_stmt = select(Course).order_by(Course.created_at.desc()).limit(limit).offset(offset)

        if member_user_id is not None:
            count_stmt = count_stmt.join(
                CourseMembership, CourseMembership.course_id == Course.id
            ).where(CourseMembership.user_id == member_user_id)
            list_stmt = list_stmt.join(
                CourseMembership, CourseMembership.course_id == Course.id
            ).where(CourseMembership.user_id == member_user_id)

        if term is not None and term.strip():
            cond = Course.term == term.strip()
            count_stmt = count_stmt.where(cond)
            list_stmt = list_stmt.where(cond)
        if status is not None:
            cond_status = Course.status == status
            count_stmt = count_stmt.where(cond_status)
            list_stmt = list_stmt.where(cond_status)

        total = int((await self.session.scalar(count_stmt)) or 0)
        items = list((await self.session.scalars(list_stmt)).all())
        return items, total

    async def create(self, values: dict[str, Any]) -> Course:
        course = Course(**values)
        self.session.add(course)
        await self.session.flush()
        await self.session.refresh(course)
        return course

    async def update(self, course: Course, values: dict[str, Any]) -> Course:
        for key, value in values.items():
            setattr(course, key, value)
        await self.session.flush()
        await self.session.refresh(course)
        return course

    async def get_membership(
        self, course_id: UUID, user_id: UUID
    ) -> CourseMembership | None:
        statement = select(CourseMembership).where(
            CourseMembership.course_id == course_id,
            CourseMembership.user_id == user_id,
        )
        return (await self.session.scalars(statement)).one_or_none()

    async def count_instructors(self, course_id: UUID) -> int:
        statement = (
            select(func.count())
            .select_from(CourseMembership)
            .where(
                CourseMembership.course_id == course_id,
                CourseMembership.role == "instructor",
            )
        )
        return int((await self.session.scalar(statement)) or 0)

    async def list_members(self, course_id: UUID) -> list[tuple[CourseMembership, User]]:
        statement = (
            select(CourseMembership, User)
            .join(User, User.id == CourseMembership.user_id)
            .where(CourseMembership.course_id == course_id)
            .order_by(CourseMembership.created_at.asc())
        )
        rows = (await self.session.execute(statement)).all()
        return [(row[0], row[1]) for row in rows]

    async def add_member(self, course_id: UUID, user_id: UUID, role: str) -> CourseMembership:
        membership = CourseMembership(course_id=course_id, user_id=user_id, role=role)
        self.session.add(membership)
        await self.session.flush()
        await self.session.refresh(membership)
        return membership

    async def update_member_role(
        self, membership: CourseMembership, role: str
    ) -> CourseMembership:
        membership.role = role
        await self.session.flush()
        await self.session.refresh(membership)
        return membership

    async def remove_member(self, membership: CourseMembership) -> None:
        await self.session.delete(membership)
        await self.session.flush()

    async def get_user(self, user_id: UUID) -> User | None:
        return await self.session.get(User, user_id)

    async def ensure_shadow_user(
        self,
        *,
        user_id: UUID,
        email: str,
        display_name: str,
        global_role: str,
        is_active: bool = True,
    ) -> User:
        existing = await self.session.get(User, user_id)
        if existing is not None:
            return existing
        normalized_email = email.strip().lower() or f"{user_id}@auth.local"
        user = User(
            id=user_id,
            email=normalized_email,
            display_name=display_name.strip() or normalized_email,
            global_role=global_role,
            is_active=is_active,
        )
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user
