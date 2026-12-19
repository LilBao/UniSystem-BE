import re
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

from sqlalchemy.exc import IntegrityError

from app.core.config import Settings
from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.core.security import AuthenticatedUser
from app.models.submission_model import Artifact
from app.repositories.artifact_repository import ArtifactRepository
from app.repositories.submission_repository import SubmissionRepository
from app.schemas.artifact_schema import ArtifactCreate, ArtifactResponse
from app.schemas.submission_schema import (
    PipelineRunSummary,
    SubmissionCreate,
    SubmissionDetailResponse,
    SubmissionListResponse,
    SubmissionResponse,
    SubmissionResubmitRequest,
)


class SubmissionService:
    def __init__(
        self,
        repository: SubmissionRepository,
        artifact_repository: ArtifactRepository | None = None,
        settings: Settings | None = None,
    ) -> None:
        self.repository = repository
        self.artifact_repository = artifact_repository
        self.settings = settings

    async def create_submission(
        self, data: SubmissionCreate, idempotency_key: str | None
    ) -> SubmissionResponse:
        if idempotency_key:
            existing = await self.repository.get_by_idempotency_key(idempotency_key)
            if existing is not None:
                same_request = all(
                    getattr(existing, field) == value for field, value in data.model_dump().items()
                )
                if not same_request:
                    raise AppError(
                        ErrorCode.CONFLICT,
                        "Idempotency-Key was already used for a different request",
                    )
                return SubmissionResponse.model_validate(existing, from_attributes=True)

        if not await self.repository.check_project_is_open(data.project_id):
            raise AppError(ErrorCode.INVALID_STATE_TRANSITION, "Project không mở")
        if not await self.repository.check_rubric_is_published(data.rubric_version_id):
            raise AppError(ErrorCode.INVALID_STATE_TRANSITION, "Rubric chưa publish")
        if not await self.repository.check_user_in_group(
            group_id=data.group_id,
            user_id=data.submitted_by_user_id,
        ):
            raise AppError(ErrorCode.FORBIDDEN, "User không thuộc group")

        values = data.model_dump()
        values["idempotency_key"] = idempotency_key
        try:
            entity = await self.repository.create(values)
        except IntegrityError as exc:
            raise AppError(ErrorCode.DUPLICATE_RESOURCE) from exc
        return SubmissionResponse.model_validate(entity, from_attributes=True)

    async def register_artifact(
        self, submission_id: UUID, data: ArtifactCreate
    ) -> ArtifactResponse:
        submission = await self.repository.get(submission_id)
        if submission is None:
            raise AppError(ErrorCode.SUBMISSION_NOT_FOUND)
        if submission.status != "uploaded":
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                "Submission no longer accepts source artifacts",
            )
        values = data.model_dump()
        values["submission_id"] = submission_id
        try:
            entity = await self.repository.create_artifact(values)
        except IntegrityError as exc:
            raise AppError(ErrorCode.DUPLICATE_RESOURCE) from exc
        return self._to_artifact_response(entity)

    @staticmethod
    def _to_artifact_response(entity: Artifact) -> ArtifactResponse:
        return ArtifactResponse(
            id=entity.id,
            submission_id=entity.submission_id,
            kind=entity.kind,
            version_no=entity.version_no,
            object_uri=entity.object_uri,
            media_type=entity.media_type,
            byte_size=entity.byte_size,
            sha256=entity.sha256,
            metadata=entity.metadata_json,
        )

    async def list_project_submissions(
        self,
        project_id: UUID,
        *,
        group_id: UUID | None = None,
        status: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> SubmissionListResponse:
        if await self.repository.get_project(project_id) is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")
        items, total = await self.repository.list_by_project(
            project_id,
            group_id=group_id,
            status=status,
            limit=limit,
            offset=offset,
        )
        return SubmissionListResponse(
            items=[SubmissionResponse.model_validate(item, from_attributes=True) for item in items],
            total=total,
            limit=limit,
            offset=offset,
        )

    async def list_group_submissions(
        self,
        group_id: UUID,
        *,
        limit: int = 50,
        offset: int = 0,
    ) -> SubmissionListResponse:
        if await self.repository.get_group(group_id) is None:
            raise AppError(ErrorCode.NOT_FOUND, "Group not found")
        items, total = await self.repository.list_by_group(
            group_id,
            limit=limit,
            offset=offset,
        )
        return SubmissionListResponse(
            items=[SubmissionResponse.model_validate(item, from_attributes=True) for item in items],
            total=total,
            limit=limit,
            offset=offset,
        )

    async def get_submission_detail(self, submission_id: UUID) -> SubmissionDetailResponse:
        submission = await self.repository.get(submission_id)
        if submission is None:
            raise AppError(ErrorCode.SUBMISSION_NOT_FOUND)
        artifacts = await self.repository.list_artifacts(submission_id)
        runs = await self.repository.list_pipeline_runs(submission_id)
        base = SubmissionResponse.model_validate(submission, from_attributes=True)
        return SubmissionDetailResponse(
            **base.model_dump(),
            artifacts=[self._to_artifact_response(artifact) for artifact in artifacts],
            pipeline_runs=[
                PipelineRunSummary.model_validate(run, from_attributes=True) for run in runs
            ],
        )

    async def list_submission_artifacts(self, submission_id: UUID) -> list[ArtifactResponse]:
        if await self.repository.get(submission_id) is None:
            raise AppError(ErrorCode.SUBMISSION_NOT_FOUND)
        artifacts = await self.repository.list_artifacts(submission_id)
        return [self._to_artifact_response(artifact) for artifact in artifacts]

    async def get_report_pdf_file(self, submission_id: UUID) -> tuple[Path, str]:
        if await self.repository.get(submission_id) is None:
            raise AppError(ErrorCode.SUBMISSION_NOT_FOUND)
        artifact = await self.repository.get_latest_artifact(submission_id, "report_pdf")
        if artifact is None:
            raise AppError(ErrorCode.ARTIFACT_NOT_FOUND, "Report PDF artifact not found")
        if self.artifact_repository is None or self.settings is None:
            raise AppError(
                ErrorCode.SERVICE_UNAVAILABLE,
                "Artifact storage reader is not configured",
            )
        pdf_path = await self.artifact_repository.ensure_cached(
            artifact,
            self.settings.max_report_bytes,
        )
        raw_name = (
            artifact.metadata_json.get("original_filename")
            if isinstance(artifact.metadata_json, dict)
            else None
        )
        safe_name = (
            re.sub(r"[^A-Za-z0-9._-]", "_", str(raw_name)).strip("._")
            if raw_name
            else ""
        )
        if not safe_name.lower().endswith(".pdf"):
            safe_name = f"report-{submission_id}.pdf"
        return pdf_path, safe_name

    async def resubmit_submission(
        self,
        submission_id: UUID,
        data: SubmissionResubmitRequest,
        current_user: AuthenticatedUser | None = None,
        idempotency_key: str | None = None,
    ) -> SubmissionResponse:
        original = await self.repository.get(submission_id)
        if original is None:
            raise AppError(ErrorCode.SUBMISSION_NOT_FOUND)

        actor_user_id = data.submitted_by_user_id or (
            current_user.id if current_user is not None else original.submitted_by_user_id
        )
        if (
            current_user is not None
            and not current_user.is_admin
            and actor_user_id != current_user.id
        ):
            raise AppError(
                ErrorCode.FORBIDDEN,
                "submitted_by_user_id must match the authenticated user",
            )

        rubric_version_id = data.rubric_version_id or original.rubric_version_id

        if idempotency_key:
            existing = await self.repository.get_by_idempotency_key(idempotency_key)
            if existing is not None:
                same_request = (
                    existing.project_id == original.project_id
                    and existing.group_id == original.group_id
                    and existing.submitted_by_user_id == actor_user_id
                    and existing.rubric_version_id == rubric_version_id
                )
                if not same_request:
                    raise AppError(
                        ErrorCode.CONFLICT,
                        "Idempotency-Key was already used for a different request",
                    )
                return SubmissionResponse.model_validate(existing, from_attributes=True)

        if original.status in ("validating", "processing"):
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                f"Cannot resubmit while submission is '{original.status}'",
            )

        project = await self.repository.get_project(original.project_id)
        if project is None or project.status != "open":
            raise AppError(ErrorCode.INVALID_STATE_TRANSITION, "Project không mở")

        if project.due_at is not None:
            due_at = (
                project.due_at.replace(tzinfo=UTC)
                if project.due_at.tzinfo is None
                else project.due_at
            )
            if datetime.now(UTC) > due_at:
                raise AppError(
                    ErrorCode.INVALID_STATE_TRANSITION,
                    "Project submission deadline has passed",
                )

        if not await self.repository.check_user_in_group(
            group_id=original.group_id,
            user_id=actor_user_id,
        ):
            raise AppError(ErrorCode.FORBIDDEN, "User không thuộc group")

        if not await self.repository.check_rubric_belongs_to_project_and_published(
            rubric_version_id, original.project_id
        ):
            raise AppError(ErrorCode.INVALID_STATE_TRANSITION, "Rubric chưa publish")

        next_attempt = await self.repository.get_next_attempt_no(
            original.project_id, original.group_id
        )
        values = {
            "project_id": original.project_id,
            "group_id": original.group_id,
            "submitted_by_user_id": actor_user_id,
            "rubric_version_id": rubric_version_id,
            "attempt_no": next_attempt,
            "idempotency_key": idempotency_key,
        }
        try:
            entity = await self.repository.create(values)
        except IntegrityError as exc:
            raise AppError(ErrorCode.DUPLICATE_RESOURCE) from exc
        return SubmissionResponse.model_validate(entity, from_attributes=True)

    async def archive_submission(
        self,
        submission_id: UUID,
        current_user: AuthenticatedUser | None = None,
    ) -> SubmissionResponse:
        submission = await self.repository.get(submission_id)
        if submission is None:
            raise AppError(ErrorCode.SUBMISSION_NOT_FOUND)

        if (
            current_user is not None
            and not current_user.is_admin
            and not await self.repository.check_user_in_group(
                group_id=submission.group_id,
                user_id=current_user.id,
            )
        ):
            raise AppError(ErrorCode.FORBIDDEN, "User không thuộc group")

        if submission.status in ("validating", "processing"):
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                f"Cannot archive submission while status is '{submission.status}'",
            )
        if submission.status == "archived":
            return SubmissionResponse.model_validate(submission, from_attributes=True)

        await self.repository.update_status(submission_id, "archived")
        refreshed = await self.repository.get(submission_id)
        assert refreshed is not None
        return SubmissionResponse.model_validate(refreshed, from_attributes=True)
