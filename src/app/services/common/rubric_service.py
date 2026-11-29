from decimal import Decimal
from typing import Any, Literal, cast
from uuid import UUID

from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.core.security import AuthenticatedUser
from app.models.academic_model import RubricVersion
from app.models.rubric_model import RubricCriterion
from app.repositories.rubric_repository import RubricRepository
from app.schemas.rubric_schema import (
    CseDefaultRubricResponse,
    RubricCriterionInput,
    RubricCriterionResponse,
    RubricVersionCreate,
    RubricVersionListResponse,
    RubricVersionResponse,
    RubricVersionUpdate,
)

CSE_DEFAULT_RUBRIC_NAME = "Rubric CSE (Khoa KH&KT Máy tính)"
CSE_DEFAULT_POLICY_VERSION = "2.0-cse"
CSE_DEFAULT_SCORE_SCALE = "Thang 10 (0 - 10)"

CSE_DEFAULT_CRITERIA: tuple[dict[str, Any], ...] = (
    {
        "code": "CRIT-1",
        "title": "Đặt vấn đề, Bối cảnh & Mục tiêu đề tài",
        "description": (
            "Đánh giá bối cảnh thực tiễn, lý do chọn đề tài, mục tiêu tổng quát, "
            "mục tiêu cụ thể có thể đo lường và phạm vi giới hạn của đồ án."
        ),
        "weight": Decimal("0.08"),
        "min_score": Decimal("0.0"),
        "max_score": Decimal("10.0"),
        "ordinal": 1,
        "grading_rules": {
            "excellent": (
                "8.5 - 10.0: Trình bày thuyết phục bối cảnh thực tế kèm dẫn chứng, "
                "mục tiêu định lượng đo lường được và phạm vi giới hạn rõ ràng."
            ),
            "good": (
                "7.0 - 8.4: Nêu rõ lý do chọn đề tài, mục tiêu và phạm vi hợp lý "
                "nhưng thiếu một số chỉ tiêu định lượng cụ thể."
            ),
            "average": (
                "5.0 - 6.9: Đặt vấn đề chung chung, mục tiêu liệt kê sơ sài "
                "hoặc phạm vi hệ thống chưa được khoanh vùng rõ."
            ),
            "poor": "0.0 - 4.9: Mơ hồ về bài toán, thiếu mục tiêu hoặc lạc đề.",
        },
    },
    {
        "code": "CRIT-2",
        "title": "Tổng quan tài liệu & Khảo sát giải pháp liên quan",
        "description": (
            "Trình bày cơ sở lý thuyết, khảo sát công trình nghiên cứu hoặc hệ thống/sản phẩm "
            "tương tự, có bảng so sánh ưu nhược điểm và chỉ rõ điểm cải tiến của đề tài."
        ),
        "weight": Decimal("0.07"),
        "min_score": Decimal("0.0"),
        "max_score": Decimal("10.0"),
        "ordinal": 2,
        "grading_rules": {
            "excellent": (
                "8.5 - 10.0: Khảo sát tối thiểu 2-3 giải pháp/công trình liên quan, "
                "có bảng so sánh tiêu chí rõ ràng và chỉ ra khoảng trống/cải tiến cụ thể."
            ),
            "good": (
                "7.0 - 8.4: Trình bày tốt cơ sở lý thuyết và có đề cập giải pháp tương tự "
                "nhưng so sánh ưu nhược điểm chưa sâu."
            ),
            "average": (
                "5.0 - 6.9: Chỉ liệt kê khái niệm lý thuyết hoặc công nghệ rời rạc, "
                "thiếu khảo sát và so sánh giải pháp liên quan."
            ),
            "poor": (
                "0.0 - 4.9: Không có khảo sát tài liệu/hệ thống liên quan "
                "hoặc sao chép lạc hậu."
            ),
        },
    },
    {
        "code": "CRIT-3",
        "title": "Phân tích Yêu cầu, Bài toán & Dữ liệu đầu vào",
        "description": (
            "Xác định tác nhân (Actor), quy trình nghiệp vụ, đặc tả Use-case, yêu cầu chức năng "
            "và phi chức năng (hoặc đặc tả bài toán, tập dữ liệu, độ đo cho đề tài AI/IoT)."
        ),
        "weight": Decimal("0.10"),
        "min_score": Decimal("0.0"),
        "max_score": Decimal("10.0"),
        "ordinal": 3,
        "grading_rules": {
            "excellent": (
                "8.5 - 10.0: Đầy đủ Actor, Use-case kèm luồng chính/ngoại lệ, quy tắc nghiệp vụ "
                "và yêu cầu phi chức năng định lượng (hoặc đặc tả dữ liệu/độ đo chặt chẽ)."
            ),
            "good": (
                "7.0 - 8.4: Đầy đủ yêu cầu chức năng chính và mô hình hóa bài toán rõ, "
                "nhưng một số luồng ngoại lệ hoặc ràng buộc phi chức năng còn ngắn."
            ),
            "average": (
                "5.0 - 6.9: Chỉ liệt kê tên chức năng hoặc mô tả bài toán ở mức khái quát, "
                "thiếu đặc tả chi tiết và ràng buộc."
            ),
            "poor": (
                "0.0 - 4.9: Phân tích sơ sài, thiếu yêu cầu trọng tâm "
                "hoặc mâu thuẫn nghiệp vụ."
            ),
        },
    },
    {
        "code": "CRIT-4",
        "title": "Thiết kế Kiến trúc tổng thể & Mô hình hệ thống",
        "description": (
            "Thiết kế kiến trúc tổng thể (Layered, Microservices, Pipeline AI, IoT...), "
            "phân rã module, sơ đồ kiến trúc/triển khai và lý giải đánh đổi kỹ thuật (trade-off)."
        ),
        "weight": Decimal("0.12"),
        "min_score": Decimal("0.0"),
        "max_score": Decimal("10.0"),
        "ordinal": 4,
        "grading_rules": {
            "excellent": (
                "8.5 - 10.0: Có sơ đồ kiến trúc và triển khai rõ ràng, phân tách trách nhiệm "
                "module hợp lý kèm phân tích trade-off kỹ thuật thuyết phục."
            ),
            "good": (
                "7.0 - 8.4: Có mô hình kiến trúc tổng thể và luồng tương tác chính "
                "nhưng thiếu sơ đồ triển khai hoặc phân tích đánh đổi còn ngắn."
            ),
            "average": (
                "5.0 - 6.9: Mô tả kiến trúc ở mức khái niệm chung chung, "
                "thiếu sơ đồ kiến trúc chi tiết hoặc phân rã module chưa rõ."
            ),
            "poor": "0.0 - 4.9: Không có thiết kế kiến trúc hoặc thiết kế sai nguyên lý hệ thống.",
        },
    },
    {
        "code": "CRIT-5",
        "title": "Thiết kế Chi tiết: Dữ liệu, Thuật toán & Giao diện/API",
        "description": (
            "Thiết kế CSDL (ERD, Schema, ràng buộc toàn vẹn), luồng xử lý/thuật toán cốt lõi, "
            "đặc tả API (REST/Swagger) hoặc thiết kế giao diện người dùng (UI/UX)."
        ),
        "weight": Decimal("0.13"),
        "min_score": Decimal("0.0"),
        "max_score": Decimal("10.0"),
        "ordinal": 5,
        "grading_rules": {
            "excellent": (
                "8.5 - 10.0: CSDL chuẩn hóa (có khóa/ràng buộc), sơ đồ lớp/luồng xử lý nhất quán, "
                "đặc tả đầy đủ API/thuật toán và giao diện trực quan."
            ),
            "good": (
                "7.0 - 8.4: Có đầy đủ các bảng dữ liệu, luồng xử lý và nhóm API cốt lõi "
                "nhưng thiếu một số payload mẫu hoặc trường hợp biên."
            ),
            "average": (
                "5.0 - 6.9: Chỉ liệt kê tên bảng/API hoặc mô tả thuật toán rời rạc, "
                "thiếu giải thích thuộc tính và mối quan hệ."
            ),
            "poor": "0.0 - 4.9: Thiếu thiết kế chi tiết hoặc sai lệch rõ so với yêu cầu đã nêu.",
        },
    },
    {
        "code": "CRIT-6",
        "title": "Hiện thực hóa, Công nghệ & Độ khớp Mã nguồn",
        "description": (
            "Lựa chọn công nghệ/framework phù hợp, tổ chức mã nguồn sạch sẽ, hiện thực đầy đủ "
            "các chức năng/thuật toán cốt lõi và nhất quán với mô tả trong báo cáo."
        ),
        "weight": Decimal("0.16"),
        "min_score": Decimal("0.0"),
        "max_score": Decimal("10.0"),
        "ordinal": 6,
        "grading_rules": {
            "excellent": (
                "8.5 - 10.0: Tech stack phù hợp bài toán, tổ chức mã nguồn chuẩn chỉnh, "
                "hiện thực trọn vẹn tính năng/thuật toán cốt lõi và khớp báo cáo."
            ),
            "good": (
                "7.0 - 8.4: Hiện thực đủ chức năng chính và có minh chứng triển khai "
                "nhưng giải thích kỹ thuật xử lý khó còn ngắn gọn."
            ),
            "average": (
                "5.0 - 6.9: Chỉ liệt kê công nghệ sử dụng, thiếu minh chứng hiện thực cụ thể "
                "hoặc mới hoàn thiện một phần nhỏ yêu cầu."
            ),
            "poor": (
                "0.0 - 4.9: Hiện thực sơ sài, mã nguồn không khớp báo cáo "
                "hoặc không chạy được."
            ),
        },
    },
    {
        "code": "CRIT-7",
        "title": "Kiểm thử Phần mềm, Thực nghiệm & So sánh Baseline",
        "description": (
            "Chiến lược kiểm thử (Unit/Integration/E2E) kèm bảng test case Pass/Fail, "
            "hoặc thực nghiệm định lượng, so sánh baseline và phân tích kết quả/sai số."
        ),
        "weight": Decimal("0.14"),
        "min_score": Decimal("0.0"),
        "max_score": Decimal("10.0"),
        "ordinal": 7,
        "grading_rules": {
            "excellent": (
                "8.5 - 10.0: Kiểm thử nhiều mức kèm bảng test case Pass/Fail đầy đủ hoặc "
                "số liệu thực nghiệm tái lập được, có so sánh baseline và phân tích nguyên nhân."
            ),
            "good": (
                "7.0 - 8.4: Có chiến lược kiểm thử và kết quả test luồng chính "
                "nhưng thiếu ca ngoại lệ hoặc chưa có số liệu đo hiệu năng/tải thực tế."
            ),
            "average": (
                "5.0 - 6.9: Mới dừng ở kế hoạch kiểm thử hoặc nêu vài ví dụ hình thức, "
                "thiếu số liệu kiểm chứng định lượng."
            ),
            "poor": (
                "0.0 - 4.9: Không thực hiện kiểm thử hoặc không có kết quả "
                "đánh giá thực nghiệm."
            ),
        },
    },
    {
        "code": "CRIT-8",
        "title": "Hiệu năng, Bảo mật, Khả năng mở rộng & Độ tin cậy",
        "description": (
            "Cơ chế xác thực/phân quyền, bảo vệ dữ liệu, xử lý đồng thời (concurrency), "
            "tối ưu hiệu năng/tài nguyên và khả năng chịu lỗi, mở rộng hệ thống."
        ),
        "weight": Decimal("0.08"),
        "min_score": Decimal("0.0"),
        "max_score": Decimal("10.0"),
        "ordinal": 8,
        "grading_rules": {
            "excellent": (
                "8.5 - 10.0: Có giải pháp kỹ thuật cụ thể cho bảo mật, đồng thời, "
                "tối ưu hiệu năng và mở rộng kèm dẫn chứng triển khai hoặc số liệu đo."
            ),
            "good": (
                "7.0 - 8.4: Có áp dụng các biện pháp bảo mật và ổn định cơ bản "
                "nhưng chưa phân tích sâu tải cao hoặc nút thắt cổ chai."
            ),
            "average": (
                "5.0 - 6.9: Chỉ nêu mục tiêu hiệu năng/bảo mật ở mức lý thuyết, "
                "thiếu giải pháp kỹ thuật cụ thể."
            ),
            "poor": "0.0 - 4.9: Bỏ qua hoàn toàn các yêu cầu bảo mật, hiệu năng và độ tin cậy.",
        },
    },
    {
        "code": "CRIT-9",
        "title": "Quản lý Dự án, Kết luận & Hướng phát triển",
        "description": (
            "Phân công nhiệm vụ nhóm, quản lý tiến độ/rủi ro (ABET SO5), tổng kết kết quả "
            "đối chiếu mục tiêu, đánh giá khách quan hạn chế và đề xuất hướng phát triển."
        ),
        "weight": Decimal("0.06"),
        "min_score": Decimal("0.0"),
        "max_score": Decimal("10.0"),
        "ordinal": 9,
        "grading_rules": {
            "excellent": (
                "8.5 - 10.0: Phân công nhóm/tiến độ rõ ràng, nhận diện và có giải pháp rủi ro, "
                "tổng kết sát mục tiêu kèm hạn chế khách quan và hướng mở rộng khả thi."
            ),
            "good": (
                "7.0 - 8.4: Có tổng kết, phân công nhóm và hướng phát triển "
                "nhưng phân tích hạn chế hoặc đánh giá rủi ro còn ngắn gọn."
            ),
            "average": (
                "5.0 - 6.9: Kết luận chung chung lặp lại mở đầu, thiếu phân công nhóm "
                "hoặc không chỉ ra hạn chế của sản phẩm."
            ),
            "poor": "0.0 - 4.9: Thiếu phần kết luận, phân công nhóm và hướng phát triển.",
        },
    },
    {
        "code": "CRIT-10",
        "title": "Trình bày Học thuật, Trích dẫn & Minh bạch (AI)",
        "description": (
            "Bố cục mạch lạc, văn phong học thuật, hình/bảng có đánh số chú thích, trích dẫn "
            "tài liệu chuẩn IEEE/APA khớp nội dung và khai báo minh bạch sử dụng AI (ABET SO4)."
        ),
        "weight": Decimal("0.06"),
        "min_score": Decimal("0.0"),
        "max_score": Decimal("10.0"),
        "ordinal": 10,
        "grading_rules": {
            "excellent": (
                "8.5 - 10.0: Trình bày chuẩn học thuật, hình/bảng đánh số rõ, trích dẫn chuẩn "
                "IEEE/APA có liên kết trong nội dung và có mục khai báo sử dụng AI minh bạch."
            ),
            "good": (
                "7.0 - 8.4: Bố cục sạch đẹp và có danh mục tài liệu tham khảo uy tín "
                "nhưng còn vài lỗi nhỏ về trích dẫn trong văn bản hoặc chế bản."
            ),
            "average": (
                "5.0 - 6.9: Trình bày thiếu nhất quán, danh mục tài liệu tham khảo sơ sài "
                "hoặc thiếu khai báo minh bạch công cụ hỗ trợ."
            ),
            "poor": "0.0 - 4.9: Trình bày cẩu thả, sai quy chuẩn và thiếu tài liệu tham khảo.",
        },
    },
)


class RubricService:
    def __init__(self, repository: RubricRepository) -> None:
        self.repository = repository

    @staticmethod
    def get_cse_default_template() -> CseDefaultRubricResponse:
        return CseDefaultRubricResponse(
            name=CSE_DEFAULT_RUBRIC_NAME,
            is_cse_default=True,
            policy_version=CSE_DEFAULT_POLICY_VERSION,
            score_scale=CSE_DEFAULT_SCORE_SCALE,
            evaluation_count_per_criterion=3,
            show_variance=True,
            escalate_on_disagreement=True,
            enable_code_audit=True,
            enable_ai_signal=True,
            criteria=[
                RubricCriterionResponse(
                    id=None,
                    code=str(c["code"]),
                    title=str(c["title"]),
                    description=str(c["description"]),
                    weight=Decimal(str(c["weight"])),
                    min_score=Decimal(str(c["min_score"])),
                    max_score=Decimal(str(c["max_score"])),
                    ordinal=int(c["ordinal"]),
                    grading_rules=dict(c["grading_rules"]),
                )
                for c in CSE_DEFAULT_CRITERIA
            ],
        )

    async def _require_rubric_manager(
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
                "Chỉ giảng viên hoặc trợ giảng phụ trách lớp mới có quyền chỉnh sửa rubric",
            )

    @staticmethod
    def _build_default_grading_rules(
        min_score: Decimal, max_score: Decimal
    ) -> dict[str, str]:
        span = max_score - min_score
        exc_low = (min_score + span * Decimal("0.85")).quantize(Decimal("0.1"))
        good_low = (min_score + span * Decimal("0.70")).quantize(Decimal("0.1"))
        good_high = (exc_low - Decimal("0.1")).quantize(Decimal("0.1"))
        avg_low = (min_score + span * Decimal("0.50")).quantize(Decimal("0.1"))
        avg_high = (good_low - Decimal("0.1")).quantize(Decimal("0.1"))
        poor_high = (avg_low - Decimal("0.1")).quantize(Decimal("0.1"))
        min_s = min_score.quantize(Decimal("0.1"))
        max_s = max_score.quantize(Decimal("0.1"))
        return {
            "excellent": (
                f"{exc_low} - {max_s}: Đáp ứng xuất sắc, đầy đủ và có chiều sâu kỹ thuật cao."
            ),
            "good": f"{good_low} - {good_high}: Đáp ứng tốt các yêu cầu chính, trình bày rõ ràng.",
            "average": (
                f"{avg_low} - {avg_high}: Đáp ứng mức cơ bản nhưng còn sơ sài hoặc thiếu chi tiết."
            ),
            "poor": f"{min_s} - {poor_high}: Chưa đáp ứng yêu cầu hoặc thiếu nội dung trọng tâm.",
        }

    @classmethod
    def _normalize_grading_rules(
        cls,
        raw_rules: dict[str, Any] | None,
        *,
        min_score: Decimal,
        max_score: Decimal,
    ) -> dict[str, Any]:
        defaults = cls._build_default_grading_rules(min_score, max_score)
        cleaned: dict[str, Any] = {}
        if isinstance(raw_rules, dict):
            for key, value in raw_rules.items():
                if isinstance(value, str):
                    trimmed = value.strip()
                    if trimmed:
                        cleaned[key] = trimmed
                elif value is not None:
                    cleaned[key] = value
        # Đảm bảo 4 mức chuẩn G-EVAL (excellent/good/average/poor) luôn có mặt đầy đủ
        for tier in ("excellent", "good", "average", "poor"):
            if not cleaned.get(tier):
                cleaned[tier] = defaults[tier]
        return cleaned

    @classmethod
    def _validate_criteria(cls, criteria: list[RubricCriterionInput]) -> list[dict[str, Any]]:
        if not criteria:
            raise AppError(ErrorCode.BAD_REQUEST, "Bộ rubric phải có ít nhất 1 tiêu chí")
        seen_codes: set[str] = set()
        seen_ordinals: set[int] = set()
        total_weight = Decimal("0")
        normalized: list[dict[str, Any]] = []

        for idx, item in enumerate(criteria, start=1):
            code = item.code.strip().upper()
            if code in seen_codes:
                raise AppError(ErrorCode.BAD_REQUEST, f"Trùng mã tiêu chí '{code}'")
            seen_codes.add(code)

            ordinal = item.ordinal or idx
            if ordinal in seen_ordinals:
                raise AppError(ErrorCode.BAD_REQUEST, f"Trùng thứ tự tiêu chí '{ordinal}'")
            seen_ordinals.add(ordinal)

            if item.max_score <= item.min_score:
                raise AppError(
                    ErrorCode.BAD_REQUEST,
                    f"Tiêu chí '{code}' phải có max_score > min_score",
                )

            total_weight += item.weight
            normalized.append(
                {
                    "code": code,
                    "title": item.title.strip(),
                    "description": item.description.strip(),
                    "weight": item.weight,
                    "min_score": item.min_score,
                    "max_score": item.max_score,
                    "ordinal": ordinal,
                    "grading_rules": cls._normalize_grading_rules(
                        item.grading_rules,
                        min_score=item.min_score,
                        max_score=item.max_score,
                    ),
                }
            )

        if abs(total_weight - Decimal("1")) > Decimal("0.005"):
            pct = (total_weight * Decimal("100")).quantize(Decimal("0.01"))
            raise AppError(
                ErrorCode.BAD_REQUEST,
                f"Tổng trọng số các tiêu chí phải bằng 100% (hiện tại: {pct}%)",
            )
        return normalized

    @staticmethod
    def _to_response(
        version: RubricVersion,
        criteria: list[RubricCriterion],
        creator_name: str | None = None,
    ) -> RubricVersionResponse:
        cfg = version.config if isinstance(version.config, dict) else {}
        is_cse = bool(cfg.get("is_cse_default", False))
        default_name = (
            CSE_DEFAULT_RUBRIC_NAME if is_cse else f"Rubric phiên bản v{version.version_no}"
        )
        return RubricVersionResponse(
            id=version.id,
            project_id=version.project_id,
            version_no=version.version_no,
            name=str(cfg.get("name") or default_name),
            is_cse_default=is_cse,
            status=cast(Literal["draft", "published", "retired"], version.status),
            policy_version=version.policy_version,
            score_scale=str(cfg.get("score_scale") or CSE_DEFAULT_SCORE_SCALE),
            evaluation_count_per_criterion=int(cfg.get("evaluation_count_per_criterion", 3)),
            show_variance=bool(cfg.get("show_variance", True)),
            escalate_on_disagreement=bool(cfg.get("escalate_on_disagreement", True)),
            enable_code_audit=bool(cfg.get("enable_code_audit", True)),
            enable_ai_signal=bool(cfg.get("enable_ai_signal", True)),
            published_at=version.published_at,
            created_by=version.created_by,
            created_by_name=creator_name,
            created_at=version.created_at,
            criteria=[
                RubricCriterionResponse(
                    id=c.id,
                    code=c.code,
                    title=c.title,
                    description=c.description,
                    weight=c.weight,
                    min_score=c.min_score,
                    max_score=c.max_score,
                    ordinal=c.ordinal,
                    grading_rules=c.grading_rules if isinstance(c.grading_rules, dict) else {},
                )
                for c in criteria
            ],
        )

    async def _ensure_cse_default_for_project(
        self,
        project_id: UUID,
        *,
        actor_id: UUID,
        activate: bool = True,
    ) -> tuple[RubricVersion, list[RubricCriterion]]:
        versions = await self.repository.list_versions(project_id)
        for existing in versions:
            cfg = existing.config if isinstance(existing.config, dict) else {}
            if cfg.get("is_cse_default"):
                if activate and existing.status != "published":
                    existing = await self.repository.activate_version(existing)
                criteria = await self.repository.list_criteria(existing.id)
                return existing, criteria

        if activate:
            await self.repository.retire_published_versions(project_id)

        next_no = await self.repository.get_next_version_no(project_id)
        config = {
            "name": CSE_DEFAULT_RUBRIC_NAME,
            "is_cse_default": True,
            "score_scale": CSE_DEFAULT_SCORE_SCALE,
            "evaluation_count_per_criterion": 3,
            "show_variance": True,
            "escalate_on_disagreement": True,
            "enable_code_audit": True,
            "enable_ai_signal": True,
        }
        return await self.repository.create_version_with_criteria(
            project_id=project_id,
            version_no=next_no,
            status="published" if activate else "draft",
            policy_version=CSE_DEFAULT_POLICY_VERSION,
            config=config,
            created_by=actor_id,
            criteria_values=[dict(c) for c in CSE_DEFAULT_CRITERIA],
        )

    async def list_project_rubrics(self, project_id: UUID) -> RubricVersionListResponse:
        project = await self.repository.get_project(project_id)
        if project is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")

        versions = await self.repository.list_versions(project_id)
        if not versions:
            # Nếu giảng viên chưa chủ động tạo rubric nào, tự cấp bản mặc định Rubric CSE
            version, criteria = await self._ensure_cse_default_for_project(
                project_id,
                actor_id=project.created_by,
                activate=True,
            )
            names = await self.repository.get_user_names([version.created_by])
            resp = self._to_response(version, criteria, names.get(version.created_by))
            return RubricVersionListResponse(
                project_id=project_id,
                active_rubric_id=version.id,
                items=[resp],
                total=1,
            )

        criteria_map = await self.repository.list_criteria_for_versions([v.id for v in versions])
        names = await self.repository.get_user_names(list({v.created_by for v in versions}))
        active = next((v for v in versions if v.status == "published"), None)
        items = [
            self._to_response(v, criteria_map.get(v.id, []), names.get(v.created_by))
            for v in versions
        ]
        # Đưa bản đang áp dụng (published) lên đầu danh sách
        items.sort(key=lambda item: (0 if item.status == "published" else 1, -item.version_no))
        return RubricVersionListResponse(
            project_id=project_id,
            active_rubric_id=active.id if active else None,
            items=items,
            total=len(items),
        )

    async def get_active_rubric(self, project_id: UUID) -> RubricVersionResponse:
        project = await self.repository.get_project(project_id)
        if project is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")

        active = await self.repository.get_active_version(project_id)
        if active is None:
            active, criteria = await self._ensure_cse_default_for_project(
                project_id,
                actor_id=project.created_by,
                activate=True,
            )
        else:
            criteria = await self.repository.list_criteria(active.id)

        names = await self.repository.get_user_names([active.created_by])
        return self._to_response(active, criteria, names.get(active.created_by))

    async def apply_cse_default(
        self,
        project_id: UUID,
        current_user: AuthenticatedUser | None = None,
    ) -> RubricVersionResponse:
        project = await self.repository.get_project(project_id)
        if project is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")

        await self._require_rubric_manager(project.course_id, current_user)
        actor_id = current_user.id if current_user is not None else project.created_by
        if await self.repository.get_user(actor_id) is None:
            actor_id = project.created_by

        version, criteria = await self._ensure_cse_default_for_project(
            project_id,
            actor_id=actor_id,
            activate=True,
        )
        names = await self.repository.get_user_names([version.created_by])
        return self._to_response(version, criteria, names.get(version.created_by))

    async def create_rubric_version(
        self,
        project_id: UUID,
        data: RubricVersionCreate,
        current_user: AuthenticatedUser | None = None,
    ) -> RubricVersionResponse:
        project = await self.repository.get_project(project_id)
        if project is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")

        await self._require_rubric_manager(project.course_id, current_user)
        normalized_criteria = self._validate_criteria(data.criteria)

        actor_id = current_user.id if current_user is not None else project.created_by
        if await self.repository.get_user(actor_id) is None:
            actor_id = project.created_by

        if data.activate:
            await self.repository.retire_published_versions(project_id)

        next_no = await self.repository.get_next_version_no(project_id)
        config = {
            "name": data.name.strip(),
            "is_cse_default": False,
            "score_scale": data.score_scale.strip() or CSE_DEFAULT_SCORE_SCALE,
            "evaluation_count_per_criterion": data.evaluation_count_per_criterion,
            "show_variance": data.show_variance,
            "escalate_on_disagreement": data.escalate_on_disagreement,
            "enable_code_audit": data.enable_code_audit,
            "enable_ai_signal": data.enable_ai_signal,
        }
        version, criteria = await self.repository.create_version_with_criteria(
            project_id=project_id,
            version_no=next_no,
            status="published" if data.activate else "draft",
            policy_version=data.policy_version.strip() or "1.0",
            config=config,
            created_by=actor_id,
            criteria_values=normalized_criteria,
        )
        names = await self.repository.get_user_names([version.created_by])
        return self._to_response(version, criteria, names.get(version.created_by))

    async def update_rubric_version(
        self,
        rubric_version_id: UUID,
        data: RubricVersionUpdate,
        current_user: AuthenticatedUser | None = None,
    ) -> RubricVersionResponse:
        version = await self.repository.get_version(rubric_version_id)
        if version is None:
            raise AppError(ErrorCode.RUBRIC_NOT_FOUND, "Không tìm thấy phiên bản rubric")

        project = await self.repository.get_project(version.project_id)
        if project is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")

        await self._require_rubric_manager(project.course_id, current_user)

        cfg = dict(version.config) if isinstance(version.config, dict) else {}
        if cfg.get("is_cse_default") and data.criteria is not None:
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                "Không thể sửa trực tiếp mẫu Rubric CSE chuẩn; hãy tạo bộ rubric mới từ mẫu này",
            )

        if data.criteria is not None and await self.repository.has_submissions(version.id):
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                "Phiên bản rubric này đã có bài nộp sử dụng; hãy tạo phiên bản rubric mới",
            )

        normalized_criteria = (
            self._validate_criteria(data.criteria) if data.criteria is not None else None
        )

        if data.name is not None:
            cfg["name"] = data.name.strip()
        if data.score_scale is not None:
            cfg["score_scale"] = data.score_scale.strip()
        if data.evaluation_count_per_criterion is not None:
            cfg["evaluation_count_per_criterion"] = data.evaluation_count_per_criterion
        if data.show_variance is not None:
            cfg["show_variance"] = data.show_variance
        if data.escalate_on_disagreement is not None:
            cfg["escalate_on_disagreement"] = data.escalate_on_disagreement
        if data.enable_code_audit is not None:
            cfg["enable_code_audit"] = data.enable_code_audit
        if data.enable_ai_signal is not None:
            cfg["enable_ai_signal"] = data.enable_ai_signal

        updated_version, criteria = await self.repository.update_version(
            version,
            config=cfg,
            criteria_values=normalized_criteria,
        )
        names = await self.repository.get_user_names([updated_version.created_by])
        return self._to_response(updated_version, criteria, names.get(updated_version.created_by))

    async def activate_rubric_version(
        self,
        rubric_version_id: UUID,
        current_user: AuthenticatedUser | None = None,
    ) -> RubricVersionResponse:
        version = await self.repository.get_version(rubric_version_id)
        if version is None:
            raise AppError(ErrorCode.RUBRIC_NOT_FOUND, "Không tìm thấy phiên bản rubric")

        project = await self.repository.get_project(version.project_id)
        if project is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")

        await self._require_rubric_manager(project.course_id, current_user)
        activated = await self.repository.activate_version(version)
        criteria = await self.repository.list_criteria(activated.id)
        names = await self.repository.get_user_names([activated.created_by])
        return self._to_response(activated, criteria, names.get(activated.created_by))

    async def delete_rubric_version(
        self,
        rubric_version_id: UUID,
        current_user: AuthenticatedUser | None = None,
    ) -> None:
        version = await self.repository.get_version(rubric_version_id)
        if version is None:
            raise AppError(ErrorCode.RUBRIC_NOT_FOUND, "Không tìm thấy phiên bản rubric")

        project = await self.repository.get_project(version.project_id)
        if project is None:
            raise AppError(ErrorCode.NOT_FOUND, "Project not found")

        await self._require_rubric_manager(project.course_id, current_user)

        cfg = version.config if isinstance(version.config, dict) else {}
        if cfg.get("is_cse_default"):
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                "Không thể xóa bộ Rubric CSE mặc định của Khoa KH&KT Máy tính",
            )

        if await self.repository.has_submissions(
            version.id
        ) or await self.repository.has_final_evaluations(version.id):
            raise AppError(
                ErrorCode.INVALID_STATE_TRANSITION,
                "Không thể xóa phiên bản rubric đã có bài nộp hoặc kết quả đánh giá sử dụng",
            )

        was_published = version.status == "published"
        project_id = version.project_id
        actor_id = current_user.id if current_user is not None else project.created_by
        if await self.repository.get_user(actor_id) is None:
            actor_id = project.created_by

        await self.repository.delete_version(version)

        if was_published:
            # Nếu vừa xóa bản đang áp dụng, tự động kích hoạt lại Rubric CSE mặc định
            await self._ensure_cse_default_for_project(
                project_id,
                actor_id=actor_id,
                activate=True,
            )
