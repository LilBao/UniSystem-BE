# Ghi chú về các tệp JSON mẫu trong `tests/layer1/output/` và `tests/layer2/*/output/`

- **`tests/layer2/pipeline4/output/output.json`:** Đã được đồng bộ bằng bản đầu ra đã ẩn danh mới nhất (`submission_id: e1c1cf03-c319-40e6-9cbf-b4711e4522ee`, ngày `20/12/2026`) với đơn vị tách bạch sau khi sửa bộ đếm Tier 1: `total_blocks = 559`, `excluded_blocks = 368`, `eligible_blocks = 191`, `analyzed_segments = 42` (`3.019` từ).
- **Các tệp JSON còn lại trong `tests/layer1/output/` và `tests/layer2/pipeline1..3/output/`:** Là **dữ liệu snapshot lịch sử** lưu từ các lần chạy thử ban đầu trong quá trình phát triển (mang tính tham khảo cấu trúc JSON cho Frontend/kiểm thử cục bộ), **không phải** bộ dữ liệu của lượt chạy tuần tự liên tục ngày `20/12/2026`.
- Để tạo lại toàn bộ kết quả mới từ database cục bộ, chạy các script `export_*_results.py` hoặc tham khảo bộ đầu ra đầy đủ đã ẩn danh trong gói minh chứng nộp kèm báo cáo (`evidence-package-for-advisor/03-anonymized-outputs/`).
