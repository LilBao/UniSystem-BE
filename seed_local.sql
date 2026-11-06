BEGIN;

-- ── 1. Users (Mật khẩu mặc định cho tất cả tài khoản mẫu: Password123!) ─────
INSERT INTO users (id, email, display_name, password_hash, global_role, is_active)
VALUES
    (
        '00000000-0000-4000-8000-000000000001',
        'local-test@example.test',
        'Nguyễn Văn A (Student Leader)',
        '$2b$12$R3oRLA8UNdVlYdHGDAwOiuznu56cLqUtBGhqAdVQZ9exgFketyCh.',
        'student',
        true
    ),
    (
        '00000000-0000-4000-8000-000000000010',
        'admin@example.test',
        'System Administrator',
        '$2b$12$R3oRLA8UNdVlYdHGDAwOiuznu56cLqUtBGhqAdVQZ9exgFketyCh.',
        'admin',
        true
    ),
    (
        '00000000-0000-4000-8000-000000000011',
        'instructor@example.test',
        'TS. Trần Văn Giảng Viên',
        '$2b$12$R3oRLA8UNdVlYdHGDAwOiuznu56cLqUtBGhqAdVQZ9exgFketyCh.',
        'instructor',
        true
    ),
    (
        '00000000-0000-4000-8000-000000000012',
        'ta@example.test',
        'Lê Thị Trợ Giảng (TA)',
        '$2b$12$R3oRLA8UNdVlYdHGDAwOiuznu56cLqUtBGhqAdVQZ9exgFketyCh.',
        'user',
        true
    ),
    (
        '00000000-0000-4000-8000-000000000013',
        'student2@example.test',
        'Phạm Minh B (Student Member)',
        '$2b$12$R3oRLA8UNdVlYdHGDAwOiuznu56cLqUtBGhqAdVQZ9exgFketyCh.',
        'student',
        true
    )
ON CONFLICT (id) DO UPDATE
SET
    password_hash = COALESCE(users.password_hash, EXCLUDED.password_hash),
    global_role = EXCLUDED.global_role,
    is_active = true;

-- ── 2. Course ──────────────────────────────────────────────────────────────
INSERT INTO courses (id, code, name, term, status, created_by)
VALUES (
    '00000000-0000-4000-8000-000000000002',
    'DACN-LOCAL',
    'Đồ án chuyên ngành Công nghệ phần mềm',
    'HK261',
    'active',
    '00000000-0000-4000-8000-000000000011'
)
ON CONFLICT (id) DO NOTHING;

-- ── 3. Course memberships (Giảng viên, TA, Sinh viên) ──────────────────────
INSERT INTO course_memberships (course_id, user_id, role)
VALUES
    ('00000000-0000-4000-8000-000000000002', '00000000-0000-4000-8000-000000000011', 'instructor'),
    ('00000000-0000-4000-8000-000000000002', '00000000-0000-4000-8000-000000000012', 'ta'),
    ('00000000-0000-4000-8000-000000000002', '00000000-0000-4000-8000-000000000001', 'student'),
    ('00000000-0000-4000-8000-000000000002', '00000000-0000-4000-8000-000000000013', 'student')
ON CONFLICT (course_id, user_id) DO NOTHING;

-- Tự động thêm các tài khoản đã đăng ký trên máy local vào khóa học với vai trò student
INSERT INTO course_memberships (course_id, user_id, role)
SELECT '00000000-0000-4000-8000-000000000002', u.id, 'student'
FROM users u
WHERE u.global_role IN ('user', 'student')
ON CONFLICT (course_id, user_id) DO NOTHING;

-- ── 4. Project (status = "open" — đã được giảng viên duyệt mở) ─────────────
INSERT INTO projects (id, course_id, title, description, max_score, status, created_by)
VALUES (
    '00000000-0000-4000-8000-000000000003',
    '00000000-0000-4000-8000-000000000002',
    'Local project - Hệ thống tự động đánh giá đồ án',
    'Đồ án chuyên ngành: Xây dựng pipeline tự động thẩm định báo cáo PDF và đối soát mã nguồn.',
    10.000,
    'open',
    '00000000-0000-4000-8000-000000000011'
)
ON CONFLICT (id) DO UPDATE
SET status = 'open';

-- ── 5. Project groups ──────────────────────────────────────────────────────
INSERT INTO project_groups (id, project_id, name, status)
VALUES
    (
        '00000000-0000-4000-8000-000000000004',
        '00000000-0000-4000-8000-000000000003',
        'Local group',
        'active'
    ),
    (
        '00000000-0000-4000-8000-000000000006',
        '00000000-0000-4000-8000-000000000003',
        'Group 02 - Capstone Team',
        'active'
    )
ON CONFLICT (id) DO NOTHING;

-- ── 6. Group members ───────────────────────────────────────────────────────
INSERT INTO group_members (group_id, project_id, user_id, role)
VALUES
    (
        '00000000-0000-4000-8000-000000000004',
        '00000000-0000-4000-8000-000000000003',
        '00000000-0000-4000-8000-000000000001',
        'leader'
    ),
    (
        '00000000-0000-4000-8000-000000000004',
        '00000000-0000-4000-8000-000000000003',
        '00000000-0000-4000-8000-000000000013',
        'member'
    )
ON CONFLICT (project_id, user_id) DO NOTHING;

-- Tự động thêm các tài khoản sinh viên/user đã đăng ký vào Local group để test nộp bài ngay
INSERT INTO group_members (group_id, project_id, user_id, role)
SELECT
    '00000000-0000-4000-8000-000000000004',
    '00000000-0000-4000-8000-000000000003',
    u.id,
    'member'
FROM users u
WHERE u.global_role IN ('user', 'student')
  AND u.id NOT IN (
      '00000000-0000-4000-8000-000000000010',
      '00000000-0000-4000-8000-000000000011',
      '00000000-0000-4000-8000-000000000012'
  )
ON CONFLICT (project_id, user_id) DO NOTHING;

-- ── 7. Rubric version (status = "published") ───────────────────────────────
INSERT INTO rubric_versions (id, project_id, version_no, status, policy_version, published_at, created_by)
VALUES (
    '00000000-0000-4000-8000-000000000005',
    '00000000-0000-4000-8000-000000000003',
    1,
    'published',
    '1.0',
    NOW(),
    '00000000-0000-4000-8000-000000000011'
)
ON CONFLICT (id) DO NOTHING;

-- ── 8. Rubric criteria ─────────────────────────────────────────────────────
INSERT INTO rubric_criteria (
    id, rubric_version_id, code, title, description, weight, min_score, max_score, ordinal
)
VALUES
    (
        '00000000-0000-4000-8000-000000000021',
        '00000000-0000-4000-8000-000000000005',
        'C1',
        'Cấu trúc báo cáo & Trích dẫn học thuật',
        'Trình bày rõ ràng, đầy đủ căn cứ lý thuyết và trích dẫn tài liệu tham khảo chính xác.',
        0.300000,
        0.000,
        10.000,
        1
    ),
    (
        '00000000-0000-4000-8000-000000000022',
        '00000000-0000-4000-8000-000000000005',
        'C2',
        'Kiến trúc hệ thống & Độ nhất quán Code - Báo cáo',
        'Thiết kế kiến trúc hợp lý, hiện thực mã nguồn khớp với các tuyên bố kỹ thuật trong báo cáo.',
        0.400000,
        0.000,
        10.000,
        2
    ),
    (
        '00000000-0000-4000-8000-000000000023',
        '00000000-0000-4000-8000-000000000005',
        'C3',
        'Thực nghiệm, Kiểm thử & Đánh giá kết quả',
        'Có kịch bản kiểm thử, số liệu thực nghiệm minh bạch và phân tích kết quả.',
        0.300000,
        0.000,
        10.000,
        3
    )
ON CONFLICT (rubric_version_id, ordinal) DO NOTHING;

-- ── 8. Rubric Criteria (10 Tiêu chí chấm điểm đề tài đồ án chuẩn học thuật) ──
INSERT INTO rubric_criteria (id, rubric_version_id, code, title, description, weight, min_score, max_score, ordinal, grading_rules)
VALUES
(
    '00000000-0000-4000-8000-000000000011',
    '00000000-0000-4000-8000-000000000005',
    'CRIT-1',
    'Đặt vấn đề, Bối cảnh & Mục tiêu đề tài',
    'Đánh giá bối cảnh nghiên cứu, lý do chọn đề tài, tính cấp thiết thực tiễn, bài toán cần giải quyết, mục tiêu tổng quát, mục tiêu cụ thể, đối tượng sử dụng và phạm vi giới hạn của đề tài đồ án.',
    0.10,
    0.0,
    10.0,
    1,
    '{
        "excellent": "8.5 - 10.0: Trình bày thuyết phục bối cảnh và tính cấp thiết của bài toán; phân tách rõ mục tiêu tổng quát, mục tiêu cụ thể có thể đo lường và xác định rõ phạm vi trong/ngoài hệ thống.",
        "good": "7.0 - 8.4: Nêu rõ lý do chọn đề tài, mục tiêu và phạm vi hệ thống hợp lý nhưng phân tích tính cấp thiết hoặc thách thức thực tế chưa thật sự sâu sắc.",
        "average": "5.0 - 6.9: Đặt vấn đề còn chung chung, mục tiêu và phạm vi đề tài liệt kê sơ sài, thiếu ranh giới rõ ràng.",
        "poor": "0.0 - 4.9: Mơ hồ, không nêu được bài toán cốt lõi, thiếu mục tiêu hoặc lạc đề."
    }'::jsonb
),
(
    '00000000-0000-4000-8000-000000000012',
    '00000000-0000-4000-8000-000000000005',
    'CRIT-2',
    'Tổng quan tài liệu & Khảo sát giải pháp liên quan',
    'Khảo sát hiện trạng nghiệp vụ (As-Is), phân tích các công trình nghiên cứu hoặc hệ thống/giải pháp hiện có trên thị trường, so sánh ưu nhược điểm, cơ sở lý thuyết nền tảng và chỉ ra khoảng trống nghiên cứu hoặc điểm cải tiến.',
    0.10,
    0.0,
    10.0,
    2,
    '{
        "excellent": "8.5 - 10.0: Khảo sát sâu rộng các giải pháp/công trình liên quan, có bảng so sánh ưu nhược điểm rõ ràng, nắm vững cơ sở lý thuyết và chỉ ra được điểm khác biệt/cải tiến của đề tài.",
        "good": "7.0 - 8.4: Có trình bày cơ sở lý thuyết và khảo sát một số hệ thống tương tự nhưng phân tích so sánh hoặc đánh giá hạn chế của giải pháp cũ chưa sâu.",
        "average": "5.0 - 6.9: Chỉ liệt kê lý thuyết sách giáo khoa hoặc giới thiệu công cụ rời rạc, thiếu khảo sát và so sánh với các giải pháp thực tế.",
        "poor": "0.0 - 4.9: Thiếu hoàn toàn phần khảo sát liên quan và cơ sở lý thuyết hoặc nội dung sao chép, lạc hậu."
    }'::jsonb
),
(
    '00000000-0000-4000-8000-000000000013',
    '00000000-0000-4000-8000-000000000005',
    'CRIT-3',
    'Phân tích Yêu cầu Chức năng & Phi chức năng',
    'Xác định các tác nhân (Actor), phân tích quy trình nghiệp vụ, sơ đồ Use-case, đặc tả chi tiết Use-case (luồng sự kiện chính, luồng rẽ nhánh, tiền điều kiện, hậu điều kiện), danh sách yêu cầu chức năng (Functional Requirements) và yêu cầu phi chức năng (Non-functional Requirements).',
    0.10,
    0.0,
    10.0,
    3,
    '{
        "excellent": "8.5 - 10.0: Xác định đầy đủ Actor, quy trình nghiệp vụ chuẩn xác; đặc tả Use-case chi tiết (có luồng chính, luồng ngoại lệ, điều kiện ràng buộc); phân loại rõ ràng yêu cầu chức năng và phi chức năng.",
        "good": "7.0 - 8.4: Có danh sách yêu cầu chức năng, phi chức năng và mô tả Use-case khá đầy đủ nhưng một số luồng ngoại lệ hoặc ràng buộc nghiệp vụ chưa chi tiết.",
        "average": "5.0 - 6.9: Chỉ liệt kê tên chức năng dạng gạch đầu dòng, thiếu đặc tả kịch bản Use-case chi tiết hoặc bỏ sót yêu cầu phi chức năng.",
        "poor": "0.0 - 4.9: Phân tích yêu cầu sơ sài, mâu thuẫn nghiệp vụ hoặc không xác định được yêu cầu hệ thống."
    }'::jsonb
),
(
    '00000000-0000-4000-8000-000000000014',
    '00000000-0000-4000-8000-000000000005',
    'CRIT-4',
    'Thiết kế Kiến trúc tổng thể & Mô hình hệ thống',
    'Đề xuất giải pháp tổng thể (To-Be), thiết kế kiến trúc hệ thống (kiến trúc phân tầng Layered, Microservices, Client-Server, Event-driven), phân rã thành phần/module, sơ đồ kiến trúc, sơ đồ triển khai (Deployment) và lý giải lựa chọn kiến trúc.',
    0.15,
    0.0,
    10.0,
    4,
    '{
        "excellent": "8.5 - 10.0: Kiến trúc hệ thống rõ ràng, hiện đại, phân tách trách nhiệm các tầng/module mạch lạc; giải thích thuyết phục lý do lựa chọn kiến trúc và cơ chế giao tiếp giữa các thành phần.",
        "good": "7.0 - 8.4: Trình bày được mô hình kiến trúc tổng thể và chức năng của từng tầng/thành phần, nhưng thiếu phân tích đánh đổi (trade-off) hoặc sơ đồ triển khai chưa chi tiết.",
        "average": "5.0 - 6.9: Mô tả kiến trúc còn chung chung ở mức khái niệm, chưa gắn kết chặt chẽ với bài toán thực tế của đồ án.",
        "poor": "0.0 - 4.9: Thiết kế chắp vá, không có kiến trúc tổng thể hoặc hiểu sai nguyên lý kiến trúc phần mềm."
    }'::jsonb
),
(
    '00000000-0000-4000-8000-000000000015',
    '00000000-0000-4000-8000-000000000005',
    'CRIT-5',
    'Thiết kế Chi tiết: Cơ sở dữ liệu, Luồng xử lý & API',
    'Thiết kế cơ sở dữ liệu (sơ đồ thực thể liên kết ERD, lược đồ quan hệ Schema, đặc tả bảng dữ liệu, khóa chính, khóa ngoại, kiểu dữ liệu, ràng buộc), thiết kế luồng xử lý (Sequence Diagram, Activity Diagram, State Machine), thuật toán và đặc tả giao diện lập trình API (Endpoint, Method, Request/Response).',
    0.15,
    0.0,
    10.0,
    5,
    '{
        "excellent": "8.5 - 10.0: Thiết kế CSDL chuẩn hóa, đầy đủ bảng biểu, kiểu dữ liệu và ràng buộc toàn vẹn; luồng xử lý nghiệp vụ và đặc tả API (RESTful/GraphQL/gRPC) rõ ràng, nhất quán và xử lý tốt các trường hợp biên.",
        "good": "7.0 - 8.4: Có thiết kế các bảng CSDL chính, luồng xử lý và danh sách API cốt lõi, nhưng thiếu một số ràng buộc dữ liệu hoặc mã lỗi phản hồi chi tiết.",
        "average": "5.0 - 6.9: Thiết kế CSDL hoặc API còn sơ sài, chỉ liệt kê tên bảng/API mà thiếu giải thích cấu trúc trường dữ liệu và luồng tương tác.",
        "poor": "0.0 - 4.9: Thiếu thiết kế chi tiết CSDL và luồng xử lý, hoặc thiết kế sai lệch nghiêm trọng so với yêu cầu."
    }'::jsonb
),
(
    '00000000-0000-4000-8000-000000000016',
    '00000000-0000-4000-8000-000000000005',
    'CRIT-6',
    'Hiện thực hóa, Công nghệ & Triển khai Mã nguồn',
    'Lựa chọn công nghệ, ngôn ngữ lập trình, Framework, thư viện, cơ sở dữ liệu, công cụ hạ tầng (Docker, Redis, Message Queue, CI/CD); tổ chức cấu trúc thư mục mã nguồn và hiện thực hóa các chức năng/thuật toán cốt lõi của hệ thống.',
    0.10,
    0.0,
    10.0,
    6,
    '{
        "excellent": "8.5 - 10.0: Lựa chọn Tech Stack phù hợp và giải thích rõ vai trò từng công nghệ; tổ chức mã nguồn sạch sẽ, tuân thủ chuẩn thiết kế; trình bày rõ cách hiện thực hóa các module/thuật toán phức tạp.",
        "good": "7.0 - 8.4: Nêu đầy đủ bộ công nghệ sử dụng và hiện thực được các chức năng chính, nhưng phần giải thích cách cài đặt các kỹ thuật khó chưa sâu.",
        "average": "5.0 - 6.9: Chỉ liệt kê danh sách công nghệ/thư viện mà không làm rõ cách áp dụng và tích hợp chúng vào hệ thống.",
        "poor": "0.0 - 4.9: Hiện thực sơ sài, không chứng minh được kết quả triển khai mã nguồn."
    }'::jsonb
),
(
    '00000000-0000-4000-8000-000000000017',
    '00000000-0000-4000-8000-000000000005',
    'CRIT-7',
    'Kiểm thử Phần mềm & Đánh giá Thực nghiệm',
    'Kế hoạch và chiến lược kiểm thử (Unit Test, Integration Test, System Test, End-to-End Test), thiết kế kịch bản kiểm thử (Test Case, dữ liệu đầu vào, kết quả kỳ vọng, kết quả thực tế), hoặc đánh giá thực nghiệm mô hình, phân tích số liệu và so sánh với baseline.',
    0.10,
    0.0,
    10.0,
    7,
    '{
        "excellent": "8.5 - 10.0: Xây dựng chiến lược kiểm thử bài bản ở nhiều mức (Unit, Integration, E2E) kèm bảng Test Case chi tiết (hoặc thực nghiệm định lượng so sánh baseline đầy đủ); có phân tích kết quả rõ ràng.",
        "good": "7.0 - 8.4: Có trình bày quy trình kiểm thử và các kịch bản Test Case cho những luồng chức năng chính, nhưng độ bao phủ các ca kiểm thử ngoại lệ hoặc số liệu thống kê chưa toàn diện.",
        "average": "5.0 - 6.9: Mô tả kiểm thử mang tính hình thức, thiếu kịch bản Test Case cụ thể hoặc không có số liệu/kết quả kiểm chứng thực tế.",
        "poor": "0.0 - 4.9: Hoàn toàn không đề cập đến kiểm thử phần mềm hoặc đánh giá thực nghiệm."
    }'::jsonb
),
(
    '00000000-0000-4000-8000-000000000018',
    '00000000-0000-4000-8000-000000000005',
    'CRIT-8',
    'Hiệu năng, Bảo mật, Khả năng mở rộng & Độ tin cậy',
    'Các giải pháp kỹ thuật đảm bảo an toàn bảo mật (xác thực Authentication, phân quyền Authorization, JWT, mã hóa, chống SQL Injection/XSS), xử lý truy cập đồng thời (Concurrency, Race Condition, Transaction, Locking), tối ưu hiệu năng (Caching, Indexing) và khả năng chịu lỗi/mở rộng.',
    0.08,
    0.0,
    10.0,
    8,
    '{
        "excellent": "8.5 - 10.0: Thiết kế kỹ lưỡng cơ chế xác thực/phân quyền, bảo vệ dữ liệu, kiểm soát giao dịch đồng thời (Transaction/Locking/Caching) và tối ưu hóa thời gian phản hồi có dẫn chứng kỹ thuật cụ thể.",
        "good": "7.0 - 8.4: Có áp dụng các biện pháp bảo mật cơ bản (như JWT, phân quyền Role) và đề cập đến tối ưu hiệu năng, nhưng chưa đi sâu vào xử lý tải cao hoặc lỗi hệ thống.",
        "average": "5.0 - 6.9: Chỉ nêu yêu cầu bảo mật/hiệu năng trên lý thuyết mà chưa trình bày giải pháp kỹ thuật cụ thể trong thiết kế hoặc code.",
        "poor": "0.0 - 4.9: Bỏ qua hoàn toàn các khía cạnh về bảo mật, toàn vẹn giao dịch và hiệu năng hệ thống."
    }'::jsonb
),
(
    '00000000-0000-4000-8000-000000000019',
    '00000000-0000-4000-8000-000000000005',
    'CRIT-9',
    'Kết luận, Đóng góp & Hướng phát triển',
    'Tổng kết các kết quả đã hoàn thành so với mục tiêu ban đầu, đánh giá mức độ đáp ứng yêu cầu, phân tích thẳng thắn các hạn chế/tồn đọng của hệ thống hiện tại và đề xuất hướng mở rộng, phát triển trong tương lai.',
    0.05,
    0.0,
    10.0,
    9,
    '{
        "excellent": "8.5 - 10.0: Tổng kết rõ ràng các kết quả đạt được đối chiếu với mục tiêu đề ra; nhìn nhận khách quan các hạn chế kỹ thuật và đề xuất hướng phát triển (Future Work) khả thi, có giá trị.",
        "good": "7.0 - 8.4: Nêu được kết quả đạt được và hướng phát triển tương lai, nhưng phần phân tích hạn chế của đề tài còn ngắn gọn.",
        "average": "5.0 - 6.9: Phần kết luận viết qua loa, lặp lại phần mở đầu, thiếu đánh giá hạn chế hoặc hướng phát triển chung chung.",
        "poor": "0.0 - 4.9: Thiếu phần kết luận và hướng phát triển."
    }'::jsonb
),
(
    '00000000-0000-4000-8000-000000000020',
    '00000000-0000-4000-8000-000000000005',
    'CRIT-10',
    'Hình thức Trình bày, Văn phong & Chuẩn trích dẫn',
    'Cấu trúc bố cục báo cáo mạch lạc, văn phong học thuật chuẩn mực, trình bày bảng biểu, sơ đồ, hình vẽ rõ ràng có đánh số và chú thích; phân công nhiệm vụ nhóm minh bạch; danh mục tài liệu tham khảo và trích dẫn đúng quy chuẩn (IEEE/APA).',
    0.07,
    0.0,
    10.0,
    10,
    '{
        "excellent": "8.5 - 10.0: Bố cục báo cáo logic, văn phong học thuật mạch lạc; các bảng biểu, sơ đồ được định dạng và chú thích chuẩn xác; trích dẫn tài liệu tham khảo đầy đủ, đúng chuẩn.",
        "good": "7.0 - 8.4: Trình bày rõ ràng, dễ theo dõi, bảng biểu đầy đủ nhưng còn một vài lỗi nhỏ về chính tả, chế bản hoặc định dạng trích dẫn chưa đồng nhất.",
        "average": "5.0 - 6.9: Định dạng văn bản thiếu nhất quán, nhiều bảng biểu/hình vẽ thiếu chú thích hoặc danh mục tài liệu tham khảo sơ sài.",
        "poor": "0.0 - 4.9: Trình bày cẩu thả, nhiều lỗi chính tả, thiếu cấu trúc chương mục và không có trích dẫn tài liệu."
    }'::jsonb
)
ON CONFLICT (id) DO UPDATE SET
    code = EXCLUDED.code,
    title = EXCLUDED.title,
    description = EXCLUDED.description,
    weight = EXCLUDED.weight,
    min_score = EXCLUDED.min_score,
    max_score = EXCLUDED.max_score,
    ordinal = EXCLUDED.ordinal,
    grading_rules = EXCLUDED.grading_rules;

COMMIT;
