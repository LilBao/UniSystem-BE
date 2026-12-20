from enum import StrEnum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class AISignalLevel(StrEnum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"


class Pipeline4RunRequest(BaseModel):
    force_rerun: bool = False
    use_llm_audit: bool = True


class InstructorIntegrityNoteRequest(BaseModel):
    note: str = Field(min_length=1, max_length=2000)
    segment_id: UUID | None = None
    author_name: str | None = None


class InstructorIntegrityNote(BaseModel):
    id: str
    note: str
    segment_id: str | None = None
    author_name: str = "Giảng viên"
    created_at: str


class SegmentStylometryMetrics(BaseModel):
    word_count: int = 0
    sentence_count: int = 0
    avg_sentence_length: float = 0.0
    sentence_length_std: float = 0.0
    burstiness_index: float = 0.5
    uniformity_score: float = 0.0
    lexical_diversity: float = 0.5
    repetition_score: float = 0.0
    template_marker_score: float = 0.0
    specificity_score: float = 0.5
    style_shift_score: float = 0.0
    matched_markers: list[str] = Field(default_factory=list)


class SegmentSignalDetail(BaseModel):
    segment_id: UUID
    page_no: int
    section_title: str | None = None
    text_excerpt: str
    word_count: int
    stylometry_score: float = Field(ge=0.0, le=1.0)
    llm_audit_score: float | None = Field(default=None, ge=0.0, le=1.0)
    combined_score: float = Field(ge=0.0, le=1.0)
    level: AISignalLevel
    reasons: list[str] = Field(default_factory=list)
    llm_rationale: str | None = None
    verification_question: str | None = None
    metrics: SegmentStylometryMetrics = Field(default_factory=SegmentStylometryMetrics)


class SectionStyleProfile(BaseModel):
    section_title: str
    page_start: int
    segment_count: int
    word_count: int
    mean_signal_score: float = Field(ge=0.0, le=1.0)
    level: AISignalLevel
    style_shift_from_doc: float = Field(ge=0.0, le=1.0)


class EligibilitySummary(BaseModel):
    total_blocks: int = 0
    eligible_blocks: int = 0
    excluded_blocks: int = 0
    analyzed_segments: int = 0
    analyzed_word_count: int = 0
    exclusion_breakdown: dict[str, int] = Field(default_factory=dict)


class LLMSegmentAuditOutput(BaseModel):
    signal_score: float = Field(ge=0.0, le=1.0)
    rationale: str
    verification_question: str | None = None


class Pipeline4DetailResult(BaseModel):
    submission_id: UUID
    pipeline_run_id: UUID
    ai_signal_id: UUID
    status: str
    level: AISignalLevel
    raw_score: float = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)
    uncertainty: float = Field(ge=0.0, le=1.0)
    requires_review: bool = False
    language: str
    domain: str
    threshold_profile: str
    detector_version: str
    model_version: str | None = None
    duration_seconds: float | None = None
    academic_score_effect: float = 0.0
    disclaimer: str
    recommendation: str
    warning_reasons: list[str] = Field(default_factory=list)
    eligibility: EligibilitySummary = Field(default_factory=EligibilitySummary)
    aggregate_metrics: dict[str, float] = Field(default_factory=dict)
    section_profiles: list[SectionStyleProfile] = Field(default_factory=list)
    segments: list[SegmentSignalDetail] = Field(default_factory=list)
    instructor_notes: list[InstructorIntegrityNote] = Field(default_factory=list)
    created_at: Any = None


class InstructorNotesResponse(BaseModel):
    submission_id: UUID
    instructor_notes: list[InstructorIntegrityNote] = Field(default_factory=list)
