import asyncio
import math
import re
import time
from typing import Any

from app.adapters.llm_rubric_evaluator import LLMRubricEvaluator
from app.schemas.p1_schema import (
    CriterionEvidencePack,
    CriterionScoringResult,
    ScoringMethod,
    SingleScoreRun,
)


class GEvalScoringService:
    """Service thực hiện quy trình chấm điểm G-EVAL với Multi-run Self-Consistency và thống kê Variance."""

    def __init__(
        self,
        evaluator: LLMRubricEvaluator,
        default_runs: int = 3,
        default_variance_threshold: float = 0.15,
    ) -> None:
        self.evaluator = evaluator
        self.default_runs = default_runs
        self.default_variance_threshold = default_variance_threshold

    async def score_criterion(
        self,
        pack: CriterionEvidencePack,
        method: ScoringMethod = ScoringMethod.G_EVAL,
        num_runs: int | None = None,
        variance_threshold: float | None = None,
        temperature: float = 0.3,
    ) -> CriterionScoringResult:
        runs_count = num_runs or self.default_runs
        var_threshold = (
            variance_threshold
            if variance_threshold is not None
            else self.default_variance_threshold
        )

        # Baseline Zero-shot / Few-shot chỉ cần chạy 1 lần; G-EVAL chạy 3-5 lần Multi-run Self-Consistency
        effective_runs = runs_count if method == ScoringMethod.G_EVAL else 1

        # Chạy tuần tự từng lượt chấm để tránh 3 request xếp hàng chờ nhau trên 1 GPU
        # làm tổng thời gian chờ của request thứ 3 vượt ngưỡng timeout 100s của Cloudflare Tunnel
        runs: list[SingleScoreRun] = []
        for i in range(effective_runs):
            t0 = time.perf_counter()
            run_result = await self.evaluator.evaluate_criterion_run(
                pack=pack,
                method=method,
                run_index=i + 1,
                temperature=temperature if method == ScoringMethod.G_EVAL else 0.0,
            )
            elapsed = time.perf_counter() - t0
            print(
                f"    -> [{pack.criterion_code}] Lượt {i + 1}/{effective_runs}: "
                f"điểm={run_result.raw_score:.1f} ({elapsed:.1f}s)",
                flush=True,
            )
            runs.append(run_result)

        # Tính toán thống kê
        raw_scores = [r.raw_score for r in runs]
        mean_raw = sum(raw_scores) / len(raw_scores)
        
        # Sample variance s^2
        if len(raw_scores) > 1:
            variance = sum((x - mean_raw) ** 2 for x in raw_scores) / (len(raw_scores) - 1)
        else:
            variance = 0.0
        std_dev = math.sqrt(variance)

        # Chuẩn hóa điểm
        score_range = pack.max_score - pack.min_score
        normalized_mean = (
            (mean_raw - pack.min_score) / score_range if score_range > 0 else 1.0
        )
        normalized_mean = max(0.0, min(1.0, normalized_mean))

        # Kiểm tra ngưỡng dao động (Uncertainty threshold)
        uncertainty_flag = variance > var_threshold

        # Tổng hợp Consensus Rationale, Strengths, Weaknesses, Cited Evidence, Suggestions
        consensus_rationale = self._synthesize_consensus_rationale(runs, mean_raw, variance)
        strengths = self._aggregate_unique_items([r.strengths for r in runs])
        weaknesses = self._aggregate_unique_items([r.weaknesses for r in runs])
        cited_evidence = self._aggregate_unique_items([r.cited_evidence for r in runs])
        suggestions = self._aggregate_suggestions(runs)
        quality_band = LLMRubricEvaluator._infer_quality_band(normalized_mean)
        verdict = "PASS" if normalized_mean >= 0.5 else "FAIL"

        return CriterionScoringResult(
            criterion_id=pack.criterion_id,
            criterion_code=pack.criterion_code,
            criterion_title=pack.criterion_title,
            weight=pack.weight,
            min_score=pack.min_score,
            max_score=pack.max_score,
            scoring_method=method,
            verdict=verdict,
            runs=runs,
            mean_raw_score=round(mean_raw, 3),
            mean_normalized_score=round(normalized_mean, 4),
            quality_band=quality_band,
            variance=round(variance, 4),
            std_dev=round(std_dev, 4),
            uncertainty_flag=uncertainty_flag,
            consensus_rationale=consensus_rationale,
            strengths=strengths,
            weaknesses=weaknesses,
            cited_evidence=cited_evidence,
            improvement_suggestions=suggestions,
        )

    @staticmethod
    def _synthesize_consensus_rationale(
        runs: list[SingleScoreRun],
        mean_score: float,
        variance: float,
    ) -> str:
        if not runs:
            return "Không có dữ liệu đánh giá."

        # Chọn lời giải trình (rationale) từ lượt chấm có điểm gần với điểm trung bình (mean_score) nhất
        best_run = min(runs, key=lambda r: abs(r.raw_score - mean_score))
        base_rationale = best_run.rationale
        if len(runs) == 1:
            return base_rationale

        variance_note = (
            f" (Độ ổn định cao, phương sai {variance:.3f})"
            if variance <= 0.15
            else f" (Có độ dao động giữa các lượt chấm, phương sai {variance:.3f})"
        )
        return (
            f"Đánh giá đồng thuận (Điểm TB: {mean_score:.2f}/10 qua {len(runs)} lượt chấm G-EVAL{variance_note}):\n"
            f"{base_rationale}"
        )

    @classmethod
    def _aggregate_unique_items(cls, item_lists: list[list[str]], max_items: int = 5) -> list[str]:
        result: list[str] = []
        for lst in item_lists:
            for item in lst:
                clean = item.strip()
                if not clean:
                    continue
                if not cls._is_near_duplicate(clean, result):
                    result.append(clean)
                if len(result) >= max_items:
                    break
            if len(result) >= max_items:
                break
        return result

    @classmethod
    def _aggregate_suggestions(cls, runs: list[SingleScoreRun], max_items: int = 5) -> list[str]:
        suggestions = cls._aggregate_unique_items(
            [r.improvement_suggestions for r in runs], max_items=max_items
        )
        if suggestions:
            return suggestions

        # Fallback: nếu LLM không trả về improvement_suggestions nào thì mới tổng hợp từ weaknesses
        fallback_weaknesses = cls._aggregate_unique_items(
            [r.weaknesses for r in runs], max_items=max_items
        )
        return [f"Cần khắc phục: {w}" for w in fallback_weaknesses]

    @classmethod
    def _is_near_duplicate(
        cls,
        candidate: str,
        existing_items: list[str],
        threshold: float = 0.65,
    ) -> bool:
        norm_cand = cls._normalize_for_dedup(candidate)
        cand_tokens = cls._tokenize_for_dedup(norm_cand)
        for existing in existing_items:
            norm_exist = cls._normalize_for_dedup(existing)
            if norm_cand == norm_exist or norm_cand in norm_exist or norm_exist in norm_cand:
                return True
            exist_tokens = cls._tokenize_for_dedup(norm_exist)
            if cand_tokens and exist_tokens:
                union_size = len(cand_tokens | exist_tokens)
                if union_size > 0 and (len(cand_tokens & exist_tokens) / union_size) >= threshold:
                    return True
        return False

    @staticmethod
    def _normalize_for_dedup(text: str) -> str:
        lowered = text.strip().lower().rstrip(".,;:")
        lowered = re.sub(r"^(bài nộp đã|bài nộp|sinh viên đã|sinh viên|đề tài đã|đề tài)\s+", "", lowered)
        return re.sub(r"\s+", " ", lowered).strip()

    @staticmethod
    def _tokenize_for_dedup(norm_text: str) -> set[str]:
        words = re.findall(r"\b[\w\u00C0-\u1EF9]{2,}\b", norm_text)
        stopwords = {"các", "những", "cho", "của", "với", "trong", "được", "và", "một", "số", "có", "về"}
        return {w for w in words if w not in stopwords}
