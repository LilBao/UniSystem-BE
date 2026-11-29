from datetime import UTC, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.attributes import flag_modified

from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.models.evaluation_model import AISignal, PipelineResult
from app.models.layer1_model import DocumentBlock, DocumentSection
from app.models.pipeline_model import PipelineRun
from app.models.submission_model import Artifact
from app.schemas.p4_schema import (
    AISignalLevel,
    EligibilitySummary,
    InstructorIntegrityNote,
    InstructorNotesResponse,
    Pipeline4DetailResult,
    SectionStyleProfile,
    SegmentSignalDetail,
)
from app.services.layer2.pipeline4.stylometry_analyzer import RawDocumentBlock

DEFAULT_DISCLAIMER = (
    "Đây là tín hiệu văn phong tham khảo, không phải kết luận vi phạm học thuật. "
    "Không tự động trừ điểm và không tham gia tính điểm học thuật."
)


class P4Repository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_document_blocks(self, submission_id: UUID) -> list[RawDocumentBlock]:
        """Lấy toàn bộ DocumentBlock thuộc báo cáo PDF mới nhất của submission."""
        artifact_stmt = (
            select(Artifact.id)
            .where(Artifact.submission_id == submission_id)
            .order_by(Artifact.version_no.desc(), Artifact.created_at.desc())
        )
        artifact_ids = list((await self.session.scalars(artifact_stmt)).all())
        if not artifact_ids:
            return []

        stmt = (
            select(
                DocumentBlock.id,
                DocumentBlock.page_no,
                DocumentBlock.reading_order,
                DocumentBlock.block_type,
                DocumentBlock.text_content,
                DocumentBlock.confidence,
                DocumentSection.title,
            )
            .outerjoin(DocumentSection, DocumentSection.id == DocumentBlock.section_id)
            .where(DocumentBlock.artifact_id.in_(artifact_ids))
            .order_by(DocumentBlock.page_no.asc(), DocumentBlock.reading_order.asc())
        )
        rows = list((await self.session.execute(stmt)).all())
        return [
            RawDocumentBlock(
                block_id=row[0],
                page_no=int(row[1]),
                reading_order=int(row[2]),
                block_type=str(row[3] or "paragraph"),
                text_content=str(row[4] or ""),
                confidence=float(row[5]) if row[5] is not None else None,
                section_title=str(row[6]) if row[6] is not None else None,
            )
            for row in rows
        ]

    async def save_result(
        self,
        *,
        submission_id: UUID,
        pipeline_run_id: UUID,
        language: str,
        domain: str,
        raw_score: float,
        level: AISignalLevel,
        confidence: float,
        uncertainty: float,
        threshold_profile: str,
        detector_version: str,
        requires_review: bool,
        recommendation: str,
        warning_reasons: list[str],
        eligibility: EligibilitySummary,
        aggregate_metrics: dict[str, float],
        section_profiles: list[SectionStyleProfile],
        segments: list[SegmentSignalDetail],
        llm_audited_count: int,
    ) -> AISignal:
        """Lưu kết quả Pipeline 4 vào pipeline_results và ai_signals."""
        flagged_segment_ids = [
            s.segment_id
            for s in segments
            if s.level in (AISignalLevel.MODERATE, AISignalLevel.HIGH)
        ]

        # Giữ nguyên ghi chú giảng viên từ lần chạy trước (nếu có) khi chạy lại P4
        existing_notes = await self._load_existing_notes(submission_id)

        stylometric_payload: dict[str, Any] = {
            "recommendation": recommendation,
            "warning_reasons": warning_reasons,
            "eligibility": eligibility.model_dump(mode="json"),
            "aggregate_metrics": aggregate_metrics,
            "section_profiles": [p.model_dump(mode="json") for p in section_profiles],
            "segments": [s.model_dump(mode="json") for s in segments],
            "llm_audited_count": llm_audited_count,
            "instructor_notes": existing_notes,
        }

        reason_codes = [f"AI_SIGNAL_{level.value.upper()}"]
        if llm_audited_count > 0:
            reason_codes.append("HYBRID_STYLOMETRY_LLM")
        else:
            reason_codes.append("STYLOMETRY_ONLY")

        pr_status = "requires_review" if requires_review else "succeeded"
        pipeline_result = PipelineResult(
            id=uuid4(),
            pipeline_run_id=pipeline_run_id,
            subject_type="submission",
            subject_id=submission_id,
            status=pr_status,
            verdict=level.value,
            confidence=Decimal(str(round(confidence, 4))),
            reason_codes=reason_codes,
            escalation_history=(
                ["ELIGIBILITY", "STYLOMETRY", "LLM_AUDIT"]
                if llm_audited_count > 0
                else ["ELIGIBILITY", "STYLOMETRY"]
            ),
            result={
                "level": level.value,
                "raw_score": raw_score,
                "uncertainty": uncertainty,
                "requires_review": requires_review,
                "recommendation": recommendation,
                "warning_reasons": warning_reasons,
                "llm_audited_count": llm_audited_count,
            },
        )
        self.session.add(pipeline_result)
        await self.session.flush()

        signal_row = AISignal(
            id=uuid4(),
            pipeline_result_id=pipeline_result.id,
            submission_id=submission_id,
            language=language,
            domain=domain,
            raw_score=float(raw_score),
            level=level.value,
            confidence=Decimal(str(round(confidence, 4))),
            uncertainty=Decimal(str(round(uncertainty, 4))),
            threshold_profile=threshold_profile,
            detector_version=detector_version,
            stylometric_signals=stylometric_payload,
            segment_ids=flagged_segment_ids,
            requires_review=requires_review,
            academic_score_effect=Decimal("0"),
            disclaimer=DEFAULT_DISCLAIMER,
        )
        self.session.add(signal_row)
        await self.session.flush()
        return signal_row

    async def get_latest_detail_result(
        self, submission_id: UUID
    ) -> Pipeline4DetailResult | None:
        """Truy vấn kết quả Pipeline 4 chi tiết mới nhất của submission."""
        row = await self._get_latest_signal_and_run(submission_id)
        if row is None:
            return None

        signal, run = row
        payload = (
            signal.stylometric_signals if isinstance(signal.stylometric_signals, dict) else {}
        )

        eligibility_raw = payload.get("eligibility")
        eligibility = (
            EligibilitySummary.model_validate(eligibility_raw)
            if isinstance(eligibility_raw, dict)
            else EligibilitySummary()
        )

        segments: list[SegmentSignalDetail] = []
        for raw_seg in payload.get("segments", []):
            try:
                segments.append(SegmentSignalDetail.model_validate(raw_seg))
            except Exception:
                pass

        section_profiles: list[SectionStyleProfile] = []
        for raw_sec in payload.get("section_profiles", []):
            try:
                section_profiles.append(SectionStyleProfile.model_validate(raw_sec))
            except Exception:
                pass

        notes: list[InstructorIntegrityNote] = []
        for raw_note in payload.get("instructor_notes", []):
            try:
                notes.append(InstructorIntegrityNote.model_validate(raw_note))
            except Exception:
                pass

        agg_raw = payload.get("aggregate_metrics")
        agg_metrics = (
            {str(k): float(v) for k, v in agg_raw.items()}
            if isinstance(agg_raw, dict)
            else {}
        )

        duration_seconds: float | None = None
        if run.started_at and run.finished_at:
            duration_seconds = round((run.finished_at - run.started_at).total_seconds(), 2)

        level = AISignalLevel(signal.level)
        return Pipeline4DetailResult(
            submission_id=submission_id,
            pipeline_run_id=run.id,
            ai_signal_id=signal.id,
            status=run.status,
            level=level,
            raw_score=float(signal.raw_score),
            confidence=float(signal.confidence),
            uncertainty=(
                float(signal.uncertainty)
                if signal.uncertainty is not None
                else round(1.0 - float(signal.confidence), 4)
            ),
            requires_review=bool(signal.requires_review),
            language=signal.language,
            domain=signal.domain,
            threshold_profile=signal.threshold_profile,
            detector_version=signal.detector_version,
            model_version=run.model_version,
            duration_seconds=duration_seconds,
            academic_score_effect=0.0,
            disclaimer=signal.disclaimer or DEFAULT_DISCLAIMER,
            recommendation=str(
                payload.get(
                    "recommendation",
                    "Đối chiếu ngữ cảnh báo cáo và trao đổi trực tiếp với sinh viên khi vấn đáp.",
                )
            ),
            warning_reasons=[str(r) for r in payload.get("warning_reasons", [])],
            eligibility=eligibility,
            aggregate_metrics=agg_metrics,
            section_profiles=section_profiles,
            segments=segments,
            instructor_notes=notes,
            created_at=signal.created_at,
        )

    async def add_instructor_note(
        self,
        *,
        submission_id: UUID,
        note: str,
        segment_id: UUID | None = None,
        author_name: str = "Giảng viên",
    ) -> InstructorNotesResponse:
        row = await self._get_latest_signal_and_run(submission_id)
        if row is None:
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                "Pipeline 4 must be executed before adding instructor notes",
            )
        signal, _ = row
        payload = (
            dict(signal.stylometric_signals)
            if isinstance(signal.stylometric_signals, dict)
            else {}
        )
        raw_notes = list(payload.get("instructor_notes", []))
        new_note = InstructorIntegrityNote(
            id=str(uuid4()),
            note=note.strip(),
            segment_id=str(segment_id) if segment_id else None,
            author_name=author_name.strip() or "Giảng viên",
            created_at=datetime.now(UTC).isoformat(),
        )
        raw_notes.insert(0, new_note.model_dump(mode="json"))
        payload["instructor_notes"] = raw_notes
        signal.stylometric_signals = payload
        flag_modified(signal, "stylometric_signals")
        await self.session.flush()

        return InstructorNotesResponse(
            submission_id=submission_id,
            instructor_notes=[InstructorIntegrityNote.model_validate(n) for n in raw_notes],
        )

    async def delete_instructor_note(
        self,
        *,
        submission_id: UUID,
        note_id: str,
    ) -> InstructorNotesResponse:
        row = await self._get_latest_signal_and_run(submission_id)
        if row is None:
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                "Pipeline 4 result not found for submission",
            )
        signal, _ = row
        payload = (
            dict(signal.stylometric_signals)
            if isinstance(signal.stylometric_signals, dict)
            else {}
        )
        raw_notes = [
            n
            for n in list(payload.get("instructor_notes", []))
            if isinstance(n, dict) and str(n.get("id", "")) != note_id
        ]
        payload["instructor_notes"] = raw_notes
        signal.stylometric_signals = payload
        flag_modified(signal, "stylometric_signals")
        await self.session.flush()

        return InstructorNotesResponse(
            submission_id=submission_id,
            instructor_notes=[InstructorIntegrityNote.model_validate(n) for n in raw_notes],
        )

    async def _get_latest_signal_and_run(
        self, submission_id: UUID
    ) -> tuple[AISignal, PipelineRun] | None:
        stmt = (
            select(AISignal, PipelineRun)
            .join(PipelineResult, PipelineResult.id == AISignal.pipeline_result_id)
            .join(PipelineRun, PipelineRun.id == PipelineResult.pipeline_run_id)
            .where(
                AISignal.submission_id == submission_id,
                PipelineRun.pipeline == "P4",
            )
            .order_by(PipelineRun.started_at.desc(), AISignal.created_at.desc())
            .limit(1)
        )
        res = (await self.session.execute(stmt)).first()
        if res is None:
            return None
        return res[0], res[1]

    async def _load_existing_notes(self, submission_id: UUID) -> list[dict[str, Any]]:
        row = await self._get_latest_signal_and_run(submission_id)
        if row is None:
            return []
        signal, _ = row
        if isinstance(signal.stylometric_signals, dict):
            notes = signal.stylometric_signals.get("instructor_notes", [])
            if isinstance(notes, list):
                return [n for n in notes if isinstance(n, dict)]
        return []
