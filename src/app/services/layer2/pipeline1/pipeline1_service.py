import hashlib
import json
from datetime import UTC, datetime
from uuid import UUID

from app.adapters.llm_rubric_evaluator import LLMRubricEvaluator
from app.core.config import Settings
from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.repositories.p1_repository import P1Repository
from app.repositories.pipeline_repository import PipelineRepository
from app.repositories.submission_repository import SubmissionRepository
from app.schemas.p1_schema import (
    CriterionScoringResult,
    DefenseQuestion,
    DefenseQuestionCreateRequest,
    DefenseQuestionsResponse,
    GenerateDefenseQuestionsRequest,
    P1ResultStatus,
    Pipeline1Config,
    Pipeline1DetailResult,
    ScoringMethod,
)
from app.schemas.pipeline_schema import PipelineRunResponse
from app.services.layer2.pipeline1.geval_scoring_service import GEvalScoringService
from app.services.layer2.pipeline1.section_understanding_service import (
    SectionUnderstandingService,
)


class Pipeline1Service:
    """Service điều phối toàn bộ Pipeline 1: Tóm tắt & Đánh giá theo Rubric (Rubric Scoring)."""

    def __init__(
        self,
        submission_repository: SubmissionRepository,
        pipeline_repository: PipelineRepository,
        p1_repository: P1Repository,
        section_service: SectionUnderstandingService,
        scoring_service: GEvalScoringService,
        evaluator: LLMRubricEvaluator,
        settings: Settings,
    ) -> None:
        self.submission_repository = submission_repository
        self.pipeline_repository = pipeline_repository
        self.p1_repository = p1_repository
        self.section_service = section_service
        self.scoring_service = scoring_service
        self.evaluator = evaluator
        self.settings = settings

    async def run(
        self,
        submission_id: UUID,
        config: Pipeline1Config | None = None,
    ) -> PipelineRunResponse:
        scoring_config = config or Pipeline1Config(
            scoring_method=ScoringMethod.G_EVAL,
            num_runs=self.settings.rubric_geval_runs,
            variance_threshold=self.settings.rubric_variance_threshold,
        )

        print(
            f"[Pipeline 1] 🚀 Nhận lệnh thực thi cho submission_id={submission_id} "
            f"(method={scoring_config.scoring_method.value}, runs={scoring_config.num_runs}, force={scoring_config.force_rerun})",
            flush=True,
        )

        submission = await self.submission_repository.get(submission_id)
        if submission is None:
            raise AppError(ErrorCode.SUBMISSION_NOT_FOUND)

        # 1. Kiểm tra Layer 1 đã chạy thành công trước đó
        layer1_run = await self.pipeline_repository.get_latest_succeeded(submission_id, "L1")
        if layer1_run is None:
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                "Layer 1 must succeed before Pipeline 1",
            )

        # 2. Lấy danh sách tiêu chí Rubric
        criteria = await self.p1_repository.list_criteria(submission.rubric_version_id)
        if not criteria:
            raise AppError(
                ErrorCode.RUBRIC_NOT_FOUND,
                "No rubric criteria found for this submission rubric version",
            )

        # 3. Tính toán Fingerprint đầu vào (bảo đảm tính tái lập Idempotency)
        input_fingerprint = self._fingerprint(
            {
                "layer1_output_fingerprint": layer1_run.output_fingerprint,
                "scoring_method": scoring_config.scoring_method.value,
                "num_runs": scoring_config.num_runs,
                "variance_threshold": scoring_config.variance_threshold,
                "evaluator_version": self.evaluator.version,
                "criteria_ids": [str(c.id) for c in criteria],
            }
        )

        # 4. Kiểm tra xem đã có run thành công với cùng fingerprint chưa (nếu không force rerun)
        if not scoring_config.force_rerun:
            reusable = await self.pipeline_repository.find_reusable_run(
                submission_id, "P1", input_fingerprint
            )
            if reusable is not None:
                print(
                    f"[Pipeline 1] ⚡ Tái sử dụng kết quả PipelineRun có sẵn: run_id={reusable.id}, "
                    f"status={reusable.status} (bỏ qua chấm lại LLM do Idempotency).",
                    flush=True,
                )
                return PipelineRunResponse.model_validate(reusable, from_attributes=True)
        else:
            print("[Pipeline 1] 🔄 Chế độ force_rerun=True: Bỏ qua kết quả cũ, chấm lại mới hoàn toàn.", flush=True)

        # 5. Khởi tạo PipelineRun
        attempt_no = await self.pipeline_repository.next_attempt_no(
            submission_id, "P1", input_fingerprint
        )
        run = await self.pipeline_repository.create_run(
            {
                "submission_id": submission_id,
                "pipeline": "P1",
                "status": "running",
                "attempt_no": attempt_no,
                "code_version": "p1-geval-1",
                "model_version": self.evaluator.model or None,
                "prompt_version": self.evaluator.version,
                "schema_version": "1.0",
                "policy_version": "p1-rubric-scoring-1",
                "input_fingerprint": input_fingerprint,
                "config": scoring_config.model_dump(mode="json"),
                "started_at": datetime.now(UTC),
            }
        )
        print(f"[Pipeline 1] 📝 Đã tạo PipelineRun mới (attempt={attempt_no}, run_id={run.id})", flush=True)

        # 6. Thu thập blocks, sections, claims từ Layer 1
        blocks = await self.p1_repository.list_document_blocks(submission_id)
        sections = await self.p1_repository.list_document_sections(submission_id)
        claims = await self.p1_repository.list_claims(submission_id)
        print(
            f"[Pipeline 1] 📥 Dữ liệu nạp từ Layer 1: {len(blocks)} blocks, {len(sections)} sections, {len(claims)} claims.",
            flush=True,
        )

        # 7. Section Understanding & Evidence Synthesis
        evidence_packs = self.section_service.build_evidence_packs(
            criteria=criteria,
            blocks=blocks,
            sections=sections,
            claims=claims,
        )
        print(f"[Pipeline 1] 📦 Đã tổng hợp xong {len(evidence_packs)} gói bằng chứng cho {len(criteria)} tiêu chí.", flush=True)

        # 8. Chấm điểm từng tiêu chí với G-EVAL / Baseline
        criteria_results: list[CriterionScoringResult] = []
        total_packs = len(evidence_packs)
        for idx, pack in enumerate(evidence_packs, start=1):
            print(
                f"[Pipeline 1] ({idx}/{total_packs}) Đang chấm {pack.criterion_code} - "
                f"{pack.criterion_title} (model={self.evaluator.model}, chars={len(pack.synthesized_context)})...",
                flush=True,
            )
            result = await self.scoring_service.score_criterion(
                pack=pack,
                method=scoring_config.scoring_method,
                num_runs=scoring_config.num_runs,
                variance_threshold=scoring_config.variance_threshold,
                temperature=scoring_config.temperature,
            )
            await self.p1_repository.save_criterion_evaluation(
                submission_id=submission_id,
                pipeline_run_id=run.id,
                pack=pack,
                result=result,
            )
            criteria_results.append(result)

        # 9. Tính toán điểm tổng hợp và thống kê toàn hệ thống
        total_weight = sum(float(c.weight) for c in criteria) or 1.0
        total_raw = sum(
            r.mean_raw_score * (float(r.weight) / total_weight) for r in criteria_results
        )
        total_normalized = sum(
            r.mean_normalized_score * (float(r.weight) / total_weight) for r in criteria_results
        )
        mean_variance = (
            sum(r.variance for r in criteria_results) / len(criteria_results)
            if criteria_results
            else 0.0
        )
        requires_human_review = any(r.uncertainty_flag for r in criteria_results) or (
            total_normalized < 0.5
        )

        # 10. Tạo Executive Summary + Điểm mạnh/yếu chính + Câu hỏi phản biện cho giảng viên
        pack_by_crit = {p.criterion_id: p for p in evidence_packs}
        criteria_summaries = []
        for r in criteria_results:
            matched_pack = pack_by_crit.get(r.criterion_id)
            first_ev = (
                next((e for e in matched_pack.evidence_items if e.page_no), None)
                if matched_pack
                else None
            )
            criteria_summaries.append(
                {
                    "code": r.criterion_code,
                    "title": r.criterion_title,
                    "mean_score": r.mean_raw_score,
                    "uncertainty_flag": r.uncertainty_flag,
                    "variance": r.variance,
                    "strengths": r.strengths[:2],
                    "weaknesses": r.weaknesses[:2],
                    "suggestions": r.improvement_suggestions[:2],
                    "top_page": first_ev.page_no if first_ev else None,
                    "top_section": first_ev.section_title if first_ev else None,
                }
            )

        project_title: str | None = None
        if hasattr(self.p1_repository, "get_project_title"):
            raw_title = await self.p1_repository.get_project_title(submission.project_id)
            if isinstance(raw_title, str) and raw_title.strip():
                project_title = raw_title.strip()

        clean_title = project_title or next(
            (
                s.title
                for s in sections[:5]
                if s.title and "mục lục" not in s.title.lower() and len(s.title) <= 120
            ),
            None,
        )
        if hasattr(self.evaluator, "generate_review_synthesis"):
            synthesis = await self.evaluator.generate_review_synthesis(
                submission_title=clean_title,
                criteria_summaries=criteria_summaries,
            )
        else:
            fallback = LLMRubricEvaluator._build_fallback_synthesis(criteria_summaries)
            summary_str = await self.evaluator.generate_executive_summary(
                submission_title=clean_title,
                criteria_summaries=criteria_summaries,
            )
            synthesis = {
                **fallback,
                "executive_summary": summary_str or fallback["executive_summary"],
            }
        executive_summary = str(synthesis.get("executive_summary") or "")
        key_strengths = list(synthesis.get("key_strengths") or [])
        key_weaknesses = list(synthesis.get("key_weaknesses") or [])
        defense_questions = [
            DefenseQuestion.model_validate(q)
            for q in (synthesis.get("defense_questions") or [])
        ]

        # 11. Lưu kết quả chi tiết tổng thể
        finished_at = datetime.now(UTC)
        duration_seconds = (
            round((finished_at - run.started_at).total_seconds(), 2)
            if run.started_at
            else None
        )

        detail_result = Pipeline1DetailResult(
            submission_id=submission_id,
            rubric_version_id=submission.rubric_version_id,
            pipeline_run_id=run.id,
            status=(
                P1ResultStatus.REQUIRES_REVIEW.value
                if requires_human_review
                else P1ResultStatus.SUCCEEDED.value
            ),
            scoring_method=scoring_config.scoring_method,
            total_raw_score=round(total_raw, 3),
            total_max_score=10.0,
            total_normalized_score=round(total_normalized, 4),
            mean_variance=round(mean_variance, 4),
            requires_human_review=requires_human_review,
            executive_summary=executive_summary,
            key_strengths=key_strengths,
            key_weaknesses=key_weaknesses,
            defense_questions=defense_questions,
            model_version=self.evaluator.model or None,
            started_at=run.started_at,
            finished_at=finished_at,
            duration_seconds=duration_seconds,
            criteria_results=criteria_results,
        )
        await self.p1_repository.save_overall_result(submission_id, run.id, detail_result)

        # 12. Finalize PipelineRun
        metrics = {
            "total_criteria": len(criteria_results),
            "scoring_method": scoring_config.scoring_method.value,
            "total_raw_score": round(total_raw, 3),
            "total_normalized_score": round(total_normalized, 4),
            "mean_variance": round(mean_variance, 4),
            "uncertain_criteria_count": sum(1 for r in criteria_results if r.uncertainty_flag),
            "requires_human_review": requires_human_review,
        }
        output_fingerprint = self._fingerprint(detail_result.model_dump(mode="json"))

        run_status = (
            P1ResultStatus.REQUIRES_REVIEW.value
            if requires_human_review
            else P1ResultStatus.SUCCEEDED.value
        )
        await self.pipeline_repository.finalize(
            run.id,
            status=run_status,
            output_fingerprint=output_fingerprint,
            metrics=metrics,
        )

        return PipelineRunResponse.model_validate(run, from_attributes=True)

    async def get_results(self, submission_id: UUID) -> Pipeline1DetailResult | None:
        """Lấy kết quả đánh giá chi tiết Pipeline 1."""
        return await self.p1_repository.get_latest_detail_result(submission_id)

    async def generate_more_defense_questions(
        self,
        submission_id: UUID,
        req: GenerateDefenseQuestionsRequest,
    ) -> DefenseQuestionsResponse:
        """Sinh thêm câu hỏi phản biện mới (1 lượt LLM) và lưu vào kết quả P1 hiện tại."""
        detail = await self.p1_repository.get_latest_detail_result(submission_id)
        if detail is None:
            raise AppError(
                ErrorCode.NOT_FOUND,
                "Bài nộp chưa có kết quả đánh giá Pipeline 1 để sinh thêm câu hỏi phản biện",
            )

        submission = await self.submission_repository.get(submission_id)
        project_title: str | None = None
        if submission is not None and hasattr(self.p1_repository, "get_project_title"):
            raw_title = await self.p1_repository.get_project_title(submission.project_id)
            if isinstance(raw_title, str) and raw_title.strip():
                project_title = raw_title.strip()

        criteria_summaries = []
        for c in detail.criteria_results:
            first_ev = next((e for e in c.evidence_items if e.page_no), None)
            criteria_summaries.append(
                {
                    "code": c.criterion_code,
                    "title": c.criterion_title,
                    "mean_score": c.mean_raw_score,
                    "uncertainty_flag": c.uncertainty_flag,
                    "variance": c.variance,
                    "strengths": c.strengths[:2],
                    "weaknesses": c.weaknesses[:2],
                    "suggestions": c.improvement_suggestions[:2],
                    "top_page": first_ev.page_no if first_ev else None,
                    "top_section": first_ev.section_title if first_ev else None,
                }
            )

        existing = [q.model_dump(mode="json") for q in detail.defense_questions]
        new_items = await self.evaluator.generate_additional_defense_questions(
            submission_title=project_title,
            criteria_summaries=criteria_summaries,
            existing_questions=existing,
            count=req.count,
            criterion_code=req.criterion_code,
            focus_note=req.focus_note,
        )
        merged = existing + new_items
        await self.p1_repository.update_latest_defense_questions(submission_id, merged)
        validated = [DefenseQuestion.model_validate(item) for item in merged]
        return DefenseQuestionsResponse(
            submission_id=submission_id,
            added_count=len(new_items),
            defense_questions=validated,
        )

    async def add_manual_defense_question(
        self,
        submission_id: UUID,
        req: DefenseQuestionCreateRequest,
    ) -> DefenseQuestionsResponse:
        """Giảng viên tự thêm câu hỏi phản biện riêng và lưu vào kết quả P1."""
        detail = await self.p1_repository.get_latest_detail_result(submission_id)
        if detail is None:
            raise AppError(
                ErrorCode.NOT_FOUND,
                "Bài nộp chưa có kết quả đánh giá Pipeline 1",
            )

        existing = [q.model_dump(mode="json") for q in detail.defense_questions]
        new_q = DefenseQuestion(
            topic=req.topic.strip(),
            related_criterion_code=(
                req.related_criterion_code.strip() if req.related_criterion_code else None
            ),
            page_no=req.page_no,
            section_title=req.section_title.strip() if req.section_title else None,
            question=req.question.strip(),
            expected_points=req.expected_points.strip(),
        )
        merged = existing + [new_q.model_dump(mode="json")]
        await self.p1_repository.update_latest_defense_questions(submission_id, merged)
        return DefenseQuestionsResponse(
            submission_id=submission_id,
            added_count=1,
            defense_questions=[DefenseQuestion.model_validate(item) for item in merged],
        )

    async def delete_defense_question(
        self,
        submission_id: UUID,
        question_index: int,
    ) -> DefenseQuestionsResponse:
        """Xóa 1 câu hỏi phản biện theo vị trí trong danh sách."""
        detail = await self.p1_repository.get_latest_detail_result(submission_id)
        if detail is None:
            raise AppError(ErrorCode.NOT_FOUND, "Bài nộp chưa có kết quả đánh giá Pipeline 1")
        if question_index < 0 or question_index >= len(detail.defense_questions):
            raise AppError(ErrorCode.BAD_REQUEST, "Vị trí câu hỏi không hợp lệ")

        existing = [q.model_dump(mode="json") for q in detail.defense_questions]
        existing.pop(question_index)
        await self.p1_repository.update_latest_defense_questions(submission_id, existing)
        return DefenseQuestionsResponse(
            submission_id=submission_id,
            added_count=0,
            defense_questions=[DefenseQuestion.model_validate(item) for item in existing],
        )

    @staticmethod
    def _fingerprint(payload: object) -> str:
        canonical = json.dumps(
            payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True
        ).encode()
        return hashlib.sha256(canonical).hexdigest()
