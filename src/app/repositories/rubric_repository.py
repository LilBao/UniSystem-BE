from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.academic_model import CourseMembership, Project, RubricVersion, User
from app.models.evaluation_model import FinalEvaluation
from app.models.rubric_model import RubricCriterion, RubricSource
from app.models.submission_model import Submission


class RubricRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_project(self, project_id: UUID) -> Project | None:
        return await self.session.get(Project, project_id)

    async def get_course_membership(
        self, course_id: UUID, user_id: UUID
    ) -> CourseMembership | None:
        statement = select(CourseMembership).where(
            CourseMembership.course_id == course_id,
            CourseMembership.user_id == user_id,
        )
        return (await self.session.scalars(statement)).one_or_none()

    async def get_user(self, user_id: UUID) -> User | None:
        return await self.session.get(User, user_id)

    async def get_version(self, rubric_version_id: UUID) -> RubricVersion | None:
        return await self.session.get(RubricVersion, rubric_version_id)

    async def list_versions(self, project_id: UUID) -> list[RubricVersion]:
        statement = (
            select(RubricVersion)
            .where(RubricVersion.project_id == project_id)
            .order_by(RubricVersion.version_no.desc())
        )
        return list((await self.session.scalars(statement)).all())

    async def get_active_version(self, project_id: UUID) -> RubricVersion | None:
        statement = (
            select(RubricVersion)
            .where(
                RubricVersion.project_id == project_id,
                RubricVersion.status == "published",
            )
            .order_by(RubricVersion.version_no.desc())
            .limit(1)
        )
        return (await self.session.scalars(statement)).one_or_none()

    async def get_next_version_no(self, project_id: UUID) -> int:
        statement = select(func.coalesce(func.max(RubricVersion.version_no), 0)).where(
            RubricVersion.project_id == project_id
        )
        current_max = int((await self.session.scalar(statement)) or 0)
        return current_max + 1

    async def list_criteria(self, rubric_version_id: UUID) -> list[RubricCriterion]:
        statement = (
            select(RubricCriterion)
            .where(RubricCriterion.rubric_version_id == rubric_version_id)
            .order_by(RubricCriterion.ordinal.asc())
        )
        return list((await self.session.scalars(statement)).all())

    async def list_criteria_for_versions(
        self, version_ids: list[UUID]
    ) -> dict[UUID, list[RubricCriterion]]:
        if not version_ids:
            return {}
        statement = (
            select(RubricCriterion)
            .where(RubricCriterion.rubric_version_id.in_(version_ids))
            .order_by(RubricCriterion.ordinal.asc())
        )
        rows = list((await self.session.scalars(statement)).all())
        grouped: dict[UUID, list[RubricCriterion]] = {vid: [] for vid in version_ids}
        for row in rows:
            grouped[row.rubric_version_id].append(row)
        return grouped

    async def get_user_names(self, user_ids: list[UUID]) -> dict[UUID, str]:
        if not user_ids:
            return {}
        statement = select(User.id, User.display_name).where(User.id.in_(user_ids))
        rows = (await self.session.execute(statement)).all()
        return {row[0]: str(row[1]) for row in rows}

    async def has_submissions(self, rubric_version_id: UUID) -> bool:
        statement = select(Submission.id).where(
            Submission.rubric_version_id == rubric_version_id
        )
        return await self.session.scalar(statement.limit(1)) is not None

    async def has_final_evaluations(self, rubric_version_id: UUID) -> bool:
        statement = select(FinalEvaluation.id).where(
            FinalEvaluation.rubric_version_id == rubric_version_id
        )
        return await self.session.scalar(statement.limit(1)) is not None

    async def delete_version(self, version: RubricVersion) -> None:
        await self.session.execute(
            delete(RubricSource).where(RubricSource.rubric_version_id == version.id)
        )
        await self.session.execute(
            delete(RubricCriterion).where(RubricCriterion.rubric_version_id == version.id)
        )
        await self.session.delete(version)
        await self.session.flush()

    async def retire_published_versions(
        self, project_id: UUID, *, exclude_id: UUID | None = None
    ) -> None:
        statement = select(RubricVersion).where(
            RubricVersion.project_id == project_id,
            RubricVersion.status == "published",
        )
        if exclude_id is not None:
            statement = statement.where(RubricVersion.id != exclude_id)
        versions = list((await self.session.scalars(statement)).all())
        for version in versions:
            version.status = "retired"
        if versions:
            await self.session.flush()

    async def create_version_with_criteria(
        self,
        *,
        project_id: UUID,
        version_no: int,
        status: str,
        policy_version: str,
        config: dict[str, Any],
        created_by: UUID,
        criteria_values: list[dict[str, Any]],
    ) -> tuple[RubricVersion, list[RubricCriterion]]:
        now = datetime.now(UTC)
        version = RubricVersion(
            project_id=project_id,
            version_no=version_no,
            status=status,
            policy_version=policy_version,
            config=config,
            published_at=now if status == "published" else None,
            created_by=created_by,
        )
        self.session.add(version)
        await self.session.flush()
        await self.session.refresh(version)

        created_criteria: list[RubricCriterion] = []
        for item in criteria_values:
            crit = RubricCriterion(rubric_version_id=version.id, **item)
            self.session.add(crit)
            created_criteria.append(crit)
        await self.session.flush()
        for crit in created_criteria:
            await self.session.refresh(crit)
        return version, created_criteria

    async def update_version(
        self,
        version: RubricVersion,
        *,
        config: dict[str, Any] | None = None,
        criteria_values: list[dict[str, Any]] | None = None,
    ) -> tuple[RubricVersion, list[RubricCriterion]]:
        if config is not None:
            version.config = config
            await self.session.flush()
            await self.session.refresh(version)

        if criteria_values is not None:
            await self.session.execute(
                delete(RubricCriterion).where(RubricCriterion.rubric_version_id == version.id)
            )
            await self.session.flush()
            new_criteria: list[RubricCriterion] = []
            for item in criteria_values:
                crit = RubricCriterion(rubric_version_id=version.id, **item)
                self.session.add(crit)
                new_criteria.append(crit)
            await self.session.flush()
            for crit in new_criteria:
                await self.session.refresh(crit)
            return version, new_criteria

        existing_criteria = await self.list_criteria(version.id)
        return version, existing_criteria

    async def activate_version(self, version: RubricVersion) -> RubricVersion:
        await self.retire_published_versions(version.project_id, exclude_id=version.id)
        version.status = "published"
        if version.published_at is None:
            version.published_at = datetime.now(UTC)
        await self.session.flush()
        await self.session.refresh(version)
        return version
