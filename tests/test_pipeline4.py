from datetime import UTC, datetime
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient

from app.dependencies import get_pipeline4_service
from app.main import app
from app.models.pipeline_model import PipelineRun
from app.models.submission_model import Submission
from app.schemas.p4_schema import (
    AISignalLevel,
    EligibilitySummary,
    InstructorIntegrityNote,
    InstructorNotesResponse,
    LLMSegmentAuditOutput,
    Pipeline4DetailResult,
)
from app.schemas.pipeline_schema import PipelineRunResponse
from app.services.layer2.pipeline4.pipeline4_service import Pipeline4Service
from app.services.layer2.pipeline4.stylometry_analyzer import (
    RawDocumentBlock,
    StylometryAnalyzer,
)


def _sample_blocks() -> list[RawDocumentBlock]:
    return [
        # Excluded: TOC / Table / Short block
        RawDocumentBlock(
            block_id=uuid4(),
            page_no=1,
            reading_order=1,
            block_type="table",
            text_content="Bảng phân công công việc của nhóm sinh viên thực hiện đề tài.",
            confidence=0.98,
            section_title="Mục lục",
        ),
        RawDocumentBlock(
            block_id=uuid4(),
            page_no=2,
            reading_order=2,
            block_type="paragraph",
            text_content="Đoạn quá ngắn.",
            confidence=0.99,
            section_title="1. Giới thiệu",
        ),
        # Eligible technical prose (concrete CSE details -> should stay low)
        RawDocumentBlock(
            block_id=uuid4(),
            page_no=5,
            reading_order=1,
            block_type="paragraph",
            text_content=(
                "Trong module đặt vé, endpoint /api/v1/bookings gọi OrderServiceImpl để kiểm tra "
                "trạng thái ghế trong Redis bằng khóa phân tán với TTL 300s trước khi ghi xuống "
                "PostgreSQL ở mức cô lập READ COMMITTED. Kết quả đo thực tế tại Bảng 4.2 cho thấy "
                "độ trễ p95 đạt 142ms với 200 req/s. Khi xảy ra xung đột ghế, hệ thống trả về HTTP "
                "409 và giải phóng kết nối ngay lập tức để tránh nghẽn connection pool."
            ),
            confidence=0.97,
            section_title="3.2 Thiết kế xử lý đồng thời",
        ),
        # Eligible template-heavy generic prose (should score higher than concrete CSE prose)
        RawDocumentBlock(
            block_id=uuid4(),
            page_no=8,
            reading_order=1,
            block_type="paragraph",
            text_content=(
                "Trong bối cảnh chuyển đổi số mạnh mẽ hiện nay, hệ thống mang đến một giải pháp "
                "toàn diện nhằm tối ưu hóa trải nghiệm người dùng và nâng cao hiệu quả vận hành. "
                "Bên cạnh đó, nền tảng này không chỉ giúp cải thiện quy trình quản lý mà còn góp "
                "phần mở ra tiềm năng ứng dụng rộng rãi trong tương lai. Hơn thế nữa, kiến trúc "
                "hiện đại đóng vai trò quan trọng trong việc đáp ứng nhu cầu ngày càng cao một "
                "cách hiệu quả và linh hoạt."
            ),
            confidence=0.98,
            section_title="1.1 Tổng quan đề tài",
        ),
    ]


def test_stylometry_eligibility_and_cse_specificity() -> None:
    analyzer = StylometryAnalyzer(min_words=40)
    output = analyzer.analyze(_sample_blocks())

    assert output.eligibility.total_blocks == 4
    assert output.eligibility.eligible_blocks == 2
    assert output.eligibility.excluded_blocks == 2
    assert output.eligibility.analyzed_segments == 2
    assert (
        output.eligibility.eligible_blocks + output.eligibility.excluded_blocks
        == output.eligibility.total_blocks
    )
    assert (
        sum(output.eligibility.exclusion_breakdown.values())
        == output.eligibility.excluded_blocks
    )
    assert output.language in ("vi", "mixed_vi_en")

    by_page = {seg.page_no: seg for seg in output.segments}
    assert 5 in by_page and 8 in by_page
    # Generic AI-template prose (page 8) must score distinctly higher than concrete CSE prose (p.5)
    assert by_page[8].stylometry_score > by_page[5].stylometry_score
    assert by_page[5].metrics.specificity_score > by_page[8].metrics.specificity_score
    assert len(by_page[8].metrics.matched_markers) >= 2


def test_stylometry_separates_merged_segments_from_filtered_blocks() -> None:
    """Ensure merged prose blocks are counted as eligible blocks, not subtracted as excluded."""
    blocks = [
        RawDocumentBlock(
            block_id=uuid4(),
            page_no=1,
            reading_order=1,
            block_type="table",
            text_content="Bảng 1.1: Danh sách yêu cầu chức năng của hệ thống.",
            confidence=0.98,
            section_title="1. Giới thiệu",
        ),
        RawDocumentBlock(
            block_id=uuid4(),
            page_no=1,
            reading_order=2,
            block_type="paragraph",
            text_content="Tiêu đề ngắn.",
            confidence=0.99,
            section_title="1. Giới thiệu",
        ),
        # Three consecutive prose blocks on the same (page_no, section_title) -> merged into 1 segment
        RawDocumentBlock(
            block_id=uuid4(),
            page_no=4,
            reading_order=1,
            block_type="paragraph",
            text_content=(
                "Hệ thống quản lý rạp chiếu phim sử dụng Spring Boot cho tầng backend và "
                "PostgreSQL để đảm bảo tính toàn vẹn giao dịch khi đặt ghế trực tuyến."
            ),
            confidence=0.97,
            section_title="2.1 Kiến trúc hệ thống",
        ),
        RawDocumentBlock(
            block_id=uuid4(),
            page_no=4,
            reading_order=2,
            block_type="paragraph",
            text_content=(
                "Mỗi yêu cầu đặt vé đi qua endpoint /api/v1/bookings và kiểm tra khóa ghế "
                "tạm thời trong Redis trước khi ghi nhận hóa đơn chính thức."
            ),
            confidence=0.97,
            section_title="2.1 Kiến trúc hệ thống",
        ),
        RawDocumentBlock(
            block_id=uuid4(),
            page_no=4,
            reading_order=3,
            block_type="paragraph",
            text_content=(
                "Cơ chế này giúp giảm xung đột đồng thời và giữ độ trễ phản hồi ổn định "
                "dưới 200ms trong kịch bản nhiều khách hàng chọn cùng một phòng chiếu."
            ),
            confidence=0.97,
            section_title="2.1 Kiến trúc hệ thống",
        ),
    ]

    output = StylometryAnalyzer(min_words=40).analyze(blocks)

    assert output.eligibility.total_blocks == 5
    assert output.eligibility.excluded_blocks == 2
    assert output.eligibility.eligible_blocks == 3
    assert output.eligibility.analyzed_segments == 1
    assert len(output.segments) == 1
    assert (
        output.eligibility.eligible_blocks + output.eligibility.excluded_blocks
        == output.eligibility.total_blocks
    )
    assert (
        sum(output.eligibility.exclusion_breakdown.values())
        == output.eligibility.excluded_blocks
    )


@pytest.mark.asyncio
async def test_pipeline4_hybrid_run_with_llm_audit() -> None:
    submission_id = uuid4()
    run_id = uuid4()

    mock_sub_repo = AsyncMock()
    mock_sub_repo.get.return_value = Submission(
        id=submission_id,
        project_id=uuid4(),
        group_id=uuid4(),
        submitted_by_user_id=uuid4(),
        rubric_version_id=uuid4(),
        status="processing",
    )

    mock_pipeline_repo = AsyncMock()
    mock_pipeline_repo.get_latest_succeeded.return_value = PipelineRun(
        id=uuid4(),
        submission_id=submission_id,
        pipeline="L1",
        status="succeeded",
        attempt_no=1,
        code_version="1.0",
        schema_version="1.0",
        policy_version="1.0",
        input_fingerprint="fp",
        output_fingerprint="fp_l1",
    )
    mock_pipeline_repo.find_reusable_run.return_value = None
    mock_pipeline_repo.next_attempt_no.return_value = 1
    mock_pipeline_repo.create_run.return_value = PipelineRun(
        id=run_id,
        submission_id=submission_id,
        pipeline="P4",
        status="running",
        attempt_no=1,
        code_version="p4-hybrid-1",
        schema_version="1.0",
        policy_version="p4-non-punitive-signal-1",
        input_fingerprint="in_fp",
        started_at=datetime.now(UTC),
    )

    mock_p4_repo = AsyncMock()
    mock_p4_repo.list_document_blocks.return_value = _sample_blocks()

    mock_auditor = AsyncMock()
    mock_auditor.is_configured = True
    mock_auditor.model = "qwen2.5:7b"
    mock_auditor.prompt_version = "ai-signal-audit-1"
    mock_auditor.version = "qwen2.5:7b:ai-signal-audit-1"
    mock_auditor.audit_segment.return_value = LLMSegmentAuditOutput(
        signal_score=0.72,
        rationale="Đoạn văn sử dụng nhiều cụm từ khuôn mẫu và khái quát chung.",
        verification_question="Sinh viên hãy nêu ví dụ cụ thể về bottleneck thực tế của hệ thống?",
    )

    service = Pipeline4Service(
        submission_repository=mock_sub_repo,
        pipeline_repository=mock_pipeline_repo,
        p4_repository=mock_p4_repo,
        stylometry_analyzer=StylometryAnalyzer(min_words=40),
        llm_auditor=mock_auditor,
        max_llm_segments=2,
    )

    resp = await service.run(submission_id, force_rerun=True, use_llm_audit=True)
    assert resp.pipeline == "P4"
    assert mock_p4_repo.save_result.called
    assert mock_pipeline_repo.finalize.called
    saved_kwargs = mock_p4_repo.save_result.call_args.kwargs
    assert saved_kwargs["llm_audited_count"] >= 1
    assert saved_kwargs["detector_version"] == "hybrid-stylometry-llm-v1"


@pytest.mark.asyncio
async def test_pipeline4_api_endpoints() -> None:
    submission_id = uuid4()
    run_id = uuid4()
    signal_id = uuid4()

    mock_service = AsyncMock()
    mock_service.run.return_value = PipelineRunResponse(
        id=run_id,
        submission_id=submission_id,
        pipeline="P4",
        status="requires_review",
        attempt_no=1,
        code_version="p4-hybrid-1",
        schema_version="1.0",
        policy_version="p4-non-punitive-signal-1",
        input_fingerprint="fp",
    )
    mock_service.get_results.return_value = Pipeline4DetailResult(
        submission_id=submission_id,
        pipeline_run_id=run_id,
        ai_signal_id=signal_id,
        status="requires_review",
        level=AISignalLevel.MODERATE,
        raw_score=0.51,
        confidence=0.78,
        uncertainty=0.22,
        requires_review=True,
        language="vi",
        domain="Báo cáo kỹ thuật CSE",
        threshold_profile="cse-vi-en-fpr5-v1",
        detector_version="hybrid-stylometry-llm-v1",
        model_version="qwen2.5:7b",
        academic_score_effect=0.0,
        disclaimer="Tín hiệu tham khảo.",
        recommendation="Trao đổi trực tiếp với sinh viên.",
        eligibility=EligibilitySummary(
            total_blocks=10,
            eligible_blocks=6,
            excluded_blocks=4,
            analyzed_word_count=620,
        ),
    )
    mock_service.add_note.return_value = InstructorNotesResponse(
        submission_id=submission_id,
        instructor_notes=[
            InstructorIntegrityNote(
                id="note-1",
                note="Đã trao đổi với SV, SV hiểu rõ nội dung.",
                author_name="GV1",
                created_at=datetime.now(UTC).isoformat(),
            )
        ],
    )

    app.dependency_overrides[get_pipeline4_service] = lambda: mock_service
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            r_post = await client.post(
                f"/api/v1/submissions/{submission_id}/pipelines/p4",
                json={"force_rerun": True, "use_llm_audit": True},
            )
            assert r_post.status_code == 200
            mock_service.run.assert_awaited_once_with(
                submission_id, force_rerun=True, use_llm_audit=True
            )

            r_get = await client.get(f"/api/v1/submissions/{submission_id}/pipelines/p4/results")
            assert r_get.status_code == 200
            body = r_get.json()
            assert body["level"] == "moderate"
            assert body["academic_score_effect"] == 0.0

            r_note = await client.post(
                f"/api/v1/submissions/{submission_id}/pipelines/p4/notes",
                json={"note": "Đã trao đổi với SV, SV hiểu rõ nội dung."},
            )
            assert r_note.status_code == 200
            assert len(r_note.json()["instructor_notes"]) == 1
    finally:
        app.dependency_overrides.clear()
