import asyncio
import hashlib
import json
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from app.adapters.llm_ai_signal_auditor import LLMAISignalAuditor
from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.repositories.p4_repository import P4Repository
from app.repositories.pipeline_repository import PipelineRepository
from app.repositories.submission_repository import SubmissionRepository
from app.schemas.p4_schema import (
    AISignalLevel,
    InstructorIntegrityNoteRequest,
    InstructorNotesResponse,
    Pipeline4DetailResult,
    SegmentSignalDetail,
)
from app.schemas.pipeline_schema import PipelineRunResponse
from app.services.layer2.pipeline4.stylometry_analyzer import (
    StylometryAnalyzer,
    score_to_level,
)


class Pipeline4Service:
    """Pipeline 4: Hybrid Multi-Signal AI Text Signals (Stylometry + Targeted LLM Audit)."""

    def __init__(
        self,
        submission_repository: SubmissionRepository,
        pipeline_repository: PipelineRepository,
        p4_repository: P4Repository,
        stylometry_analyzer: StylometryAnalyzer,
        llm_auditor: LLMAISignalAuditor | None = None,
        max_llm_segments: int = 5,
        llm_concurrency: int = 2,
    ) -> None:
        self.submission_repository = submission_repository
        self.pipeline_repository = pipeline_repository
        self.p4_repository = p4_repository
        self.stylometry_analyzer = stylometry_analyzer
        self.llm_auditor = llm_auditor
        self.max_llm_segments = max_llm_segments
        self.llm_concurrency = llm_concurrency

    async def run(
        self,
        submission_id: UUID,
        *,
        force_rerun: bool = False,
        use_llm_audit: bool = True,
    ) -> PipelineRunResponse:
        """Thực thi Pipeline 4: Phân tích tín hiệu văn bản AI đa tầng (không chấm điểm)."""
        submission = await self.submission_repository.get(submission_id)
        if submission is None:
            raise AppError(ErrorCode.SUBMISSION_NOT_FOUND)

        layer1_run = await self.pipeline_repository.get_latest_succeeded(submission_id, "L1")
        if layer1_run is None:
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                "Layer 1 must succeed before Pipeline 4",
            )

        blocks = await self.p4_repository.list_document_blocks(submission_id)
        can_use_llm = bool(
            use_llm_audit and self.llm_auditor is not None and self.llm_auditor.is_configured
        )

        input_fingerprint = self._fingerprint(
            {
                "layer1_output_fingerprint": layer1_run.output_fingerprint,
                "code_version": "p4-hybrid-1",
                "use_llm_audit": can_use_llm,
                "auditor_version": (
                    self.llm_auditor.version if can_use_llm and self.llm_auditor else "stylometry"
                ),
                "block_count": len(blocks),
            }
        )

        if not force_rerun:
            reusable = await self.pipeline_repository.find_reusable_run(
                submission_id, "P4", input_fingerprint
            )
            if reusable is not None:
                return PipelineRunResponse.model_validate(reusable, from_attributes=True)

        attempt_no = await self.pipeline_repository.next_attempt_no(
            submission_id, "P4", input_fingerprint
        )
        run = await self.pipeline_repository.create_run(
            {
                "submission_id": submission_id,
                "pipeline": "P4",
                "status": "running",
                "attempt_no": attempt_no,
                "code_version": "p4-hybrid-1",
                "model_version": (
                    self.llm_auditor.model
                    if can_use_llm and self.llm_auditor
                    else "stylometry-heuristic-v1"
                ),
                "prompt_version": (
                    self.llm_auditor.prompt_version
                    if can_use_llm and self.llm_auditor
                    else "stylometry-only"
                ),
                "schema_version": "1.0",
                "policy_version": "p4-non-punitive-signal-1",
                "input_fingerprint": input_fingerprint,
                "config": {
                    "mode": "hybrid_stylometry_llm" if can_use_llm else "stylometry_only",
                    "max_llm_segments": self.max_llm_segments,
                    "academic_score_effect": 0,
                },
                "started_at": datetime.now(UTC),
            }
        )

        # Tier 1 + Tier 2: Eligibility Filter & Stylometry + Intra-doc Style Shift
        analysis = self.stylometry_analyzer.analyze(blocks)
        segments = analysis.segments

        # Tier 3: Targeted LLM Audit on top suspect segments only (fast: ~15-20s)
        llm_audited_count = 0
        if can_use_llm and self.llm_auditor and segments:
            candidates = [s for s in segments if s.stylometry_score >= 0.30][
                : self.max_llm_segments
            ]
            if not candidates:
                candidates = segments[: min(3, len(segments))]

            sem = asyncio.Semaphore(self.llm_concurrency)

            async def _audit(seg: SegmentSignalDetail) -> None:
                nonlocal llm_audited_count
                assert self.llm_auditor is not None
                async with sem:
                    out = await self.llm_auditor.audit_segment(seg)
                    if out is not None:
                        llm_audited_count += 1
                        seg.llm_audit_score = out.signal_score
                        seg.llm_rationale = out.rationale
                        seg.verification_question = out.verification_question
                        # Blend 55% quantitative stylometry + 45% targeted LLM stylistic audit
                        blended = round(
                            max(
                                0.0,
                                min(1.0, 0.55 * seg.stylometry_score + 0.45 * out.signal_score),
                            ),
                            4,
                        )
                        seg.combined_score = blended
                        seg.level = score_to_level(blended)

            await asyncio.gather(*[_audit(seg) for seg in candidates])

        # Re-sort segments and recompute calibrated document-level score after LLM fusion
        segments.sort(key=lambda s: (-s.combined_score, s.page_no))
        section_profiles = self.stylometry_analyzer._build_section_profiles(segments)
        doc_score = self.stylometry_analyzer._aggregate_document_score(segments)
        level = score_to_level(doc_score)
        confidence, uncertainty = self.stylometry_analyzer._calibrate_confidence(
            eligibility=analysis.eligibility,
            language=analysis.language,
            segments=segments,
            doc_score=doc_score,
        )
        if llm_audited_count > 0:
            confidence = round(min(0.94, confidence + 0.05), 4)
            uncertainty = round(1.0 - confidence, 4)

        warning_reasons = self.stylometry_analyzer._build_document_reasons(
            agg_metrics=analysis.aggregate_metrics,
            segments=segments,
            section_profiles=section_profiles,
            language=analysis.language,
        )
        requires_review = level in (AISignalLevel.MODERATE, AISignalLevel.HIGH)
        recommendation = self._build_recommendation(level, segments)

        detector_version = (
            "hybrid-stylometry-llm-v1" if llm_audited_count > 0 else "stylometry-v1"
        )

        await self.p4_repository.save_result(
            submission_id=submission_id,
            pipeline_run_id=run.id,
            language=analysis.language,
            domain=analysis.domain,
            raw_score=doc_score,
            level=level,
            confidence=confidence,
            uncertainty=uncertainty,
            threshold_profile=analysis.threshold_profile,
            detector_version=detector_version,
            requires_review=requires_review,
            recommendation=recommendation,
            warning_reasons=warning_reasons,
            eligibility=analysis.eligibility,
            aggregate_metrics=analysis.aggregate_metrics,
            section_profiles=section_profiles,
            segments=segments,
            llm_audited_count=llm_audited_count,
        )

        final_status = "abstained" if not segments else (
            "requires_review" if requires_review else "succeeded"
        )
        metrics = {
            "level": level.value,
            "raw_score": doc_score,
            "confidence": confidence,
            "uncertainty": uncertainty,
            "total_blocks": analysis.eligibility.total_blocks,
            "eligible_blocks": analysis.eligibility.eligible_blocks,
            "excluded_blocks": analysis.eligibility.excluded_blocks,
            "analyzed_segments": analysis.eligibility.analyzed_segments,
            "analyzed_word_count": analysis.eligibility.analyzed_word_count,
            "high_segments": sum(1 for s in segments if s.level == AISignalLevel.HIGH),
            "moderate_segments": sum(1 for s in segments if s.level == AISignalLevel.MODERATE),
            "llm_audited_count": llm_audited_count,
            "academic_score_effect": 0,
        }
        output_fingerprint = self._fingerprint(
            {"level": level.value, "raw_score": doc_score, "segments": len(segments)}
        )
        await self.pipeline_repository.finalize(
            run.id,
            status=final_status,
            output_fingerprint=output_fingerprint,
            metrics=metrics,
        )
        return PipelineRunResponse.model_validate(run, from_attributes=True)

    async def get_results(self, submission_id: UUID) -> Pipeline4DetailResult | None:
        return await self.p4_repository.get_latest_detail_result(submission_id)

    async def add_note(
        self,
        submission_id: UUID,
        request: InstructorIntegrityNoteRequest,
        *,
        default_author: str = "Giảng viên",
    ) -> InstructorNotesResponse:
        author = (request.author_name or "").strip() or default_author
        return await self.p4_repository.add_instructor_note(
            submission_id=submission_id,
            note=request.note,
            segment_id=request.segment_id,
            author_name=author,
        )

    async def delete_note(
        self,
        submission_id: UUID,
        note_id: str,
    ) -> InstructorNotesResponse:
        return await self.p4_repository.delete_instructor_note(
            submission_id=submission_id,
            note_id=note_id,
        )

    @staticmethod
    def _build_recommendation(
        level: AISignalLevel, segments: list[SegmentSignalDetail]
    ) -> str:
        if not segments:
            return (
                "Chưa đủ đoạn văn xuôi hợp lệ để đánh giá văn phong. "
                "Giảng viên xem trực tiếp nội dung báo cáo gốc."
            )
        if level == AISignalLevel.HIGH:
            return (
                "Nhiều đoạn mang dấu hiệu diễn đạt công thức rõ rệt. "
                "Khuyến nghị giảng viên dùng các câu hỏi kiểm chứng gợi ý để trao đổi trực tiếp "
                "với sinh viên về quá trình thiết kế và viết báo cáo."
            )
        if level == AISignalLevel.MODERATE:
            return (
                "Một số đoạn có tín hiệu văn phong công thức ở mức trung bình "
                "(có thể do biên tập/dịch thuật hoặc hỗ trợ viết). "
                "Cần đối chiếu ngữ cảnh và hỏi nhanh sinh viên khi vấn đáp."
            )
        return (
            "Tín hiệu văn phong ở mức thấp, diễn đạt tự nhiên và nhất quán với đặc thù "
            "báo cáo kỹ thuật CSE. Không cần lưu ý đặc biệt."
        )

    @staticmethod
    def _fingerprint(payload: Any) -> str:
        serialized = json.dumps(payload, sort_keys=True, default=str)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()
