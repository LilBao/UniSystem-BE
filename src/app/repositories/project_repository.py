from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.academic_model import Course, CourseMembership, Project, User


class ProjectRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, project_id: UUID) -> Project | None:
        return await self.session.get(Project, project_id)

    async def get_by_course(self, course_id: UUID) -> Project | None:
        statement = select(Project).where(Project.course_id == course_id)
        return (await self.session.scalars(statement)).one_or_none()

    async def course_exists(self, course_id: UUID) -> bool:
        statement = select(Course.id).where(Course.id == course_id)
        return await self.session.scalar(statement) is not None

    async def user_exists(self, user_id: UUID) -> bool:
        statement = select(User.id).where(User.id == user_id)
        return await self.session.scalar(statement) is not None

    async def get_course_membership(
        self, course_id: UUID, user_id: UUID
    ) -> CourseMembership | None:
        statement = select(CourseMembership).where(
            CourseMembership.course_id == course_id,
            CourseMembership.user_id == user_id,
        )
        return (await self.session.scalars(statement)).one_or_none()

    async def create(self, values: dict[str, Any]) -> Project:
        project = Project(**values)
        self.session.add(project)
        await self.session.flush()
        await self.session.refresh(project)
        return project

    async def update(self, project: Project, values: dict[str, Any]) -> Project:
        for key, value in values.items():
            setattr(project, key, value)
        await self.session.flush()
        await self.session.refresh(project)
        return project
