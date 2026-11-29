import asyncio
import json
from typing import Any

from app.adapters.json_http import JsonHttpClient
from app.core.config import Settings
from app.core.exceptions import AppError
from app.schemas.p4_schema import LLMSegmentAuditOutput, SegmentSignalDetail

AI_SIGNAL_AUDIT_PROMPT_VERSION = "ai-signal-audit-1"

AUDIT_SYSTEM_PROMPT = """Bạn là chuyên gia phân tích văn phong học thuật cho báo cáo Đồ án CSE.
Nhiệm vụ KHÔNG PHẢI kết tội gian lận, mà là thẩm định xem đoạn văn dưới đây có mang
các dấu hiệu diễn đạt công thức đặc trưng của AI tạo sinh (LLM) hay không, nhằm hỗ trợ
giảng viên đặt câu hỏi kiểm chứng nhanh khi vấn đáp.

Trả về JSON thuần (không dùng markdown fence):
{
  "signal_score": số thực 0.0-1.0 (0.0=tự nhiên/cụ thể, 0.5=trung bình, 0.8-1.0=rất khuôn mẫu),
  "rationale": "Giải thích 1-2 câu bằng TIẾNG VIỆT 100%, trung lập, nêu rõ dấu hiệu cụ thể",
  "verification_question": "1 câu hỏi TIẾNG VIỆT giúp giảng viên kiểm chứng hiểu bài khi vấn đáp"
}

Quy tắc quan trọng để tránh báo oan (False Positive):
- Báo cáo CSE dùng thuật ngữ chuẩn hóa (RESTful API, Spring Boot, ACID, Redis, JWT...).
  KHÔNG đánh điểm cao chỉ vì văn phong trang trọng hoặc có thuật ngữ tiếng Anh.
- Chỉ đánh signal_score >= 0.65 khi đoạn văn đồng thời có diễn đạt sáo rỗng/khuôn mẫu
  ('trong bối cảnh chuyển đổi số', 'giải pháp toàn diện', 'tối ưu hóa trải nghiệm'...),
  cấu trúc câu đối xứng lặp đều và thiếu chi tiết gắn với cài đặt thực tế.
- Toàn bộ nội dung phản hồi phải là TIẾNG VIỆT 100%."""


class LLMAISignalAuditor:
    """Tier 3 Targeted LLM Stylistic Auditor (reuses local Ollama / OpenAI-compatible endpoint)."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.model = (
            settings.code_llm_model
            or settings.rubric_llm_model
            or settings.citation_llm_model
            or settings.claim_llm_model
        )
        base_url = (
            settings.code_llm_url
            or settings.rubric_llm_url
            or settings.citation_llm_url
            or settings.claim_llm_url
        )
        api_key = (
            settings.code_llm_api_key
            or settings.rubric_llm_api_key
            or settings.citation_llm_api_key
            or settings.claim_llm_api_key
        )
        self.client = JsonHttpClient(settings, base_url=base_url, api_key=api_key)

    @property
    def is_configured(self) -> bool:
        return bool(self.client.base_url and self.model)

    @property
    def prompt_version(self) -> str:
        return AI_SIGNAL_AUDIT_PROMPT_VERSION

    @property
    def version(self) -> str:
        return f"{self.model}:{self.prompt_version}" if self.model else self.prompt_version

    async def audit_segment(self, segment: SegmentSignalDetail) -> LLMSegmentAuditOutput | None:
        """Thẩm định riêng 1 đoạn văn nghi vấn; trả về None nếu LLM không khả dụng."""
        if not self.is_configured:
            return None

        payload = {
            "section_title": segment.section_title or "Không rõ mục",
            "page_no": segment.page_no,
            "stylometry_signals": {
                "uniformity_score": segment.metrics.uniformity_score,
                "template_marker_score": segment.metrics.template_marker_score,
                "specificity_score": segment.metrics.specificity_score,
                "style_shift_score": segment.metrics.style_shift_score,
                "matched_markers": segment.metrics.matched_markers,
            },
            "excerpt": segment.text_excerpt,
        }

        try:
            data = await self._request(payload)
            raw_score = float(data.get("signal_score", segment.stylometry_score))
            score = max(0.0, min(1.0, raw_score))
            rationale = str(data.get("rationale", "")).strip()
            question = str(data.get("verification_question", "")).strip() or None
            if not rationale:
                return None
            return LLMSegmentAuditOutput(
                signal_score=round(score, 4),
                rationale=rationale,
                verification_question=question,
            )
        except Exception:
            return None

    async def _request(self, payload: dict[str, Any]) -> dict[str, Any]:
        last_exc: Exception | None = None
        response: dict[str, Any] | None = None
        for attempt in range(2):
            try:
                response = await self.client.request(
                    "chat/completions",
                    {
                        "model": self.model,
                        "temperature": 0,
                        "response_format": {"type": "json_object"},
                        "messages": [
                            {"role": "system", "content": AUDIT_SYSTEM_PROMPT},
                            {
                                "role": "user",
                                "content": json.dumps(payload, ensure_ascii=False),
                            },
                        ],
                    },
                )
                break
            except AppError as exc:
                last_exc = exc
                if attempt == 0 and "JSON HTTP request failed" in str(exc):
                    await asyncio.sleep(1.5)
                    continue
                raise

        if response is None:
            raise ValueError(f"LLM request failed: {last_exc}")

        choice = response["choices"][0]
        content = choice["message"]["content"]
        parsed = json.loads(content)
        if not isinstance(parsed, dict):
            raise ValueError("Expected JSON object")
        return parsed
