from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.artifact_schema import ArtifactResponse

SubmissionStatusLiteral = Literal[
    "uploaded",
    "validating",
    "processing",
    "requires_review",
    "completed",
    "failed",
    "archived",
]


class SubmissionCreate(BaseModel):
    project_id: UUID
    group_id: UUID
    submitted_by_user_id: UUID
    rubric_version_id: UUID
    attempt_no: int = Field(default=1, gt=0)


class SubmissionResubmitRequest(BaseModel):
    submitted_by_user_id: UUID | None = None
    rubric_version_id: UUID | None = None


class SubmissionResponse(SubmissionCreate):
    id: UUID
    status: str
    submitted_at: datetime | None = None
    completed_at: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class PipelineRunSummary(BaseModel):
    id: UUID
    pipeline: str
    status: str
    attempt_no: int
    started_at: datetime | None = None
    finished_at: datetime | None = None
    created_at: datetime


class SubmissionDetailResponse(SubmissionResponse):
    artifacts: list[ArtifactResponse] = Field(default_factory=list)
    pipeline_runs: list[PipelineRunSummary] = Field(default_factory=list)


class SubmissionListResponse(BaseModel):
    items: list[SubmissionResponse]
    total: int
    limit: int
    offset: int
