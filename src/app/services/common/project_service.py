from uuid import UUID

from sqlalchemy.exc import IntegrityError

from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.core.security import AuthenticatedUser
from app.repositories.project_repository import ProjectRepository
from app.schemas.project_schema import (
    ProjectCreate,
    ProjectResponse,
    ProjectStatusUpdate,
    ProjectUpdate,
)

_DEFAULT_LOCAL_USER_ID = UUID("00000000-0000-4000-8000-000000000101")

_VALID_PROJECT_TRANSITIONS: dict[str, set[str]] = {
    "draft": {"open", "archived"},
    "open": {"closed", "archived"},
    "closed": {"open", "archived"},
    "archived": {"open", "closed"},
}


class ProjectService:
    def __init__(self, repository: ProjectRepository) -> None:
        self.repository = repository

    async def _require_course_instructor_or_ta(
        self,
        course_id: UUID,
        current_user: AuthenticatedUser | None,
    ) -> None:
        if current_user is None or current_user.is_admin:
            return
        membership = await self.repository.get_course_membership(course_id, current_user.id)
        if membership is None or membership.role not in ("instructor", "ta"):
            raise AppError(
                ErrorCode.FORBIDDEN,
                "Only course instructors or TAs can manage projects",
            )

    async def create_project(
        self,
        course_id: UUID,
        data: ProjectCreate,
        current_user: AuthenticatedUser | None = None,
    ) -> ProjectResponse:
        if not await self.repository.course_exists(course_id):
            raise AppError(ErrorCode.NOT_FOUND, "Course not found")

        await self._require_course_instructor_or_ta(course_id, current_user)

        if await self.repository.get_by_course(course_id) is not None:
            raise AppError(ErrorCode.DUPLICATE_RESOURCE, "Course already has a project")

        creator_id = data.created_by or (
            current_user.id if current_user is not None else _DEFAULT_LOCAL_USER_ID
        )
        if not await self.repository.user_exists(creator_id):
            raise AppError(ErrorCode.NOT_FOUND, "Creator user not found")

        values = data.model_dump()
        values["course_id"] = course_id
        values["title"] = data.title.strip()
        values["created_by"] = creator_id
        try:
            project = await self.repository.create(values)
        except IntegrityError as exc:
            raise AppError(ErrorCode.DUPLICATE_RESOURCE, "Course already has a project") from exc
        return ProjectResponse.model_validate(project, from_attributes=True)

    async def get_project_by_course(self, course_id: UUID) -> ProjectResponse:
        if not await self.repository.course_exists(course_id):
            raise AppError(ErrorCode.NOT_FOUND, "Course not found")
        project = await self.repository.get_by_course(course_id)
        if project is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found for this course")
        return ProjectResponse.model_validate(project, from_attributes=True)

    async def get_project(self, project_id: UUID) -> ProjectResponse:
        project = await self.repository.get(project_id)
        if project is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")
        return ProjectResponse.model_validate(project, from_attributes=True)

    async def update_project(
        self,
        project_id: UUID,
        data: ProjectUpdate,
        current_user: AuthenticatedUser | None = None,
    ) -> ProjectResponse:
        project = await self.repository.get(project_id)
        if project is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")

        await self._require_course_instructor_or_ta(project.course_id, current_user)

        updates = data.model_dump(exclude_unset=True)
        if not updates:
            return ProjectResponse.model_validate(project, from_attributes=True)

        if "status" in updates and updates["status"] is not None:
            self._validate_status_transition(project.status, updates["status"])

        if "title" in updates and updates["title"] is not None:
            updates["title"] = updates["title"].strip()

        updated = await self.repository.update(project, updates)
        return ProjectResponse.model_validate(updated, from_attributes=True)

    async def update_project_status(
        self,
        project_id: UUID,
        data: ProjectStatusUpdate,
        current_user: AuthenticatedUser | None = None,
    ) -> ProjectResponse:
        project = await self.repository.get(project_id)
        if project is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")

        await self._require_course_instructor_or_ta(project.course_id, current_user)
        self._validate_status_transition(project.status, data.status)
        if data.status == project.status:
            return ProjectResponse.model_validate(project, from_attributes=True)

        updated = await self.repository.update(project, {"status": data.status})
        return ProjectResponse.model_validate(updated, from_attributes=True)

    @staticmethod
    def _validate_status_transition(current_status: str, new_status: str) -> None:
        if new_status != current_status and new_status not in _VALID_PROJECT_TRANSITIONS.get(
            current_status, set()
        ):
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                f"Cannot transition project from '{current_status}' to '{new_status}'",
            )
