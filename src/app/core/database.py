# ruff: noqa: E501
import asyncio
import logging
from collections.abc import AsyncIterator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings

logger = logging.getLogger("uvicorn.error")

engine = create_async_engine(get_settings().database_url, pool_pre_ping=True)
SessionFactory = async_sessionmaker(engine, expire_on_commit=False)

_IDEMPOTENT_MIGRATION_STATEMENTS: tuple[str, ...] = (
    """
    ALTER TABLE users
    DROP CONSTRAINT IF EXISTS users_global_role_check,
    DROP CONSTRAINT IF EXISTS ck_users_global_role
    """,
    """
    ALTER TABLE users
    ADD CONSTRAINT ck_users_global_role
    CHECK (global_role IN ('user', 'student', 'instructor', 'admin'))
    """,
    """
    CREATE UNIQUE INDEX IF NOT EXISTS uq_reference_documents_normalized_doi
    ON reference_documents (lower(doi))
    WHERE doi IS NOT NULL
    """,
    """
    CREATE UNIQUE INDEX IF NOT EXISTS uq_reference_documents_canonical_url
    ON reference_documents (canonical_url)
    WHERE canonical_url IS NOT NULL
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_submission_references_resolution
    ON submission_references (submission_id, resolver_status)
    """,
)

_LOCAL_SEED_STATEMENTS: tuple[str, ...] = (
    """
    INSERT INTO users (id, email, display_name, global_role, is_active)
    VALUES
        ('00000000-0000-4000-8000-000000000010', 'admin@example.test', 'System Administrator', 'admin', true),
        ('00000000-0000-4000-8000-000000000101', 'gv1@hcmut.edu.vn', 'TS. Nguyễn Hoàng Nam', 'instructor', true),
        ('00000000-0000-4000-8000-000000000102', 'gv2@hcmut.edu.vn', 'PGS.TS. Trần Minh Khoa', 'instructor', true),
        ('00000000-0000-4000-8000-000000000103', 'gv3@hcmut.edu.vn', 'TS. Lê Thị Thu Hà', 'instructor', true),
        ('00000000-0000-4000-8000-000000000104', 'gv4@hcmut.edu.vn', 'ThS. Phạm Đức Anh', 'instructor', true),
        ('00000000-0000-4000-8000-000000000105', 'gv5@hcmut.edu.vn', 'TS. Võ Quốc Bảo', 'instructor', true),
        ('00000000-0000-4000-8000-000000000201', 'sv01@hcmut.edu.vn', 'Nguyễn Minh Anh', 'student', true),
        ('00000000-0000-4000-8000-000000000202', 'sv02@hcmut.edu.vn', 'Trần Quốc Huy', 'student', true),
        ('00000000-0000-4000-8000-000000000203', 'sv03@hcmut.edu.vn', 'Lê Ngọc Linh', 'student', true),
        ('00000000-0000-4000-8000-000000000204', 'sv04@hcmut.edu.vn', 'Phạm Gia Bảo', 'student', true),
        ('00000000-0000-4000-8000-000000000205', 'sv05@hcmut.edu.vn', 'Huỳnh Tấn Phát', 'student', true),
        ('00000000-0000-4000-8000-000000000206', 'sv06@hcmut.edu.vn', 'Võ Thảo Nguyên', 'student', true),
        ('00000000-0000-4000-8000-000000000207', 'sv07@hcmut.edu.vn', 'Đặng Quang Vinh', 'student', true),
        ('00000000-0000-4000-8000-000000000208', 'sv08@hcmut.edu.vn', 'Bùi Khánh Vy', 'student', true),
        ('00000000-0000-4000-8000-000000000209', 'sv09@hcmut.edu.vn', 'Đỗ Hoàng Long', 'student', true),
        ('00000000-0000-4000-8000-000000000210', 'sv10@hcmut.edu.vn', 'Ngô Thanh Tùng', 'student', true),
        ('00000000-0000-4000-8000-000000000211', 'sv11@hcmut.edu.vn', 'Dương Mỹ Duyên', 'student', true),
        ('00000000-0000-4000-8000-000000000212', 'sv12@hcmut.edu.vn', 'Lý Trung Kiên', 'student', true),
        ('00000000-0000-4000-8000-000000000213', 'sv13@hcmut.edu.vn', 'Phan Nhật Minh', 'student', true),
        ('00000000-0000-4000-8000-000000000214', 'sv14@hcmut.edu.vn', 'Trương Hải Yến', 'student', true),
        ('00000000-0000-4000-8000-000000000215', 'sv15@hcmut.edu.vn', 'Vũ Tuấn Kiệt', 'student', true),
        ('00000000-0000-4000-8000-000000000216', 'sv16@hcmut.edu.vn', 'Mai Phương Thảo', 'student', true),
        ('00000000-0000-4000-8000-000000000217', 'sv17@hcmut.edu.vn', 'Hồ Văn Thịnh', 'student', true),
        ('00000000-0000-4000-8000-000000000218', 'sv18@hcmut.edu.vn', 'Nguyễn Thị Kim Ngân', 'student', true),
        ('00000000-0000-4000-8000-000000000219', 'sv19@hcmut.edu.vn', 'Tạ Duy Khang', 'student', true),
        ('00000000-0000-4000-8000-000000000220', 'sv20@hcmut.edu.vn', 'Cao Bảo Trâm', 'student', true)
    ON CONFLICT (id) DO UPDATE
    SET
        email = EXCLUDED.email,
        display_name = EXCLUDED.display_name,
        global_role = EXCLUDED.global_role,
        is_active = true
    """,
    """
    INSERT INTO courses (id, code, name, term, status, created_by)
    VALUES
        ('00000000-0000-4000-8000-000000000301', 'CO3013-L01', 'Đồ án Chuyên ngành CNPM - Lớp 01', 'HK261', 'active', '00000000-0000-4000-8000-000000000101'),
        ('00000000-0000-4000-8000-000000000302', 'CO3013-L02', 'Đồ án Chuyên ngành KHMT - Lớp 02', 'HK261', 'active', '00000000-0000-4000-8000-000000000102'),
        ('00000000-0000-4000-8000-000000000303', 'CO3013-L03', 'Đồ án Chuyên ngành HTTT - Lớp 03', 'HK261', 'active', '00000000-0000-4000-8000-000000000103'),
        ('00000000-0000-4000-8000-000000000304', 'CO3013-L04', 'Đồ án Chuyên ngành KTMT - Lớp 04', 'HK261', 'active', '00000000-0000-4000-8000-000000000104')
    ON CONFLICT (id) DO NOTHING
    """,
    """
    INSERT INTO course_memberships (course_id, user_id, role)
    VALUES
        ('00000000-0000-4000-8000-000000000301', '00000000-0000-4000-8000-000000000101', 'instructor'),
        ('00000000-0000-4000-8000-000000000301', '00000000-0000-4000-8000-000000000201', 'student'),
        ('00000000-0000-4000-8000-000000000301', '00000000-0000-4000-8000-000000000202', 'student'),
        ('00000000-0000-4000-8000-000000000301', '00000000-0000-4000-8000-000000000203', 'student'),
        ('00000000-0000-4000-8000-000000000302', '00000000-0000-4000-8000-000000000102', 'instructor'),
        ('00000000-0000-4000-8000-000000000302', '00000000-0000-4000-8000-000000000204', 'student'),
        ('00000000-0000-4000-8000-000000000302', '00000000-0000-4000-8000-000000000205', 'student'),
        ('00000000-0000-4000-8000-000000000302', '00000000-0000-4000-8000-000000000206', 'student'),
        ('00000000-0000-4000-8000-000000000303', '00000000-0000-4000-8000-000000000103', 'instructor'),
        ('00000000-0000-4000-8000-000000000303', '00000000-0000-4000-8000-000000000207', 'student'),
        ('00000000-0000-4000-8000-000000000303', '00000000-0000-4000-8000-000000000208', 'student'),
        ('00000000-0000-4000-8000-000000000303', '00000000-0000-4000-8000-000000000209', 'student'),
        ('00000000-0000-4000-8000-000000000304', '00000000-0000-4000-8000-000000000104', 'instructor'),
        ('00000000-0000-4000-8000-000000000304', '00000000-0000-4000-8000-000000000210', 'student'),
        ('00000000-0000-4000-8000-000000000304', '00000000-0000-4000-8000-000000000211', 'student'),
        ('00000000-0000-4000-8000-000000000304', '00000000-0000-4000-8000-000000000212', 'student')
    ON CONFLICT DO NOTHING
    """,
    """
    INSERT INTO projects (id, course_id, title, description, max_score, status, created_by)
    VALUES
        ('00000000-0000-4000-8000-000000000401', '00000000-0000-4000-8000-000000000301', 'Hệ thống Gợi ý Học phần thông minh', 'Xây dựng hệ thống tư vấn đăng ký môn học dựa trên học máy và đồ thị tri thức.', 10.000, 'open', '00000000-0000-4000-8000-000000000101'),
        ('00000000-0000-4000-8000-000000000402', '00000000-0000-4000-8000-000000000302', 'Nền tảng Kiểm định Mã nguồn & Báo cáo', 'Phân tích đồ thị mã nguồn và đối chiếu tự động với báo cáo kỹ thuật.', 10.000, 'open', '00000000-0000-4000-8000-000000000102'),
        ('00000000-0000-4000-8000-000000000403', '00000000-0000-4000-8000-000000000303', 'Hệ thống Quản lý Y tế từ xa', 'Ứng dụng quản lý hồ sơ bệnh án điện tử và đặt lịch khám trực tuyến.', 10.000, 'open', '00000000-0000-4000-8000-000000000103'),
        ('00000000-0000-4000-8000-000000000404', '00000000-0000-4000-8000-000000000304', 'Hệ thống IoT Giám sát Nông nghiệp', 'Thu thập dữ liệu cảm biến môi trường và điều khiển tưới tiêu tự động.', 10.000, 'open', '00000000-0000-4000-8000-000000000104')
    ON CONFLICT (id) DO UPDATE
    SET status = 'open'
    """,
    """
    INSERT INTO project_groups (id, project_id, name, status)
    VALUES
        ('00000000-0000-4000-8000-000000000501', '00000000-0000-4000-8000-000000000401', 'Nhóm 01 - CNPM', 'active'),
        ('00000000-0000-4000-8000-000000000502', '00000000-0000-4000-8000-000000000402', 'Nhóm 02 - KHMT', 'active'),
        ('00000000-0000-4000-8000-000000000503', '00000000-0000-4000-8000-000000000403', 'Nhóm 03 - HTTT', 'active'),
        ('00000000-0000-4000-8000-000000000504', '00000000-0000-4000-8000-000000000404', 'Nhóm 04 - KTMT', 'active')
    ON CONFLICT (id) DO NOTHING
    """,
    """
    INSERT INTO group_members (group_id, project_id, user_id, role)
    VALUES
        ('00000000-0000-4000-8000-000000000501', '00000000-0000-4000-8000-000000000401', '00000000-0000-4000-8000-000000000201', 'leader'),
        ('00000000-0000-4000-8000-000000000501', '00000000-0000-4000-8000-000000000401', '00000000-0000-4000-8000-000000000202', 'member'),
        ('00000000-0000-4000-8000-000000000501', '00000000-0000-4000-8000-000000000401', '00000000-0000-4000-8000-000000000203', 'member'),
        ('00000000-0000-4000-8000-000000000502', '00000000-0000-4000-8000-000000000402', '00000000-0000-4000-8000-000000000204', 'leader'),
        ('00000000-0000-4000-8000-000000000502', '00000000-0000-4000-8000-000000000402', '00000000-0000-4000-8000-000000000205', 'member'),
        ('00000000-0000-4000-8000-000000000502', '00000000-0000-4000-8000-000000000402', '00000000-0000-4000-8000-000000000206', 'member'),
        ('00000000-0000-4000-8000-000000000503', '00000000-0000-4000-8000-000000000403', '00000000-0000-4000-8000-000000000207', 'leader'),
        ('00000000-0000-4000-8000-000000000503', '00000000-0000-4000-8000-000000000403', '00000000-0000-4000-8000-000000000208', 'member'),
        ('00000000-0000-4000-8000-000000000503', '00000000-0000-4000-8000-000000000403', '00000000-0000-4000-8000-000000000209', 'member'),
        ('00000000-0000-4000-8000-000000000504', '00000000-0000-4000-8000-000000000404', '00000000-0000-4000-8000-000000000210', 'leader'),
        ('00000000-0000-4000-8000-000000000504', '00000000-0000-4000-8000-000000000404', '00000000-0000-4000-8000-000000000211', 'member'),
        ('00000000-0000-4000-8000-000000000504', '00000000-0000-4000-8000-000000000404', '00000000-0000-4000-8000-000000000212', 'member')
    ON CONFLICT DO NOTHING
    """,
    """
    INSERT INTO rubric_versions (id, project_id, version_no, status, policy_version, config, published_at, created_by)
    VALUES
        (
            '00000000-0000-4000-8000-000000000601',
            '00000000-0000-4000-8000-000000000401',
            1,
            'published',
            '1.0-cse',
            '{"name": "Rubric CSE (Khoa KH&KT Máy tính)", "is_cse_default": true, "score_scale": "Thang 10 (0 - 10)", "evaluation_count_per_criterion": 3, "show_variance": true, "escalate_on_disagreement": true, "enable_code_audit": true, "enable_ai_signal": true}'::jsonb,
            NOW(),
            '00000000-0000-4000-8000-000000000101'
        ),
        (
            '00000000-0000-4000-8000-000000000602',
            '00000000-0000-4000-8000-000000000402',
            1,
            'retired',
            '1.0-cse',
            '{"name": "Rubric CSE (Khoa KH&KT Máy tính)", "is_cse_default": true, "score_scale": "Thang 10 (0 - 10)", "evaluation_count_per_criterion": 3, "show_variance": true, "escalate_on_disagreement": true, "enable_code_audit": true, "enable_ai_signal": true}'::jsonb,
            NOW(),
            '00000000-0000-4000-8000-000000000102'
        ),
        (
            '00000000-0000-4000-8000-000000000605',
            '00000000-0000-4000-8000-000000000402',
            2,
            'published',
            '2.0-custom',
            '{"name": "Rubric Chuyên sâu Code & Thực nghiệm (GV2)", "is_cse_default": false, "score_scale": "Thang 10 (0 - 10)", "evaluation_count_per_criterion": 3, "show_variance": true, "escalate_on_disagreement": true, "enable_code_audit": true, "enable_ai_signal": true}'::jsonb,
            NOW(),
            '00000000-0000-4000-8000-000000000102'
        ),
        (
            '00000000-0000-4000-8000-000000000603',
            '00000000-0000-4000-8000-000000000403',
            1,
            'published',
            '1.0-cse',
            '{"name": "Rubric CSE (Khoa KH&KT Máy tính)", "is_cse_default": true, "score_scale": "Thang 10 (0 - 10)", "evaluation_count_per_criterion": 3, "show_variance": true, "escalate_on_disagreement": true, "enable_code_audit": true, "enable_ai_signal": true}'::jsonb,
            NOW(),
            '00000000-0000-4000-8000-000000000103'
        ),
        (
            '00000000-0000-4000-8000-000000000604',
            '00000000-0000-4000-8000-000000000404',
            1,
            'published',
            '1.0-cse',
            '{"name": "Rubric CSE (Khoa KH&KT Máy tính)", "is_cse_default": true, "score_scale": "Thang 10 (0 - 10)", "evaluation_count_per_criterion": 3, "show_variance": true, "escalate_on_disagreement": true, "enable_code_audit": true, "enable_ai_signal": true}'::jsonb,
            NOW(),
            '00000000-0000-4000-8000-000000000104'
        )
    ON CONFLICT (id) DO NOTHING
    """,
    """
    INSERT INTO rubric_criteria (rubric_version_id, code, title, description, weight, min_score, max_score, ordinal, grading_rules)
    SELECT rv_id, c.code, c.title, c.description, c.weight, 0.0, 10.0, c.ordinal, c.grading_rules
    FROM unnest(ARRAY[
        '00000000-0000-4000-8000-000000000601'::uuid,
        '00000000-0000-4000-8000-000000000602'::uuid,
        '00000000-0000-4000-8000-000000000603'::uuid,
        '00000000-0000-4000-8000-000000000604'::uuid
    ]) AS rv_id
    CROSS JOIN (
        VALUES
            ('CRIT-1', 'Đặt vấn đề, Bối cảnh & Mục tiêu đề tài', 'Đánh giá bối cảnh thực tiễn, lý do chọn đề tài, mục tiêu tổng quát, mục tiêu cụ thể có thể đo lường và phạm vi giới hạn của đồ án.', 0.08::numeric, 1, '{"excellent":"8.5 - 10.0: Trình bày thuyết phục bối cảnh thực tế kèm dẫn chứng, mục tiêu định lượng đo lường được và phạm vi giới hạn rõ ràng.","good":"7.0 - 8.4: Nêu rõ lý do chọn đề tài, mục tiêu và phạm vi hợp lý nhưng thiếu một số chỉ tiêu định lượng cụ thể.","average":"5.0 - 6.9: Đặt vấn đề chung chung, mục tiêu liệt kê sơ sài hoặc phạm vi hệ thống chưa được khoanh vùng rõ.","poor":"0.0 - 4.9: Mơ hồ về bài toán, thiếu mục tiêu hoặc lạc đề."}'::jsonb),
            ('CRIT-2', 'Tổng quan tài liệu & Khảo sát giải pháp liên quan', 'Trình bày cơ sở lý thuyết, khảo sát công trình nghiên cứu hoặc hệ thống/sản phẩm tương tự, có bảng so sánh ưu nhược điểm và chỉ rõ điểm cải tiến của đề tài.', 0.07::numeric, 2, '{"excellent":"8.5 - 10.0: Khảo sát tối thiểu 2-3 giải pháp/công trình liên quan, có bảng so sánh tiêu chí rõ ràng và chỉ ra khoảng trống/cải tiến cụ thể.","good":"7.0 - 8.4: Trình bày tốt cơ sở lý thuyết và có đề cập giải pháp tương tự nhưng so sánh ưu nhược điểm chưa sâu.","average":"5.0 - 6.9: Chỉ liệt kê khái niệm lý thuyết hoặc công nghệ rời rạc, thiếu khảo sát và so sánh giải pháp liên quan.","poor":"0.0 - 4.9: Không có khảo sát tài liệu/hệ thống liên quan hoặc sao chép lạc hậu."}'::jsonb),
            ('CRIT-3', 'Phân tích Yêu cầu, Bài toán & Dữ liệu đầu vào', 'Xác định tác nhân (Actor), quy trình nghiệp vụ, đặc tả Use-case, yêu cầu chức năng và phi chức năng (hoặc đặc tả bài toán, tập dữ liệu, độ đo cho đề tài AI/IoT).', 0.10::numeric, 3, '{"excellent":"8.5 - 10.0: Đầy đủ Actor, Use-case kèm luồng chính/ngoại lệ, quy tắc nghiệp vụ và yêu cầu phi chức năng định lượng (hoặc đặc tả dữ liệu/độ đo chặt chẽ).","good":"7.0 - 8.4: Đầy đủ yêu cầu chức năng chính và mô hình hóa bài toán rõ, nhưng một số luồng ngoại lệ hoặc ràng buộc phi chức năng còn ngắn.","average":"5.0 - 6.9: Chỉ liệt kê tên chức năng hoặc mô tả bài toán ở mức khái quát, thiếu đặc tả chi tiết và ràng buộc.","poor":"0.0 - 4.9: Phân tích sơ sài, thiếu yêu cầu trọng tâm hoặc mâu thuẫn nghiệp vụ."}'::jsonb),
            ('CRIT-4', 'Thiết kế Kiến trúc tổng thể & Mô hình hệ thống', 'Thiết kế kiến trúc tổng thể (Layered, Microservices, Pipeline AI, IoT...), phân rã module, sơ đồ kiến trúc/triển khai và lý giải đánh đổi kỹ thuật (trade-off).', 0.12::numeric, 4, '{"excellent":"8.5 - 10.0: Có sơ đồ kiến trúc và triển khai rõ ràng, phân tách trách nhiệm module hợp lý kèm phân tích trade-off kỹ thuật thuyết phục.","good":"7.0 - 8.4: Có mô hình kiến trúc tổng thể và luồng tương tác chính nhưng thiếu sơ đồ triển khai hoặc phân tích đánh đổi còn ngắn.","average":"5.0 - 6.9: Mô tả kiến trúc ở mức khái niệm chung chung, thiếu sơ đồ kiến trúc chi tiết hoặc phân rã module chưa rõ.","poor":"0.0 - 4.9: Không có thiết kế kiến trúc hoặc thiết kế sai nguyên lý hệ thống."}'::jsonb),
            ('CRIT-5', 'Thiết kế Chi tiết: Dữ liệu, Thuật toán & Giao diện/API', 'Thiết kế CSDL (ERD, Schema, ràng buộc toàn vẹn), luồng xử lý/thuật toán cốt lõi, đặc tả API (REST/Swagger) hoặc thiết kế giao diện người dùng (UI/UX).', 0.13::numeric, 5, '{"excellent":"8.5 - 10.0: CSDL chuẩn hóa (có khóa/ràng buộc), sơ đồ lớp/luồng xử lý nhất quán, đặc tả đầy đủ API/thuật toán và giao diện trực quan.","good":"7.0 - 8.4: Có đầy đủ các bảng dữ liệu, luồng xử lý và nhóm API cốt lõi nhưng thiếu một số payload mẫu hoặc trường hợp biên.","average":"5.0 - 6.9: Chỉ liệt kê tên bảng/API hoặc mô tả thuật toán rời rạc, thiếu giải thích thuộc tính và mối quan hệ.","poor":"0.0 - 4.9: Thiếu thiết kế chi tiết hoặc sai lệch rõ so với yêu cầu đã nêu."}'::jsonb),
            ('CRIT-6', 'Hiện thực hóa, Công nghệ & Độ khớp Mã nguồn', 'Lựa chọn công nghệ/framework phù hợp, tổ chức mã nguồn sạch sẽ, hiện thực đầy đủ các chức năng/thuật toán cốt lõi và nhất quán với mô tả trong báo cáo.', 0.16::numeric, 6, '{"excellent":"8.5 - 10.0: Tech stack phù hợp bài toán, tổ chức mã nguồn chuẩn chỉnh, hiện thực trọn vẹn tính năng/thuật toán cốt lõi và khớp báo cáo.","good":"7.0 - 8.4: Hiện thực đủ chức năng chính và có minh chứng triển khai nhưng giải thích kỹ thuật xử lý khó còn ngắn gọn.","average":"5.0 - 6.9: Chỉ liệt kê công nghệ sử dụng, thiếu minh chứng hiện thực cụ thể hoặc mới hoàn thiện một phần nhỏ yêu cầu.","poor":"0.0 - 4.9: Hiện thực sơ sài, mã nguồn không khớp báo cáo hoặc không chạy được."}'::jsonb),
            ('CRIT-7', 'Kiểm thử Phần mềm, Thực nghiệm & So sánh Baseline', 'Chiến lược kiểm thử (Unit/Integration/E2E) kèm bảng test case Pass/Fail, hoặc thực nghiệm định lượng, so sánh baseline và phân tích kết quả/sai số.', 0.14::numeric, 7, '{"excellent":"8.5 - 10.0: Kiểm thử nhiều mức kèm bảng test case Pass/Fail đầy đủ hoặc số liệu thực nghiệm tái lập được, có so sánh baseline và phân tích nguyên nhân.","good":"7.0 - 8.4: Có chiến lược kiểm thử và kết quả test luồng chính nhưng thiếu ca ngoại lệ hoặc chưa có số liệu đo hiệu năng/tải thực tế.","average":"5.0 - 6.9: Mới dừng ở kế hoạch kiểm thử hoặc nêu vài ví dụ hình thức, thiếu số liệu kiểm chứng định lượng.","poor":"0.0 - 4.9: Không thực hiện kiểm thử hoặc không có kết quả đánh giá thực nghiệm."}'::jsonb),
            ('CRIT-8', 'Hiệu năng, Bảo mật, Khả năng mở rộng & Độ tin cậy', 'Cơ chế xác thực/phân quyền, bảo vệ dữ liệu, xử lý đồng thời (concurrency), tối ưu hiệu năng/tài nguyên và khả năng chịu lỗi, mở rộng hệ thống.', 0.08::numeric, 8, '{"excellent":"8.5 - 10.0: Có giải pháp kỹ thuật cụ thể cho bảo mật, đồng thời, tối ưu hiệu năng và mở rộng kèm dẫn chứng triển khai hoặc số liệu đo.","good":"7.0 - 8.4: Có áp dụng các biện pháp bảo mật và ổn định cơ bản nhưng chưa phân tích sâu tải cao hoặc nút thắt cổ chai.","average":"5.0 - 6.9: Chỉ nêu mục tiêu hiệu năng/bảo mật ở mức lý thuyết, thiếu giải pháp kỹ thuật cụ thể.","poor":"0.0 - 4.9: Bỏ qua hoàn toàn các yêu cầu bảo mật, hiệu năng và độ tin cậy."}'::jsonb),
            ('CRIT-9', 'Quản lý Dự án, Kết luận & Hướng phát triển', 'Phân công nhiệm vụ nhóm, quản lý tiến độ/rủi ro (ABET SO5), tổng kết kết quả đối chiếu mục tiêu, đánh giá khách quan hạn chế và đề xuất hướng phát triển.', 0.06::numeric, 9, '{"excellent":"8.5 - 10.0: Phân công nhóm/tiến độ rõ ràng, nhận diện và có giải pháp rủi ro, tổng kết sát mục tiêu kèm hạn chế khách quan và hướng mở rộng khả thi.","good":"7.0 - 8.4: Có tổng kết, phân công nhóm và hướng phát triển nhưng phân tích hạn chế hoặc đánh giá rủi ro còn ngắn gọn.","average":"5.0 - 6.9: Kết luận chung chung lặp lại mở đầu, thiếu phân công nhóm hoặc không chỉ ra hạn chế của sản phẩm.","poor":"0.0 - 4.9: Thiếu phần kết luận, phân công nhóm và hướng phát triển."}'::jsonb),
            ('CRIT-10', 'Trình bày Học thuật, Trích dẫn & Minh bạch (AI)', 'Bố cục mạch lạc, văn phong học thuật, hình/bảng có đánh số chú thích, trích dẫn tài liệu chuẩn IEEE/APA khớp nội dung và khai báo minh bạch sử dụng AI (ABET SO4).', 0.06::numeric, 10, '{"excellent":"8.5 - 10.0: Trình bày chuẩn học thuật, hình/bảng đánh số rõ, trích dẫn chuẩn IEEE/APA có liên kết trong nội dung và có mục khai báo sử dụng AI minh bạch.","good":"7.0 - 8.4: Bố cục sạch đẹp và có danh mục tài liệu tham khảo uy tín nhưng còn vài lỗi nhỏ về trích dẫn trong văn bản hoặc chế bản.","average":"5.0 - 6.9: Trình bày thiếu nhất quán, danh mục tài liệu tham khảo sơ sài hoặc thiếu khai báo minh bạch công cụ hỗ trợ.","poor":"0.0 - 4.9: Trình bày cẩu thả, sai quy chuẩn và thiếu tài liệu tham khảo."}'::jsonb)
    ) AS c(code, title, description, weight, ordinal, grading_rules)
    ON CONFLICT (rubric_version_id, ordinal) DO UPDATE
    SET
        title = EXCLUDED.title,
        description = EXCLUDED.description,
        weight = EXCLUDED.weight,
        grading_rules = EXCLUDED.grading_rules
    """,
    """
    INSERT INTO rubric_criteria (rubric_version_id, code, title, description, weight, min_score, max_score, ordinal, grading_rules)
    VALUES
        ('00000000-0000-4000-8000-000000000605', 'GV2-1', 'Đặt bài toán & Cơ sở khoa học', 'Xác định bài toán nghiên cứu, câu hỏi nghiên cứu và trích dẫn chuẩn mực.', 0.15, 0.0, 10.0, 1, '{"excellent":"8.5 - 10.0: Xác định rõ bài toán nghiên cứu, câu hỏi nghiên cứu sắc nét và trích dẫn chuẩn mực.","good":"7.0 - 8.4: Nêu rõ bài toán và cơ sở khoa học, còn thiếu một vài so sánh liên quan.","average":"5.0 - 6.9: Đặt vấn đề chung chung, cơ sở lý thuyết rời rạc.","poor":"0.0 - 4.9: Mơ hồ về bài toán hoặc thiếu cơ sở khoa học."}'::jsonb),
        ('00000000-0000-4000-8000-000000000605', 'GV2-2', 'Kiến trúc & Thiết kế Thuật toán', 'Phân tích kiến trúc, độ phức tạp thuật toán và thiết kế dữ liệu.', 0.25, 0.0, 10.0, 2, '{"excellent":"8.5 - 10.0: Kiến trúc chặt chẽ, phân tích độ phức tạp thuật toán và đánh đổi kỹ thuật rõ ràng.","good":"7.0 - 8.4: Có thiết kế kiến trúc và thuật toán hợp lý, phân tích đánh đổi chưa sâu.","average":"5.0 - 6.9: Mô tả kiến trúc ở mức tổng quan, thiếu chi tiết thuật toán.","poor":"0.0 - 4.9: Thiết kế thiếu nhất quán hoặc sai nguyên lý thuật toán."}'::jsonb),
        ('00000000-0000-4000-8000-000000000605', 'GV2-3', 'Độ nhất quán Mã nguồn – Báo cáo', 'Mã nguồn hiện thực đầy đủ, đúng như mô tả thuật toán trong báo cáo.', 0.30, 0.0, 10.0, 3, '{"excellent":"8.5 - 10.0: Mã nguồn sạch, đầy đủ và khớp hoàn toàn với kiến trúc, thuật toán trong báo cáo.","good":"7.0 - 8.4: Hiện thực đúng các thành phần chính, còn sai khác nhỏ ở chi tiết phụ.","average":"5.0 - 6.9: Mã nguồn chỉ đáp ứng một phần mô tả trong báo cáo.","poor":"0.0 - 4.9: Sai lệch nghiêm trọng giữa mã nguồn và báo cáo hoặc thiếu hiện thực."}'::jsonb),
        ('00000000-0000-4000-8000-000000000605', 'GV2-4', 'Thực nghiệm & So sánh Baseline', 'Thiết lập thí nghiệm tái lập được, đánh giá định lượng và phân tích sai số.', 0.20, 0.0, 10.0, 4, '{"excellent":"8.5 - 10.0: Thí nghiệm tái lập rõ ràng, so sánh baseline đầy đủ kèm phân tích sai số sâu sắc.","good":"7.0 - 8.4: Có kết quả định lượng và baseline, phân tích nguyên nhân sai số còn ngắn.","average":"5.0 - 6.9: Thực nghiệm sơ sài, thiếu so sánh với phương pháp chuẩn.","poor":"0.0 - 4.9: Không có thực nghiệm định lượng hoặc số liệu thiếu tin cậy."}'::jsonb),
        ('00000000-0000-4000-8000-000000000605', 'GV2-5', 'Trình bày & Trích dẫn chuẩn IEEE', 'Bố cục học thuật, hình vẽ rõ ràng và trích dẫn chính xác.', 0.10, 0.0, 10.0, 5, '{"excellent":"8.5 - 10.0: Trình bày chuẩn học thuật, hình bảng sắc nét và trích dẫn chuẩn IEEE không lỗi.","good":"7.0 - 8.4: Bố cục rõ ràng, còn một vài lỗi nhỏ về định dạng trích dẫn.","average":"5.0 - 6.9: Trình bày thiếu nhất quán, danh mục tài liệu tham khảo còn sơ sài.","poor":"0.0 - 4.9: Trình bày cẩu thả, sai quy chuẩn hoặc thiếu trích dẫn."}'::jsonb)
    ON CONFLICT (rubric_version_id, ordinal) DO UPDATE
    SET grading_rules = EXCLUDED.grading_rules
    WHERE rubric_criteria.grading_rules = '{}'::jsonb
    """,
    """
    INSERT INTO submissions (id, project_id, group_id, submitted_by_user_id, rubric_version_id, attempt_no, status)
    VALUES
        ('00000000-0000-4000-8000-000000000701', '00000000-0000-4000-8000-000000000401', '00000000-0000-4000-8000-000000000501', '00000000-0000-4000-8000-000000000201', '00000000-0000-4000-8000-000000000601', 1, 'requires_review'),
        ('00000000-0000-4000-8000-000000000702', '00000000-0000-4000-8000-000000000402', '00000000-0000-4000-8000-000000000502', '00000000-0000-4000-8000-000000000204', '00000000-0000-4000-8000-000000000605', 1, 'completed'),
        ('00000000-0000-4000-8000-000000000703', '00000000-0000-4000-8000-000000000403', '00000000-0000-4000-8000-000000000503', '00000000-0000-4000-8000-000000000207', '00000000-0000-4000-8000-000000000603', 1, 'processing'),
        ('00000000-0000-4000-8000-000000000704', '00000000-0000-4000-8000-000000000404', '00000000-0000-4000-8000-000000000504', '00000000-0000-4000-8000-000000000210', '00000000-0000-4000-8000-000000000604', 1, 'uploaded')
    ON CONFLICT (id) DO NOTHING
    """,
)


async def _apply_incremental_migrations(app_env: str) -> None:
    async with engine.begin() as conn:
        users_table = await conn.scalar(text("SELECT to_regclass('public.users')"))
        if users_table is None:
            logger.warning(
                "Database table 'public.users' does not exist yet; "
                "run db/migrations/001_initial_schema.sql first."
            )
            return

        for statement in _IDEMPOTENT_MIGRATION_STATEMENTS:
            await conn.execute(text(statement))

        if app_env == "local":
            for statement in _LOCAL_SEED_STATEMENTS:
                await conn.execute(text(statement))


async def ensure_schema_migrations() -> None:
    """Apply idempotent incremental migrations and local seed data if base schema exists."""
    try:
        settings = get_settings()
        await asyncio.wait_for(
            _apply_incremental_migrations(settings.app_env),
            timeout=5.0,
        )
        logger.info(
            "Database incremental migrations and local seed data verified "
            "(002_ref_resolution, seed_local)."
        )
    except Exception as exc:
        logger.warning("Could not auto-apply incremental database migrations on startup: %s", exc)


async def get_session() -> AsyncIterator[AsyncSession]:
    async with SessionFactory() as session:
        async with session.begin():
            yield session
