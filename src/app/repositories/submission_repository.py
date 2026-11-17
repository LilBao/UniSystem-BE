from typing import Any, cast
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.academic_model import GroupMember, Project, ProjectGroup, RubricVersion
from app.models.pipeline_model import PipelineRun
from app.models.submission_model import Artifact, Submission


class SubmissionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def check_project_is_open(self, project_id: UUID) -> bool:
        statement = select(Project.id).where(
            Project.id == project_id,
            Project.status == "open",
        )
        return await self.session.scalar(statement) is not None

    async def check_rubric_is_published(self, rubric_version_id: UUID) -> bool:
        statement = select(RubricVersion.id).where(
            RubricVersion.id == rubric_version_id,
            RubricVersion.status == "published",
        )
        return await self.session.scalar(statement) is not None

    async def check_user_in_group(self, group_id: UUID, user_id: UUID) -> bool:
        statement = select(GroupMember.user_id).where(
            GroupMember.group_id == group_id,
            GroupMember.user_id == user_id,
        )
        return await self.session.scalar(statement) is not None

    async def create(self, values: dict[str, Any]) -> Submission:
        submission = Submission(**values)
        self.session.add(submission)
        await self.session.flush()
        await self.session.refresh(submission)
        return submission

    async def get_for_update(self, submission_id: UUID) -> Submission | None:
        statement = select(Submission).where(Submission.id == submission_id).with_for_update()
        return (await self.session.scalars(statement)).one_or_none()

    async def list_artifacts(self, submission_id: UUID) -> list[Artifact]:
        statement = (
            select(Artifact)
            .where(Artifact.submission_id == submission_id)
            .order_by(Artifact.kind, Artifact.version_no.desc())
        )
        return list((await self.session.scalars(statement)).all())

    async def get(self, submission_id: UUID) -> Submission | None:
        return await self.session.get(Submission, submission_id)

    async def get_by_idempotency_key(self, idempotency_key: str) -> Submission | None:
        statement = select(Submission).where(Submission.idempotency_key == idempotency_key)
        return (await self.session.scalars(statement)).one_or_none()

    async def get_latest_artifact(self, submission_id: UUID, kind: str) -> Artifact | None:
        statement = (
            select(Artifact)
            .where(
                Artifact.submission_id == submission_id,
                Artifact.kind == kind,
            )
            .order_by(Artifact.version_no.desc())
            .limit(1)
        )
        return (await self.session.scalars(statement)).one_or_none()

    async def get_latest_artifact_id(self, submission_id: UUID, kind: str) -> UUID | None:
        statement = (
            select(Artifact.id)
            .where(
                Artifact.submission_id == submission_id,
                Artifact.kind == kind,
            )
            .order_by(Artifact.version_no.desc())
            .limit(1)
        )
        return cast(UUID | None, await self.session.scalar(statement))

    async def create_artifact(self, values: dict[str, Any]) -> Artifact:
        artifact_values = dict(values)
        artifact_values["metadata_json"] = artifact_values.pop("metadata", {})
        artifact = Artifact(**artifact_values)
        self.session.add(artifact)
        await self.session.flush()
        await self.session.refresh(artifact)
        return artifact

    async def update_status(self, submission_id: UUID, new_status: str) -> None:
        submission = await self.session.get(Submission, submission_id)
        if submission is None:
            return
        submission.status = new_status
        await self.session.flush()

    async def get_project(self, project_id: UUID) -> Project | None:
        return await self.session.get(Project, project_id)

    async def get_group(self, group_id: UUID) -> ProjectGroup | None:
        return await self.session.get(ProjectGroup, group_id)

    async def check_rubric_belongs_to_project_and_published(
        self, rubric_version_id: UUID, project_id: UUID
    ) -> bool:
        statement = select(RubricVersion.id).where(
            RubricVersion.id == rubric_version_id,
            RubricVersion.project_id == project_id,
            RubricVersion.status == "published",
        )
        return await self.session.scalar(statement) is not None

    async def get_next_attempt_no(self, project_id: UUID, group_id: UUID) -> int:
        # Lock group row to serialize concurrent resubmission attempts
        group_lock_stmt = (
            select(ProjectGroup.id)
            .where(ProjectGroup.id == group_id)
            .with_for_update()
        )
        await self.session.scalar(group_lock_stmt)

        max_stmt = select(func.coalesce(func.max(Submission.attempt_no), 0)).where(
            Submission.project_id == project_id,
            Submission.group_id == group_id,
        )
        current_max = int((await self.session.scalar(max_stmt)) or 0)
        return current_max + 1

    async def list_by_project(
        self,
        project_id: UUID,
        *,
        group_id: UUID | None = None,
        status: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Submission], int]:
        count_stmt = (
            select(func.count())
            .select_from(Submission)
            .where(Submission.project_id == project_id)
        )
        list_stmt = (
            select(Submission)
            .where(Submission.project_id == project_id)
            .order_by(Submission.submitted_at.desc(), Submission.attempt_no.desc())
            .limit(limit)
            .offset(offset)
        )
        if group_id is not None:
            count_stmt = count_stmt.where(Submission.group_id == group_id)
            list_stmt = list_stmt.where(Submission.group_id == group_id)
        if status is not None:
            count_stmt = count_stmt.where(Submission.status == status)
            list_stmt = list_stmt.where(Submission.status == status)

        total = int((await self.session.scalar(count_stmt)) or 0)
        items = list((await self.session.scalars(list_stmt)).all())
        return items, total

    async def list_by_group(
        self,
        group_id: UUID,
        *,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Submission], int]:
        count_stmt = (
            select(func.count())
            .select_from(Submission)
            .where(Submission.group_id == group_id)
        )
        list_stmt = (
            select(Submission)
            .where(Submission.group_id == group_id)
            .order_by(Submission.attempt_no.desc(), Submission.submitted_at.desc())
            .limit(limit)
            .offset(offset)
        )
        total = int((await self.session.scalar(count_stmt)) or 0)
        items = list((await self.session.scalars(list_stmt)).all())
        return items, total

    async def list_pipeline_runs(self, submission_id: UUID) -> list[PipelineRun]:
        statement = (
            select(PipelineRun)
            .where(PipelineRun.submission_id == submission_id)
            .order_by(PipelineRun.created_at.desc())
        )
        return list((await self.session.scalars(statement)).all())
