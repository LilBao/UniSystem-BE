from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

ProjectStatusLiteral = Literal["draft", "open", "closed", "archived"]


class ProjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=5000)
    due_at: datetime | None = None
    max_score: Decimal = Field(default=Decimal("10"), gt=Decimal("0"))
    status: ProjectStatusLiteral = "draft"
    created_by: UUID | None = None


class ProjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=5000)
    due_at: datetime | None = None
    max_score: Decimal | None = Field(default=None, gt=Decimal("0"))
    status: ProjectStatusLiteral | None = None


class ProjectStatusUpdate(BaseModel):
    status: ProjectStatusLiteral


class ProjectResponse(BaseModel):
    id: UUID
    course_id: UUID
    title: str
    description: str | None
    due_at: datetime | None
    max_score: Decimal
    status: str
    created_by: UUID
    created_at: datetime
    updated_at: datetime
