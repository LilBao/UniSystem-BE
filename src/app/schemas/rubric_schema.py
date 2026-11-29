from datetime import datetime
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

RubricStatusLiteral = Literal["draft", "published", "retired"]


class RubricCriterionInput(BaseModel):
    code: str = Field(min_length=1, max_length=32)
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(default="", max_length=4000)
    weight: Decimal = Field(gt=Decimal("0"), le=Decimal("1"))
    min_score: Decimal = Field(default=Decimal("0"), ge=Decimal("0"))
    max_score: Decimal = Field(default=Decimal("10"), gt=Decimal("0"))
    ordinal: int = Field(ge=1)
    grading_rules: dict[str, Any] = Field(default_factory=dict)

    @field_validator("code", "title")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field must not be blank")
        return cleaned


class RubricCriterionResponse(BaseModel):
    id: UUID | None = None
    code: str
    title: str
    description: str
    weight: Decimal
    min_score: Decimal
    max_score: Decimal
    ordinal: int
    grading_rules: dict[str, Any] = Field(default_factory=dict)


class RubricSettingsConfig(BaseModel):
    name: str = Field(default="Rubric CSE (Khoa KH&KT Máy tính)", min_length=1, max_length=255)
    is_cse_default: bool = False
    score_scale: str = Field(default="Thang 10 (0 - 10)", max_length=100)
    evaluation_count_per_criterion: int = Field(default=3, ge=1, le=10)
    show_variance: bool = True
    escalate_on_disagreement: bool = True
    enable_code_audit: bool = True
    enable_ai_signal: bool = True


class RubricVersionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    policy_version: str = Field(default="1.0", min_length=1, max_length=64)
    score_scale: str = Field(default="Thang 10 (0 - 10)", max_length=100)
    evaluation_count_per_criterion: int = Field(default=3, ge=1, le=10)
    show_variance: bool = True
    escalate_on_disagreement: bool = True
    enable_code_audit: bool = True
    enable_ai_signal: bool = True
    activate: bool = True
    criteria: list[RubricCriterionInput] = Field(min_length=1)


class RubricVersionUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    score_scale: str | None = Field(default=None, max_length=100)
    evaluation_count_per_criterion: int | None = Field(default=None, ge=1, le=10)
    show_variance: bool | None = None
    escalate_on_disagreement: bool | None = None
    enable_code_audit: bool | None = None
    enable_ai_signal: bool | None = None
    criteria: list[RubricCriterionInput] | None = None


class RubricVersionResponse(BaseModel):
    id: UUID
    project_id: UUID
    version_no: int
    name: str
    is_cse_default: bool
    status: RubricStatusLiteral
    policy_version: str
    score_scale: str
    evaluation_count_per_criterion: int
    show_variance: bool
    escalate_on_disagreement: bool
    enable_code_audit: bool
    enable_ai_signal: bool
    published_at: datetime | None = None
    created_by: UUID
    created_by_name: str | None = None
    created_at: datetime
    criteria: list[RubricCriterionResponse] = Field(default_factory=list)


class RubricVersionListResponse(BaseModel):
    project_id: UUID
    active_rubric_id: UUID | None = None
    items: list[RubricVersionResponse] = Field(default_factory=list)
    total: int


class CseDefaultRubricResponse(BaseModel):
    name: str
    is_cse_default: bool = True
    policy_version: str
    score_scale: str
    evaluation_count_per_criterion: int
    show_variance: bool
    escalate_on_disagreement: bool
    enable_code_audit: bool
    enable_ai_signal: bool
    criteria: list[RubricCriterionResponse]
