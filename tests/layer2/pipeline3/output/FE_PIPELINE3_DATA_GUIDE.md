# Hướng dẫn Sử dụng Dữ liệu Output Pipeline 3 (Code-Report Consistency Verification) trên Frontend (FE)

Tài liệu này mô tả chi tiết cách **Frontend (FE)** khai thác, ánh xạ và hiển thị toàn bộ dữ liệu từ **7 file JSON output của Pipeline 3 (Kiểm chứng tính nhất quán giữa Báo cáo & Mã nguồn — Code-Report Consistency Verification)** thuộc tầng đánh giá `layer2`. Mọi ví dụ, bảng biểu và cấu trúc UI dưới đây đều sử dụng **100% dữ liệu thực tế** từ phiên chạy kiểm thử của bài nộp `2387a33f-cb2d-40ef-808b-291348cb17c9` (dự án mẫu: *Cinema Management System - CMS Backend Spring Boot*).

---

## 1. Tổng quan các File Output của Pipeline 3 & Vai trò trên UI

| STT | Tên File Output | Dung lượng / Số bản ghi | Nguồn DB / API | Vai trò trên Frontend (FE) |
| :--- | :--- | :--- | :--- | :--- |
| 1 | [`summary.json`](./summary.json) | 1 object (`metrics` + metadata) | `pipeline_runs` | **Header trạng thái Pipeline 3 & KPI Overview**: Hiển thị trạng thái `requires_review`, model `qwen2.5:7b`, thời gian chạy (`84.9s`), tỷ lệ nhất quán (`76.47%` — 13/17 claims), số điểm nổi bật kiến trúc (`15`) và số mâu thuẫn (`0`). |
| 2 | [`code_consistency_verdicts.json`](./code_consistency_verdicts.json) | 17 claims (`13` `CONSISTENT`, `4` `NEI`) | `pipeline_results` + `claims` + `evidence_items` | **Bảng đối sánh Khẳng định Báo cáo vs. Mã nguồn (Claim-to-Code Verdicts Table) & Code Evidence Drawer**: Hiển thị từng câu khẳng định kỹ thuật trong báo cáo, phán quyết của AI (`CONSISTENT` / `NEI` / `INCONSISTENT` / `PARTIAL`), giải thích (`rationale`), lịch sử leo thang (`STRUCTURAL` -> `SEMANTIC`), và danh sách file/dòng code minh chứng (`205` vị trí code). |
| 3 | [`important_highlights.json`](./important_highlights.json) | 15 feature clusters (`CORE_FEATURE`) | `pipeline_runs.summary_json` (`important_highlights`) | **Khám phá Kiến trúc & Tính năng cốt lõi (Architectural Feature Explorer)**: Hiển thị 15 cụm tính năng quan trọng nhất trong source code (Movie, Employee, Customer, Showtime, Order, Payment, Branch, Seat, Food, User, Jwt, Screen, Work, Merchandise, Review), các tầng kiến trúc (`controller`, `service`, `repository`, `entity`, `infrastructure`), điểm quan trọng (`importance_score` PageRank) và danh sách class/file thành viên. |
| 4 | [`mismatch_witnesses.json`](./mismatch_witnesses.json) | `[]` (`0` mâu thuẫn trong phiên chạy này) | `pipeline_results.result.mismatch_witnesses` | **Cảnh báo Mâu thuẫn Báo cáo - Code (Mismatch Witnesses Alert Panel)**: Hiển thị danh sách bằng chứng mâu thuẫn trực tiếp giữa báo cáo và code (`expected_behavior` vs `actual_behavior` tại `code_location`). Khi mảng rỗng `[]`, FE hiển thị **Zero-Mismatch Verified Banner** màu xanh lá. |
| 5 | [`visual_graph.json`](./visual_graph.json) | `1,597` nodes & `4,858` edges | `GET /api/v1/submissions/{id}/pipelines/p3/graph` (`artifacts/graph.json`) | **Đồ thị Tri thức Tương tác Code - Báo cáo (Interactive Code-Claim Knowledge Graph)**: Render bằng **React Flow** hoặc **Cytoscape.js**, trực quan hóa mối liên hệ giữa `17` Claim Nodes, `15` Feature Cluster Groups, và `1,565` Code Nodes (Classes, Methods, Modules, Entities) cùng `13` cạnh nối `verifies_against` (`VERIFIED`). |
| 6 | [`evidence_packs.json`](./evidence_packs.json) | 205 bản ghi (thuộc 13 `evidence_pack_id`) | `evidence_packs` + `evidence_items` | **Audit Trail & Code Evidence Inspector**: Tra cứu chi tiết gói bằng chứng theo từng `evidence_pack_id`, độ phủ (`coverage.evidence_count`, `stages`), và đường dẫn file code (`source_uri`, `start_line`–`end_line`). |
| 7 | [`output.json`](./output.json) | 1 object tổng hợp (6 nhánh dữ liệu) | Payload hợp nhất | **Unified Store Payload**: Dùng để hydrate toàn bộ trang chi tiết Pipeline 3 trong một lần tải hoặc làm dữ liệu mock/snapshot hoàn chỉnh. |

---

## 2. Chi tiết Sử dụng Từng File trên Frontend (Kèm Toàn bộ Dữ liệu Thực tế)

---

### 2.1. File [`summary.json`](./summary.json) — Header Trạng thái & Thẻ KPI Tổng quan

#### A. Dữ liệu thực tế từ [`summary.json`](./summary.json)
```json
{
  "submission_id": "2387a33f-cb2d-40ef-808b-291348cb17c9",
  "pipeline_run_id": "98b787c6-0818-4f29-9ff5-e32c527b9408",
  "pipeline_type": "code_consistency",
  "status": "requires_review",
  "model_version": "qwen2.5:7b",
  "prompt_version": "code-term-expansion-1+code-judge-2",
  "started_at": "2026-10-30 12:25:22.437099+00:00",
  "finished_at": "2026-10-30 12:26:47.332940+00:00",
  "metrics": {
    "total_claims": 17,
    "consistent_count": 13,
    "inconsistent_count": 0,
    "partial_count": 0,
    "nei_count": 4,
    "requires_review_count": 4,
    "mismatches_found": 0,
    "important_highlights_count": 15
  }
}
```

#### B. Cách hiển thị trên Frontend (UI Components)

1. **Pipeline Run Metadata Bar (Thanh thông tin phiên chạy)**:
   - **Submission ID**: `2387a33f-cb2d-40ef-808b-291348cb17c9` (nút copy nhanh UUID).
   - **Run ID**: `98b787c6-0818-4f29-9ff5-e32c527b9408`.
   - **Pipeline Type Badge**: `code_consistency` -> Hiển thị nhãn **"Pipeline 3: Kiểm chứng Nhất quán Báo cáo & Mã nguồn (Code-Report Consistency)"**.
   - **Status Badge (`status: "requires_review"`)**:
     - Mặc dù tất cả 17 khẳng định đều chạy thành công (`status: "succeeded"` ở từng claim) và không có mâu thuẫn (`inconsistent_count: 0`), trạng thái tổng của lần chạy là `requires_review` (Badge màu vàng cam `Amber` ⚠️ **"Cần Giảng viên Duyệt / Xem xét — 4 khẳng định chưa đủ bằng chứng trong code"**) vì có `requires_review_count: 4` (4 khẳng định `NEI` liên quan đến Frontend repo hoặc chỉ số hiệu năng phi chức năng/hạ tầng Docker/K8s không nằm trong source code Java backend).
   - **AI Model & Prompt Badge**:
     - Model: `qwen2.5:7b`
     - Prompt pipeline: `code-term-expansion-1+code-judge-2` (gồm 2 pha: Mở rộng thuật ngữ code `code-term-expansion-1` + Thẩm định ngữ nghĩa code `code-judge-2`).
   - **Thời gian thực thi**:
     - Bắt đầu (`started_at`): `30/10/2026 19:25:22 (GMT+7)` (`12:25:22 UTC`).
     - Kết thúc (`finished_at`): `30/10/2026 19:26:47 (GMT+7)` (`12:26:47 UTC`).
     - Tổng thời gian xử lý: **`84.90 giây`** (`1 phút 24.9 giây`).

2. **Hệ thống 6 Thẻ KPI (Summary KPI Cards) & Biểu đồ Donut**:
   - **Card 1 — Tổng số Khẳng định Kỹ thuật (`total_claims`)**: **`17`** khẳng định được trích xuất từ báo cáo để đối chiếu với source code.
   - **Card 2 — Nhất quán với Mã nguồn (`consistent_count`)**: **`13 / 17`** (`76.47%`) — Màu xanh lá (`Emerald`), khớp chính xác với `visual_graph.metrics.consistency_score = 0.7647`.
   - **Card 3 — Chưa đủ bằng chứng trong Code (`nei_count` / `requires_review_count`)**: **`4 / 17`** (`23.53%`) — Màu vàng cam (`Amber`), gắn cờ `requires_review: true` để giảng viên kiểm tra thêm (ví dụ: repo FE riêng hoặc báo cáo JMeter/Docker).
   - **Card 4 — Mâu thuẫn / Sai lệch (`inconsistent_count` + `partial_count`)**: **`0`** (`inconsistent_count: 0`, `partial_count: 0`, `mismatches_found: 0`) — Màu xanh lá an toàn (`0` phát hiện khai khống tính năng).
   - **Card 5 — Cụm Tính năng Cốt lõi (`important_highlights_count`)**: **`15`** cụm tính năng (`CORE_FEATURE`) được phát hiện tự động từ AST & Call Graph của mã nguồn.
   - **Card 6 — Quy mô Đồ thị Mã nguồn (`visual_graph.metrics`)**: **`1,597` Nodes** (`564` Important Nodes) & **`4,858` Edges**.

---

### 2.2. File [`code_consistency_verdicts.json`](./code_consistency_verdicts.json) — Bảng Đối sánh Khẳng định Báo cáo vs. Mã nguồn & Code Evidence Drawer

File này chứa **17 phần tử** tương ứng với 17 khẳng định kỹ thuật trong báo cáo được kiểm chứng qua 2 tầng (`escalation_history: ["STRUCTURAL", "SEMANTIC"]`) và đánh giá bởi `db_stage: "LLM_JUDGE"`.

#### A. Bảng Tổng hợp Toàn bộ 17 Phán quyết Nhất quán Báo cáo - Mã nguồn

| # | `claim_id` / `pipeline_result_id` | Loại (`claim_type`) | Nội dung Khẳng định trong Báo cáo (`claim_text`) | Phán quyết (`verdict`) | Độ tin cậy (`confidence`) | Mã lý do (`reason_codes`) | Cần duyệt (`requires_review`) | Số bằng chứng Code (`evidence_items`) |
| :-: | :--- | :---: | :--- | :---: | :---: | :--- | :---: | :---: |
| **1** | `c1c11870-116f-4f49-bfd6-0d24097fdc0d`<br/>*(Result: `fd4df2e2-a28b-4acf-8c43-d3152ac9d078`)* | `factual` | "Xuất phát từ thực tế trên, đề tài Cinema Management System (CMS) được lựa chọn nhằm nghiên cứu, phân tích và xây dựng một hệ thống phần mềm quản lý rập chiếu phim hiện đại, toàn diện và có khả năng triển khai trong thực tế." | 🟢 **`CONSISTENT`** | `0.95` (95%) | `LLM_JUDGE_CONSISTENT` | `false` | **6** items<br/>*(6 files)* |
| **2** | `205d8d19-1736-4ce1-a19b-b35cd11b6d35`<br/>*(Result: `6091675a-a607-40b9-b0aa-4e613ad980dc`)* | `factual` | "Làm cơ sở cho các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai." | 🟢 **`CONSISTENT`** | `0.95` (95%) | `LLM_JUDGE_CONSISTENT` | `false` | **6** items<br/>*(6 files)* |
| **3** | `eb05ec52-3400-4cf5-ad7c-a561b0033c50`<br/>*(Result: `494579d4-2515-4e76-89ad-3f6e908fac1c`)* | `text` | "Frontend: React.js / Next.js (TypeScript), SPA, Responsive UI." | 🟠 **`NEI`** | `0.50` (50%) | `LLM_JUDGE_NEI` | **`true`** ⚠️ | **0** items |
| **4** | `c239f03b-ac07-44d7-8ed6-47906d606f40`<br/>*(Result: `190a0f5e-cbfd-4a9f-bcfb-740b04bb7778`)* | `text` | "Backend: RESTful API, Spring boot, xǔ lý nghiệp vụ và concurrency." | 🟢 **`CONSISTENT`** | `0.95` (95%) | `LLM_JUDGE_CONSISTENT` | `false` | **6** items<br/>*(6 files)* |
| **5** | `bc55cc5a-2c54-4684-9727-942a7476f39a`<br/>*(Result: `a8d5b6e7-8a37-478b-951a-259baf990d54`)* | `text` | "Database: RDBMS (ACID) + Cache (Redis)." | 🟢 **`CONSISTENT`** | `0.95` (95%) | `LLM_JUDGE_CONSISTENT` | `false` | **57** items<br/>*(6 files)* |
| **6** | `8ed9770e-4ccd-48d7-84b6-019135a6aa8b`<br/>*(Result: `d0935e8e-5733-494b-8f20-d2dc45520756`)* | `factual` | "95% request < 500ms." | 🟠 **`NEI`** | `0.50` (50%) | `LLM_JUDGE_NEI` | **`true`** ⚠️ | **0** items |
| **7** | `b9731258-cae8-4e95-a332-9a16c8575685`<br/>*(Result: `dc078cd1-97fa-43a0-982f-cde7de87b852`)* | `factual` | "• Chống SQLi, XSS, CSRF." | 🟢 **`CONSISTENT`** | `0.95` (95%) | `LLM_JUDGE_CONSISTENT` | `false` | **5** items<br/>*(5 files)* |
| **8** | `18b8f68d-8c8c-4756-88f3-0c6d5fb42b78`<br/>*(Result: `8d2d2ffa-38a8-413b-ac1d-68458aaddc24`)* | `implementation` | "• Hỗ trợ multi-cinema." | 🟢 **`CONSISTENT`** | `0.85` (85%) | `LLM_JUDGE_CONSISTENT` | `false` | **20** items<br/>*(4 files)* |
| **9** | `c4b5e1e1-0c5f-470a-8b77-ddad60634eb2`<br/>*(Result: `fc393788-3749-4976-bf9d-bc492c837bcb`)* | `implementation` | "• Horizontal Scaling (Docker/K8s)." | 🟠 **`NEI`** | `0.50` (50%) | `LLM_JUDGE_NEI` | **`true`** ⚠️ | **0** items |
| **10** | `1b3edaf4-edd5-49bb-9975-f4ec9445873f`<br/>*(Result: `3d97a08c-56d3-4226-a0b5-7561abc5fff3`)* | `implementation` | "• RESTful API tích hợp bên thứ ba." | 🟢 **`CONSISTENT`** | `0.90` (90%) | `LLM_JUDGE_CONSISTENT` | `false` | **4** items<br/>*(4 files)* |
| **11** | `cf70314e-3502-4523-aee0-5119f5bd09b6`<br/>*(Result: `67e83ff0-a5bb-4d10-af80-64c67069267a`)* | `factual` | "cinemaName, cinemaAddress, cinemaPhone: Thông tin thương hiệu chung." | 🟢 **`CONSISTENT`** | `0.95` (95%) | `LLM_JUDGE_CONSISTENT` | `false` | **6** items<br/>*(6 files)* |
| **12** | `e5f96452-6035-4a5a-a7b8-17c6fbe491c4`<br/>*(Result: `eea32b41-54f8-42ce-9912-9e1b650bf7fb`)* | `factual` | "RESTful API, dữ liệu trao đổi ở định dạng JSON." | 🟢 **`CONSISTENT`** | `0.95` (95%) | `LLM_JUDGE_CONSISTENT` | `false` | **4** items<br/>*(4 files)* |
| **13** | `8994ceef-4181-4717-a46e-094990037b6b`<br/>*(Result: `b4ae196f-f090-4ad4-8814-71272df112d2`)* | `factual` | "Base URL chuẩn:/api/v1." | 🟢 **`CONSISTENT`** | `0.95` (95%) | `LLM_JUDGE_CONSISTENT` | `false` | **1** item<br/>*(1 file)* |
| **14** | `cbaeeecf-991d-48c7-9ad3-4846a36922a5`<br/>*(Result: `ad73cbe8-9f6e-4aa0-b997-6089dfc92614`)* | `factual` | "Cơ chế xác thực: Bearer JWT Token trong header Authorization." | 🟢 **`CONSISTENT`** | `0.95` (95%) | `LLM_JUDGE_CONSISTENT` | `false` | **31** items<br/>*(6 files)* |
| **15** | `6249fe14-6465-47d0-86ad-e8d9a8c9801d`<br/>*(Result: `a2a32268-2e50-435c-ad8c-4057ecd3a8f5`)* | `factual` | "HTTP Status Code sử dụng thống nhất: 200 OK, 201 Created, 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 500 Internal Server Error." | 🟢 **`CONSISTENT`** | `0.95` (95%) | `LLM_JUDGE_CONSISTENT` | `false` | **57** items<br/>*(6 files)* |
| **16** | `0477485f-9c22-4dca-b5f2-1e5093dc06ee`<br/>*(Result: `3a3912a4-1f7d-40e1-b222-3ec246685424`)* | `factual` | "Mục tiêu xử lý 500 request/giấy cho các API xem lịch chiếu." | 🟠 **`NEI`** | `0.50` (50%) | `LLM_JUDGE_NEI` | **`true`** ⚠️ | **0** items |
| **17** | `4c9c4d58-d45f-454c-9814-d5e5413ea376`<br/>*(Result: `64611998-e551-4f20-99cf-fdb3ec278043`)* | `factual` | "Đã cấu hình CORS, CSRF (vô hiệu hóa cho Stateless API) và bộ lọc JWT cho mọi request." | 🟢 **`CONSISTENT`** | `0.95` (95%) | `LLM_JUDGE_CONSISTENT` | `false` | **2** items<br/>*(2 files)* |

---

#### B. Chi tiết Từng Khẳng định, Lập luận AI (`rationale`) & Danh sách Vị trí Mã nguồn (`evidence_items`)

Khi người dùng click vào một dòng trong bảng **Claim-to-Code Verdicts**, FE mở **Side-by-Side Code Evidence Drawer** hiển thị đầy đủ các thông tin dưới đây:

---

##### 🔹 Claim #1: Hệ thống phần mềm quản lý rạp chiếu phim (CMS)
- **Claim ID**: `c1c11870-116f-4f49-bfd6-0d24097fdc0d` | **Pipeline Result ID**: `fd4df2e2-a28b-4acf-8c43-d3152ac9d078`
- **Evidence Pack ID**: `01fdac6e-67e2-4d05-bf80-801a48a8e1d4`
- **Claim Text**: *"Xuất phát từ thực tế trên, đề tài Cinema Management System (CMS) được lựa chọn nhằm nghiên cứu, phân tích và xây dựng một hệ thống phần mềm quản lý rập chiếu phim hiện đại, toàn diện và có khả năng triển khai trong thực tế."*
- **Loại (`claim_type`)**: `factual` | **Verdict**: `CONSISTENT` (`confidence: 0.95`) | **Stage**: `STRUCTURAL` -> `SEMANTIC` (`LLM_JUDGE`)
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng code từ các file f1, f2, f3, f4, f5 và f6 đều hỗ trợ khẳng định về tính năng của hệ thống CMS. Các file code này đều liên quan đến quản lý rạp chiếu phim, bao gồm việc quản lý thành viên, thanh toán, thực phẩm và đồ uống, cũng như các tính năng quản lý doanh thu. Các phương thức và lớp trong code đều thể hiện tính toàn diện và khả năng triển khai trong thực tế của hệ thống CMS."
- **Danh sách bằng chứng Code (`6` items, `retrieval_score: 0.95`, `usage: "support"`)**:
  1. `9d1f57a6-152e-49aa-9855-26af987763be`: `cms-backend/src/main/java/com/cms/repository/customer/MembershipRepository.java` (Lines `1`–`12`)
  2. `ecef3754-157e-42de-a2dd-846909054d01`: `cms-backend/src/main/java/com/cms/repository/booking/PaymentRepository.java` (Lines `1`–`16`)
  3. `841c7893-1d17-41af-baa9-57ae0a0c6247`: `cms-backend/src/main/java/com/cms/repository/products/FoodDrinkRepository.java` (Lines `1`–`12`)
  4. `e93a8c5d-f8ce-4573-b9c9-cb5ba22c8d78`: `cms-backend/src/main/java/com/cms/repository/booking/OrderRepository.java` (Lines `1`–`112`)
  5. `b8fd77af-621e-4661-b261-9e578a55634a`: `cms-backend/src/main/java/com/cms/service/products/FoodDrinkServiceImpl.java` (Lines `1`–`86`)
  6. `03ea954c-eea3-437b-9179-223b380a7d42`: `cms-backend/src/main/java/com/cms/entity/cinema/SystemSetting.java` (Lines `1`–`6`)

---

##### 🔹 Claim #2: Thiết kế kiến trúc, thiết kế chi tiết và triển khai
- **Claim ID**: `205d8d19-1736-4ce1-a19b-b35cd11b6d35` | **Pipeline Result ID**: `6091675a-a607-40b9-b0aa-4e613ad980dc`
- **Evidence Pack ID**: `7c01a724-867e-4314-b3ca-8d7ca016db0d`
- **Claim Text**: *"Làm cơ sở cho các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai."*
- **Loại (`claim_type`)**: `factual` | **Verdict**: `CONSISTENT` (`confidence: 0.95`) | **Stage**: `STRUCTURAL` -> `SEMANTIC` (`LLM_JUDGE`)
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng code từ các file f1, f2, f3, f4, f5, f6 cho thấy các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai đã được thực hiện. File f1 (ERType.java) chứa các lớp và phương thức liên quan đến thiết kế kiến trúc. File f2 (BranchServiceImpl.java) và f3 (BranchRepository.java) chứa các phương thức và phương thức tìm kiếm liên quan đến thiết kế chi tiết. File f4 (JwtAuthenticationFilter.java), f5 (SSEServiceImpl.java) và f6 (UserServiceImpl.java) chứa các phương thức liên quan đến triển khai."
- **Danh sách bằng chứng Code (`6` items, `retrieval_score: 0.95`, `usage: "support"`)**:
  1. `f141eec6-02c1-4c1f-957d-b664a3415c67`: `cms-backend/src/main/java/com/cms/enums/ERType.java` (Lines `1`–`36`)
  2. `87b186e0-cb49-435c-bbb6-a4a11fa3c317`: `cms-backend/src/main/java/com/cms/service/cinema/BranchServiceImpl.java` (Lines `1`–`99`)
  3. `250b62ee-58dd-4111-97ff-295ea68b5a75`: `cms-backend/src/main/java/com/cms/repository/cinema/BranchRepository.java` (Lines `1`–`13`)
  4. `5e97c199-847b-450f-8e3e-2295a1d7d81f`: `cms-backend/src/main/java/com/cms/security/jwt/JwtAuthenticationFilter.java` (Lines `1`–`72`)
  5. `a52a4da1-4d23-45bc-be22-7f8ba59fc1fa`: `cms-backend/src/main/java/com/cms/service/sse/SSEServiceImpl.java` (Lines `1`–`25`)
  6. `0c688430-c4c6-4a21-a673-f9c4c018bdd6`: `cms-backend/src/main/java/com/cms/service/user/UserServiceImpl.java` (Lines `1`–`22`)

---

##### 🔸 Claim #3: Frontend React.js / Next.js (TypeScript) — *Cần xem xét (`NEI`)*
- **Claim ID**: `eb05ec52-3400-4cf5-ad7c-a561b0033c50` | **Pipeline Result ID**: `494579d4-2515-4e76-89ad-3f6e908fac1c`
- **Claim Text**: *"Frontend: React.js / Next.js (TypeScript), SPA, Responsive UI."*
- **Loại (`claim_type`)**: `text` | **Verdict**: `NEI` (`confidence: 0.5`) | **Requires Review**: `true` ⚠️
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng code cung cấp không liên quan đến việc sử dụng React.js / Next.js (TypeScript), SPA, và Responsive UI. Các file code được cung cấp chủ yếu liên quan đến các lớp enum và repository, không có bằng chứng về việc sử dụng frontend framework như đề cập trong báo cáo."
- **Danh sách bằng chứng Code**: `[]` (Gợi ý UI: Hiển thị thông báo cho giảng viên *"Source code nộp kèm chỉ chứa thư mục `cms-backend` (Java Spring Boot), không bao gồm repository Frontend"*).

---

##### 🔹 Claim #4: Backend RESTful API, Spring Boot, xử lý nghiệp vụ và concurrency
- **Claim ID**: `c239f03b-ac07-44d7-8ed6-47906d606f40` | **Pipeline Result ID**: `190a0f5e-cbfd-4a9f-bcfb-740b04bb7778`
- **Evidence Pack ID**: `589250c7-3edb-40bd-8094-2161183c70ef`
- **Claim Text**: *"Backend: RESTful API, Spring boot, xǔ lý nghiệp vụ và concurrency."*
- **Loại (`claim_type`)**: `text` | **Verdict**: `CONSISTENT` (`confidence: 0.95`) | **Stage**: `STRUCTURAL` -> `SEMANTIC` (`LLM_JUDGE`)
- **Lập luận của AI (`result.rationale`)**:
  > "Code cung cấp bằng chứng cho thấy backend sử dụng Spring Boot và RESTful API. Các class như CmsApplication.java, BranchRepository.java, MovieControllerIT.java, EmailServiceImpl.java, SwaggerConfig.java và JwtConfig.java đều được phát hiện và hỗ trợ khẳng định. CmsApplication.java sử dụng @SpringBootApplication, SwaggerConfig.java cung cấp cấu hình cho API, MovieControllerIT.java kiểm thử API, EmailServiceImpl.java sử dụng @Async cho xử lý đồng thời, và JwtConfig.java cung cấp cấu hình cho JWT. Điều này cho thấy backend đã xử lý nghiệp vụ và concurrency."
- **Danh sách bằng chứng Code (`6` items, `retrieval_score: 0.95`, `usage: "support"`)**:
  1. `1c319608-8ec3-4807-a291-c47c4277382f`: `cms-backend/src/main/java/com/cms/CmsApplication.java` (Lines `1`–`17`)
  2. `655fd66a-7879-48a7-b5a9-2501f10f5a15`: `cms-backend/src/main/java/com/cms/repository/cinema/BranchRepository.java` (Lines `1`–`13`)
  3. `bf5f2f6e-6365-44a4-9815-f395eb203c40`: `cms-backend/src/test/java/com/cms/controller/MovieControllerIT.java` (Lines `1`–`36`)
  4. `bd62ed52-fb09-4c6b-907f-9e2e7b9e8840`: `cms-backend/src/main/java/com/cms/service/email/EmailServiceImpl.java` (Lines `1`–`110`)
  5. `72c874a1-5563-4af6-9ec0-1827956b0c94`: `cms-backend/src/main/java/com/cms/config/SwaggerConfig.java` (Lines `1`–`14`)
  6. `b8d7876f-92c1-48dd-a90f-4d3a17a68c1d`: `cms-backend/src/main/java/com/cms/config/JwtConfig.java` (Lines `1`–`10`)

---

##### 🔹 Claim #5: Database RDBMS (ACID) + Cache (Redis)
- **Claim ID**: `bc55cc5a-2c54-4684-9727-942a7476f39a` | **Pipeline Result ID**: `a8d5b6e7-8a37-478b-951a-259baf990d54`
- **Evidence Pack ID**: `9666a64a-c48d-48eb-bcfc-905d467518f6`
- **Claim Text**: *"Database: RDBMS (ACID) + Cache (Redis)."*
- **Loại (`claim_type`)**: `text` | **Verdict**: `CONSISTENT` (`confidence: 0.95`) | **Stage**: `STRUCTURAL` -> `SEMANTIC` (`LLM_JUDGE`)
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng code từ các file f1, f2, f3, f4, f5, f6 đều sử dụng RedisCacheManager và StringRedisTemplate, cho thấy hệ thống sử dụng RDBMS (ACID) kết hợp với Redis làm cache. Các file này bao gồm RedisConfig.java (f1), các service như MovieServiceImpl.java (f2), MerchandiseServiceImpl.java (f3), BranchServiceImpl.java (f4), FoodDrinkServiceImpl.java (f5), và ShowtimeServiceImpl.java (f6). Điều này chứng tỏ rằng hệ thống đã được thiết kế để sử dụng cả RDBMS và Redis Cache."
- **Danh sách bằng chứng Code (`57` items trên `6` files, `retrieval_score: 0.95`, `usage: "support"` — FE nên gom nhóm theo file `source_uri` dưới dạng Accordion)**:
  - **`cms-backend/src/main/java/com/cms/config/RedisConfig.java` (5 vị trí)**:
    - Line `1` (`3203e4c3-ba54-4284-9563-235a17f96763`), Line `19` (`3adb0cd6-d82a-4289-925f-03dc58d159c1`), Line `22` (`4138ec72-8cd5-4901-8370-baf315c84286`), Line `27` (`64dd5727-3ea3-49fb-945b-d27b15261e3c`), Line `47` (`6ec67b8f-cc74-425b-bc03-27dc574a978d`).
  - **`cms-backend/src/main/java/com/cms/service/movie/MovieServiceImpl.java` (12 vị trí)**:
    - Line `24` (`3abdf7d0-4b53-40b8-badb-e109c5ca0d6d`), Line `37` (`ef28e6a1-9cdd-4cc4-ab65-cc97d8c0fbc1`), Line `71` (`b8ba67b6-756e-4145-9f7e-fa57dbe85bf1`), Line `79` (`4055ffb6-49ff-43d8-ab88-8c7ea61eb5ee`), Line `88` (`1590e52c-ddca-4aad-ac6d-01975f300438`), Line `104` (`1f5ac50a-42ac-4f4c-ab2f-e607f4709d18`), Line `112` (`30a2c369-d11c-4801-be46-400751442c15`), Line `119` (`b8f7fa5d-a621-48fd-ab76-e161dd8c7939`), Line `127` (`7a6f888a-8ea0-4208-8c03-82080d34abc7`), Line `137` (`ff8acb37-17b6-4e35-bd8c-53c39c94938b`), Line `155` (`e7cd34eb-dde3-4806-b50f-7bc1116ab8b9`), Line `172` (`cb73daf3-acf9-4223-9b0d-39c9125f001b`).
  - **`cms-backend/src/main/java/com/cms/service/products/MerchandiseServiceImpl.java` (8 vị trí)**:
    - Line `1` (`99092f80-7f04-43bf-b6ef-2a8aa98f2273`), Line `18` (`a5079165-b7d6-47ed-945a-c4a55bd4fea9`), Line `26` (`65f18a73-d335-40a6-b026-173914168d93`), Line `35` (`5bd6ecfc-dd71-4fbf-97c7-f0a0faa7b5dd`), Line `44` (`bd445aa8-ad4f-44b3-8b4a-61773f219fad`), Line `52` (`77652932-cac3-4662-8823-f91cdc73eed1`), Line `60` (`7a5f0692-418b-410e-a47f-8030a5a002c5`), Line `70` (`e2e2baa7-fd63-430b-b791-da5bba22fefe`).
  - **`cms-backend/src/main/java/com/cms/service/cinema/BranchServiceImpl.java` (10 vị trí)**:
    - Line `1` (`cdfe5998-28a7-4874-b1b3-d0d7e4d2dd17`), Line `21` (`9c31e63e-76b3-4e28-8fe1-0f6a85b3494f`), Line `30` (`75e584c4-6152-4bc2-98aa-a3a21f041838`), Line `40` (`7629337d-6ea6-457d-b4aa-3e485af6fb2a`), Line `58` (`60f43174-3b0a-4660-9c97-c7b7203b5041`), Line `66` (`f3b1f00f-8de3-48a4-9da3-6537edd47d47`), Line `75` (`6b0aad7f-cb4d-4cd4-9c76-695f0d358d8e`), Line `82` (`763fe26e-7859-4f0b-9c6c-9b865f3ebee7`), Line `90` (`33a57e1f-ddd2-47b7-a413-7396c7686452`), Line `99` (`bfe1d787-0db3-4c5f-bb8d-4ec274002889`).
  - **`cms-backend/src/main/java/com/cms/service/products/FoodDrinkServiceImpl.java` (10 vị trí)**:
    - Line `1` (`6488a545-6837-43b8-9a5a-9fbbc9a659f1`), Line `19` (`0bb704d8-0a8f-425d-8b6a-8f25a0b1ec76`), Line `27` (`466c8f72-f3e7-45b3-aca6-1957038cd914`), Line `31` (`5e9c545d-ce4c-4df8-9a46-00b1ddeb96d7`), Line `39` (`06104d06-5b10-4912-8e1c-147aff05f464`), Line `47` (`38c98d71-be4e-4512-84c9-d0c1eb4f0168`), Line `55` (`aeba4af7-2f92-478d-9fe8-9e2938ca3b41`), Line `62` (`4d300bac-ebd8-48db-a04c-ceacbad633f8`), Line `73` (`b60defe9-f98b-4680-97c4-528fea03acde`), Line `86` (`df3a3fbc-e776-4842-b0c7-0896a2435e74`).
  - **`cms-backend/src/main/java/com/cms/service/screening/ShowtimeServiceImpl.java` (12 vị trí)**:
    - Line `1` (`b06e2a2e-fd7e-44a5-aafd-cb86652eca35`), Line `30` (`3e25f3e9-dd14-4f22-966e-de48aeea49cd`), Line `41` (`bc1e13e4-194f-4b85-b57d-36b03cd8ecc2`), Line `62` (`2784ff4a-5fb4-4fe0-9854-1d00fb2fb41f`), Line `86` (`9b817727-a2b2-4307-ae3b-77acf182b4d8`), Line `93` (`4a3253ed-5a0a-42ef-9a95-b27664d02a83`), Line `101` (`20a1806b-0f28-4354-8a65-8474938ac05a`), Line `109` (`554621ca-bee5-4c4f-acdd-7f143f834122`), Line `117` (`cf685afa-e47d-4e2e-83f5-8b96bf6558c3`), Line `126` (`d403dcd9-cfac-463f-866d-18f1cc49192b`), Line `154` (`1398f687-2162-4925-a2ca-d9cf94910349`), Line `198` (`db56589a-7557-4606-afa9-1e26f1adf9f6`).

---

##### 🔸 Claim #6: Chỉ tiêu hiệu năng 95% request < 500ms — *Cần xem xét (`NEI`)*
- **Claim ID**: `8ed9770e-4ccd-48d7-84b6-019135a6aa8b` | **Pipeline Result ID**: `d0935e8e-5733-494b-8f20-d2dc45520756`
- **Claim Text**: *"95% request < 500ms."*
- **Loại (`claim_type`)**: `factual` | **Verdict**: `NEI` (`confidence: 0.5`) | **Requires Review**: `true` ⚠️
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng code cung cấp không đủ thông tin để xác định 95% request < 500ms. Các file code được cung cấp chủ yếu liên quan đến xử lý yêu cầu và thao tác dữ liệu, nhưng không có thông tin về thời gian phản hồi cụ thể. Do đó, không đủ cơ sở để kết luận tính nhất quán giữa báo cáo và mã nguồn."
- **Danh sách bằng chứng Code**: `[]` (Chỉ số SLA/latency runtime cần kiểm tra qua kết quả benchmark/JMeter thay vì static code).

---

##### 🔹 Claim #7: Bảo mật chống SQLi, XSS, CSRF
- **Claim ID**: `b9731258-cae8-4e95-a332-9a16c8575685` | **Pipeline Result ID**: `dc078cd1-97fa-43a0-982f-cde7de87b852`
- **Evidence Pack ID**: `eb588b89-e1ba-4b7a-b748-021c7c192f38`
- **Claim Text**: *"• Chống SQLi, XSS, CSRF."*
- **Loại (`claim_type`)**: `factual` | **Verdict**: `CONSISTENT` (`confidence: 0.95`) | **Stage**: `STRUCTURAL` -> `SEMANTIC` (`LLM_JUDGE`)
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng code từ các file f1, f2, f3, f4, f6 đều chứa các từ khóa liên quan đến việc chống SQLi, XSS, CSRF. Các phương thức như findByCustomerCUserId(), findByOrderCustomerCUserId(), findByOrder_OrderId() được sử dụng trong các lớp repository, cho thấy việc sử dụng các phương thức an toàn để truy vấn cơ sở dữ liệu. Đồng thời, các phương thức trong CustomerController.java cũng sử dụng các phương thức an toàn để xử lý yêu cầu từ phía khách hàng, giảm thiểu nguy cơ CSRF. Tuy nhiên, không có bằng chứng cụ thể về việc chống SQLi và XSS, nhưng từ ngữ cảnh, các phương thức này có thể được sử dụng trong các truy vấn an toàn."
- **Danh sách bằng chứng Code (`5` items, `retrieval_score: 0.95`, `usage: "support"`)**:
  1. `b20132bd-0e96-4c6e-a8c8-13fe45c6109d`: `cms-backend/src/main/java/com/cms/repository/customer/MembershipRepository.java` (Line `12`)
  2. `87c67ca6-c451-4dc8-be5d-4da0ce503bdd`: `cms-backend/src/main/java/com/cms/repository/booking/PaymentRepository.java` (Line `12`)
  3. `c08ddaf4-34fa-4463-afa4-35fef19d14c3`: `cms-backend/src/main/java/com/cms/repository/booking/OrderRepository.java` (Line `1`)
  4. `1a97d95f-b353-4612-9d6b-e0894174d19e`: `cms-backend/src/main/java/com/cms/service/payment/PaymentServiceImpl.java` (Line `195`)
  5. `cf6165d0-e347-4f2a-8d6f-92bee97dd6f5`: `cms-backend/src/main/java/com/cms/controller/CustomerController.java` (Line `60`)

---

##### 🔹 Claim #8: Hỗ trợ multi-cinema (Đa cụm rạp)
- **Claim ID**: `18b8f68d-8c8c-4756-88f3-0c6d5fb42b78` | **Pipeline Result ID**: `8d2d2ffa-38a8-413b-ac1d-68458aaddc24`
- **Evidence Pack ID**: `b5bd47a7-8766-411e-b804-b320d036a07a`
- **Claim Text**: *"• Hỗ trợ multi-cinema."*
- **Loại (`claim_type`)**: `implementation` | **Verdict**: `CONSISTENT` (`confidence: 0.85`) | **Stage**: `STRUCTURAL` -> `SEMANTIC` (`LLM_JUDGE`)
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng code từ các file f1, f2, f3, f5 đều chứa từ khóa 'multi' hoặc 'multi-cinema', cho thấy hệ thống hỗ trợ nhiều rạp chiếu phim (multi-cinema). File f1, f3, f5 đều có các phương thức liên quan đến việc xử lý và quản lý nội dung của nhiều rạp, trong khi f2 và f3 cũng chứa các phương thức upload liên quan đến nội dung đa rạp. File f6 không liên quan trực tiếp đến khẳng định này."
- **Danh sách bằng chứng Code (`20` items trên `4` files, `retrieval_score: 0.85`, `usage: "support"`)**:
  - **`cms-backend/src/main/java/com/cms/repository/movie/MovieRepository.java` (8 vị trí)**:
    - Line `1` (`8078b590-a3f4-4fae-a912-089c89caf130`), Line `12` (`ba52aba0-e811-4be1-b67f-6f4b6fb1c3fc`), Line `15` (`50cd615c-5ff0-4586-b0e4-978f8a452d15`), Line `17` (`edca7b81-d974-493c-8b77-56cde1b3329d`), Line `20` (`c80a51a9-f752-46ee-902e-a81aa582feec`), Line `23` (`08517f4a-aaef-4df0-9ec3-9dbff6a96269`), Line `30` (`1cc151be-5ae5-40ee-a081-fb4babdc89b2`), Line `33` (`bac14725-5222-4fc1-8e62-fe59502f2100`).
  - **`cms-backend/src/main/java/com/cms/service/file/FileService.java` (4 vị trí)**:
    - Line `1` (`fe3dda34-aeb5-4bf9-9dfa-72212dfce464`), Line `8` (`44a0bcc8-d99d-4123-a161-1da85f0aade0`), Line `9` (`7fa8dc91-f53c-4b20-bdc1-c7854af2a037`), Line `10` (`a7cb2dde-13cc-4572-a7d1-f3b5ed01b9bf`).
  - **`cms-backend/src/main/java/com/cms/service/file/FileServiceImpl.java` (4 vị trí)**:
    - Line `1` (`b098394b-11c2-4b3a-b0db-f427bca71a5b`), Line `14` (`f002c7e8-2f54-47c3-8951-7c95843e838a`), Line `19` (`e71d6556-99a3-4ffd-b2e5-0379677b0eb0`), Line `40` (`0dd141e0-43f7-4080-a74a-9209c628c4da`).
  - **`cms-backend/src/main/java/com/cms/controller/FileController.java` (4 vị trí)**:
    - Line `1` (`d44bf419-dafd-454d-9f0a-82109735ccf8`), Line `17` (`18699417-84f2-4e59-945f-341b8b9c58f7`), Line `24` (`73442cf2-ec45-4d7f-8a51-3b62f079f735`), Line `43` (`7266d8bd-030a-4c1a-8011-68b8bc0c3cc5`).

---

##### 🔸 Claim #9: Horizontal Scaling (Docker/K8s) — *Cần xem xét (`NEI`)*
- **Claim ID**: `c4b5e1e1-0c5f-470a-8b77-ddad60634eb2` | **Pipeline Result ID**: `fc393788-3749-4976-bf9d-bc492c837bcb`
- **Claim Text**: *"• Horizontal Scaling (Docker/K8s)."*
- **Loại (`claim_type`)**: `implementation` | **Verdict**: `NEI` (`confidence: 0.5`) | **Requires Review**: `true` ⚠️
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng code không cung cấp thông tin về việc triển khai horizontal scaling bằng Docker/K8s. Các file code chỉ đề cập đến JWT authentication và enum ERType, không có thông tin liên quan đến horizontal scaling."
- **Danh sách bằng chứng Code**: `[]` (Không tìm thấy manifest Kubernetes/HorizontalPodAutoscaler trong AST Java).

---

##### 🔹 Claim #10: RESTful API tích hợp bên thứ ba
- **Claim ID**: `1b3edaf4-edd5-49bb-9975-f4ec9445873f` | **Pipeline Result ID**: `3d97a08c-56d3-4226-a0b5-7561abc5fff3`
- **Evidence Pack ID**: `4aa1bdf7-e006-46d0-8df9-617ddd10555f`
- **Claim Text**: *"• RESTful API tích hợp bên thứ ba."*
- **Loại (`claim_type`)**: `implementation` | **Verdict**: `CONSISTENT` (`confidence: 0.90`) | **Stage**: `STRUCTURAL` -> `SEMANTIC` (`LLM_JUDGE`)
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng code cho thấy có RESTful API được tích hợp, cụ thể là trong file SwaggerConfig.java có cấu hình Swagger cho API, và trong file MovieControllerIT.java có các test case cho các API liên quan đến Movie. Ngoài ra, file MomoStrategy.java cũng sử dụng RestTemplate, cho thấy có sự tích hợp với bên thứ ba thông qua API RESTful."
- **Danh sách bằng chứng Code (`4` items, `retrieval_score: 0.90`, `usage: "support"`)**:
  1. `b0ed553f-a31b-4894-aa37-c54a5c69df01`: `cms-backend/src/main/java/com/cms/config/SwaggerConfig.java` (Line `14`)
  2. `aafe44af-2706-4c19-89f8-76a8983649af`: `cms-backend/src/test/java/com/cms/service/movie/MovieServiceImplTest.java` (Line `67`)
  3. `c7e8a41e-2cab-47c3-9d9d-8bfeefc5da89`: `cms-backend/src/test/java/com/cms/controller/MovieControllerIT.java` (Line `28`)
  4. `99813c0e-f4ae-4efb-89ab-5cecf158fdcf`: `cms-backend/src/main/java/com/cms/service/payment/MomoStrategy.java` (Line `110`)

---

##### 🔹 Claim #11: Thuộc tính `cinemaName`, `cinemaAddress`, `cinemaPhone`
- **Claim ID**: `cf70314e-3502-4523-aee0-5119f5bd09b6` | **Pipeline Result ID**: `67e83ff0-a5bb-4d10-af80-64c67069267a`
- **Evidence Pack ID**: `e8bae688-ba5d-47ce-9ec2-52c9fd64fb11`
- **Claim Text**: *"cinemaName, cinemaAddress, cinemaPhone: Thông tin thương hiệu chung."*
- **Loại (`claim_type`)**: `factual` | **Verdict**: `CONSISTENT` (`confidence: 0.95`) | **Stage**: `STRUCTURAL` -> `SEMANTIC` (`LLM_JUDGE`)
- **Lập luận của AI (`result.rationale`)**:
  > "Thông tin thương hiệu chung như cinemaName, cinemaAddress, cinemaPhone xuất hiện trong nhiều repository và service, chứng tỏ chúng được sử dụng như thông tin thương hiệu chung. Các repository như MembershipRepository, BranchRepository, PaymentRepository và các service như BranchService, BranchServiceImpl, OrderRepository đều sử dụng các thuộc tính này."
- **Danh sách bằng chứng Code (`6` items, `retrieval_score: 0.95`, `usage: "support"`)**:
  1. `783bb0a9-d668-4f5f-ab8e-2b654fec673d`: `cms-backend/src/main/java/com/cms/repository/customer/MembershipRepository.java` (Line `12`)
  2. `e8269542-afd4-4734-956d-e63c62c34291`: `cms-backend/src/main/java/com/cms/repository/cinema/BranchRepository.java` (Line `1`)
  3. `1e43fda9-fba6-4533-b92b-8ee0eeec0136`: `cms-backend/src/main/java/com/cms/repository/booking/PaymentRepository.java` (Line `12`)
  4. `222b43b5-9283-4c8f-8c37-2ef037510ba2`: `cms-backend/src/main/java/com/cms/service/cinema/BranchService.java` (Line `13`)
  5. `e5f45bcf-a359-49d8-a17a-6cb655c29fd7`: `cms-backend/src/main/java/com/cms/service/cinema/BranchServiceImpl.java` (Line `30`)
  6. `2261746a-0ed5-4545-9bcf-01831d971487`: `cms-backend/src/main/java/com/cms/repository/booking/OrderRepository.java` (Line `1`)

---

##### 🔹 Claim #12: RESTful API, dữ liệu trao đổi ở định dạng JSON
- **Claim ID**: `e5f96452-6035-4a5a-a7b8-17c6fbe491c4` | **Pipeline Result ID**: `eea32b41-54f8-42ce-9912-9e1b650bf7fb`
- **Evidence Pack ID**: `14898735-b255-461b-809f-c74a605e8314`
- **Claim Text**: *"RESTful API, dữ liệu trao đổi ở định dạng JSON."*
- **Loại (`claim_type`)**: `factual` | **Verdict**: `CONSISTENT` (`confidence: 0.95`) | **Stage**: `STRUCTURAL` -> `SEMANTIC` (`LLM_JUDGE`)
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng code cho thấy API được thiết kế theo chuẩn RESTful và sử dụng định dạng JSON. Class ApiResponse.java (f1) và SwaggerConfig.java (f2) đều sử dụng JSON. Các test case (f3, f4) cũng xác nhận việc sử dụng JSON trong các phản hồi API. Tuy nhiên, không có code cụ thể về việc trao đổi dữ liệu theo JSON trong f5 và f6, nhưng không đủ cơ sở để kết luận là INCONSISTENT."
- **Danh sách bằng chứng Code (`4` items, `retrieval_score: 0.95`, `usage: "support"`)**:
  1. `73b4d4a4-a3e0-4160-a6de-882771dffe23`: `cms-backend/src/main/java/com/cms/common/response/ApiResponse.java` (Lines `1`–`54`)
  2. `ae34397b-edc5-427d-808f-5901154a549c`: `cms-backend/src/main/java/com/cms/config/SwaggerConfig.java` (Lines `1`–`14`)
  3. `51655f60-5d68-4cbb-9d57-591e0c89ca43`: `cms-backend/src/test/java/com/cms/service/movie/MovieServiceImplTest.java` (Lines `1`–`89`)
  4. `248d74ef-2829-4895-96e5-f9acaac8c5f2`: `cms-backend/src/test/java/com/cms/controller/MovieControllerIT.java` (Lines `1`–`36`)

---

##### 🔹 Claim #13: Base URL chuẩn `/api/v1`
- **Claim ID**: `8994ceef-4181-4717-a46e-094990037b6b` | **Pipeline Result ID**: `b4ae196f-f090-4ad4-8814-71272df112d2`
- **Evidence Pack ID**: `dc10931e-d442-4a00-88c1-42921e520f45`
- **Claim Text**: *"Base URL chuẩn:/api/v1."*
- **Loại (`claim_type`)**: `factual` | **Verdict**: `CONSISTENT` (`confidence: 0.95`) | **Stage**: `STRUCTURAL` -> `SEMANTIC` (`LLM_JUDGE`)
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng từ file SwaggerConfig.java (f1) cho thấy base URL được cấu hình là /api/v1, phù hợp với khẳng định. Các file khác như ApiResponse.java (f2), MovieServiceImplTest.java (f3), MovieControllerIT.java (f4) không liên quan trực tiếp đến base URL, nhưng không mâu thuẫn với khẳng định."
- **Danh sách bằng chứng Code (`1` item, `retrieval_score: 0.95`, `usage: "support"`)**:
  1. `5a192c24-3329-4cf5-a945-04123e958951`: `cms-backend/src/main/java/com/cms/config/SwaggerConfig.java` (Lines `1`–`14`)

---

##### 🔹 Claim #14: Cơ chế xác thực Bearer JWT Token trong header Authorization
- **Claim ID**: `cbaeeecf-991d-48c7-9ad3-4846a36922a5` | **Pipeline Result ID**: `ad73cbe8-9f6e-4aa0-b997-6089dfc92614`
- **Evidence Pack ID**: `25ddb6be-f712-40f5-9e96-b97113bbd66e`
- **Claim Text**: *"Cơ chế xác thực: Bearer JWT Token trong header Authorization."*
- **Loại (`claim_type`)**: `factual` | **Verdict**: `CONSISTENT` (`confidence: 0.95`) | **Stage**: `STRUCTURAL` -> `SEMANTIC` (`LLM_JUDGE`)
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng code từ các file f1, f2, f3, f4, f5, f6 đều hỗ trợ cơ chế xác thực bằng Bearer JWT Token trong header Authorization. Các file này chứa các phương thức như .parseClaims(), .validateToken(), .generateAccessToken(), .generateRefreshToken() và .blacklistToken() đều liên quan đến việc xử lý và xác thực JWT Token. Đặc biệt, file f4 (JwtAuthenticationFilter) có phương thức .doFilterInternal() kiểm tra JWT Token từ header Authorization, chứng minh cơ chế xác thực được mô tả."
- **Danh sách bằng chứng Code (`31` items trên `6` files, `retrieval_score: 0.95`, `usage: "support"`)**:
  - **`cms-backend/src/main/java/com/cms/security/jwt/JwtTokenBlacklist.java` (3 vị trí)**:
    - Line `28` (`8cce02f0-6856-4847-89ee-98b028fd0b74`), Line `46` (`b209ec63-40fb-4fc5-8634-f3c5f5bf5c8b`), Line `60` (`54559d2e-ed00-4f26-a42d-208824e1d5ad`).
  - **`cms-backend/src/main/java/com/cms/security/jwt/JwtTokenProvider.java` (12 vị trí)**:
    - Line `1` (`1b0eb525-4c91-41ca-9252-b9b6c74adbbb`), Line `18` (`fbb7c3a8-52f5-4fea-9bc9-23e48a43ccb4`), Line `35` (`a2c8a01a-c8ba-4e39-8f30-2eba441ca000`), Line `44` (`ce37a35e-5578-4fe1-a199-324f8c397370`), Line `68` (`ead217c4-ab45-4f8e-a345-511139e7da7b`), Line `86` (`2883a143-84e3-42a6-a7ee-a688b765c4be`), Line `98` (`be15d328-cbb4-48fc-95e1-0f60459494b8`), Line `105` (`85680ef1-8ffb-4673-b6fb-ec9a5b6797c6`), Line `112` (`a8fe80bb-d6ea-4ac1-ba41-69c87a23f116`), Line `121` (`4aad2f5d-8804-4748-bf6b-0941c6bcf424`), Line `142` (`6a8bd403-7460-4fdc-8511-091ecc81abcf`), Line `154` (`78b01f54-e7a7-4db0-98c7-d32de4485af7`).
  - **`cms-backend/src/main/java/com/cms/auth/service/AuthService.java` (3 vị trí)**:
    - Line `1` (`4de59197-2e31-4bc2-8e8a-39c2caa9a0ac`), Line `65` (`1ce9a734-0a99-45a1-ab65-fd6780aa6e33`), Line `125` (`6c0a1e45-f106-4a4b-b3eb-089cb813a876`).
  - **`cms-backend/src/main/java/com/cms/security/jwt/JwtAuthenticationFilter.java` (2 vị trí)**:
    - Line `1` (`264e800d-11e8-4a40-94b5-de3e8e634ef2`), Line `23` (`e55dd2c0-e4f6-42ea-ada2-4ccdb73e7060`).
  - **`cms-backend/src/main/java/com/cms/auth/strategy/LocalAuthStrategy.java` (5 vị trí)**:
    - Line `51` (`46248624-1f86-4049-ba80-75c112f51483`), Line `56` (`c477c60c-16dd-4372-a305-d0b8065c578f`), Line `84` (`b2b22cb2-c290-4073-bd32-9205f82d431c`), Line `110` (`8c326887-5d1c-4d36-88a0-97848b26c402`), Line `146` (`40bcda15-687a-4347-873f-6a78439095c2`).
  - **`cms-backend/src/main/java/com/cms/auth/strategy/GoogleAuthStrategy.java` (6 vị trí)**:
    - Line `40` (`4871f5f7-d96e-4456-a3a3-33d2eb3537ee`), Line `59` (`d2503dc4-f9a6-4b82-bcf0-1aaf0ecbee54`), Line `64` (`d1b701c1-54de-4e60-85e9-53560c376dfb`), Line `108` (`9139cdd6-6816-4e1f-9677-f189626befb1`), Line `141` (`f6dcf644-1c87-4a74-9b90-f9c418f6e1d2`), Line `181` (`78690ba8-4b66-4962-8c66-806d53ab582f`).

---

##### 🔹 Claim #15: HTTP Status Code sử dụng thống nhất (200, 201, 400, 401, 403, 404, 500)
- **Claim ID**: `6249fe14-6465-47d0-86ad-e8d9a8c9801d` | **Pipeline Result ID**: `a2a32268-2e50-435c-ad8c-4057ecd3a8f5`
- **Evidence Pack ID**: `cf8d5836-b4cb-43bb-80af-da355210bebe`
- **Claim Text**: *"HTTP Status Code sử dụng thống nhất: 200 OK, 201 Created, 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 500 Internal Server Error."*
- **Loại (`claim_type`)**: `factual` | **Verdict**: `CONSISTENT` (`confidence: 0.95`) | **Stage**: `STRUCTURAL` -> `SEMANTIC` (`LLM_JUDGE`)
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng code từ các file f1, f2, f3, f4, f5, f6 đều sử dụng HTTP Status Code thống nhất như 200 OK, 201 Created, 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 500 Internal Server Error. Các method trong các class đều gọi đến các method của ResponseEntity để trả về các trạng thái HTTP tương ứng, do đó khẳng định kỹ thuật là nhất quán."
- **Danh sách bằng chứng Code (`57` items trên `6` files, `retrieval_score: 0.95`, `usage: "support"`)**:
  - **`cms-backend/src/main/java/com/cms/controller/CatalogController.java` (11 vị trí)**:
    - Line `1` (`02957d80-1741-42e3-a58a-ccb5f06e4352`), Line `20` (`744f030c-c837-4a06-8512-d6b8e4e9db67`), Line `32` (`08b717eb-136c-4600-9044-df334721ff8e`), Line `38` (`06e7ada5-6859-42ab-8ba3-a4a957fa0a63`), Line `48` (`85d3fa7a-a11e-4f3a-8c04-5e1b5c981185`), Line `56` (`cc0e0e25-0dc2-4ec4-bd39-71d49646d861`), Line `62` (`b1af8b7e-a790-4a81-a71d-824235b2a359`), Line `72` (`57759b9a-99bb-43a8-805f-e96e99564392`), Line `80` (`3946b45d-1dd8-451d-a5d4-54f10e669ad0`), Line `86` (`edb71b08-8520-4c79-b26f-362a09a8412e`), Line `96` (`d0495a48-7274-4af1-b44b-2212458bf8cb`).
  - **`cms-backend/src/main/java/com/cms/common/exception/AppException.java` (8 vị trí)**:
    - Line `1` (`39c2ebe5-27ac-4097-9aaa-1772245840c2`), Line `6` (`2b503b56-27e6-4b44-9e10-6035fd4c95ae`), Line `11` (`1645cfbd-2564-41ef-bc06-55c74a9387c0`), Line `25` (`cd77b661-52e7-40a0-be2c-276eebbfc12c`), Line `30` (`9388d877-d044-45de-a056-d13c1879de08`), Line `34` (`b863f054-21f8-44e9-be12-4d4c1b8df8e8`), Line `38` (`d4ad44ba-3362-46d6-8de0-1ae4cae6718b`), Line `42` (`dffc8a52-69dd-4fbc-8472-d100caa87b86`).
  - **`cms-backend/src/main/java/com/cms/service/booking/OrderServiceImpl.java` (10 vị trí)**:
    - Line `1` (`36b0f3f9-7ecb-4bf6-b632-68d0780528fa`), Line `42` (`5145bf47-f36e-4f39-bdb2-2fd1cbd09e8b`), Line `54` (`a276554c-8649-441c-ab27-5f55e33b72df`), Line `63` (`a2ea4387-7d45-4b6c-b3d6-cb7a81f15370`), Line `71` (`daf13fda-8fa6-452f-a64d-8a7a449f960b`), Line `81` (`2b2f1461-7f7e-473d-a780-776531653483`), Line `209` (`84d020f9-e5ba-4b1d-9ac1-bfec1eab3241`), Line `218` (`37fb45b3-4427-4d68-ac1c-9e1863fa43b5`), Line `231` (`f48d2530-5eea-44ff-b15a-8fd9c4c1e861`), Line `285` (`0ba1abaa-f8bd-454b-bc5b-de75e98d997f`).
  - **`cms-backend/src/main/java/com/cms/service/staff/EmployeeServiceImpl.java` (12 vị trí)**:
    - Line `1` (`0a086bdc-2802-442b-b763-62b5d412512b`), Line `27` (`6236b4a8-2561-4ce0-9109-25651ddb7770`), Line `38` (`8307e61a-24ea-4449-9347-349047967114`), Line `52` (`4afa4710-1523-4cac-9a98-965da19c9fb0`), Line `66` (`ae35dc83-e1d3-4c4f-a11d-7b850d61e62c`), Line `73` (`a4fef0ee-7b2e-4fc3-b8f0-062d24e18bd0`), Line `119` (`f00d639c-a632-4805-8ce4-ffab763cbeb8`), Line `168` (`50ecd5b2-7028-492c-90e0-793aad421f73`), Line `176` (`e307ffdc-82da-4a0a-8a1a-d70af80cb29c`), Line `184` (`43a12013-277d-4102-ad83-6c97833d1e81`), Line `192` (`ebbe239f-799a-429d-a932-ef968b874062`), Line `222` (`f8fef4f0-d654-4004-9118-fdcd07701fba`).
  - **`cms-backend/src/main/java/com/cms/controller/ReviewController.java` (4 vị trí)**:
    - Line `1` (`5f672535-88c3-43df-8857-3a1072f5f28f`), Line `19` (`fb5956c4-9d6a-4fcb-ad5e-3795517ae186`), Line `27` (`e849c547-3668-4b6a-bd30-798c255a69e1`), Line `43` (`8ac3a271-29a8-4e00-8ff2-9548f54ec655`).
  - **`cms-backend/src/main/java/com/cms/service/screening/ShowtimeServiceImpl.java` (12 vị trí)**:
    - Line `1` (`d85ce7b7-c81f-4600-92b9-5248cd4ba0ca`), Line `30` (`a71fe9bb-15c5-4535-ac95-a29ace39ad91`), Line `41` (`8595f0ed-b631-44f0-89e2-cf9d542b3799`), Line `62` (`6d8d4819-3f20-4124-a663-c4ae7acb139d`), Line `86` (`7bdf6c0b-0509-4b6e-99e3-0848229ccfd0`), Line `93` (`d478e923-4b63-4918-b972-cfa8b668e498`), Line `101` (`a15fe3db-0bb2-45e7-a12f-2781882200d9`), Line `109` (`b7b2fa0a-02b6-4881-82d3-ab850b4f6b47`), Line `117` (`360d21a8-40fc-44d4-bac8-bc9a22558d95`), Line `126` (`c3a83579-f1f3-4abb-b745-6bcde8215541`), Line `154` (`31e231f3-d4cf-49ca-a21e-90528310ee32`), Line `198` (`3684c8e2-8464-47ee-8a53-051a18e3a119`).

---

##### 🔸 Claim #16: Mục tiêu xử lý 500 request/giây cho API xem lịch chiếu — *Cần xem xét (`NEI`)*
- **Claim ID**: `0477485f-9c22-4dca-b5f2-1e5093dc06ee` | **Pipeline Result ID**: `3a3912a4-1f7d-40e1-b222-3ec246685424`
- **Claim Text**: *"Mục tiêu xử lý 500 request/giấy cho các API xem lịch chiếu."*
- **Loại (`claim_type`)**: `factual` | **Verdict**: `NEI` (`confidence: 0.5`) | **Requires Review**: `true` ⚠️
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng code cung cấp không đủ thông tin để xác nhận việc xử lý 500 request/giây cho các API xem lịch chiếu. Các file code chỉ đề cập đến các phương thức xử lý yêu cầu và chiến lược thanh toán, nhưng không có thông tin về khả năng xử lý số lượng yêu cầu cụ thể. Cần thêm thông tin về cấu hình và kiểm thử hệ thống để xác nhận tính năng này."
- **Danh sách bằng chứng Code**: `[]`

---

##### 🔹 Claim #17: Cấu hình CORS, CSRF (vô hiệu hóa cho Stateless API) và bộ lọc JWT
- **Claim ID**: `4c9c4d58-d45f-454c-9814-d5e5413ea376` | **Pipeline Result ID**: `64611998-e551-4f20-99cf-fdb3ec278043`
- **Evidence Pack ID**: `8b593f7a-91bf-465a-b4d4-4deb3722ae1c`
- **Claim Text**: *"Đã cấu hình CORS, CSRF (vô hiệu hóa cho Stateless API) và bộ lọc JWT cho mọi request."*
- **Loại (`claim_type`)**: `factual` | **Verdict**: `CONSISTENT` (`confidence: 0.95`) | **Stage**: `STRUCTURAL` -> `SEMANTIC` (`LLM_JUDGE`)
- **Lập luận của AI (`result.rationale`)**:
  > "Bằng chứng từ các file code cho thấy đã cấu hình CORS, CSRF và JWT. File SecurityConfig.java (f2) đã cấu hình CORS, CSRF và JWT. File JwtConfig.java (f3) chứa cấu hình JWT. Không tìm thấy code mâu thuẫn với khẳng định."
- **Danh sách bằng chứng Code (`2` items, `retrieval_score: 0.95`, `usage: "support"`)**:
  1. `bf769e28-1067-4ef1-b078-79f7e39b1a78`: `cms-backend/src/main/java/com/cms/config/SecurityConfig.java` (Line `122`)
  2. `b79dd402-d51f-4331-b915-c40f44f269ae`: `cms-backend/src/main/java/com/cms/config/JwtConfig.java` (Line `10`)

---

### 2.3. File [`important_highlights.json`](./important_highlights.json) — Khám phá Kiến trúc & 15 Tính năng Cốt lõi (`CORE_FEATURE`)

File này cung cấp **15 cụm tính năng quan trọng nhất** trong mã nguồn của sinh viên, được xếp hạng theo `importance_score` (thuật toán đồ thị trên Call/Reference Graph của AST).

#### A. Bảng Tổng hợp Toàn bộ 15 Cụm Tính năng Cốt lõi (`important_highlights.json`)

| # | `id` (`feature_key`) | Tiêu đề (`title`) | Điểm quan trọng (`importance_score`) | Các tầng kiến trúc (`layers`) | Số Files / Nodes (`member_paths` / `member_node_ids`) | Vị trí neo (`location.path` : `line`) | Các thành phần chính (`components`) |
| :-: | :--- | :--- | :---: | :--- | :---: | :--- | :--- |
| **1** | `feat_movie`<br/>(`movie`) | **Feature: Movie** | **`0.1873`** (18.73%) | `controller`, `entity`, `repository`, `service` | **7 files**<br/>**55 nodes** | `.../controller/MovieController.java:17` | `MovieController`, `MovieService`, `MovieServiceImpl`, `MovieDocument`, `Movie`, `MovieRepository`, `MovieSearchRepository` |
| **2** | `feat_employee`<br/>(`employee`) | **Feature: Employee** | **`0.1581`** (15.81%) | `controller`, `entity`, `repository`, `service` | **5 files**<br/>**47 nodes** | `.../controller/EmployeeController.java:21` | `EmployeeController`, `EmployeeService`, `EmployeeServiceImpl`, `Employee`, `EmployeeRepository` |
| **3** | `feat_customer`<br/>(`customer`) | **Feature: Customer** | **`0.1565`** (15.65%) | `controller`, `entity`, `repository`, `service` | **5 files**<br/>**42 nodes** | `.../controller/CustomerController.java:21` | `CustomerController`, `CustomerService`, `CustomerServiceImpl`, `Customer`, `CustomerRepository` |
| **4** | `feat_showtime`<br/>(`showtime`) | **Feature: Showtime** | **`0.1545`** (15.45%) | `controller`, `entity`, `repository`, `service` | **6 files**<br/>**51 nodes** | `.../controller/ShowtimeController.java:21` | `ShowtimeController`, `ShowtimeService`, `ShowtimeCleanupTask`, `ShowtimeServiceImpl`, `Showtime`, `ShowtimeRepository` |
| **5** | `feat_order`<br/>(`order`) | **Feature: Order** | **`0.1498`** (14.98%) | `controller`, `entity`, `repository`, `service` | **5 files**<br/>**45 nodes** | `.../controller/OrderController.java:20` | `OrderController`, `OrderService`, `OrderServiceImpl`, `Order`, `OrderRepository` |
| **6** | `feat_payment`<br/>(`payment`) | **Feature: Payment** | **`0.1456`** (14.56%) | `controller`, `entity`, `repository`, `service` | **8 files**<br/>**39 nodes** | `.../controller/PaymentController.java:26` | `PaymentController`, `PaymentStrategy`, `PaymentService`, `PaymentServiceImpl`, `Payment`, `PaymentHistory`, `PaymentHistoryRepository`, `PaymentRepository` |
| **7** | `feat_branch`<br/>(`branch`) | **Feature: Branch** | **`0.1382`** (13.82%) | `controller`, `entity`, `repository`, `service` | **5 files**<br/>**38 nodes** | `.../controller/BranchController.java:22` | `BranchController`, `BranchService`, `BranchServiceImpl`, `Branch`, `BranchRepository` |
| **8** | `feat_seat`<br/>(`seat`) | **Feature: Seat** | **`0.1340`** (13.40%) | `controller`, `entity`, `repository`, `service` | **6 files**<br/>**35 nodes** | `.../controller/SeatController.java:17` | `SeatController`, `SeatWebSocketController`, `SeatService`, `SeatServiceImpl`, `Seat`, `SeatRepository` |
| **9** | `feat_food`<br/>(`food`) | **Feature: Food** | **`0.1307`** (13.07%) | `controller`, `entity`, `repository`, `service` | **5 files**<br/>**34 nodes** | `.../controller/FoodDrinkController.java:17` | `FoodDrinkController`, `FoodDrinkService`, `FoodDrinkServiceImpl`, `FoodDrink`, `FoodDrinkRepository` |
| **10** | `feat_user`<br/>(`user`) | **Feature: User** | **`0.1297`** (12.97%) | `controller`, `infrastructure`, `service` | **5 files**<br/>**23 nodes** | `.../controller/UserController.java:15` | `UserController`, `UserService`, `UserPrincipalService`, `UserServiceImpl`, `UserPrincipal` |
| **11** | `feat_jwt`<br/>(`jwt`) | **Feature: Jwt** | **`0.1287`** (12.87%) | `infrastructure` | **4 files**<br/>**25 nodes** | `.../security/jwt/JwtTokenProvider.java:18` | `JwtTokenProvider`, `JwtTokenBlacklist`, `JwtAuthenticationFilter`, `JwtConfig` |
| **12** | `feat_screen`<br/>(`screen`) | **Feature: Screen** | **`0.1263`** (12.63%) | `controller`, `entity`, `repository`, `service` | **5 files**<br/>**29 nodes** | `.../controller/ScreenRoomController.java:15` | `ScreenRoomController`, `ScreenRoomService`, `ScreenRoomServiceImpl`, `ScreenRoom`, `ScreenRoomRepository` |
| **13** | `feat_work`<br/>(`work`) | **Feature: Work** | **`0.1185`** (11.85%) | `controller`, `entity`, `repository`, `service` | **5 files**<br/>**29 nodes** | `.../controller/WorkShiftController.java:21` | `WorkShiftController`, `WorkShiftService`, `WorkShiftServiceImpl`, `WorkShift`, `WorkShiftRepository` |
| **14** | `feat_merchandise`<br/>(`merchandise`) | **Feature: Merchandise** | **`0.1171`** (11.71%) | `controller`, `entity`, `repository`, `service` | **5 files**<br/>**29 nodes** | `.../controller/MerchandiseController.java:17` | `MerchandiseController`, `MerchandiseService`, `MerchandiseServiceImpl`, `Merchandise`, `MerchandiseRepository` |
| **15** | `feat_review`<br/>(`review`) | **Feature: Review** | **`0.1128`** (11.28%) | `controller`, `entity`, `repository`, `service` | **5 files**<br/>**24 nodes** | `.../controller/ReviewController.java:19` | `ReviewController`, `ReviewService`, `ReviewServiceImpl`, `Review`, `ReviewRepository` |

#### B. Danh sách Đầy đủ `member_paths` của cả 15 Cụm Tính năng (Hiển thị trong Feature Card / Tree View)

1. **`feat_movie`** (`description`: *"Tính năng 'Movie' bao gồm các tầng: controller, entity, repository, service (7 files, 55 methods/classes)."*):
   - `cms-backend/src/main/java/com/cms/controller/MovieController.java`
   - `cms-backend/src/main/java/com/cms/entity/movie/Movie.java`
   - `cms-backend/src/main/java/com/cms/entity/search/MovieDocument.java`
   - `cms-backend/src/main/java/com/cms/repository/movie/MovieRepository.java`
   - `cms-backend/src/main/java/com/cms/repository/search/MovieSearchRepository.java`
   - `cms-backend/src/main/java/com/cms/service/movie/MovieService.java`
   - `cms-backend/src/main/java/com/cms/service/movie/MovieServiceImpl.java`
2. **`feat_employee`** (`description`: *"Tính năng 'Employee' bao gồm các tầng: controller, entity, repository, service (5 files, 47 methods/classes)."*):
   - `cms-backend/src/main/java/com/cms/controller/EmployeeController.java`
   - `cms-backend/src/main/java/com/cms/entity/staff/Employee.java`
   - `cms-backend/src/main/java/com/cms/repository/staff/EmployeeRepository.java`
   - `cms-backend/src/main/java/com/cms/service/staff/EmployeeService.java`
   - `cms-backend/src/main/java/com/cms/service/staff/EmployeeServiceImpl.java`
3. **`feat_customer`** (`description`: *"Tính năng 'Customer' bao gồm các tầng: controller, entity, repository, service (5 files, 42 methods/classes)."*):
   - `cms-backend/src/main/java/com/cms/controller/CustomerController.java`
   - `cms-backend/src/main/java/com/cms/entity/customer/Customer.java`
   - `cms-backend/src/main/java/com/cms/repository/customer/CustomerRepository.java`
   - `cms-backend/src/main/java/com/cms/service/customer/CustomerService.java`
   - `cms-backend/src/main/java/com/cms/service/customer/CustomerServiceImpl.java`
4. **`feat_showtime`** (`description`: *"Tính năng 'Showtime' bao gồm các tầng: controller, entity, repository, service (6 files, 51 methods/classes)."*):
   - `cms-backend/src/main/java/com/cms/controller/ShowtimeController.java`
   - `cms-backend/src/main/java/com/cms/entity/screening/Showtime.java`
   - `cms-backend/src/main/java/com/cms/repository/screening/ShowtimeRepository.java`
   - `cms-backend/src/main/java/com/cms/service/screening/ShowtimeCleanupTask.java`
   - `cms-backend/src/main/java/com/cms/service/screening/ShowtimeService.java`
   - `cms-backend/src/main/java/com/cms/service/screening/ShowtimeServiceImpl.java`
5. **`feat_order`** (`description`: *"Tính năng 'Order' bao gồm các tầng: controller, entity, repository, service (5 files, 45 methods/classes)."*):
   - `cms-backend/src/main/java/com/cms/controller/OrderController.java`
   - `cms-backend/src/main/java/com/cms/entity/booking/Order.java`
   - `cms-backend/src/main/java/com/cms/repository/booking/OrderRepository.java`
   - `cms-backend/src/main/java/com/cms/service/booking/OrderService.java`
   - `cms-backend/src/main/java/com/cms/service/booking/OrderServiceImpl.java`
6. **`feat_payment`** (`description`: *"Tính năng 'Payment' bao gồm các tầng: controller, entity, repository, service (8 files, 39 methods/classes)."*):
   - `cms-backend/src/main/java/com/cms/controller/PaymentController.java`
   - `cms-backend/src/main/java/com/cms/entity/booking/Payment.java`
   - `cms-backend/src/main/java/com/cms/entity/booking/PaymentHistory.java`
   - `cms-backend/src/main/java/com/cms/repository/booking/PaymentHistoryRepository.java`
   - `cms-backend/src/main/java/com/cms/repository/booking/PaymentRepository.java`
   - `cms-backend/src/main/java/com/cms/service/payment/PaymentService.java`
   - `cms-backend/src/main/java/com/cms/service/payment/PaymentServiceImpl.java`
   - `cms-backend/src/main/java/com/cms/service/payment/PaymentStrategy.java`
7. **`feat_branch`** (`description`: *"Tính năng 'Branch' bao gồm các tầng: controller, entity, repository, service (5 files, 38 methods/classes)."*):
   - `cms-backend/src/main/java/com/cms/controller/BranchController.java`
   - `cms-backend/src/main/java/com/cms/entity/cinema/Branch.java`
   - `cms-backend/src/main/java/com/cms/repository/cinema/BranchRepository.java`
   - `cms-backend/src/main/java/com/cms/service/cinema/BranchService.java`
   - `cms-backend/src/main/java/com/cms/service/cinema/BranchServiceImpl.java`
8. **`feat_seat`** (`description`: *"Tính năng 'Seat' bao gồm các tầng: controller, entity, repository, service (6 files, 35 methods/classes)."*):
   - `cms-backend/src/main/java/com/cms/controller/SeatController.java`
   - `cms-backend/src/main/java/com/cms/controller/SeatWebSocketController.java`
   - `cms-backend/src/main/java/com/cms/entity/cinema/Seat.java`
   - `cms-backend/src/main/java/com/cms/repository/cinema/SeatRepository.java`
   - `cms-backend/src/main/java/com/cms/service/cinema/SeatService.java`
   - `cms-backend/src/main/java/com/cms/service/cinema/SeatServiceImpl.java`
9. **`feat_food`** (`description`: *"Tính năng 'Food' bao gồm các tầng: controller, entity, repository, service (5 files, 34 methods/classes)."*):
   - `cms-backend/src/main/java/com/cms/controller/FoodDrinkController.java`
   - `cms-backend/src/main/java/com/cms/entity/products/FoodDrink.java`
   - `cms-backend/src/main/java/com/cms/repository/products/FoodDrinkRepository.java`
   - `cms-backend/src/main/java/com/cms/service/products/FoodDrinkService.java`
   - `cms-backend/src/main/java/com/cms/service/products/FoodDrinkServiceImpl.java`
10. **`feat_user`** (`description`: *"Tính năng 'User' bao gồm các tầng: controller, infrastructure, service (5 files, 23 methods/classes)."*):
    - `cms-backend/src/main/java/com/cms/controller/UserController.java`
    - `cms-backend/src/main/java/com/cms/security/UserPrincipal.java`
    - `cms-backend/src/main/java/com/cms/security/UserPrincipalService.java`
    - `cms-backend/src/main/java/com/cms/service/user/UserService.java`
    - `cms-backend/src/main/java/com/cms/service/user/UserServiceImpl.java`
11. **`feat_jwt`** (`description`: *"Tính năng 'Jwt' bao gồm các tầng: infrastructure (4 files, 25 methods/classes)."*):
    - `cms-backend/src/main/java/com/cms/config/JwtConfig.java`
    - `cms-backend/src/main/java/com/cms/security/jwt/JwtAuthenticationFilter.java`
    - `cms-backend/src/main/java/com/cms/security/jwt/JwtTokenBlacklist.java`
    - `cms-backend/src/main/java/com/cms/security/jwt/JwtTokenProvider.java`
12. **`feat_screen`** (`description`: *"Tính năng 'Screen' bao gồm các tầng: controller, entity, repository, service (5 files, 29 methods/classes)."*):
    - `cms-backend/src/main/java/com/cms/controller/ScreenRoomController.java`
    - `cms-backend/src/main/java/com/cms/entity/cinema/ScreenRoom.java`
    - `cms-backend/src/main/java/com/cms/repository/cinema/ScreenRoomRepository.java`
    - `cms-backend/src/main/java/com/cms/service/cinema/ScreenRoomService.java`
    - `cms-backend/src/main/java/com/cms/service/cinema/ScreenRoomServiceImpl.java`
13. **`feat_work`** (`description`: *"Tính năng 'Work' bao gồm các tầng: controller, entity, repository, service (5 files, 29 methods/classes)."*):
    - `cms-backend/src/main/java/com/cms/controller/WorkShiftController.java`
    - `cms-backend/src/main/java/com/cms/entity/staff/WorkShift.java`
    - `cms-backend/src/main/java/com/cms/repository/staff/WorkShiftRepository.java`
    - `cms-backend/src/main/java/com/cms/service/staff/WorkShiftService.java`
    - `cms-backend/src/main/java/com/cms/service/staff/WorkShiftServiceImpl.java`
14. **`feat_merchandise`** (`description`: *"Tính năng 'Merchandise' bao gồm các tầng: controller, entity, repository, service (5 files, 29 methods/classes)."*):
    - `cms-backend/src/main/java/com/cms/controller/MerchandiseController.java`
    - `cms-backend/src/main/java/com/cms/entity/products/Merchandise.java`
    - `cms-backend/src/main/java/com/cms/repository/products/MerchandiseRepository.java`
    - `cms-backend/src/main/java/com/cms/service/products/MerchandiseService.java`
    - `cms-backend/src/main/java/com/cms/service/products/MerchandiseServiceImpl.java`
15. **`feat_review`** (`description`: *"Tính năng 'Review' bao gồm các tầng: controller, entity, repository, service (5 files, 24 methods/classes)."*):
    - `cms-backend/src/main/java/com/cms/controller/ReviewController.java`
    - `cms-backend/src/main/java/com/cms/entity/movie/Review.java`
    - `cms-backend/src/main/java/com/cms/repository/movie/ReviewRepository.java`
    - `cms-backend/src/main/java/com/cms/service/movie/ReviewService.java`
    - `cms-backend/src/main/java/com/cms/service/movie/ReviewServiceImpl.java`

#### C. Cách hiển thị trên Frontend (UI Components)
- **Architectural Layer Matrix (Ma trận Tầng kiến trúc)**:
  - Render bảng 15 dòng (Features) x 5 cột (`controller`, `service`, `repository`, `entity`, `infrastructure`).
  - Các feature nghiệp vụ chuẩn (#1–#9, #12–#15) đều tích xanh đủ 4 tầng `controller` -> `service` -> `repository` -> `entity`, giúp giảng viên nhìn ngay kiến trúc phân tầng Clean/Layered Architecture của sinh viên.
  - Riêng `feat_user` (#10) phủ `controller`, `infrastructure`, `service`; và `feat_jwt` (#11) nằm thuần ở tầng `infrastructure`.
- **Liên kết đồng bộ với Đồ thị (`member_node_ids`)**:
  - Mỗi highlight chứa mảng `member_node_ids` (các SHA256 hash của code node). Khi click vào một card `Feature: Movie`, FE thêm tiền tố `"code_"` vào từng ID trong `member_node_ids` (hoặc lọc theo `cluster_id === "cluster_movie"`) để **zoom & highlight** cụm 55 nodes của tính năng Movie trên đồ thị `visual_graph.json`.

---

### 2.4. File [`mismatch_witnesses.json`](./mismatch_witnesses.json) — Panel Cảnh báo Mâu thuẫn Báo cáo - Code

#### A. Dữ liệu thực tế từ [`mismatch_witnesses.json`](./mismatch_witnesses.json)
```json
[]
```

#### B. Cách hiển thị trên Frontend (Empty State vs. Active Mismatch State)
1. **Khi `mismatch_witnesses` là mảng rỗng `[]` (Như trong phiên chạy thực tế này)**:
   - FE hiển thị **Banner Xác nhận Không có Mâu thuẫn (Zero Discrepancies Banner)** màu xanh lá:
     > ✅ **Không phát hiện mâu thuẫn giữa Báo cáo và Mã nguồn (`0` Mismatch Witnesses)**
     > Toàn bộ 13/17 khẳng định tìm thấy bằng chứng trong code đều nhất quán (`CONSISTENT`), không có khẳng định nào bị phát hiện làm sai lệch hoặc khai khống so với logic code thực tế.
2. **Khi có phần tử trong `mismatch_witnesses` (Trường hợp bài nộp có verdict `INCONSISTENT` hoặc `PARTIAL`)**:
   - Mỗi witness object (trích từ `export_pipeline3_results.py`) có cấu trúc:
     - `claim_id`, `claim_text`, `verdict`, `confidence`
     - `code_location`: Vị trí file/dòng code mâu thuẫn
     - `expected_behavior`: Hành vi mô tả trong báo cáo
     - `actual_behavior`: Hành vi thực tế trong source code
     - `rationale`: Giải thích mâu thuẫn của LLM Judge
   - FE hiển thị thẻ cảnh báo màu đỏ (`Red Alert Card`) so sánh song song **Báo cáo viết (`expected_behavior`)** vs. **Code thực tế (`actual_behavior`)** kèm nút nhảy tới `code_location`.

---

### 2.5. File [`visual_graph.json`](./visual_graph.json) — Đồ thị Tri thức Tương tác Code - Báo cáo (`React Flow` / `Cytoscape.js`)

Đây là dữ liệu trả về từ endpoint `GET /api/v1/submissions/{id}/pipelines/p3/graph`, dùng để dựng **Interactive Code-Claim Knowledge Graph** trên FE.

#### A. Chỉ số Tổng quan Đồ thị (`visual_graph.metrics`)
```json
{
  "run_id": "98b787c6-0818-4f29-9ff5-e32c527b9408",
  "submission_id": "2387a33f-cb2d-40ef-808b-291348cb17c9",
  "metrics": {
    "total_edges": 4858,
    "total_nodes": 1597,
    "consistency_score": 0.7647,
    "important_nodes_count": 564,
    "mismatched_edges_count": 0,
    "mismatched_nodes_count": 0
  },
  "mismatch_witnesses": []
}
```

#### B. Phân rã Toàn bộ `1,597` Nodes trong `visual_graph.nodes`

##### 1. Phân loại theo `type` (3 nhóm Node chính)
| `node.type` | Số lượng | Ý nghĩa & Cách Render trên Canvas (React Flow / Cytoscape) |
| :--- | :---: | :--- |
| **`claim_node`** | **17** | Đại diện cho 17 khẳng định trong báo cáo (`id: "claim_<claim_id>"`, `cluster_id: "claims_cluster"`, `cluster_name: "Report Claims"`).<br/>- `data.status === "consistent"` (**13 nodes**): Viền xanh lá (`#10B981`), `is_important: false`.<br/>- `data.status === "unsupported"` (**4 nodes** tương ứng với 4 claims `NEI`): Viền vàng cam (`#F59E0B`), `is_important: true` để thu hút sự chú ý của giảng viên. |
| **`cluster_group`** | **15** | Đại diện cho 15 cụm tính năng cốt lõi (`id: "group_<feature_key>"`, `data.kind: "FEATURE"`, `data.role: "feature_group"`). Dùng làm **Compound / Parent Node** hoặc tâm cụm trên đồ thị. |
| **`code_node`** | **1,565** | Đại diện cho các thực thể mã nguồn (`id: "code_<sha256>"`). Thuộc về các `cluster_<feature_key>` hoặc `boilerplate_cluster` (`"Boilerplate & Utilities"`). |

##### 2. Phân loại theo `data.kind` (8 loại thực thể) & `data.role` (9 vai trò kiến trúc)
- **Theo `data.kind` (`1,597` nodes)**:
  - `METHOD`: **571** nodes (Ví dụ: `.createReview() (method)`, `.getNowShowingAtBranch() (method)`).
  - `ENTITY`: **555** nodes (Các class/annotation/enum constants được tham chiếu như `GetMapping`, `CHECKED_IN`, `Builder`).
  - `CLASS`: **221** nodes (Ví dụ: `MovieController (class)`, `RedisConfig (class)`, `MomoStrategy (class)`).
  - `MODULE`: **216** nodes (Các file `.java` như `PaymentServiceImpl.java (module)`).
  - `CLAIM`: **17** nodes (`Claim: c1c118`, `Claim: 205d8d`, ...).
  - `FEATURE`: **15** nodes (`Feature: Movie`, `Feature: Employee`, ...).
  - `FUNCTION`: **1** node (`fromLabel() (function)` trong `ERType.java`).
  - `PACKAGE`: **1** node.
- **Theo `data.role` (`1,597` nodes)**:
  - `component`: **536** nodes
  - `service`: **377** nodes
  - `boilerplate`: **240** nodes (`importance_score: 0.1`, `cluster_id: "boilerplate_cluster"`)
  - `controller`: **173** nodes
  - `repository`: **114** nodes
  - `infrastructure`: **71** nodes
  - `entity`: **54** nodes
  - `claim`: **17** nodes
  - `feature_group`: **15** nodes

#### C. Phân rã Toàn bộ `4,858` Edges trong `visual_graph.edges`

##### 1. Phân loại theo `edge.relation` (10 loại quan hệ)
| `edge.relation` | Số lượng | Ý nghĩa & Kiểu đường vẽ (Edge Style) |
| :--- | :---: | :--- |
| **`references`** | **2,301** | Tham chiếu tới kiểu/biến/hằng số — Đường nét đứt mảnh màu xám nhạt. |
| **`imports`** | **1,017** | File/Module import — Đường mảnh (mặc định ẩn trên UI, chỉ bật khi chọn *"Show Imports"*). |
| **`calls`** | **597** | Lời gọi phương thức (`Method A` -> `Method B`) — Đường liền có mũi tên màu xanh dương. |
| **`declares`** | **571** | Class khai báo Method/Function — Đường liền mảnh nối từ Class tới Method. |
| **`contains`** | **222** | Module (`.java`) chứa Class — Đường phân cấp cấu trúc file. |
| **`case_of`** | **47** | Hằng số Enum thuộc về kiểu Enum (`ERType`, `EOrderStatus`, `ETicketStatus`). |
| **`inherits`** | **30** | Kế thừa class (`extends`). |
| **`implements`** | **30** | Thực thi interface (`implements`, ví dụ `PaymentServiceImpl` -> `PaymentService`). |
| **`depends_on`** | **30** | Phụ thuộc cấp cao giữa các cụm tính năng (`group_order` -> `group_payment`, v.v.). |
| **`verifies_against`** | **13** | **Cạnh nối Quan trọng nhất giữa Báo cáo và Code (`Claim Node` -> `Code Node`)** — Nhãn `label: "VERIFIED"`, vẽ đường dày nổi bật màu xanh ngọc (`#10B981`) có hiệu ứng chuyển động (animated dashed line). |

##### 2. Bảng Chi tiết Toàn bộ 13 Cạnh `verifies_against` (`Claim Node` -> `Code Node`) trên Đồ thị

| # | `edge.id` | Nguồn (`source` Claim Node) | Đích (`target` Code Node) | Nhãn Code Node Đích (`data.label`) | Vị trí File & Dòng (`data.location`) |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **1** | `edge_match_c1c1_code_1` | `claim_c1c11870-116f-4f49-bfd6-0d24097fdc0d` *(Claim #1)* | `code_113d9a53fb8fdafd717810bc3ecdb8f3838a1b184e10444f10cd85a9087e3ede` | `MembershipRepository (class)` | `.../repository/customer/MembershipRepository.java:9` |
| **2** | `edge_match_205d_code_4` | `claim_205d8d19-1736-4ce1-a19b-b35cd11b6d35` *(Claim #2)* | `code_4bda753069efb2a394207e28ee947eb3ce137e9e4330f1616fe2e61fcf1c6456` | `fromLabel() (function)` | `.../enums/ERType.java:19` |
| **3** | `edge_match_c239_code_4` | `claim_c239f03b-ac07-44d7-8ed6-47906d606f40` *(Claim #4)* | `code_4acb53a0c56b6f1cbd67189e0eae0b3de724beabff388ac4ab67bdfd024a0540` | `CmsApplication (class)` | `.../CmsApplication.java:11` |
| **4** | `edge_match_bc55_code_4` | `claim_bc55cc5a-2c54-4684-9727-942a7476f39a` *(Claim #5)* | `code_4460f383958103207555da5f918bc7f53b5aad3b8c2a3563c85264869830a88b` | `RedisConfig (class)` | `.../config/RedisConfig.java:19` |
| **5** | `edge_match_b973_code_1` | `claim_b9731258-cae8-4e95-a332-9a16c8575685` *(Claim #7)* | `code_113d9a53fb8fdafd717810bc3ecdb8f3838a1b184e10444f10cd85a9087e3ede` | `MembershipRepository (class)` | `.../repository/customer/MembershipRepository.java:9` |
| **6** | `edge_match_18b8_code_c` | `claim_18b8f68d-8c8c-4756-88f3-0c6d5fb42b78` *(Claim #8)* | `code_cf6848884f0b4b5d601aef34f75e95cd8d3aa43e4f48eb967849167baa27c83e` | `MovieRepository (class)` | `.../repository/movie/MovieRepository.java:12` |
| **7** | `edge_match_1b3e_code_e` | `claim_1b3edaf4-edd5-49bb-9975-f4ec9445873f` *(Claim #10)* | `code_e831f5cb09d45560ba64a46e8dcf6c170cc578ad11b0a23865c8a88b15c8af9f` | `SwaggerConfig (class)` | `.../config/SwaggerConfig.java:11` |
| **8** | `edge_match_cf70_code_1` | `claim_cf70314e-3502-4523-aee0-5119f5bd09b6` *(Claim #11)* | `code_113d9a53fb8fdafd717810bc3ecdb8f3838a1b184e10444f10cd85a9087e3ede` | `MembershipRepository (class)` | `.../repository/customer/MembershipRepository.java:9` |
| **9** | `edge_match_e5f9_code_8` | `claim_e5f96452-6035-4a5a-a7b8-17c6fbe491c4` *(Claim #12)* | `code_8c7e2305d3bb37da21c31565294466263e337eb6c75586cbf5185231dbc1e66d` | `ApiResponse (class)` | `.../common/response/ApiResponse.java:12` |
| **10** | `edge_match_8994_code_e` | `claim_8994ceef-4181-4717-a46e-094990037b6b` *(Claim #13)* | `code_e831f5cb09d45560ba64a46e8dcf6c170cc578ad11b0a23865c8a88b15c8af9f` | `SwaggerConfig (class)` | `.../config/SwaggerConfig.java:11` |
| **11** | `edge_match_cbae_code_6` | `claim_cbaeeecf-991d-48c7-9ad3-4846a36922a5` *(Claim #14)* | `code_6f9bb7bbd2d8d6c78f76558a97ad5f538b7f9d08828469f3e68bc42b8fe1494c` | `JwtTokenBlacklist (class)` | `.../security/jwt/JwtTokenBlacklist.java:14` |
| **12** | `edge_match_6249_code_8` | `claim_6249fe14-6465-47d0-86ad-e8d9a8c9801d` *(Claim #15)* | `code_8c4e739dc99b3ef758b1af571861d557c267f4d6a0250121d6229c114996404f` | `CatalogController (class)` | `.../controller/CatalogController.java:20` |
| **13** | `edge_match_4c9c_code_7` | `claim_4c9c4d58-d45f-454c-9814-d5e5413ea376` *(Claim #17)* | `code_743b74df9ddad2a8434f0f2d1764ab32f46251326b92cb1b7543dc474f580c93` | `SecurityConfig (class)` | `.../config/SecurityConfig.java:29` |

#### D. Khuyến nghị Tối ưu Hiệu năng Render Đồ thị trên FE (Best Practices cho `1,597` Nodes)
> [!TIP]
> Với **1,597 nodes** và **4,858 edges**, nếu render toàn bộ lên DOM cùng lúc sẽ gây giật lag và rối mắt. FE nên áp dụng **3 chế độ lọc thông minh (Progressive Disclosure)** dựa trên các cờ có sẵn trong `visual_graph.json`:
> 1. **Chế độ Mặc định — "Overview Mode (Claims + Feature Clusters + Important Classes)"**:
>    - Chỉ hiển thị `claim_node` (**17**), `cluster_group` (**15**), các `code_node` là đích của cạnh `verifies_against` (**9** classes/functions đại diện), và các `code_node` có `data.is_important === true && data.kind === "CLASS"`.
>    - Ẩn toàn bộ nodes có `data.cluster_id === "boilerplate_cluster"` (`240` boilerplate nodes + `536` component annotation/import entities).
> 2. **Chế độ "Focus on Claim" (Khi click vào 1 Claim)**:
>    - Hiển thị `claim_node` đang chọn, cạnh `verifies_against` nối tới `code_node` chính, và mở rộng (expand) các `code_node` lân cận bậc 1 (`calls`, `declares`, `implements`) hoặc toàn bộ các file nằm trong `evidence_items` của claim đó.
> 3. **Chế độ "Explore Feature Cluster" (Khi click vào 1 trong 15 `cluster_group`)**:
>    - Lọc các node có `data.cluster_id === "cluster_<feature_key>"` (ví dụ `cluster_movie` gồm 55 nodes) và vẽ sơ đồ phân tầng `Controller` -> `Service` -> `Repository` -> `Entity` bằng thuật toán `dagre` (`rankdir: 'LR'` hoặc `'TB'`).

---

### 2.6. File [`evidence_packs.json`](./evidence_packs.json) — Audit Trail & Gói Bằng chứng Mã nguồn

File này chứa **205 bản ghi** phẳng (tương ứng với 205 `evidence_items` của 13 khẳng định `CONSISTENT`), kết hợp thêm thông tin gói bằng chứng (`evidence_pack_id`) và thống kê độ phủ (`coverage`).

#### A. Bảng Tổng hợp Toàn bộ 13 Gói Bằng chứng (`evidence_pack_id`) trong [`evidence_packs.json`](./evidence_packs.json)

| # | `evidence_pack_id` | `claim_id` | `pipeline_result_id` | `coverage.stages` | `coverage.verification_stage` | `coverage.evidence_count` | `coverage.mismatch_count` | `source_type` |
| :-: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | `01fdac6e-67e2-4d05-bf80-801a48a8e1d4` | `c1c11870-116f-4f49-bfd6-0d24097fdc0d` *(Claim #1)* | `fd4df2e2-a28b-4acf-8c43-d3152ac9d078` | `["STRUCTURAL", "SEMANTIC"]` | `SEMANTIC` | **6** | `0` | `code_node` |
| **2** | `7c01a724-867e-4314-b3ca-8d7ca016db0d` | `205d8d19-1736-4ce1-a19b-b35cd11b6d35` *(Claim #2)* | `6091675a-a607-40b9-b0aa-4e613ad980dc` | `["STRUCTURAL", "SEMANTIC"]` | `SEMANTIC` | **6** | `0` | `code_node` |
| **3** | `589250c7-3edb-40bd-8094-2161183c70ef` | `c239f03b-ac07-44d7-8ed6-47906d606f40` *(Claim #4)* | `190a0f5e-cbfd-4a9f-bcfb-740b04bb7778` | `["STRUCTURAL", "SEMANTIC"]` | `SEMANTIC` | **6** | `0` | `code_node` |
| **4** | `9666a64a-c48d-48eb-bcfc-905d467518f6` | `bc55cc5a-2c54-4684-9727-942a7476f39a` *(Claim #5)* | `a8d5b6e7-8a37-478b-951a-259baf990d54` | `["STRUCTURAL", "SEMANTIC"]` | `SEMANTIC` | **57** | `0` | `code_node` |
| **5** | `eb588b89-e1ba-4b7a-b748-021c7c192f38` | `b9731258-cae8-4e95-a332-9a16c8575685` *(Claim #7)* | `dc078cd1-97fa-43a0-982f-cde7de87b852` | `["STRUCTURAL", "SEMANTIC"]` | `SEMANTIC` | **5** | `0` | `code_node` |
| **6** | `b5bd47a7-8766-411e-b804-b320d036a07a` | `18b8f68d-8c8c-4756-88f3-0c6d5fb42b78` *(Claim #8)* | `8d2d2ffa-38a8-413b-ac1d-68458aaddc24` | `["STRUCTURAL", "SEMANTIC"]` | `SEMANTIC` | **20** | `0` | `code_node` |
| **7** | `4aa1bdf7-e006-46d0-8df9-617ddd10555f` | `1b3edaf4-edd5-49bb-9975-f4ec9445873f` *(Claim #10)* | `3d97a08c-56d3-4226-a0b5-7561abc5fff3` | `["STRUCTURAL", "SEMANTIC"]` | `SEMANTIC` | **4** | `0` | `code_node` |
| **8** | `e8bae688-ba5d-47ce-9ec2-52c9fd64fb11` | `cf70314e-3502-4523-aee0-5119f5bd09b6` *(Claim #11)* | `67e83ff0-a5bb-4d10-af80-64c67069267a` | `["STRUCTURAL", "SEMANTIC"]` | `SEMANTIC` | **6** | `0` | `code_node` |
| **9** | `14898735-b255-461b-809f-c74a605e8314` | `e5f96452-6035-4a5a-a7b8-17c6fbe491c4` *(Claim #12)* | `eea32b41-54f8-42ce-9912-9e1b650bf7fb` | `["STRUCTURAL", "SEMANTIC"]` | `SEMANTIC` | **4** | `0` | `code_node` |
| **10** | `dc10931e-d442-4a00-88c1-42921e520f45` | `8994ceef-4181-4717-a46e-094990037b6b` *(Claim #13)* | `b4ae196f-f090-4ad4-8814-71272df112d2` | `["STRUCTURAL", "SEMANTIC"]` | `SEMANTIC` | **1** | `0` | `code_node` |
| **11** | `25ddb6be-f712-40f5-9e96-b97113bbd66e` | `cbaeeecf-991d-48c7-9ad3-4846a36922a5` *(Claim #14)* | `ad73cbe8-9f6e-4aa0-b997-6089dfc92614` | `["STRUCTURAL", "SEMANTIC"]` | `SEMANTIC` | **31** | `0` | `code_node` |
| **12** | `cf8d5836-b4cb-43bb-80af-da355210bebe` | `6249fe14-6465-47d0-86ad-e8d9a8c9801d` *(Claim #15)* | `a2a32268-2e50-435c-ad8c-4057ecd3a8f5` | `["STRUCTURAL", "SEMANTIC"]` | `SEMANTIC` | **57** | `0` | `code_node` |
| **13** | `8b593f7a-91bf-465a-b4d4-4deb3722ae1c` | `4c9c4d58-d45f-454c-9814-d5e5413ea376` *(Claim #17)* | `64611998-e551-4f20-99cf-fdb3ec278043` | `["STRUCTURAL", "SEMANTIC"]` | `SEMANTIC` | **2** | `0` | `code_node` |
| **Tổng** | **13 Evidence Packs** | **13 Consistent Claims** | — | — | — | **205 items** | **`0`** | — |

*(Lưu ý: 4 khẳng định có phán quyết `NEI` là Claim #3, #6, #9, #16 không có bằng chứng code phù hợp nên không sinh bản ghi trong `evidence_packs.json`).*

---

### 2.7. File [`output.json`](./output.json) — Payload Hợp nhất cho State Management

File [`output.json`](./output.json) đóng gói toàn bộ 6 thành phần dữ liệu trên vào một JSON object duy nhất:
```json
{
  "summary": { ... },
  "consistency_verdicts": [ /* 17 phần tử từ code_consistency_verdicts.json */ ],
  "important_highlights": [ /* 15 phần tử từ important_highlights.json */ ],
  "mismatch_witnesses": [ /* 0 phần tử từ mismatch_witnesses.json */ ],
  "visual_graph": { /* 1,597 nodes + 4,858 edges + metrics từ visual_graph.json */ },
  "evidence_packs": [ /* 205 phần tử từ evidence_packs.json */ ]
}
```
- **Cách dùng trên FE**:
  - Có thể load phần nhẹ trước (`summary`, `consistency_verdicts`, `important_highlights`, `mismatch_witnesses`) cho Tab **"Báo cáo Đối sánh & Kiến trúc"**, và lazy-load `visual_graph` (`GET /api/v1/submissions/{id}/pipelines/p3/graph`) khi người dùng chuyển sang Tab **"Đồ thị Tri thức Code - Báo cáo"**.

---

## 3. Sơ đồ Kiến trúc Giao diện (UI Layout & Data Flow) trên Frontend

```mermaid
flowchart TD
    subgraph API["Payload Pipeline 3 (output.json / REST API)"]
        S["summary.json<br/>(status: requires_review, 13/17 Consistent, 84.9s)"]
        V["code_consistency_verdicts.json<br/>(17 Claims + Rationales + 205 Code Locations)"]
        H["important_highlights.json<br/>(15 Core Features + Layers + Member Paths)"]
        M["mismatch_witnesses.json<br/>([] -> Zero Discrepancies)"]
        G["visual_graph.json<br/>(1,597 Nodes + 4,858 Edges, Score: 76.47%)"]
        E["evidence_packs.json<br/>(13 Evidence Packs, 205 Code Items)"]
    end

    subgraph UI["Màn hình Đánh giá Pipeline 3: Nhất quán Báo cáo & Mã nguồn"]
        Header["1. Run Status & KPI Header<br/>- Badge: Cần Xem xét (4 NEI Claims)<br/>- Consistency Score: 76.47% (13/17)<br/>- Zero Mismatch Verified Banner (0 Inconsistent)<br/>- 15 Core Features | 1,597 Graph Nodes"]
        
        subgraph Tabs["Chế độ Xem (3 Main Tabs)"]
            Tab1["Tab 1: Bảng Đối sánh Khẳng định vs. Code<br/>- Bộ lọc: Tất cả (17) | Nhất quán (13) | Cần duyệt NEI (4)<br/>- Cột: Claim Text, Loại, Verdict, Độ tin cậy, Số file code"]
            Tab2["Tab 2: Khám phá Kiến trúc & 15 Core Features<br/>- Ma trận 5 tầng (Controller, Service, Repo, Entity, Infra)<br/>- Xếp hạng PageRank Importance (Movie 18.73% -> Review 11.28%)"]
            Tab3["Tab 3: Đồ thị Tương tác Code - Báo cáo (React Flow)<br/>- 17 Claim Nodes nối 13 cạnh VERIFIED tới Code Nodes<br/>- Bộ lọc ẩn Boilerplate & nhóm theo 15 Feature Clusters"]
        end

        Drawer["Code Evidence & Source Viewer Drawer (Slide-over)<br/>- Hiển thị Lập luận AI (Rationale)<br/>- Lịch sử leo thang: STRUCTURAL -> SEMANTIC (LLM_JUDGE)<br/>- Accordion gom nhóm 205 vị trí code theo file .java<br/>- Monaco / Shiki Code Viewer highlight dòng start_line..end_line"]
    end

    S --> Header
    M --> Header
    V --> Tab1
    H --> Tab2
    G --> Tab3
    Tab1 -- "Click Claim Row" --> Drawer
    Tab2 -- "Click Feature Card" --> Tab3
    Tab3 -- "Click Claim/Code Node" --> Drawer
    E --> Drawer
```

---

## 4. Định nghĩa TypeScript Interfaces cho Frontend (`pipeline3.types.ts`)

FE có thể copy trực tiếp file khai báo kiểu dưới đây vào dự án React / Next.js (TypeScript):

```typescript
export type P3VerdictType = "CONSISTENT" | "INCONSISTENT" | "PARTIAL" | "NEI";
export type P3ClaimType = "factual" | "text" | "implementation" | string;
export type P3VerificationStage = "STRUCTURAL" | "SEMANTIC" | "LLM_JUDGE";
export type P3ArchitecturalLayer =
  | "controller"
  | "service"
  | "repository"
  | "entity"
  | "infrastructure";

export interface P3SummaryMetrics {
  total_claims: number;               // 17
  consistent_count: number;           // 13
  inconsistent_count: number;         // 0
  partial_count: number;              // 0
  nei_count: number;                  // 4
  requires_review_count: number;      // 4
  mismatches_found: number;           // 0
  important_highlights_count: number; // 15
}

export interface P3Summary {
  submission_id: string;
  pipeline_run_id: string;
  pipeline_type: "code_consistency";
  status: "succeeded" | "requires_review" | "failed" | "running";
  model_version: string;              // "qwen2.5:7b"
  prompt_version: string;             // "code-term-expansion-1+code-judge-2"
  started_at: string;
  finished_at: string;
  metrics: P3SummaryMetrics;
}

export interface P3CodeLocation {
  path?: string;
  start_line?: number;
  end_line?: number;
  claim_id?: string;
}

export interface P3CodeEvidenceItem {
  evidence_item_id: string;
  source_uri: string;
  location: P3CodeLocation;
  retrieval_score: number;
  usage: "support" | "oppose" | "context";
}

export interface P3MismatchWitness {
  claim_id?: string;
  claim_text?: string;
  verdict?: P3VerdictType;
  confidence?: number;
  code_location?: string | P3CodeLocation;
  expected_behavior?: string;
  actual_behavior?: string;
  rationale?: string;
}

export interface P3ConsistencyVerdict {
  pipeline_result_id: string;
  claim_id: string;
  claim_type: P3ClaimType;
  claim_text: string;
  verdict: P3VerdictType;
  confidence: number;
  status: string;
  reason_codes: string[];             // ["LLM_JUDGE_CONSISTENT"] | ["LLM_JUDGE_NEI"]
  escalation_history: P3VerificationStage[]; // ["STRUCTURAL", "SEMANTIC"]
  result: {
    rationale: string;
    requires_review: boolean;
    mismatch_witnesses: P3MismatchWitness[];
    verification_stage: P3VerificationStage;
  };
  db_stage: P3VerificationStage;      // "LLM_JUDGE"
  requires_review: boolean;
  evidence_items: P3CodeEvidenceItem[];
  mismatch_witnesses: P3MismatchWitness[];
}

export interface P3ImportantHighlight {
  id: string;                         // "feat_movie", "feat_employee", ...
  kind: "CORE_FEATURE" | string;
  title: string;                      // "Feature: Movie"
  layers: P3ArchitecturalLayer[];
  location: P3CodeLocation;
  severity: "INFO" | "WARNING" | "CRITICAL" | string;
  components: string[];
  description: string;
  feature_key: string;
  code_snippet: string | null;
  member_paths: string[];
  member_node_ids: string[];
  importance_score: number;
  related_claim_id: string | null;
}

export type P3GraphNodeType = "claim_node" | "cluster_group" | "code_node";
export type P3GraphNodeKind =
  | "CLAIM"
  | "FEATURE"
  | "CLASS"
  | "METHOD"
  | "MODULE"
  | "ENTITY"
  | "FUNCTION"
  | "PACKAGE";
export type P3GraphNodeRole =
  | "claim"
  | "feature_group"
  | "controller"
  | "service"
  | "repository"
  | "entity"
  | "infrastructure"
  | "component"
  | "boilerplate";

export interface P3GraphNode {
  id: string;
  type: P3GraphNodeType;
  data: {
    kind: P3GraphNodeKind;
    role: P3GraphNodeRole;
    label: string;
    status: "consistent" | "unsupported" | "inconsistent" | "neutral";
    snippet: string | null;
    location: P3CodeLocation;
    cluster_id: string;
    cluster_name: string;
    has_mismatch: boolean;
    is_important: boolean;
    importance_score: number;
  };
}

export type P3GraphEdgeRelation =
  | "verifies_against"
  | "calls"
  | "declares"
  | "contains"
  | "implements"
  | "inherits"
  | "depends_on"
  | "references"
  | "imports"
  | "case_of";

export interface P3GraphEdge {
  id: string;
  label: string;
  source: string;
  target: string;
  relation: P3GraphEdgeRelation;
  severity: string | null;
  is_mismatch: boolean;
  is_aggregated: boolean;
  discrepancy_details: string | null;
}

export interface P3VisualGraph {
  run_id: string;
  submission_id: string;
  metrics: {
    total_edges: number;              // 4858
    total_nodes: number;              // 1597
    consistency_score: number;        // 0.7647
    important_nodes_count: number;    // 564
    mismatched_edges_count: number;   // 0
    mismatched_nodes_count: number;   // 0
  };
  nodes: P3GraphNode[];
  edges: P3GraphEdge[];
  mismatch_witnesses: P3MismatchWitness[];
}

export interface P3EvidencePackRecord {
  evidence_pack_id: string;
  claim_id: string;
  coverage: {
    stages: P3VerificationStage[];
    evidence_count: number;
    mismatch_count: number;
    verification_stage: P3VerificationStage;
  };
  evidence_item_id: string;
  source_type: "code_node";
  source_uri: string;
  location: P3CodeLocation;
  retrieval_score: number;
  pipeline_result_id: string;
  usage: "support" | "oppose" | "context";
}

export interface Pipeline3OutputPayload {
  summary: P3Summary;
  consistency_verdicts: P3ConsistencyVerdict[];
  important_highlights: P3ImportantHighlight[];
  mismatch_witnesses: P3MismatchWitness[];
  visual_graph: P3VisualGraph;
  evidence_packs: P3EvidencePackRecord[];
}
```

