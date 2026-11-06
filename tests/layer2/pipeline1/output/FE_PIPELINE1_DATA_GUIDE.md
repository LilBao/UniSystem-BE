# Hướng Dẫn Sử Dụng Dữ Liệu Pipeline 1 (Rubric-based Scoring & Summarization) Trên Frontend (FE)

Tài liệu này mô tả chi tiết kiến trúc hiển thị, cách ánh xạ (mapping) từng trường dữ liệu và cách vận dụng **toàn bộ dữ liệu thực tế** từ 5 file output của **Pipeline 1 (P1)** vào giao diện người dùng (Frontend - Giảng viên / Hội đồng chấm / Sinh viên).

---

## 1. Tổng Quan 5 File Dữ Liệu Đầu Ra Của Pipeline 1

| STT | Tên File | Nguồn dữ liệu (API / DB Table) | Vai trò trên Frontend (FE) |
| :-: | :--- | :--- | :--- |
| 1 | [`output.json`](./output.json) | Response trực tiếp từ `GET /api/v1/submissions/{id}/pipelines/p1/results` | Payload chính cho màn hình **Evaluation Dashboard** (chứa tổng điểm, tóm tắt học thuật, kết quả 5 tiêu chí kèm các lượt chạy G-EVAL rút gọn). |
| 2 | [`summary.json`](./summary.json) | Tổng hợp từ `pipeline_runs` + `pipeline_results` (`subject_type='submission'`) | Hiển thị **Header Card**, **Pipeline Run Metadata Badge**, **Config Tooltip**, **KPI Score Cards**, **Cảnh báo duyệt thủ công (`requires_human_review`)** và **Executive Summary**. |
| 3 | [`criteria_scores.json`](./criteria_scores.json) | `pipeline_results` (`subject_type='criterion'`) JOIN `rubric_criteria` | Hiển thị **Biểu đồ Radar/Bar Chart 5 tiêu chí**, **Bảng điểm Rubric**, và các **Accordion/Card chi tiết từng tiêu chí** (`CRIT-1` -> `CRIT-5`). |
| 4 | [`score_runs_detail.json`](./score_runs_detail.json) | Bảng `rubric_criterion_scores` (15 bản ghi = 5 tiêu chí × 3 lượt chấm) | Hiển thị trong **Modal / Drawer "Chi tiết đa lượt chấm (Self-Consistency G-EVAL)"** để Giảng viên kiểm tra độ lệch giữa 3 lần AI suy luận. |
| 5 | [`evidence_packs.json`](./evidence_packs.json) | Bảng `evidence_packs` (5 gói) JOIN `evidence_items` (75 mảnh bằng chứng) | Hiển thị ở **Side Panel "Bằng chứng trích xuất (Evidence Explorer)"** & hỗ trợ **Deep-link nhảy tới đúng trang PDF (`page_no`)** khi Giảng viên click vào dẫn chứng. |

### Sơ Đồ Kiến Trúc Hiển Thị Trên Giao Diện (FE Layout Flow)

```mermaid
flowchart TD
    subgraph TopBar["1. Header & Run Metadata (summary.json / output.json)"]
        A1["Thông tin bài nộp & Trạng thái: requires_review"]
        A2["Pipeline Run Info: qwen2.5:7b | geval (3 runs, temp 0.3, threshold 0.15)"]
        A3["Banner Cảnh báo Giảng viên: requires_human_review = true (do CRIT-3 variance 0.25 > 0.15)"]
    end

    subgraph OverviewSection["2. Khu Vực Tổng Quan Điểm & Tóm Tắt Học Thuật (summary.json / output.json)"]
        B1["KPI Cards: Điểm tổng 7.417/10 (74.17%) | Phương sai TB: 0.0667 | 5 Tiêu chí | 15 Lượt chấm | 75 Bằng chứng"]
        B2["Biểu đồ Radar / Thanh ngang đối sánh 5 tiêu chí (CRIT-1..CRIT-5)"]
        B3["Khối Executive Summary (Tóm tắt học thuật toàn diện)"]
    end

    subgraph MainContent["3. Khu Vực Đánh Giá Chi Tiết (Split View: Trái 60% - Phải 40%)"]
        subgraph LeftPane["Cột Trái: Danh Sách Tiêu Chí & Lượt Chấm (criteria_scores.json + output.json + score_runs_detail.json)"]
            C1["Danh sách 5 thẻ Tiêu chí (CRIT-1 -> CRIT-5)"]
            C2["Tab 1: Nhận xét đồng thuận (Consensus) + Điểm mạnh / Điểm yếu / Gợi ý cải thiện"]
            C3["Tab 2: Chi tiết 3 lượt chấm G-EVAL (Run #1, #2, #3) + Chuỗi suy luận CoT 4 bước"]
        end

        subgraph RightPane["Cột Phải: Trình Duyệt Bằng Chứng & PDF Viewer (evidence_packs.json)"]
            D1["Thống kê độ phủ Evidence Pack (Coverage: 15 items, synthesized_length)"]
            D2["Danh sách 15 Evidence Items theo từng tiêu chí (Text & HTML Table)"]
            D3["PDF Viewer tích hợp nhảy tới Page (page_no) & Mục (section_title)"]
        end
    end

    TopBar --> OverviewSection --> MainContent
    C3 -. "Click trích dẫn (cited_evidence)" .-> D2
    D2 -. "Click 'Xem trang X'" .-> D3
```

---

## 2. Chi Tiết Cách Sử Dụng Dữ Liệu Ở Từng Khu Vực Giao Diện FE

### 2.1. Khu Vực 1: Header, Pipeline Metadata & Banner Cảnh Báo (`summary.json` & `output.json`)

#### A. Cách hiển thị trên FE
1. **Breadcrumb & Định danh:** Hiển thị mã bài nộp (`submission_id`), phiên bản Rubric (`rubric_version_id`), mã lượt chạy (`pipeline_run.id`).
2. **Badge Trạng Thái (`status` & `requires_human_review`):**
   - Khi `status === "requires_review"` hoặc `requires_human_review === true`: Hiển thị **Banner màu vàng/cam (Warning Alert)** ở đầu trang: *"⚠️ Hệ thống phát hiện độ dao động điểm số vượt ngưỡng ở một số tiêu chí (Phương sai > 0.15). Yêu cầu Giảng viên kiểm tra và xác nhận lại điểm!"*
3. **Popover/Tooltip Thông số AI (`pipeline_run`):**
   - Hiển thị model `qwen2.5:7b`, phương pháp `G-EVAL (Self-Consistency)`, thời gian xử lý: tính từ `started_at` (`09:45:52`) đến `finished_at` (`09:47:59`) = **2 phút 07 giây** (`127.23s`).

#### B. Bảng Ánh Xạ Trường Dữ Liệu Thực Tế Từ Output P1

| Trường dữ liệu (JSON Path) | Giá trị thực tế trong Output P1 | Component FE đề xuất | Quy tắc hiển thị (UI Logic) |
| :--- | :--- | :--- | :--- |
| `submission_id` | `"2387a33f-cb2d-40ef-808b-291348cb17c9"` | Copyable Chip / URL Param | Rút gọn `2387a33f...17c9` kèm nút Copy UUID |
| `rubric_version_id` (`output.json`) | `"00000000-0000-4000-8000-000000000005"` | Badge phụ trên Header | Liên kết tới cấu hình bộ tiêu chí chấm điểm |
| `pipeline_run.id` | `"94594f16-262d-44e4-8af1-994e2202caf0"` | Metadata Popover | Hiển thị trong mục thông tin kỹ thuật của lượt chấm |
| `pipeline_run.status` | `"requires_review"` | Status Badge (Warning) | Màu cam (`#F59E0B`), nhãn `"Cần Giảng viên duyệt"` |
| `pipeline_run.code_version` | `"p1-geval-1"` | Tag kỹ thuật | Hiển thị trong Tooltip thông tin phiên bản |
| `pipeline_run.model_version` | `"qwen2.5:7b"` | AI Model Badge | Icon AI + nhãn `"Model: qwen2.5:7b"` |
| `pipeline_run.prompt_version` | `"qwen2.5:7b:geval-cot-2"` | Tag kỹ thuật | Cho biết prompt dùng kỹ thuật Chain-of-Thought v2 |
| `pipeline_run.started_at` | `"2026-10-30 09:45:52.097593+00:00"` | Timestamp Text | Format sang giờ địa phương (`16:45:52 30/10/2026`) |
| `pipeline_run.finished_at` | `"2026-10-30 09:47:59.325232+00:00"` | Duration Badge | Tính hiệu số: `2m 07s` |
| `pipeline_run.config.num_runs` | `3` | Info Pill | `"3 lượt chấm độc lập / tiêu chí"` |
| `pipeline_run.config.temperature` | `0.3` | Info Pill | `"Temperature: 0.3"` |
| `pipeline_run.config.scoring_method` | `"geval"` | Method Badge | Hiển thị chữ in hoa `"G-EVAL"` |
| `pipeline_run.config.variance_threshold`| `0.15` | Threshold Line / Text | Dùng làm đường ngưỡng cảnh báo trên biểu đồ phương sai |

---

### 2.2. Khu Vực 2: Thẻ Điểm Tổng Quan (KPI Cards) & Tóm Tắt Học Thuật (`summary.json` & `output.json`)

#### A. Bảng Dữ Liệu KPI Tổng Hợp (`evaluation_summary` & `statistics`)

| Chỉ số KPI | JSON Path | Giá trị thực tế | Cách hiển thị trên FE |
| :--- | :--- | :--- | :--- |
| **Tổng điểm (Raw Score)** | `evaluation_summary.total_raw_score` / `total_max_score` | **`7.417` / `10.0`** | Hiển thị vòng tròn tiến độ (Circular Progress / Gauge) làm tròn **7.42 / 10**, kèm công thức tính trọng số: $(7.5 \times 0.2) + (6.333 \times 0.2) + (7.0 \times 0.3) + (8.5 \times 0.2) + (8.5 \times 0.1) = 7.4166 \approx 7.417$. |
| **Điểm chuẩn hóa (%)** | `evaluation_summary.total_normalized_score` | **`0.7417`** | Đổi sang phần trăm: **`74.17%`** (Xếp loại: Khá). |
| **Phương sai trung bình** | `evaluation_summary.mean_variance` | **`0.0667`** | Hiển thị kèm chú thích: $(0.0 + 0.0833 + 0.25 + 0.0 + 0.0) / 5 = 0.0667$. Độ ổn định tổng thể tốt (`< 0.15`), nhưng có 1 tiêu chí (`CRIT-3`) vượt ngưỡng. |
| **Cờ duyệt thủ công** | `evaluation_summary.requires_human_review` | **`true`** | Bật nút **"Xác nhận / Điều chỉnh điểm (Approve / Override)"** cho Giảng viên. |
| **Số tiêu chí đã chấm** | `statistics.total_criteria_evaluated` | **`5`** | Hiển thị `5 / 5 tiêu chí hoàn tất`. |
| **Tổng số lượt chạy AI** | `statistics.total_score_runs` | **`15`** | Hiển thị `15 lượt suy luận CoT (5 tiêu chí × 3 runs)`. |
| **Tổng số bằng chứng** | `statistics.total_evidence_items` | **`75`** | Hiển thị `75 đoạn trích dẫn / bảng biểu từ báo cáo (15 items/tiêu chí)`. |

#### B. Khối Tóm Tắt Học Thuật Toàn Diện (`executive_summary`)
- **Component FE:** Thẻ `ExecutiveSummaryCard` đặt nổi bật ngay dưới hàng KPI, có nút **"Sao chép nhận xét"** để Giảng viên đưa vào phiếu chấm tổng kết.
- **Nội dung thực tế hiển thị nguyên văn từ `summary.json` / `output.json`:**
  > *"Đánh giá tổng quan học thuật toàn diện về bài nộp ĐỖ ĐẦN TỔNG HỢP HƯƠNG CNPM - CO3013 cho thấy bài nộp đã thể hiện sự cố gắng đáng kể trong việc trình bày thông tin chi tiết về hệ thống quản lý rạp chiếu phim. Trong phần Đặt vấn đề & Mục tiêu đề tài, bài nộp đã cung cấp thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, mục tiêu tài liệu và phạm vi hệ thống, nhưng mục tiêu nghiên cứu và phạm vi đề tài còn thiếu sự cụ thể và rõ ràng. Phần Tổng quan tài liệu & Cơ sở lý thuyết đã nêu rõ mục tiêu tài liệu và tổng quan hệ thống, nhưng thiếu trích dẫn từ các công trình liên quan. Kiến trúc hệ thống & Phương pháp giải quyết đã đề cập đến các chức năng chính của hệ thống và chiến lược kiểm thử, nhưng thiếu minh họa sơ đồ hoặc mô hình. Hiện thực hóa & Đánh giá thực nghiệm đã cung cấp thông tin đầy đủ về triển khai mã nguồn và kết quả thử nghiệm, nhưng chưa đề cập đến kết quả thử nghiệm thực tế hoặc so sánh với baseline. Trình bày & Văn phong học thuật đã trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ theo đúng chuẩn học thuật, nhưng có một số lỗi chính tả và định dạng không chuẩn mực. Tổng thể, bài nộp đã thể hiện sự cố gắng trong việc xây dựng một hệ thống quản lý rạp chiếu phim toàn diện, nhưng cần cải thiện về sự cụ thể và rõ ràng của mục tiêu nghiên cứu, trích dẫn từ các công trình liên quan, minh họa sơ đồ hoặc mô hình, và chi tiết về kết quả thử nghiệm thực tế."*

---

### 2.3. Khu Vực 3: Bảng Tổng Hợp & Chi Tiết 5 Tiêu Chí Rubric (`criteria_scores.json` & `output.json`)

#### A. Bảng Ma Trận Điểm Số 5 Tiêu Chí (Dùng cho `RubricSummaryTable` & `RadarChart`)

Dữ liệu kết hợp từ `criteria_scores.json` và `output.json`:

| Mã (`code`) | ID Tiêu chí (`criterion_id`) | Tên tiêu chí (`title`) | Trọng số (`weight`) | Điểm TB (`mean_raw_score`) | Chuẩn hóa (`mean_normalized_score`) | Điểm đóng góp | Phương sai (`variance`) | Độ lệch chuẩn (`std_dev`) | Cờ bất định (`uncertainty_flag`) | Kết luận (`verdict`) | Số lượt (`runs_count`) |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **CRIT-1** | `00000000-0000-4000-8000-000000000011` | Đặt vấn đề & Mục tiêu đề tài | `0.2` (20%) | **7.50** / 10 | `0.75` (75%) | 1.500 | `0.0` | `0.0` | `false` 🟢 | `PASS` | `3` |
| **CRIT-2** | `00000000-0000-4000-8000-000000000012` | Tổng quan tài liệu & Cơ sở lý thuyết | `0.2` (20%) | **6.333** / 10 | `0.6333` (63.33%) | 1.267 | `0.0833` | `0.2887` | `false` 🟢 | `PASS` | `3` |
| **CRIT-3** | `00000000-0000-4000-8000-000000000013` | Kiến trúc hệ thống & Phương pháp giải quyết | `0.3` (30%) | **7.00** / 10 | `0.70` (70%) | 2.100 | **`0.25`** | **`0.5`** | **`true` ⚠️** | `PASS` | `3` |
| **CRIT-4** | `00000000-0000-4000-8000-000000000014` | Hiện thực hóa & Đánh giá thực nghiệm | `0.2` (20%) | **8.50** / 10 | `0.85` (85%) | 1.700 | `0.0` | `0.0` | `false` 🟢 | `PASS` | `3` |
| **CRIT-5** | `00000000-0000-4000-8000-000000000015` | Trình bày & Văn phong học thuật | `0.1` (10%) | **8.50** / 10 | `0.85` (85%) | 0.850 | `0.0` | `0.0` | `false` 🟢 | `PASS` | `3` |

> **Lưu ý thiết kế UI quan trọng ở bảng trên:**
> - Ở dòng **CRIT-3**, do `uncertainty_flag = true` (vì `variance = 0.25 > variance_threshold = 0.15`), FE cần highlight viền vàng cho thẻ `CRIT-3` và gắn nhãn `"⚠️ Dao động cao (σ² = 0.25, SD = 0.50) - Cần xem lại 3 lượt chấm"`.
> - Trên `criteria_scores.json` có các câu trong mảng `strengths`, `weaknesses`, `improvement_suggestions` được gom từ 3 lượt chạy nên một số câu gần giống nhau (chỉ khác dấu chấm cuối câu). **Mẹo xử lý ở FE:** Có thể hiển thị nguyên vẹn theo từng lượt chạy hoặc dùng hàm chuẩn hóa chuỗi (bỏ dấu chấm cuối câu, lọc trùng) khi hiển thị ở chế độ rút gọn, và cho phép mở rộng xem toàn bộ. Dưới đây là **toàn bộ dữ liệu nguyên bản** của cả 5 tiêu chí.

---

#### B. Chi Tiết Nội Dung Đánh Giá Từng Tiêu Chí (Hiển thị trong các `CriterionAccordionCard`)

##### 1. Tiêu chí `CRIT-1`: Đặt vấn đề & Mục tiêu đề tài
- **Metadata:** `criterion_id`: `00000000-0000-4000-8000-000000000011` | Trọng số: `20%` | Thang điểm: `0.0 - 10.0` | Điểm TB: `7.5 / 10` (`0.75`) | Phương sai: `0.0` (`std_dev: 0.0`) | `uncertainty_flag`: `false` | `verdict`: `PASS` | `runs_count`: `3`
- **Nhận xét đồng thuận (`consensus_rationale`):**
  > Đánh giá đồng thuận (Điểm TB: 7.50/10 qua 3 lượt chấm G-EVAL (Độ ổn định cao, phương sai 0.000)):
  > Bài nộp đã cung cấp thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, mục tiêu tài liệu và phạm vi hệ thống. Tuy nhiên, mục tiêu nghiên cứu và phạm vi đề tài còn thiếu sự cụ thể và rõ ràng. Các thông tin về mục tiêu tổng quát và cụ thể đã được đề cập, nhưng không thể đánh giá được tính cấp thiết và khả thi của chúng. Bằng chứng về việc phân tích nghiệp vụ, thiết kế chi tiết và kế hoạch kiểm thử cũng được trình bày đầy đủ, nhưng không thể đánh giá được tính cấp thiết của chúng. Tuy nhiên, bài nộp đã cung cấp thông tin chi tiết về phạm vi hệ thống, các chức năng và yêu cầu, điều này cho thấy sự cố gắng của sinh viên trong việc xây dựng một hệ thống quản lý rạp chiếu phim toàn diện.
- **Điểm mạnh (`strengths` - hiển thị bằng danh sách Badge xanh `✅`):**
  1. `"Bài nộp đã cung cấp thông tin chi tiết về phạm vi hệ thống, các chức năng và yêu cầu"`
  2. `"Bài nộp đã trình bày đầy đủ thông tin về phân tích nghiệp vụ, thiết kế chi tiết và kế hoạch kiểm thử"`
  3. `"Bài nộp đã trình bày rõ ràng về bối cảnh nghiên cứu, lý do chọn đề tài, mục tiêu tài liệu và phạm vi hệ thống."`
  4. `"Bài nộp đã cung cấp thông tin về bối cảnh, mục tiêu và phạm vi của hệ thống"`
  5. `"Bài nộp đã đề cập đến các chức năng và yêu cầu của hệ thống"`
- **Điểm yếu (`weaknesses` - hiển thị bằng danh sách Badge đỏ/cam `❌`):**
  1. `"Mục tiêu nghiên cứu và phạm vi đề tài còn thiếu sự cụ thể và rõ ràng"`
  2. `"Không thể đánh giá được tính cấp thiết và khả thi của mục tiêu nghiên cứu"`
  3. `"Mục tiêu nghiên cứu và phạm vi đề tài chưa được trình bày đầy đủ và rõ ràng."`
  4. `"Các mục tiêu cụ thể và tính cấp thiết của đề tài không được đề cập đầy đủ"`
  5. `"Cách trình bày không rõ ràng và mạch lạc"`
- **Gợi ý cải thiện (`improvement_suggestions` - hiển thị bằng Callout màu xanh dương `💡`):**
  1. `"Cần khắc phục: Mục tiêu nghiên cứu và phạm vi đề tài còn thiếu sự cụ thể và rõ ràng"`
  2. `"Cần khắc phục: Không thể đánh giá được tính cấp thiết và khả thi của mục tiêu nghiên cứu"`
  3. `"Cần khắc phục: Mục tiêu nghiên cứu và phạm vi đề tài chưa được trình bày đầy đủ và rõ ràng."`
  4. `"Cần khắc phục: Các mục tiêu cụ thể và tính cấp thiết của đề tài không được đề cập đầy đủ"`

---

##### 2. Tiêu chí `CRIT-2`: Tổng quan tài liệu & Cơ sở lý thuyết
- **Metadata:** `criterion_id`: `00000000-0000-4000-8000-000000000012` | Trọng số: `20%` | Thang điểm: `0.0 - 10.0` | Điểm TB: `6.333 / 10` (`0.6333`) | Phương sai: `0.0833` (`std_dev: 0.2887`) | `uncertainty_flag`: `false` | `verdict`: `PASS` | `runs_count`: `3`
- **Nhận xét đồng thuận (`consensus_rationale`):**
  > Đánh giá đồng thuận (Điểm TB: 6.33/10 qua 3 lượt chấm G-EVAL (Độ ổn định cao, phương sai 0.083)):
  > Bài nộp đã cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài, nhưng chưa đầy đủ về việc khảo sát các công trình liên quan. Các bằng chứng chỉ đề cập đến một số khía cạnh của đề tài, thiếu phân tích sâu rộng và trích dẫn từ các bài báo uy tín. Tuy nhiên, bài nộp đã nêu rõ mục tiêu tài liệu và tổng quan hệ thống, cho thấy một số nỗ lực trong việc trình bày thông tin.
- **Điểm mạnh (`strengths`):**
  1. `"Bài nộp đã nêu rõ mục tiêu tài liệu và tổng quan hệ thống"`
  2. `"Cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài"`
  3. `"Bài nộp đã cung cấp thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, và phân tích nghiệp vụ."`
  4. `"Các bảng và thông tin chi tiết về yêu cầu chức năng cũng được đề cập."`
  5. `"Bài nộp đã cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài."`
- **Điểm yếu (`weaknesses`):**
  1. `"Thiếu trích dẫn từ các công trình liên quan"`
  2. `"Phân tích điểm mạnh/yếu của các giải pháp hiện có chưa sâu sắc"`
  3. `"Bài nộp thiếu trích dẫn từ các công trình liên quan."`
  4. `"Phân tích sâu về điểm mạnh/yếu của các giải pháp hiện có chưa được thực hiện."`
  5. `"Chưa khảo sát sâu rộng các công trình liên quan."`
- **Gợi ý cải thiện (`improvement_suggestions`):**
  1. `"Cần khắc phục: Thiếu trích dẫn từ các công trình liên quan"`
  2. `"Cần khắc phục: Phân tích điểm mạnh/yếu của các giải pháp hiện có chưa sâu sắc"`
  3. `"Cần khắc phục: Bài nộp thiếu trích dẫn từ các công trình liên quan."`
  4. `"Cần khắc phục: Phân tích sâu về điểm mạnh/yếu của các giải pháp hiện có chưa được thực hiện."`
  5. `"Cần khắc phục: Chưa khảo sát sâu rộng các công trình liên quan."`

---

##### 3. Tiêu chí `CRIT-3`: Kiến trúc hệ thống & Phương pháp giải quyết ⚠️ *(Cần GV xem xét)*
- **Metadata:** `criterion_id`: `00000000-0000-4000-8000-000000000013` | Trọng số: `30%` | Thang điểm: `0.0 - 10.0` | Điểm TB: `7.0 / 10` (`0.7`) | Phương sai: `0.25` (`std_dev: 0.5`) | `uncertainty_flag`: **`true`** | `verdict`: `PASS` | `runs_count`: `3`
- **Nhận xét đồng thuận (`consensus_rationale`):**
  > Đánh giá đồng thuận (Điểm TB: 7.00/10 qua 3 lượt chấm G-EVAL (Có độ dao động giữa các lượt chấm, phương sai 0.250)):
  > Bài nộp đã đề cập đến kiến trúc hệ thống và phương pháp giải quyết, nhưng thiếu minh họa sơ đồ hoặc mô hình. Các thông tin về giải pháp đề xuất được trình bày một cách mạch lạc, nhưng không đầy đủ. Các chiến lược kiểm thử được đề cập, nhưng không có sơ đồ luồng xử lý. Các bước của use-case được trình bày chi tiết, nhưng không có sơ đồ luồng xử lý. Bài nộp đã nêu rõ mục đích và phạm vi của hệ thống, nhưng thiếu minh họa sơ đồ hoặc mô hình. Các điểm mạnh bao gồm việc trình bày giải pháp một cách mạch lạc và chi tiết, nhưng điểm yếu là thiếu minh họa sơ đồ hoặc mô hình.
- **Điểm mạnh (`strengths`):**
  1. `"Giải pháp đề xuất được trình bày một cách mạch lạc"`
  2. `"Chi tiết về các bước của use-case được nêu rõ"`
  3. `"Bài nộp đã nêu rõ các chức năng chính của hệ thống"`
  4. `"Đã đề cập đến một số công cụ kiểm thử"`
  5. `"Bài nộp đã đề cập đến chiến lược kiểm thử và luồng xử lý đặt vé"`
- **Điểm yếu (`weaknesses`):**
  1. `"Thiếu minh họa sơ đồ hoặc mô hình"`
  2. `"Giải pháp đề xuất không đầy đủ"`
  3. `"Thiếu sơ đồ minh họa kiến trúc hệ thống"`
  4. `"Giải pháp đề xuất và luồng xử lý chưa chi tiết và mạch lạc"`
  5. `"Kiến trúc hệ thống đề xuất và giải pháp đề xuất (To-Be) không được đề cập cụ thể"`
- **Gợi ý cải thiện (`improvement_suggestions`):**
  1. `"Cần khắc phục: Thiếu minh họa sơ đồ hoặc mô hình"`
  2. `"Cần khắc phục: Giải pháp đề xuất không đầy đủ"`
  3. `"Cần khắc phục: Thiếu sơ đồ minh họa kiến trúc hệ thống"`
  4. `"Cần khắc phục: Giải pháp đề xuất và luồng xử lý chưa chi tiết và mạch lạc"`
  5. `"Cần khắc phục: Kiến trúc hệ thống đề xuất và giải pháp đề xuất (To-Be) không được đề cập cụ thể"`

---

##### 4. Tiêu chí `CRIT-4`: Hiện thực hóa & Đánh giá thực nghiệm
- **Metadata:** `criterion_id`: `00000000-0000-4000-8000-000000000014` | Trọng số: `20%` | Thang điểm: `0.0 - 10.0` | Điểm TB: `8.5 / 10` (`0.85`) | Phương sai: `0.0` (`std_dev: 0.0`) | `uncertainty_flag`: `false` | `verdict`: `PASS` | `runs_count`: `3`
- **Nhận xét đồng thuận (`consensus_rationale`):**
  > Đánh giá đồng thuận (Điểm TB: 8.50/10 qua 3 lượt chấm G-EVAL (Độ ổn định cao, phương sai 0.000)):
  > Bài nộp cung cấp đầy đủ thông tin về triển khai mã nguồn và kết quả thử nghiệm, bao gồm cả thông tin về kiểm thử đơn vị và tích hợp. Tuy nhiên, bài nộp chưa đề cập đến kết quả thử nghiệm thực tế hoặc so sánh với baseline, điều này làm giảm mức độ chi tiết và độ sâu của bằng chứng. Các phần khác như thiết kế API và phân tích quy trình vận hành cũng được trình bày rõ ràng.
- **Điểm mạnh (`strengths`):**
  1. `"Bài nộp cung cấp thông tin đầy đủ về triển khai mã nguồn và kiểm thử tích hợp"`
  2. `"Thông tin về phân tích quy trình vận hành và quản trị trạng thái được trình bày chi tiết"`
  3. `"Hệ thống được xây dựng trên kiến thức phân tầng hiện đại"`
  4. `"Các yêu cầu phi chức năng về hiệu năng, bảo mật, khả năng mở rộng và trải nghiệm người dùng được thiết kế kỹ lưỡng"`
  5. `"Đã thực hiện kiểm thử đơn vị và tích hợp"`
- **Điểm yếu (`weaknesses`):**
  1. `"Bài nộp chưa đề cập đến kết quả thử nghiệm thực tế hoặc so sánh với baseline"`
  2. `"Cần cung cấp thêm thông tin về kết quả thử nghiệm và đánh giá hiệu suất của hệ thống"`
  3. `"Vẫn chưa đề cập đến việc so sánh kết quả thực nghiệm với baseline"`
  4. `"Một số thông tin chi tiết về quy trình kiểm thử và kết quả kiểm thử chưa được cung cấp"`
  5. `"Thiếu phân tích sâu sắc về kết quả thử nghiệm"`
- **Gợi ý cải thiện (`improvement_suggestions`):**
  1. `"Cần khắc phục: Bài nộp chưa đề cập đến kết quả thử nghiệm thực tế hoặc so sánh với baseline"`
  2. `"Cần khắc phục: Cần cung cấp thêm thông tin về kết quả thử nghiệm và đánh giá hiệu suất của hệ thống"`
  3. `"Cần khắc phục: Vẫn chưa đề cập đến việc so sánh kết quả thực nghiệm với baseline"`
  4. `"Cần khắc phục: Một số thông tin chi tiết về quy trình kiểm thử và kết quả kiểm thử chưa được cung cấp"`
  5. `"Cần khắc phục: Thiếu phân tích sâu sắc về kết quả thử nghiệm"`

---

##### 5. Tiêu chí `CRIT-5`: Trình bày & Văn phong học thuật
- **Metadata:** `criterion_id`: `00000000-0000-4000-8000-000000000015` | Trọng số: `10%` | Thang điểm: `0.0 - 10.0` | Điểm TB: `8.5 / 10` (`0.85`) | Phương sai: `0.0` (`std_dev: 0.0`) | `uncertainty_flag`: `false` | `verdict`: `PASS` | `runs_count`: `3`
- **Nhận xét đồng thuận (`consensus_rationale`):**
  > Đánh giá đồng thuận (Điểm TB: 8.50/10 qua 3 lượt chấm G-EVAL (Độ ổn định cao, phương sai 0.000)):
  > Bài nộp này trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ theo đúng chuẩn học thuật. Tuy nhiên, có một số lỗi chính tả và định dạng không chuẩn mực. Các bảng được trình bày rõ ràng, nhưng cần chú thích thêm để tăng độ hiểu rõ.
- **Điểm mạnh (`strengths`):**
  1. `"Bài nộp trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ theo đúng chuẩn học thuật."`
  2. `"Dữ liệu được trình bày rõ ràng và dễ hiểu."`
  3. `"Bài nộp trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ một cách rõ ràng"`
  4. `"Các bảng được trình bày trong định dạng bảng và được chú thích rõ ràng"`
  5. `"Bài nộp cung cấp thông tin chi tiết về API, quy trình nghiệp vụ và phân công nhiệm vụ"`
- **Điểm yếu (`weaknesses`):**
  1. `"Có một số lỗi chính tả và định dạng không chuẩn mực."`
  2. `"Một số trích dẫn không rõ ràng và cần thêm chú thích."`
  3. `"Có nhiều trích dẫn không liên quan và lặp lại, gây rối mắt"`
  4. `"Các bảng không được chú thích chi tiết về mục đích và cách sử dụng"`
  5. `"Định dạng văn bản không nhất quán, có nhiều trích dẫn không chính xác"`
- **Gợi ý cải thiện (`improvement_suggestions`):**
  1. `"Cần khắc phục: Có một số lỗi chính tả và định dạng không chuẩn mực."`
  2. `"Cần khắc phục: Một số trích dẫn không rõ ràng và cần thêm chú thích."`
  3. `"Cần khắc phục: Có nhiều trích dẫn không liên quan và lặp lại, gây rối mắt"`
  4. `"Cần khắc phục: Các bảng không được chú thích chi tiết về mục đích và cách sử dụng"`
  5. `"Cần khắc phục: Định dạng văn bản không nhất quán, có nhiều trích dẫn không chính xác"`

---

### 2.4. Khu Vực 4: Chi Tiết 15 Lượt Chấm G-EVAL & Chuỗi Suy Luận CoT (`score_runs_detail.json` & `output.json`)

#### A. Cách hiển thị trên FE
Trong mỗi thẻ tiêu chí (`CRIT-1` -> `CRIT-5`), khi Giảng viên bấm vào tab **"Xem 3 lượt chấm độc lập (Self-Consistency Runs)"**, FE sẽ kết hợp dữ liệu từ:
- `score_runs_detail.json` (cung cấp `id` của bản ghi điểm, `pipeline_result_id`, `rubric_criterion_id`, `variance`)
- `output.json -> criteria_results[i].runs[j]` (cung cấp thêm `cot_steps`, `strengths`, `weaknesses`, `cited_evidence` của riêng lượt chạy đó).

**Lưu ý xử lý `cot_steps` trên FE:**
- Ở phần lớn các lượt chạy, LLM trả về các nhãn bước dạng placeholder `<Bước 1: ...>`, `<Bước 2: ...>`. Tuy nhiên, ở **`CRIT-2` - Run #2**, LLM xuất ra đầy đủ nội dung giải thích bên dưới từng bước `<Bước 1...>`.
- Do đó, trên UI FE: Nếu mảng `cot_steps` chỉ gồm 4 thẻ `<Bước ...>`, FE hiển thị dưới dạng **Stepper ngang 4 bước đã hoàn thành (✓)**. Nếu có các phần tử văn bản xen kẽ (như `CRIT-2` Run #2), FE hiển thị dạng **Vertical Timeline mở rộng** kèm lời giải thích chi tiết từng bước!

#### B. Toàn Bộ Dữ Liệu 15 Lượt Chấm (`score_runs_detail.json` + `output.json`)

##### 🔹 Nhóm 1: `CRIT-1` (`pipeline_result_id`: `4fb9ee18-f3b4-427d-be55-06f5eeaa08b2` | `rubric_criterion_id`: `00000000-0000-4000-8000-000000000011` | `variance`: `0.0`)

1. **Lượt chạy 1 (`run_index: 1`)** — Score ID: `fdfcc9fd-333d-47ab-aa38-0bd6fe4f50cb`
   - **Điểm:** `raw_score: 7.5` | `normalized_score: 0.75`
   - **CoT Steps:**
     - `<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>`
     - `<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>`
     - `<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>`
     - `<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>`
   - **Lập luận (`rationale`):** Bài nộp đã cung cấp thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, mục tiêu tài liệu và phạm vi hệ thống. Tuy nhiên, mục tiêu nghiên cứu và phạm vi đề tài còn thiếu sự cụ thể và rõ ràng. Các thông tin về mục tiêu tổng quát và cụ thể đã được đề cập, nhưng không thể đánh giá được tính cấp thiết và khả thi của chúng. Bằng chứng về việc phân tích nghiệp vụ, thiết kế chi tiết và kế hoạch kiểm thử cũng được trình bày đầy đủ, nhưng không thể đánh giá được tính cấp thiết của chúng. Tuy nhiên, bài nộp đã cung cấp thông tin chi tiết về phạm vi hệ thống, các chức năng và yêu cầu, điều này cho thấy sự cố gắng của sinh viên trong việc xây dựng một hệ thống quản lý rạp chiếu phim toàn diện.
   - **Điểm mạnh riêng:**
     - `"Bài nộp đã cung cấp thông tin chi tiết về phạm vi hệ thống, các chức năng và yêu cầu"`
     - `"Bài nộp đã trình bày đầy đủ thông tin về phân tích nghiệp vụ, thiết kế chi tiết và kế hoạch kiểm thử"`
   - **Điểm yếu riêng:**
     - `"Mục tiêu nghiên cứu và phạm vi đề tài còn thiếu sự cụ thể và rõ ràng"`
     - `"Không thể đánh giá được tính cấp thiết và khả thi của mục tiêu nghiên cứu"`
   - **Bằng chứng trích dẫn (`cited_evidence`):** `[]` *(Trống - hiển thị nhãn "Tham chiếu toàn bộ gói bằng chứng CRIT-1")*

2. **Lượt chạy 2 (`run_index: 2`)** — Score ID: `c1ceb5ba-73dd-4c72-8299-c831c95453a6`
   - **Điểm:** `raw_score: 7.5` | `normalized_score: 0.75`
   - **CoT Steps:** 4 bước chuẩn (`<Bước 1...>` -> `<Bước 4...>`)
   - **Lập luận (`rationale`):** Bài nộp đã trình bày rõ ràng về bối cảnh nghiên cứu, lý do chọn đề tài, mục tiêu tài liệu và phạm vi hệ thống. Tuy nhiên, mục tiêu nghiên cứu và phạm vi đề tài chưa được trình bày đầy đủ và rõ ràng. Các thông tin về mục tiêu nghiên cứu và phạm vi đề tài cần được bổ sung và làm rõ hơn để nâng cao chất lượng của bài nộp.
   - **Điểm mạnh riêng:** `["Bài nộp đã trình bày rõ ràng về bối cảnh nghiên cứu, lý do chọn đề tài, mục tiêu tài liệu và phạm vi hệ thống."]`
   - **Điểm yếu riêng:** `["Mục tiêu nghiên cứu và phạm vi đề tài chưa được trình bày đầy đủ và rõ ràng."]`
   - **Bằng chứng trích dẫn (`cited_evidence`):**
     - `"1.1 Bối cảnh nghiên cứu và lý do chọn đề tài"`
     - `"1.2 Mục tiêu tài liệu"`
     - `"1.3 Phạm vi hệ thống"`

3. **Lượt chạy 3 (`run_index: 3`)** — Score ID: `d0a4a42a-88d4-4a6b-937d-712c93e87a5f`
   - **Điểm:** `raw_score: 7.5` | `normalized_score: 0.75`
   - **CoT Steps:** 4 bước chuẩn (`<Bước 1...>` -> `<Bước 4...>`)
   - **Lập luận (`rationale`):** Bài nộp đã đề cập đến bối cảnh nghiên cứu và lý do chọn đề tài, mục tiêu tài liệu, và phạm vi hệ thống. Tuy nhiên, các mục này không được trình bày một cách rõ ràng và mạch lạc. Các mục tiêu cụ thể và tính cấp thiết của đề tài không được đề cập đầy đủ. Điều này làm giảm mức độ rõ ràng và sức thuyết phục của bài nộp. Tuy nhiên, bài nộp đã cung cấp thông tin về các chức năng và yêu cầu của hệ thống, điều này thể hiện sự hiểu biết về đề tài.
   - **Điểm mạnh riêng:**
     - `"Bài nộp đã cung cấp thông tin về bối cảnh, mục tiêu và phạm vi của hệ thống"`
     - `"Bài nộp đã đề cập đến các chức năng và yêu cầu của hệ thống"`
   - **Điểm yếu riêng:**
     - `"Các mục tiêu cụ thể và tính cấp thiết của đề tài không được đề cập đầy đủ"`
     - `"Cách trình bày không rõ ràng và mạch lạc"`
   - **Bằng chứng trích dẫn (`cited_evidence`):**
     - `"1.1 Bối cảnh nghiên cứu và lý do chọn đề tài"`
     - `"1.2 Mục tiêu tài liệu"`
     - `"1.3 Phạm vi hệ thống"`

---

##### 🔹 Nhóm 2: `CRIT-2` (`pipeline_result_id`: `0fef8520-8336-4b01-a703-f0f2760c9a55` | `rubric_criterion_id`: `00000000-0000-4000-8000-000000000012` | `variance`: `0.0833`)

4. **Lượt chạy 1 (`run_index: 1`)** — Score ID: `af6df830-1c1c-4d8f-a652-6c6ee93a9a42`
   - **Điểm:** `raw_score: 6.5` | `normalized_score: 0.65`
   - **CoT Steps:** 4 bước chuẩn (`<Bước 1...>` -> `<Bước 4...>`)
   - **Lập luận (`rationale`):** Bài nộp đã cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài, nhưng chưa đầy đủ về việc khảo sát các công trình liên quan. Các bằng chứng chỉ đề cập đến một số khía cạnh của đề tài, thiếu phân tích sâu rộng và trích dẫn từ các bài báo uy tín. Tuy nhiên, bài nộp đã nêu rõ mục tiêu tài liệu và tổng quan hệ thống, cho thấy một số nỗ lực trong việc trình bày thông tin.
   - **Điểm mạnh riêng:**
     - `"Bài nộp đã nêu rõ mục tiêu tài liệu và tổng quan hệ thống"`
     - `"Cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài"`
   - **Điểm yếu riêng:**
     - `"Thiếu trích dẫn từ các công trình liên quan"`
     - `"Phân tích điểm mạnh/yếu của các giải pháp hiện có chưa sâu sắc"`
   - **Bằng chứng trích dẫn (`cited_evidence`):**
     - `"Bài nộp đã nêu rõ mục tiêu tài liệu và tổng quan hệ thống"`
     - `"Cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài"`

5. **Lượt chạy 2 (`run_index: 2`)** — Score ID: `9c59a637-5a3f-4dfe-9fef-72cc57ce108c`
   - **Điểm:** `raw_score: 6.0` | `normalized_score: 0.6`
   - **CoT Steps (Chi tiết đầy đủ 8 phần tử - Mẫu hiển thị Timeline CoT trên FE):**
     1. `<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>`
     2. `"Tiêu chí CRIT-2 yêu cầu khảo sát các công trình liên quan, phân tích điểm mạnh/yếu của các giải pháp hiện có. Điểm tối đa là 10.0, điểm thấp nhất là 0.0."`
     3. `<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>`
     4. `"Bài nộp cung cấp thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, phân tích nghiệp vụ, và các yêu cầu chức năng. Tuy nhiên, không có trích dẫn từ các công trình liên quan hoặc phân tích sâu về điểm mạnh/yếu của các giải pháp hiện có."`
     5. `<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>`
     6. `"Điểm mạnh: Bài nộp đã cung cấp thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, và phân tích nghiệp vụ. Các bảng và thông tin chi tiết về yêu cầu chức năng cũng được đề cập."`
     7. `"Thiếu sót: Bài nộp thiếu trích dẫn từ các công trình liên quan và phân tích sâu về điểm mạnh/yếu của các giải pháp hiện có."`
     8. `<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>`
     9. `"Bài nộp đã cung cấp một số thông tin về bối cảnh và yêu cầu chức năng, nhưng thiếu trích dẫn từ các công trình liên quan và phân tích sâu về điểm mạnh/yếu của các giải pháp hiện có. Do đó, điểm số được gán là 6.0."`
   - **Lập luận (`rationale`):** Bài nộp đã cung cấp một số thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, và phân tích nghiệp vụ. Các bảng và thông tin chi tiết về yêu cầu chức năng cũng được đề cập. Tuy nhiên, bài nộp thiếu trích dẫn từ các công trình liên quan và phân tích sâu về điểm mạnh/yếu của các giải pháp hiện có. Do đó, bài nộp được đánh giá là trung bình, đạt 6.0/10.0.
   - **Điểm mạnh riêng:**
     - `"Bài nộp đã cung cấp thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, và phân tích nghiệp vụ."`
     - `"Các bảng và thông tin chi tiết về yêu cầu chức năng cũng được đề cập."`
   - **Điểm yếu riêng:**
     - `"Bài nộp thiếu trích dẫn từ các công trình liên quan."`
     - `"Phân tích sâu về điểm mạnh/yếu của các giải pháp hiện có chưa được thực hiện."`
   - **Bằng chứng trích dẫn (`cited_evidence`):**
     - `"--- BẰNG CHỨNG [TEXT] (Trang 4 | Mục: 1.1 Bối cảnh nghiên cứu và lý do chọn đề tài) ---"`
     - `"--- BẰNG CHỨNG [TEXT] (Trang 4 | Mục: 1.4 Bối cảnh dự án) ---"`
     - `"--- BẰNG CHỨNG [TEXT] (Trang 2 | Mục: Mục lục) ---"`
     - `"--- BẰNG CHỨNG [TEXT] (Trang 4 | Mục: 1.2 Mục tiêu tài liệu) ---"`
     - `"--- BẰNG CHỨNG [TEXT] (Trang 4 | Mục: 2 Tổng quan hệ thống) ---"`

6. **Lượt chạy 3 (`run_index: 3`)** — Score ID: `9bb0187d-de3e-4fcf-8901-0f657ab47d42`
   - **Điểm:** `raw_score: 6.5` | `normalized_score: 0.65`
   - **CoT Steps:** 4 bước chuẩn (`<Bước 1...>` -> `<Bước 4...>`)
   - **Lập luận (`rationale`):** Bài nộp đã cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài, nhưng chưa khảo sát sâu rộng các công trình liên quan. Các bằng chứng chỉ đề cập đến một số khía cạnh của đề tài mà không phân tích điểm mạnh/yếu của các giải pháp hiện có. Điều này cho thấy bài nộp chỉ cung cấp thông tin cơ bản và chưa đủ để đánh giá một cách toàn diện.
   - **Điểm mạnh riêng:** `["Bài nộp đã cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài."]`
   - **Điểm yếu riêng:**
     - `"Chưa khảo sát sâu rộng các công trình liên quan."`
     - `"Chưa phân tích điểm mạnh/yếu của các giải pháp hiện có."`
   - **Bằng chứng trích dẫn (`cited_evidence`):**
     - `"Ngành công nghiệp điện ảnh và giải trí đang chứng kiến sự tăng trưởng mạnh mẽ cùng với sự thay đổi trong hành vi tiêu dùng của khách hàng."`
     - `"Xuất phát từ thực tế trên, đề tài Cinema Management System (CMS) được lựa chọn nhằm nghiên cứu, phân tích và xây dựng một hệ thống phần mềm quản lý rập chiếu phim hiện đại, toàn diện và có khả năng triển khai trong thực tế."`

---

##### 🔹 Nhóm 3: `CRIT-3` (`pipeline_result_id`: `c7c6f448-acc0-4807-afaf-d7bda5ebcbf4` | `rubric_criterion_id`: `00000000-0000-4000-8000-000000000013` | `variance`: **`0.25`** ⚠️)

7. **Lượt chạy 1 (`run_index: 1`)** — Score ID: `66dedc6a-e8b0-4b83-9e11-37bf6e5eacf0`
   - **Điểm:** `raw_score: 6.5` | `normalized_score: 0.65`
   - **CoT Steps:** 4 bước chuẩn (`<Bước 1...>` -> `<Bước 4...>`)
   - **Lập luận (`rationale`):** Bài nộp đã đề cập đến kiến trúc hệ thống và phương pháp giải quyết, nhưng thiếu minh họa sơ đồ hoặc mô hình. Các thông tin về giải pháp đề xuất được trình bày một cách mạch lạc, nhưng không đầy đủ. Các chiến lược kiểm thử được đề cập, nhưng không có sơ đồ luồng xử lý. Các bước của use-case được trình bày chi tiết, nhưng không có sơ đồ luồng xử lý. Bài nộp đã nêu rõ mục đích và phạm vi của hệ thống, nhưng thiếu minh họa sơ đồ hoặc mô hình. Các điểm mạnh bao gồm việc trình bày giải pháp một cách mạch lạc và chi tiết, nhưng điểm yếu là thiếu minh họa sơ đồ hoặc mô hình.
   - **Điểm mạnh riêng:**
     - `"Giải pháp đề xuất được trình bày một cách mạch lạc"`
     - `"Chi tiết về các bước của use-case được nêu rõ"`
   - **Điểm yếu riêng:**
     - `"Thiếu minh họa sơ đồ hoặc mô hình"`
     - `"Giải pháp đề xuất không đầy đủ"`
   - **Bằng chứng trích dẫn (`cited_evidence`):**
     - `"Hệ thống CMS tập trung vào việc quản lý nghiệp vụ cốt lõi của một hoặc nhiều rạp chiếu phim, bao gồm: quản lý phim, phòng chiếu, lịch chiếu, bán vé, thanh toán, người dùng và báo cáo"`
     - `"5 Kiến trúc hệ thống đề xuất"`
     - `"10.2.4 Xem báo cáo chi tiết"`
     - `"10.2.4 Xem báo cáo chi tiết"`
     - `"Đồ án đã trình bày toàn diện quá trình phân tích, thiết kế và đề xuất giải pháp cho Hệ thống quản lý rập chiếu phim CMS"`

8. **Lượt chạy 2 (`run_index: 2`)** — Score ID: `69a0b542-a956-4dab-bb7a-b83bf0ca679b`
   - **Điểm:** `raw_score: 7.5` | `normalized_score: 0.75`
   - **CoT Steps:** 4 bước chuẩn (`<Bước 1...>` -> `<Bước 4...>`)
   - **Lập luận (`rationale`):** Bài nộp đã đề cập đến một số khía cạnh của kiến trúc hệ thống và phương pháp giải quyết, nhưng chưa đầy đủ và mạch lạc. Bài nộp chỉ nêu tóm tắt về kiến trúc hệ thống, không có sơ đồ minh họa rõ ràng. Các giải pháp đề xuất và luồng xử lý được nêu, nhưng không chi tiết và mạch lạc. Các công cụ kiểm thử được đề cập, nhưng không có luồng xử lý chi tiết. Tuy nhiên, bài nộp đã nêu rõ các chức năng chính của hệ thống và một số luồng xử lý cơ bản.
   - **Điểm mạnh riêng:**
     - `"Bài nộp đã nêu rõ các chức năng chính của hệ thống"`
     - `"Đã đề cập đến một số công cụ kiểm thử"`
   - **Điểm yếu riêng:**
     - `"Thiếu sơ đồ minh họa kiến trúc hệ thống"`
     - `"Giải pháp đề xuất và luồng xử lý chưa chi tiết và mạch lạc"`
   - **Bằng chứng trích dẫn (`cited_evidence`):**
     - `"Hệ thống CMS tập trung vào việc quản lý nghiệp vụ cốt lõi của một hoặc nhiều rạp chiếu phim"`
     - `"Kiến trúc hệ thống đề xuất"`
     - `"Phần thiết kế dữ liệu được chia theo các phân hệ chính để dễ quản lý, mở rộng và triển khai độc lập giữa các nhóm chức năng"`
     - `"Sau khi chạy test, báo cáo chi tiết (HTML) được tạo tại đường dẫn"`

9. **Lượt chạy 3 (`run_index: 3`)** — Score ID: `9299e6df-2723-4a0b-a834-1a5aeef8acfb`
   - **Điểm:** `raw_score: 7.0` | `normalized_score: 0.7`
   - **CoT Steps:** 4 bước chuẩn (`<Bước 1...>` -> `<Bước 4...>`)
   - **Lập luận (`rationale`):** Bài nộp đã cung cấp một số thông tin về kiến trúc hệ thống và phương pháp giải quyết, nhưng chưa đầy đủ và mạch lạc. Các phần như 'Kiến trúc hệ thống đề xuất' và 'Giải pháp đề xuất (To-Be)' không được đề cập cụ thể. Tuy nhiên, bài nộp đã nêu rõ các chức năng chính của hệ thống, chiến lược kiểm thử, và luồng xử lý đặt vé. Điều này cho thấy bài nộp đã cố gắng mô tả chi tiết, nhưng cần cải thiện về mặt mạch lạc và chi tiết.
   - **Điểm mạnh riêng:**
     - `"Bài nộp đã nêu rõ các chức năng chính của hệ thống"`
     - `"Bài nộp đã đề cập đến chiến lược kiểm thử và luồng xử lý đặt vé"`
   - **Điểm yếu riêng:**
     - `"Kiến trúc hệ thống đề xuất và giải pháp đề xuất (To-Be) không được đề cập cụ thể"`
     - `"Bài nộp thiếu sơ đồ minh họa"`
     - `"Mạch lạc của bài nộp chưa rõ ràng"`
   - **Bằng chứng trích dẫn (`cited_evidence`):**
     - `"Hệ thống CMS tập trung vào việc quản lý nghiệp vụ cốt lõi của một hoặc nhiều rạp chiếu phim"`
     - `"5 Kiến trúc hệ thống đề xuất"`
     - `"Phần thiết kế dữ liệu được chia theo các phân hệ chính để dễ quản lý, mở rộng và triển khai độc lập giữa các nhóm chức năng"`
     - `"Sau khi chạy test, báo cáo chi tiết (HTML) được tạo tại đường dẫn: cms-backend/target/site/surefire-report.htm"`
     - `"Hệ thống xử lý giao dịch qua cổng thanh toán"`
     - `"Hệ thống xác nhận đặt vé thành công, sinh mã QR và gửi email xác nhận"`

---

##### 🔹 Nhóm 4: `CRIT-4` (`pipeline_result_id`: `21848657-728b-4229-9da1-9f679c2a9539` | `rubric_criterion_id`: `00000000-0000-4000-8000-000000000014` | `variance`: `0.0`)

10. **Lượt chạy 1 (`run_index: 1`)** — Score ID: `2f4e873e-0482-4650-b245-b914ab468387`
    - **Điểm:** `raw_score: 8.5` | `normalized_score: 0.85`
    - **CoT Steps:** 4 bước chuẩn (`<Bước 1...>` -> `<Bước 4...>`)
    - **Lập luận (`rationale`):** Bài nộp cung cấp đầy đủ thông tin về triển khai mã nguồn và kết quả thử nghiệm, bao gồm cả thông tin về kiểm thử đơn vị và tích hợp. Tuy nhiên, bài nộp chưa đề cập đến kết quả thử nghiệm thực tế hoặc so sánh với baseline, điều này làm giảm mức độ chi tiết và độ sâu của bằng chứng. Các phần khác như thiết kế API và phân tích quy trình vận hành cũng được trình bày rõ ràng.
    - **Điểm mạnh riêng:**
      - `"Bài nộp cung cấp thông tin đầy đủ về triển khai mã nguồn và kiểm thử tích hợp"`
      - `"Thông tin về phân tích quy trình vận hành và quản trị trạng thái được trình bày chi tiết"`
    - **Điểm yếu riêng:**
      - `"Bài nộp chưa đề cập đến kết quả thử nghiệm thực tế hoặc so sánh với baseline"`
      - `"Cần cung cấp thêm thông tin về kết quả thử nghiệm và đánh giá hiệu suất của hệ thống"`
    - **Bằng chứng trích dẫn (`cited_evidence`):** `[]`

11. **Lượt chạy 2 (`run_index: 2`)** — Score ID: `bcd923d7-abcc-4cbc-9829-09940ca1a8fc`
    - **Điểm:** `raw_score: 8.5` | `normalized_score: 0.85`
    - **CoT Steps:** 4 bước chuẩn (`<Bước 1...>` -> `<Bước 4...>`)
    - **Lập luận (`rationale`):** Bài nộp đã trình bày đầy đủ thông tin về quá trình phân tích, thiết kế và đề xuất giải pháp cho Hệ thống quản lý rập chiếu phim CMS. Các yêu cầu nghiệp vụ và phi chức năng đều được đề cập, cùng với việc triển khai mã nguồn và thực nghiệm. Tuy nhiên, bài nộp chưa đề cập đến việc so sánh kết quả thực nghiệm với baseline, điều này làm giảm mức độ chi tiết và chất lượng của bài nộp.
    - **Điểm mạnh riêng:**
      - `"Hệ thống được xây dựng trên kiến thức phân tầng hiện đại"`
      - `"Các yêu cầu phi chức năng về hiệu năng, bảo mật, khả năng mở rộng và trải nghiệm người dùng được thiết kế kỹ lưỡng"`
      - `"Đã thực hiện kiểm thử đơn vị và tích hợp"`
      - `"Thông tin về quy trình vận hành và quản trị trạng thái được cung cấp chi tiết"`
    - **Điểm yếu riêng:**
      - `"Vẫn chưa đề cập đến việc so sánh kết quả thực nghiệm với baseline"`
      - `"Một số thông tin chi tiết về quy trình kiểm thử và kết quả kiểm thử chưa được cung cấp"`
    - **Bằng chứng trích dẫn (`cited_evidence`):** `[]`

12. **Lượt chạy 3 (`run_index: 3`)** — Score ID: `1e5a4189-7c28-46fa-becf-92ea21fed18e`
    - **Điểm:** `raw_score: 8.5` | `normalized_score: 0.85`
    - **CoT Steps:** 4 bước chuẩn (`<Bước 1...>` -> `<Bước 4...>`)
    - **Lập luận (`rationale`):** Bài nộp đã cung cấp đầy đủ thông tin về quá trình triển khai mã nguồn và các thử nghiệm thực nghiệm. Tuy nhiên, việc trình bày và phân tích chi tiết kết quả thử nghiệm còn hạn chế. Các bảng kiểm thử đơn vị và tích hợp đều được trình bày chi tiết, nhưng thiếu phân tích sâu sắc về kết quả. Các biện pháp quản lý rủi ro và phân quyền thực thi cũng được đề cập, nhưng không có thông tin về việc thực hiện các biện pháp này trong quá trình triển khai.
    - **Điểm mạnh riêng:**
      - `"Cung cấp đầy đủ thông tin về quá trình triển khai mã nguồn"`
      - `"Có các bảng kiểm thử đơn vị và tích hợp chi tiết"`
    - **Điểm yếu riêng:**
      - `"Thiếu phân tích sâu sắc về kết quả thử nghiệm"`
      - `"Không có thông tin về việc thực hiện các biện pháp quản lý rủi ro và phân quyền thực thi"`
    - **Bằng chứng trích dẫn (`cited_evidence`):** `[]`

---

##### 🔹 Nhóm 5: `CRIT-5` (`pipeline_result_id`: `001b5898-ee46-4498-8795-1b6327330f9e` | `rubric_criterion_id`: `00000000-0000-4000-8000-000000000015` | `variance`: `0.0`)

13. **Lượt chạy 1 (`run_index: 1`)** — Score ID: `85bb4fc8-e10f-4539-9565-e23e36361073`
    - **Điểm:** `raw_score: 8.5` | `normalized_score: 0.85`
    - **CoT Steps:** 4 bước chuẩn (`<Bước 1...>` -> `<Bước 4...>`)
    - **Lập luận (`rationale`):** Bài nộp này trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ theo đúng chuẩn học thuật. Tuy nhiên, có một số lỗi chính tả và định dạng không chuẩn mực. Các bảng được trình bày rõ ràng, nhưng cần chú thích thêm để tăng độ hiểu rõ.
    - **Điểm mạnh riêng:**
      - `"Bài nộp trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ theo đúng chuẩn học thuật."`
      - `"Dữ liệu được trình bày rõ ràng và dễ hiểu."`
    - **Điểm yếu riêng:**
      - `"Có một số lỗi chính tả và định dạng không chuẩn mực."`
      - `"Một số trích dẫn không rõ ràng và cần thêm chú thích."`
    - **Bằng chứng trích dẫn (`cited_evidence`):**
      - `"Bảng API được trình bày (Trang 23 | Mục: 9.3.2 Các nhóm API chính)"`
      - `"Quy trình nghiệp vụ Đặt vé được trình bày (Trang 14 | Mục: 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow))"`
      - `"Phân công nhiệm vụ được trình bày (Trang 32 | Mục: 12.1 Phân công nhiệm vụ)"`

14. **Lượt chạy 2 (`run_index: 2`)** — Score ID: `81d89224-c42b-4148-8bdb-6893e0973982`
    - **Điểm:** `raw_score: 8.5` | `normalized_score: 0.85`
    - **CoT Steps:** 4 bước chuẩn (`<Bước 1...>` -> `<Bước 4...>`)
    - **Lập luận (`rationale`):** Bài nộp này trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ một cách rõ ràng. Các bảng được trình bày trong định dạng bảng và được chú thích rõ ràng. Tuy nhiên, có nhiều trích dẫn không liên quan và lặp lại, gây rối mắt. Các bảng cũng không được chú thích chi tiết về mục đích và cách sử dụng.
    - **Điểm mạnh riêng:**
      - `"Bài nộp trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ một cách rõ ràng"`
      - `"Các bảng được trình bày trong định dạng bảng và được chú thích rõ ràng"`
    - **Điểm yếu riêng:**
      - `"Có nhiều trích dẫn không liên quan và lặp lại, gây rối mắt"`
      - `"Các bảng không được chú thích chi tiết về mục đích và cách sử dụng"`
    - **Bằng chứng trích dẫn (`cited_evidence`):**
      - `"--- BẰNG CHỨNG [TABLE] (Trang 23 | Mục: 9.3.2 Các nhóm API chính)"`
      - `"--- BẰNG CHỨNG [TABLE] (Trang 14 | Mục: 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow))"`
      - `"--- BẰNG CHỨNG [TABLE] (Trang 32 | Mục: 12.1 Phân công nhiệm vụ)"`

15. **Lượt chạy 3 (`run_index: 3`)** — Score ID: `aae8331f-e551-4ec4-8475-359c8952cf49`
    - **Điểm:** `raw_score: 8.5` | `normalized_score: 0.85`
    - **CoT Steps:** 4 bước chuẩn (`<Bước 1...>` -> `<Bước 4...>`)
    - **Lập luận (`rationale`):** Bài nộp này trình bày một cách chi tiết và đầy đủ các bảng biểu, API, quy trình nghiệp vụ và phân công nhiệm vụ. Tuy nhiên, có một số điểm cần cải thiện về định dạng văn bản và trích dẫn không chính xác.
    - **Điểm mạnh riêng:**
      - `"Bài nộp cung cấp thông tin chi tiết về API, quy trình nghiệp vụ và phân công nhiệm vụ"`
      - `"Sử dụng bảng biểu để trình bày thông tin một cách rõ ràng và dễ hiểu"`
    - **Điểm yếu riêng:**
      - `"Định dạng văn bản không nhất quán, có nhiều trích dẫn không chính xác"`
      - `"Trích dẫn không rõ ràng, thiếu thông tin về nguồn gốc"`
    - **Bằng chứng trích dẫn (`cited_evidence`):**
      - `"--- BẰNG CHỨNG [TABLE] (Trang 23 | Mục: 9.3.2 Các nhóm API chính) ---"`
      - `"--- BẰNG CHỨNG [TABLE] (Trang 14 | Mục: 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow)) ---"`
      - `"--- BẰNG CHỨNG [TABLE] (Trang 32 | Mục: 12.1 Phân công nhiệm vụ) ---"`

---

### 2.5. Khu Vực 5: Trình Duyệt Bằng Chứng (Evidence Explorer) & Tích Hợp PDF Viewer (`evidence_packs.json`)

#### A. Cách hiển thị trên FE
File `evidence_packs.json` chứa **75 bản ghi** tương ứng với **5 gói bằng chứng (Evidence Packs)** cho 5 tiêu chí (`CRIT-1` -> `CRIT-5`), mỗi gói gồm **15 mảnh bằng chứng (`evidence_items`)** được truy xuất (Hybrid Retrieval) từ bài nộp.

Trên giao diện FE, khi người dùng đang chọn một tiêu chí (ví dụ `CRIT-1`), cột bên phải (**Evidence Explorer Panel**) sẽ hiển thị:
1. **Header của Evidence Pack (`coverage`):**
   - Số lượng bằng chứng: `15 items`
   - Tổng độ dài văn bản tổng hợp (`synthesized_length`): ví dụ `8,783 ký tự` ở `CRIT-1`.
2. **Bộ lọc nhanh (Filter Chips):**
   - Lọc theo loại khối (`location.block_type`): `Tất cả (15)` | `Văn bản - text` | `Bảng biểu - table`.
   - Sắp xếp theo độ liên quan (`retrieval_score`): Từ cao xuống thấp (thanh phần trăm độ khớp màu xanh lá/xanh dương).
3. **Render nội dung `text_snapshot`:**
   - Nếu `location.block_type === "table"` (hoặc `text_snapshot` bắt đầu bằng `<table>`): FE render bằng **HTML Table được sanitize (`DOMPurify`)** và bọc trong khung cuộn ngang (`overflow-x: auto`).
   - Nếu `location.block_type === "text"`: FE render văn bản có giữ ngắt dòng (`white-space: pre-line`).
4. **Nút Deep-link PDF (`location.page_no` & `location.section_title`):**
   - Mỗi thẻ bằng chứng có nút `[📄 Trang {page_no} - {section_title}]`. Khi click vào, PDF Viewer bên cạnh tự động cuộn tới đúng trang `page_no`!

#### B. Bảng Thống Kê 5 Gói Bằng Chứng (`Evidence Packs Metadata`)

| Mã tiêu chí (`criterion_code`) | Mã gói (`pack_id`) | ID Tiêu chí (`rubric_criterion_id`) | Số lượng (`coverage.evidence_count`) | Độ dài tổng hợp (`coverage.synthesized_length`) | Phương pháp (`coverage.scoring_method`) | Thời gian tạo (`created_at`) | Phân loại Block (`text` / `table`) | Khoảng điểm `retrieval_score` |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: | :---: |
| **CRIT-1** | `0afa8fb8-670d-4792-b469-16af253d7674` | `00000000-0000-4000-8000-000000000011` | `15` | `8,783` ký tự | `geval` | `2026-10-30 09:45:52.383581+00:00` | 13 `text`, 2 `table` | `0.3409` – `0.6591` |
| **CRIT-2** | `8b913c2a-a0d1-4190-95c5-87d6b12cc7ff` | `00000000-0000-4000-8000-000000000012` | `15` | `6,511` ký tự | `geval` | `2026-10-30 09:45:52.383581+00:00` | 12 `text`, 3 `table` | `0.3125` – `0.5062` |
| **CRIT-3** | `8189b0ae-cc6b-4cd9-ace0-f71d50f8e8bb` | `00000000-0000-4000-8000-000000000013` | `15` | `4,625` ký tự | `geval` | `2026-10-30 09:45:52.383581+00:00` | 13 `text`, 2 `table` | `0.2885` – `0.4038` |
| **CRIT-4** | `7f458105-cc73-43c8-b7b0-315e0ed8b972` | `00000000-0000-4000-8000-000000000014` | `15` | `8,866` ký tự | `geval` | `2026-10-30 09:45:52.383581+00:00` | 9 `text`, 6 `table` | `0.3654` – `0.6346` |
| **CRIT-5** | `0a0bfce6-5ced-4627-bd2e-4b09d6cd25dc` | `00000000-0000-4000-8000-000000000015` | `15` | `5,742` ký tự | `geval` | `2026-10-30 09:45:52.383581+00:00` | 12 `text`, 3 `table` | `0.3125` – `0.5687` |

---

#### C. Danh Mục Đầy Đủ 75 Mảnh Bằng Chứng (`evidence_items`) Theo Từng Tiêu Chí

##### 📦 Gói 1: `CRIT-1` (`pack_id`: `0afa8fb8-670d-4792-b469-16af253d7674` | `synthesized_length`: `8783`)

| # | `item_id` | Loại (`block_type`) | Trang (`page_no`) | Mục (`section_title`) | Độ khớp (`retrieval_score`) | Nội dung trích xuất (`text_snapshot` - hiển thị trên thẻ Evidence Card) |
| :-: | :--- | :---: | :---: | :--- | :---: | :--- |
| 1 | `0128a149-58fe-484e-967e-8677fa6c0994` | `text` | 3 | Mục lục | `0.6136` | `9 Thiết Kế Chi Tiết` ... `9.1 Class Diagram..... 17` ... `9.2 Mô tả thực thể chi tiết..... 17` (9.2.1 Cinema, 9.2.2 Movie, 9.2.3 Screening & Booking, 9.2.4 Staff & Customer, 9.2.5 Products) ... `9.3 Thiết kế API..... 21` ... `9.4 Thiết kế giao diện (UI/UX)..... 24` ... `9.5 Sơ đồ tuần tự (Sequence Diagrams)..... 29` ... `10 Kế hoạch kiểm thủ` (10.1 Chiến lược, 10.2 Test Cases mẫu: Unit, Integration, Performance & Security, Xem báo cáo chi tiết) ... `11 Quản lý rủi ro` ... `12 Kế hoạch dự án` (12.1 Phân công, 12.2 Tiến độ, 12.3 Công cụ) ... `13 Mã nguồn dự án` ... `14 Khai báo sử dụng AI trong dự án` (14.1–14.4) ... `15 Kết luận và hướng phát triển` (15.1–15.2) ... `TÀI LIỆU THAM KHẢO` |
| 2 | `7d64dc0b-b03b-4634-af9b-297c2f09da0b` | `table` | 14 | 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow) | `0.5318` | **Bảng HTML 4 quy tắc nghiệp vụ:**<br>• **Độ tuổi xem phim:** Hệ thống bắt buộc hiển thị cảnh báo và yêu cầu xác nhận độ tuổi đối với các phim gắn nhãn T13, T16, T18. Nhân viên sẽ kiểm tra CCCD khi soát vé.<br>• **Hủy vé và Hoàn tiền:** Khách hàng chỉ được phép hủy vé trước giờ chiếu ít nhất 60 phút. Tiền sẽ được hoàn lại dưới dạng điểm thành viên hoặc hoàn về tài khoản gốc tùy chính sách rạp.<br>• **Tích lũy điểm:** Điểm thành viên được tính dựa trên tổng giá trị hóa đơn (sau khi trừ khuyến mãi). Tỷ lệ tích điểm mặc định là 5% cho khách hàng thường và 10% cho khách hàng VIP.<br>• **Xác thực vé (Check-in):** Mỗi vé tương ứng với một mã QR duy nhất. Sau khi mã QR đã được nhân viên quét xác nhận vào phòng, trạng thái vé sẽ chuyển thành "Used" và không thể sử dụng lại. |
| 3 | `7daec4e7-a142-4c72-9c72-9762082d3d00` | `table` | 23 | 9.3.2 Các nhóm API chính | `0.4636` | **Bảng HTML 18 nhóm API:** `/auth`, `/movies`, `/showtimes`, `/orders`, `/branches`, `/rooms`, `/seats`, `/customers`, `/employees`, `/food-drinks`, `/coupons`, `/payments`, `/statistics`, `/catalogs`, `/users`, `/files`, `/work-shifts`, `/system-settings` kèm mô tả chi tiết từng endpoint group. |
| 4 | `134a91cf-f9bc-48d4-ae8a-1eebc0b11a58` | `text` | 4 | 1.1 Bối cảnh nghiên cứu và lý do chọn đề tài | `0.4318` | *"Ngành công nghiệp điện ảnh và giải trí đang chứng kiến sự tăng trưởng mạnh mẽ cùng với sự thay đổi trong hành vi tiêu dùng của khách hàng. Người xem ngày càng có xu hướng tìm kiếm, đặt vé và thanh toán trực tuyến thay vì mua vé trực tiếp tại quây. Tuy nhiên, tại nhiều rạp chiếu phim, đặc biệt là các rạp quy mô vừa và nhỏ, hệ thống quản lý vẫn còn mang tính thủ công hoặc sử dụng các phần mềm rời rạc, thiếu tính đồng bộ."* |
| 5 | `0b17035c-828e-4fd8-81df-9ef551a919e8` | `text` | 4 | 1.1 Bối cảnh nghiên cứu và lý do chọn đề tài | `0.4318` | *"Xuất phát từ thực tế trên, đề tài Cinema Management System (CMS) được lựa chọn nhằm nghiên cứu, phân tích và xây dựng một hệ thống phần mềm quản lý rập chiếu phim hiện đại, toàn diện và có khả năng triển khai trong thực tế."* |
| 6 | `38d6cd0a-6ca9-45b9-85fd-fe39cc5f90ba` | `text` | 13 | 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow) | `0.4318` | *"Quy trình đặt vế được thiết kế nhằm tối ưu hóa trải nghiệm người dùng và đảm bảo tính toàn vện dữ liệu trong môi trường đa người dùng."* |
| 7 | `43b3e4bb-a398-4c5e-a1f9-54820838a607` | `text` | 2 | Mục lục | `0.6591` | Mục lục phần đầu (Mục 1 -> Mục 8.3): `1 Giới thiệu chung` (1.1–1.4), `2 Tổng quan hệ thống` (2.1–2.2), `3 Mục tiêu dự án (Project Goals)` (3.1–3.2), `4 Phân tích nghiệp vụ (Business Analysis)` (4.1 As-Is, 4.2 To-Be), `5 Kiến trúc hệ thống đề xuất` (5.1–5.2), `6 Yêu cầu chức năng` (6.1–6.4), `7 Yêu cầu phi chức năng` (7.1–7.6), `8 Use-case` (8.1 Customer, 8.2 Staff and Manager, 8.3 Admin). |
| 8 | `866bc552-7278-486c-a6e1-cb2331648ff0` | `text` | 4 | 1.1 Bối cảnh nghiên cứu và lý do chọn đề tài | `0.3864` | *"1.1 Bối cảnh nghiên cứu và lý do chọn đề tài"* |
| 9 | `d7720999-cf59-437e-87fb-687fd6f15fff` | `text` | 34 | 14.2 Phạm vi đóng góp | `0.3864` | *"10. Hỗ trợ thiết kế bối cảnh (backgrounds). Các hình ảnh này đã được nhóm phát triển tinh chỉnh và biên tập lại để đảm bảo tính thẩm mỹ và phong cách nghệ thuật đồng nhất của trò chơi."* |
| 10 | `7088470d-5d20-4ed3-8e83-419b306f4c56` | `text` | 4 | 1.1 Bối cảnh nghiên cứu và lý do chọn đề tài | `0.3409` | *"Những hạn chế phổ biến bao gồm: khó kiểm soát số lượng ghế trống theo thời gian thực, dễ xảy ra trùng lịch chiếu, báo cáo doanh thu chậm và thiếu dữ liệu hỗ trợ ra quyết định. Điều này không chỉ làm giảm hiệu quả vận hành mà còn ảnh hưởng tiêu cực đến trải nghiệm khách hàng."* |
| 11 | `9cd322d3-1e6e-446e-b206-b39cd9116db8` | `text` | 4 | 1.2 Mục tiêu tài liệu | `0.3409` | *"1.2 Mục tiêu tài liệu"* |
| 12 | `f8996044-8ae9-4ac2-9d8e-58caa9a083d3` | `text` | 4 | 1.2 Mục tiêu tài liệu | `0.3409` | *"Mô tả đầy đủ bối cảnh, mục tiêu và phạm vi của hệ thống."* |
| 13 | `05b70e0f-588c-4091-aff3-f553d908c294` | `text` | 4 | 1.2 Mục tiêu tài liệu | `0.3409` | *"Làm cơ sở cho các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai."* |
| 14 | `6f18a084-912e-46db-88e0-f16151b9d2d4` | `text` | 4 | 1.2 Mục tiêu tài liệu | `0.3409` | *"• Phục vụ đánh giá học phần, đồ án môn học."* |
| 15 | `cb8a977c-0198-456e-afc5-6809a795506e` | `text` | 4 | 1.3 Phạm vi hệ thống | `0.3409` | *"Hệ thống CMS tập trung vào việc quản lý nghiệp vụ cốt lõi của một hoặc nhiều rạp chiếu phim, bao gồm: quản lý phim, phòng chiếu, lịch chiếu, bán vé, thanh toán, người dùng và báo cáo. Các chức năng ngoài phạm vi như sản xuất phim hoặc phân phối phim không được xem xét trong đề tài này."* |

---

##### 📦 Gói 2: `CRIT-2` (`pack_id`: `8b913c2a-a0d1-4190-95c5-87d6b12cc7ff` | `synthesized_length`: `6511`)

| # | `item_id` | Loại (`block_type`) | Trang (`page_no`) | Mục (`section_title`) | Độ khớp (`retrieval_score`) | Nội dung trích xuất (`text_snapshot`) |
| :-: | :--- | :---: | :---: | :--- | :---: | :--- |
| 1 | `a1f6305a-9cc6-41ea-ba62-7a7883ec91df` | `text` | 4 | 2 Tổng quan hệ thống | `0.3125` | *"2 Tổng quan hệ thống"* |
| 2 | `d9632508-0355-4d20-950f-aef3b7e61e97` | `text` | 4 | 1.1 Bối cảnh nghiên cứu và lý do chọn đề tài | `0.4062` | *"Ngành công nghiệp điện ảnh và giải trí đang chứng kiến sự tăng trưởng mạnh mẽ cùng với sự thay đổi trong hành vi tiêu dùng của khách hàng. Người xem ngày càng có xu hướng tìm kiếm, đặt vé và thanh toán trực tuyến thay vì mua vé trực tiếp tại quây. Tuy nhiên, tại nhiều rạp chiếu phim, đặc biệt là các rạp quy mô vừa và nhỏ, hệ thống quản lý vẫn còn mang tính thủ công hoặc sử dụng các phần mềm rời rạc, thiếu tính đồng bộ."* |
| 3 | `49be944e-37d9-4278-8981-19e15efbb236` | `table` | 14 | 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow) | `0.5062` | **Bảng HTML 4 quy tắc nghiệp vụ:** Độ tuổi xem phim (T13, T16, T18), Hủy vé và Hoàn tiền (trước 60 phút), Tích lũy điểm (5% thường, 10% VIP), Xác thực vé Check-in (QR code -> trạng thái `"Used"`). |
| 4 | `c5928953-afe5-4a9a-9cf2-fdee14e52eac` | `text` | 4 | 1.1 Bối cảnh nghiên cứu và lý do chọn đề tài | `0.375` | *"Xuất phát từ thực tế trên, đề tài Cinema Management System (CMS) được lựa chọn nhằm nghiên cứu, phân tích và xây dựng một hệ thống phần mềm quản lý rập chiếu phim hiện đại, toàn diện và có khả năng triển khai trong thực tế."* |
| 5 | `43f589af-a0bf-44b8-9018-6ab98bfe02dd` | `text` | 4 | 1.4 Bối cảnh dự án | `0.375` | *"Trong bối cảnh số hóa mạnh mẽ của ngành công nghiệp giải trí, các rập chiếu phim đang đối mặt với nhiều hạn chế từ phương thức quản lý truyền thống như bán vẻ thù công, quản lý lịch chiếu bằng bằng tính rời rạc và thiếu khả năng phân tích dữ liệu theo thời gian thực. Những vấn đề này dẫn đến sai sót vận hành, giảm trải nghiệm khác hàng và hạn chế khả năng mở rộng kinh doanh. Dự án Cinema Management System (CMS) được xây dựng nhằm phát triển một hệ thống phần mềm quản lý rập chiếu phim toàn diện, hiện đại, hỗ trợ vận hành đa cơ sở, tối ưu hóa quy trình nghiệp vụ và nâng cao trải nghiệm người dùng."* |
| 6 | `c6a3ad70-8337-44be-8b4d-0e24d31ed46a` | `table` | 31 | 10.2.2 Integration Test (Kiểm thử tích hợp) | `0.35` | **Bảng HTML Integration Test Cases:**<br>• `TC-INTEG-01`: `GET /api/v1/movies` -> Trả về 200 OK và JSON hợp lệ (`Pass`)<br>• `TC-INTEG-02`: `POST /api/v1/movies (Admin)` -> Trả về 201 Created (`Pass`)<br>• `TC-INTEG-03`: Truy cập API bảo mật không token -> Trả về 401 Unauthorized (`Pass`) |
| 7 | `95fafe4e-c879-40cc-9195-9b145937bd4a` | `table` | 32 | 12.1 Phân công nhiệm vụ | `0.35` | **Bảng HTML Phân công nhiệm vụ 3 thành viên:**<br>• Nguyễn Văn Bảo (`2433037`): Triển khai Backend API, Thiết kế Database, Thiết kế giao diện Dashboard, Mockup FE/API.<br>• Nguyễn Vũ Mai Anh (`2310133`): Thiết kế Database, Mockup FE theo figma Dashboard, Mockup API Dashboard.<br>• Mai Trịnh Thiên Ân (`2310182`): Thiết kế giao diện Customer, Mockup FE theo figma Dashboard, Mockup API Dashboard. |
| 8 | `a0322afa-219a-4d30-baa4-69fb1899e16d` | `text` | 2 | Mục lục | `0.3438` | Nội dung Mục lục từ Mục `1 Giới thiệu chung` đến `8.3 Use-case diagram and Use-case scenario Admin`. |
| 9 | `a4b0ea84-ec87-4695-8d9a-077eed2cfe60` | `text` | 4 | 1.1 Bối cảnh nghiên cứu và lý do chọn đề tài | `0.3438` | *"Những hạn chế phổ biến bao gồm: khó kiểm soát số lượng ghế trống theo thời gian thực, dễ xảy ra trùng lịch chiếu, báo cáo doanh thu chậm và thiếu dữ liệu hỗ trợ ra quyết định. Điều này không chỉ làm giảm hiệu quả vận hành mà còn ảnh hưởng tiêu cực đến trải nghiệm khách hàng."* |
| 10 | `37854ed6-5b0e-4ced-b133-1e94cd847612` | `text` | 5 | 3.1 Mục tiêu tổng quát | `0.3438` | *"Xây dựng một hệ thống quản lý rập chiếu phim ổn định, bảo mật, dễ sử dụng và có khả năng mở rộng, thay thế hoàn toàn các quy trình thủ công truyền thống."* |
| 11 | `79a4c895-9943-4ede-9615-5cf817ffd073` | `text` | 13 | 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow) | `0.3438` | *"Quy trình đặt vế được thiết kế nhằm tối ưu hóa trải nghiệm người dùng và đảm bảo tính toàn vện dữ liệu trong môi trường đa người dùng."* |
| 12 | `d54f8e20-47ef-4a24-a20e-ce40c2f0d7c5` | `text` | 15 | 8.2.1 Phân tích quy trình vận hành | `0.3438` | *"8.2.1 Phân tích quy trình vận hành"* |
| 13 | `0c7b19d0-00b1-4f5e-ab65-e4ec5d448095` | `text` | 18 | 9.2.1 Phân hệ Cinema (Quản lý Rap) | `0.3438` | *"- phoneNumbers: Danh sách các số điện thoại liên lạc (thuộc tính đa trị)."* |
| 14 | `89728e0c-839f-4819-94a6-fa6029e08c6a` | `text` | 36 | TÀI LIỆU THAM KHẢO | `0.3438` | *"TÀI LIỆU THAM KHẢO"* |
| 15 | `441ff5ba-6247-4d7e-8592-583c591c3789` | `text` | 4 | 1.2 Mục tiêu tài liệu | `0.3125` | *"1.2 Mục tiêu tài liệu"* |

---

##### 📦 Gói 3: `CRIT-3` (`pack_id`: `8189b0ae-cc6b-4cd9-ace0-f71d50f8e8bb` | `synthesized_length`: `4625`)

| # | `item_id` | Loại (`block_type`) | Trang (`page_no`) | Mục (`section_title`) | Độ khớp (`retrieval_score`) | Nội dung trích xuất (`text_snapshot`) |
| :-: | :--- | :---: | :---: | :--- | :---: | :--- |
| 1 | `5340f243-8f13-4bd2-aae4-568874efb905` | `text` | 18 | 9.2 Mô tả thực thể chi tiết | `0.3269` | *"9.2 Mô tả thực thể chi tiết"* |
| 2 | `f43a5c84-ca66-487a-993c-abe9dd70efb6` | `text` | 4 | 1.3 Phạm vi hệ thống | `0.4038` | *"Hệ thống CMS tập trung vào việc quản lý nghiệp vụ cốt lõi của một hoặc nhiều rạp chiếu phim, bao gồm: quản lý phim, phòng chiếu, lịch chiếu, bán vé, thanh toán, người dùng và báo cáo. Các chức năng ngoài phạm vi như sản xuất phim hoặc phân phối phim không được xem xét trong đề tài này."* |
| 3 | `d051dde1-15ab-47dd-837f-c2b15c35d77f` | `text` | 6 | 5 Kiến trúc hệ thống đề xuất | `0.4038` | *"5 Kiến trúc hệ thống đề xuất"* |
| 4 | `fcc2fc0f-f1da-4728-8c64-25ee02bb0a8f` | `table` | 31 | 10.1 Chiến lược kiểm thử | `0.3885` | **Bảng HTML Chiến lược kiểm thử:**<br>• `Unit Test` (Service & Repository) -> `JUnit 5, Mockito`<br>• `Integration Test` (API Endpoints, DB) -> `Spring Boot Test`<br>• `Performance Test` (Load & Stress test) -> `Apache JMeter`<br>• `Security Test` (OWASP Top 10) -> `OWASP ZAP` |
| 5 | `2afaf198-7fbf-4141-832f-4d75165c500f` | `text` | 6 | 4.2 Giải pháp đề xuất (To-Be) | `0.3654` | *"4.2 Giải pháp đề xuất (To-Be)"* |
| 6 | `63b18f71-da55-40e7-af33-522c9f673d8d` | `text` | 18 | 9 Thiết Kế Chi Tiết | `0.3654` | *"9 Thiết Kế Chi Tiết"* |
| 7 | `db485908-59b9-45e8-a6cd-d1a4d6ec6c91` | `text` | 5 | 2.1 Mô tả hệ thống | `0.3269` | *"Trường Đại Học Bách Khoa Tp. Hồ Chí Minh Khoa Khoa Học và Kỹ Thuật Máy Tính"* |
| 8 | `9d0371dd-3293-4d51-a3a6-733e6555c79d` | `text` | 6 | 5.1 Tổng quan kiến trúc | `0.3269` | *"5.1 Tổng quan kiến trúc"* |
| 9 | `4a7c1645-3414-483e-a6a9-5ce762050944` | `text` | 18 | 9.2 Mô tả thực thể chi tiết | `0.3269` | *"Phần thiết kế dữ liệu được chia theo các phân hệ chính để dễ quản lý, mở rộng và triển khai độc lập giữa các nhóm chức năng."* |
| 10 | `1bf35cea-0136-4d32-b5fc-a52aa3f1bebe` | `text` | 32 | 10.2.4 Xem báo cáo chi tiết | `0.3269` | *"10.2.4 Xem báo cáo chi tiết"* |
| 11 | `a50bff5c-924d-4654-a1fd-7d103942f2af` | `text` | 32 | 10.2.4 Xem báo cáo chi tiết | `0.3269` | *"Sau khi chạy test, báo cáo chi tiết (HTML) được tạo tại đường dẫn: cms-backend/target/site/surefire-report.htm"* |
| 12 | `d42fec0d-278a-4aea-a6aa-e81282f6034c` | `text` | 35 | 15.1 Kết luận | `0.3077` | *"Đồ án đã trình bày toàn diện quá trình phân tích, thiết kế và đề xuất giải pháp cho Hệ thống quản lý rập chiếu phim CMS. Hệ thống được xây dựng trên kiến thức phân tầng hiện đại (Spring Boot + React/Next.js + RDBMS + Redis), đáp ứng đầy đủ các yêu cầu nghiệp vụ cốt lôi: quản lý phim, lịch chiếu, phòng chiếu, đặt vẻ trực tuyến, thanh toán điện tử và báo cáo doanh thu. Các yêu cầu phi chức năng về hiệu năng, bảo mật, khả năng mở rộng và trải nghiệm người dùng đều được thiết kế bám sát các tiêu chuẩn công nghiệp (OWASP, WCAG 2.1, JWT/RBAC)..."* |
| 13 | `7b460f56-bf38-4802-96ff-99ab2f23b043` | `table` | 12 | 7.6 Bảo trì & hỗ trợ (Maintainability) | `0.2923` | **Bảng HTML Kịch bản Use-case Đặt vé:**<br>• **Steps (11 bước):** Chọn phim -> Hiển thị suất chiếu -> Chọn suất chiếu -> Hiển thị sơ đồ ghế (Standard, VIP, Sweetbox) -> Chọn ghế & Tiếp tục -> Hiển thị combo bắp nước -> Chọn dịch vụ & mã giảm giá -> Tính tổng tiền -> Chọn phương thức thanh toán (VNPay, Momo, ZaloPay, thẻ tín dụng) -> Xử lý giao dịch -> Sinh mã QR & gửi email.<br>• **Post conditions:** Vé lưu hệ thống gắn mã QR, xem trong "Vé của tôi", ghi nhận doanh thu.<br>• **Exception flow:** `EF5a` (Ghế đã được đặt), `EF8a` (Thanh toán thất bại), `EF9a` (Hết thời gian giữ ghế 5-10 phút).<br>• **Alternative flow:** `AF7a` (Mã giảm giá không hợp lệ hoặc hết hạn). |
| 14 | `568d4cd3-90dc-4ef6-bc60-42db2e58371a` | `text` | 1 | Hệ thống rap phim CMS | `0.2885` | *"Hệ thống rap phim CMS"* |
| 15 | `75994c65-1f76-4d9f-a312-99266c59f64b` | `text` | 1 | Hệ thống rap phim CMS | `0.2885` | *"TP. HỒ CHÍ MINH, 2026"* |

---

##### 📦 Gói 4: `CRIT-4` (`pack_id`: `7f458105-cc73-43c8-b7b0-315e0ed8b972` | `synthesized_length`: `8866`)

| # | `item_id` | Loại (`block_type`) | Trang (`page_no`) | Mục (`section_title`) | Độ khớp (`retrieval_score`) | Nội dung trích xuất (`text_snapshot`) |
| :-: | :--- | :---: | :---: | :--- | :---: | :--- |
| 1 | `773134c4-018a-4b7a-be86-1908a08b011a` | `text` | 35 | 15.1 Kết luận | `0.6346` | Đoạn tổng kết công nghệ (`Spring Boot + React/Next.js + RDBMS + Redis`) và tiêu chuẩn công nghiệp (`OWASP, WCAG 2.1, JWT/RBAC`). |
| 2 | `241acc98-bb38-4bfc-9c50-c419bc873e11` | `table` | 31 | 10.2.1 Unit Test (Kiểm thử đơn vị) | `0.5038` | **Bảng HTML Unit Test Cases:**<br>• `TC-UNIT-01`: Lấy danh sách phim thành công -> Trả về `List<MovieResponse>` đầy đủ (`Pass`)<br>• `TC-UNIT-02`: Lấy phim theo ID không tồn tại -> Ném lỗi `AppException (404)` (`Pass`)<br>• `TC-UNIT-03`: Xóa phim tồn tại -> Xóa trong DB và đồng bộ Elasticsearch (`Pass`)<br>• `TC-UNIT-04`: Xóa phim không tồn tại -> Ném lỗi 404, không gọi xóa DB (`Pass`) |
| 3 | `7065be6c-5ed8-49b3-a650-62a3acd2beba` | `table` | 32 | Quản lý rủi ro | `0.5038` | **Bảng HTML Quản lý rủi ro (5 rủi ro & biện pháp):**<br>• *Race condition khi đặt ghế đồng thời:* Sử dụng Redis distributed lock và transaction database.<br>• *Tấn công SQL Injection / XSS:* Sử dụng prepared statement, validate input, thoát ký tự đầu ra.<br>• *Gián đoạn cổng thanh toán:* Tích hợp nhiều cổng dự phòng (VNPay, Momo, ZaloPay), retry và rollback.<br>• *Trễ tiến độ phát triển:* Áp dụng Scrum, theo dõi tiến độ qua Trello / Jira hàng tuần.<br>• *Mất dữ liệu:* Backup hàng ngày, replication database, lưu trữ off-site. |
| 4 | `207c50cd-30bf-4a22-9b49-22a18d7166d8` | `text` | 18 | 9.2 Mô tả thực thể chi tiết | `0.4808` | *"Phần thiết kế dữ liệu được chia theo các phân hệ chính để dễ quản lý, mở rộng và triển khai độc lập giữa các nhóm chức năng."* |
| 5 | `d873546e-0659-4584-a16a-c250d10f2061` | `table` | 31 | 10.2.2 Integration Test (Kiểm thử tích hợp) | `0.4654` | **Bảng HTML Integration Test:** `TC-INTEG-01` (200 OK), `TC-INTEG-02` (201 Created), `TC-INTEG-03` (401 Unauthorized) — tất cả đều `Pass`. |
| 6 | `abe8b7d9-2641-4030-bbd7-13ff7e575e86` | `text` | 15 | 8.2.3 Quản trị trạng thái và bảo toàn giao dịch | `0.4423` | *"• Phân quyền thực thi: Quy trình này chỉ dành cho vai trò quản lý nhằm ngăn người dùng không đủ quyền can thiệp vào kế hoạch vận hành của chi nhánh."* |
| 7 | `d19769f3-82e1-4058-bd67-3578e2ff8168` | `table` | 32 | 12.1 Phân công nhiệm vụ | `0.4269` | **Bảng HTML Phân công nhiệm vụ:** Nguyễn Văn Bảo (`2433037`), Nguyễn Vũ Mai Anh (`2310133`), Mai Trịnh Thiên Ân (`2310182`). |
| 8 | `961054f9-79a1-43de-baaa-8c6060f7c3a2` | `text` | 3 | Mục lục | `0.4231` | Nội dung Mục lục từ Mục `9 Thiết Kế Chi Tiết` đến `TÀI LIỆU THAM KHẢO`. |
| 9 | `5d45bf63-d793-4ba7-93f5-b6443d2bf522` | `table` | 23 | 9.3.2 Các nhóm API chính | `0.4077` | **Bảng HTML 18 nhóm API chính** (`/auth` -> `/system-settings`). |
| 10 | `3c6e00a3-f8e2-4abf-adee-d0f0a515df70` | `text` | 4 | 1.2 Mục tiêu tài liệu | `0.4038` | *"Làm cơ sở cho các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai."* |
| 11 | `ad34b9e3-b813-4d35-a29c-6698ca4e55a2` | `text` | 15 | 8.2.1 Phân tích quy trình vận hành | `0.4038` | *"Đồng bộ hóa hạ tầng: Quy trình quản lý phụ thuộc vào cấu trúc phòng chiếu và sơ đồ ghế đã được thiết lập sẵn, bảo đảm mọi suất chiếu đều có không gian vật lý tương ứng."* |
| 12 | `e7cb7d73-1727-4e12-8d36-dc2c4601ff2c` | `text` | 34 | 14 Khai báo sử dụng AI trong dự án | `0.4038` | *"Trong quá trình thực hiện đồ án, nhóm có sử dụng công cụ Trí tuệ Nhân tạo (AI) như một nguồn hỗ trợ. Việc sử dụng AI được khai báo minh bạch và cụ thể như sau:"* |
| 13 | `f5ef2846-8134-42ab-82e5-c1db227f2dc7` | `table` | 31 | 10.1 Chiến lược kiểm thử | `0.3885` | **Bảng HTML Chiến lược kiểm thử:** Unit Test, Integration Test, Performance Test, Security Test. |
| 14 | `05f01afc-1438-4a6c-8b75-3ec6d8b2fdbe` | `text` | 15 | 8.2.3 Quản trị trạng thái và bảo toàn giao dịch | `0.3654` | *"Khóa dữ liệu vận hành: Ngay khi suất chiếu phát sinh vẻ bán đầu tiên, hệ thống sẽ khóa các thông tin trọng yếu của suất chiếu để bảo toàn tính nhất quán cho đơn hàng."* |
| 15 | `b60d7b01-dfbd-4c10-a894-2a965f32c217` | `text` | 16 | 8.2.3 Quản trị trạng thái và bảo toàn giao dịch | `0.3654` | *"Cấp nhất hiện thị thời gian thực: Mọi thay đổi của lịch chiếu phải được phản hồi ngay lên giao diện đặt vẻ của khách hàng và giao diện bán vẻ của nhân viên tại quầy."* |

---

##### 📦 Gói 5: `CRIT-5` (`pack_id`: `0a0bfce6-5ced-4627-bd2e-4b09d6cd25dc` | `synthesized_length`: `5742`)

| # | `item_id` | Loại (`block_type`) | Trang (`page_no`) | Mục (`section_title`) | Độ khớp (`retrieval_score`) | Nội dung trích xuất (`text_snapshot`) |
| :-: | :--- | :---: | :---: | :--- | :---: | :--- |
| 1 | `4d58eef5-5385-4ac2-858a-33e354b0eb59` | `table` | 23 | 9.3.2 Các nhóm API chính | `0.5687` | **Bảng HTML 18 nhóm API chính** (`/auth` -> `/system-settings`). |
| 2 | `f57010ca-b673-4ca5-ad84-42262182f1e1` | `table` | 14 | 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow) | `0.475` | **Bảng HTML 4 quy tắc nghiệp vụ:** Độ tuổi xem phim, Hủy vé và Hoàn tiền, Tích lũy điểm, Xác thực vé (Check-in). |
| 3 | `8e9b12b2-fb27-4f79-b50f-5e33c737d928` | `table` | 32 | 12.1 Phân công nhiệm vụ | `0.4125` | **Bảng HTML Phân công nhiệm vụ 3 thành viên.** |
| 4 | `1d209419-851f-4ca4-9cd6-eb2f2f2c54b0` | `text` | 14 | 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow) | `0.3438` | *"8.1.3 Bảng quy tắc nghiệp vụ (Business Rules)"* |
| 5 | `ee61a16d-e793-4d21-970c-ef487d6a41f6` | `text` | 19 | 9.2.1.4 SystemSetting (Cấu hình hệ thống) Lưu trữ các cải đặt chung cho toàn bộ hệ thống cinema. | `0.3438` | *"- currency, currencyFormat: Đơn vị và định dạng tiền tệ."* |
| 6 | `7e8948c2-f255-4807-bcd0-452ffd1095f7` | `text` | 33 | 12.3 Công cụ và quy trình làm việc | `0.3438` | *"12.3 Công cụ và quy trình làm việc"* |
| 7 | `d31d2380-31e9-43b9-a2fd-600fce98260e` | `text` | 7 | 5.2 Mô hình phân tầng | `0.3125` | *"Trường Đại Học Bách Khoa Tp. Hồ Chí Minh Khoa Khoa Học và Kỹ Thuật Máy Tính"* |
| 8 | `b1af741a-4659-43f0-8502-3c3a4fe8c7e2` | `text` | 13 | 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow) | `0.3125` | *"8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow)"* |
| 9 | `db2b9347-d10b-4f56-bdda-d19ee3e79359` | `text` | 13 | 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow) | `0.3125` | *"Quy trình đặt vế được thiết kế nhằm tối ưu hóa trải nghiệm người dùng và đảm bảo tính toàn vện dữ liệu trong môi trường đa người dùng."* |
| 10 | `3885236b-f0c8-4838-ab74-4790dbee937b` | `text` | 13 | 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow) | `0.3125` | *"Hệ thống cho phép người dùng lọc phim theo chi nhánh rạp, ngày chiếu và định dạng (2D/3D)."* |
| 11 | `da6efa14-32f7-4b42-956a-3328d0179a4c` | `text` | 14 | 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow) | `0.3125` | *"Trường Đại Học Bách Khoa Tp. Hồ Chí Minh Khoa Khoa Học và Kỹ Thuật Máy Tính"* |
| 12 | `d3a6fbfa-87a0-471c-b6ec-8c5daeb19164` | `text` | 15 | 8.2.1 Phân tích quy trình vận hành | `0.3125` | *"8.2.1 Phân tích quy trình vận hành"* |
| 13 | `a31f2a56-f355-4105-93a6-0b569bf5d13b` | `text` | 15 | 8.2.1 Phân tích quy trình vận hành | `0.3125` | *"Ràng buộc với thực thể phim: Lịch chiếu chỉ được khởi tạo thành công nếu ngày chiếu năm trong khoảng thời gian công chiếu của phim."* |
| 14 | `490a626c-b1c6-4ea0-8d55-24ca19b023d9` | `text` | 15 | 8.2.1 Phân tích quy trình vận hành | `0.3125` | *"Đồng bộ hóa hạ tầng: Quy trình quản lý phụ thuộc vào cấu trúc phòng chiếu và sơ đồ ghế đã được thiết lập sẵn, bảo đảm mọi suất chiếu đều có không gian vật lý tương ứng."* |
| 15 | `49926b76-6c10-430a-8d64-de825d041caa` | `text` | 22 | 9.3.1 Quy ước API | `0.3125` | *"RESTful API, dữ liệu trao đổi ở định dạng JSON."* |

---

## 3. Hướng Dẫn Tích Hợp API & TypeScript Interfaces Cho Frontend

### 3.1. Các Endpoint Kết Nối Giữa FE & BE Cho Pipeline 1
1. **Kích hoạt chấm điểm Pipeline 1 (Button "Chấm điểm AI - Rubric Scoring"):**
   - **Endpoint:** `POST /api/v1/submissions/{submission_id}/pipelines/p1`
   - **Request Body:**
     ```json
     {
       "scoring_method": "geval",
       "num_runs": 3,
       "variance_threshold": 0.15,
       "temperature": 0.3
     }
     ```
2. **Lấy kết quả đánh giá tổng hợp (`output.json`):**
   - **Endpoint:** `GET /api/v1/submissions/{submission_id}/pipelines/p1/results`
   - **Dữ liệu trả về:** Toàn bộ cấu trúc của `output.json` (đã bao gồm `criteria_results` và `runs`).

### 3.2. TypeScript Interfaces Gợi Ý Cho Frontend (React / Next.js)

```typescript
export type ScoringMethod = "geval" | "zero_shot" | "few_shot";
export type PipelineStatus = "succeeded" | "requires_review" | "failed" | "running";

export interface Pipeline1RunItem {
  id?: string;                  // Từ score_runs_detail.json
  pipeline_result_id?: string;  // Từ score_runs_detail.json
  rubric_criterion_id?: string; // Từ score_runs_detail.json
  code?: string;                // "CRIT-1" .. "CRIT-5"
  run_index: number;            // 1, 2, 3
  raw_score: number;            // 0.0 - 10.0
  normalized_score: number;     // 0.0 - 1.0
  variance?: number;            // Từ score_runs_detail.json
  cot_steps?: string[];         // Từ output.json
  rationale: string;
  strengths?: string[];
  weaknesses?: string[];
  cited_evidence?: string[];
}

export interface CriterionEvaluation {
  criterion_id: string;
  criterion_code: string;       // "CRIT-1" .. "CRIT-5"
  criterion_title: string;
  weight: number;               // 0.2, 0.2, 0.3, 0.2, 0.1
  min_score: number;            // 0.0
  max_score: number;            // 10.0
  scoring_method: ScoringMethod;
  runs: Pipeline1RunItem[];
  mean_raw_score: number;
  mean_normalized_score: number;
  variance: number;
  std_dev: number;
  uncertainty_flag: boolean;    // true nếu variance > variance_threshold (0.15)
  verdict?: "PASS" | "FAIL";    // Từ criteria_scores.json
  consensus_rationale: string;
  strengths: string[];
  weaknesses: string[];
  improvement_suggestions: string[];
  runs_count?: number;
}

export interface EvidenceItem {
  pack_id: string;
  rubric_criterion_id: string;
  criterion_code: string;
  coverage: {
    criterion_code: string;
    evidence_count: number;
    scoring_method: ScoringMethod;
    synthesized_length: number;
  };
  created_at: string;
  item_id: string;
  source_type: "submission_block" | string;
  text_snapshot: string;        // Text thuần hoặc chuỗi HTML <table>...</table>
  location: {
    page_no: number;
    block_type: "text" | "table";
    section_title: string;
  };
  retrieval_score: number;      // 0.0 - 1.0
}

export interface Pipeline1ResultResponse {
  submission_id: string;
  rubric_version_id: string;
  pipeline_run_id: string;
  status: PipelineStatus;
  scoring_method: ScoringMethod;
  total_raw_score: number;
  total_max_score: number;
  total_normalized_score: number;
  mean_variance: number;
  requires_human_review: boolean;
  executive_summary: string;
  model_version?: string;       // Model AI ("qwen2.5:7b")
  started_at?: string;          // ISO datetime bắt đầu chạy
  finished_at?: string;         // ISO datetime hoàn tất
  duration_seconds?: number;    // Thời gian chạy (giây, ví dụ 127.23 hoặc 361.36)
  criteria_results: CriterionEvaluation[];
}
```

### 3.3. Checklist UX/UI Quan Trọng Khi Implement Trên FE
1. **Highlight tiêu chí bất định (`uncertainty_flag === true`):**
   - Trong bài nộp hiện tại, `CRIT-3` có điểm 3 lượt chấm lần lượt là `6.5`, `7.5`, `7.0` -> `variance = 0.25` (> `0.15`). FE cần tự động mở sẵn (auto-expand) hoặc gắn icon cảnh báo nhấp nháy ở `CRIT-3` để Giảng viên ưu tiên kiểm tra.
2. **Xử lý trùng lặp danh sách Nhận xét (`strengths` / `weaknesses` / `improvement_suggestions`):**
   - Ở cấp độ tiêu chí (`criteria_scores.json`), BE tổng hợp từ 3 lượt chạy nên có các câu tương tự nhau (ví dụ: `"Thiếu trích dẫn từ các công trình liên quan"` và `"Bài nộp thiếu trích dẫn từ các công trình liên quan."`). FE nên có bộ lọc deduplicate nhẹ (trim dấu chấm câu ở cuối, so sánh độ tương đồng chuỗi) hoặc nhóm theo tag `Run #1`, `Run #2`, `Run #3`.
3. **Render bảng HTML trong `evidence_packs.json`:**
   - Các bằng chứng có `location.block_type === "table"` chứa mã HTML `<table><tr><td>...</td></tr></table>` và các HTML entities như `&amp;`, `&lt;`, `&gt;`, `&quot;`. FE cần render qua component bảng có style chuẩn (border, zebra striping) thay vì in ra chuỗi raw string.
4. **Liên kết chéo (Cross-linking) giữa `cited_evidence` và `evidence_packs.json`:**
   - Trong `output.json`, trường `cited_evidence` có thể chứa chuỗi dạng `"--- BẰNG CHỨNG [TABLE] (Trang 23 | Mục: 9.3.2 Các nhóm API chính) ---"` hoặc trích dẫn trực tiếp câu văn. FE có thể dùng Regex bắt `Trang (\d+)` và `Mục: ([^\)]+)` để tạo nút bấm nhảy thẳng tới thẻ `EvidenceItem` tương ứng ở cột bên phải và mở đúng trang PDF!

