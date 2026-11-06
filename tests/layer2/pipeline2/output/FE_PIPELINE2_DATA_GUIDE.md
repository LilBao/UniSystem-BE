# Hướng Dẫn Sử Dụng Dữ Liệu Pipeline 2 (Citation Verification & Reference Resolution) Trên Frontend (FE)

Tài liệu này mô tả chi tiết kiến trúc hiển thị, cách ánh xạ (mapping) từng trường dữ liệu và cách vận dụng **toàn bộ dữ liệu thực tế** từ 6 file output của **Pipeline 2 (P2)** vào giao diện người dùng (Frontend - Giảng viên / Hội đồng chấm / Sinh viên).

---

## 1. Tổng Quan 6 File Dữ Liệu Đầu Ra Của Pipeline 2

| STT | Tên File | Nguồn dữ liệu (API / DB Table) | Vai trò trên Frontend (FE) |
| :-: | :--- | :--- | :--- |
| 1 | [`output.json`](./output.json) | Response trực tiếp từ `GET /api/v1/submissions/{id}/pipelines/p2/results` | Payload chính cho màn hình **Citation & Reference Audit Dashboard** (chứa `metrics`, danh sách 11 `references` rút gọn và 5 `citations` đã thẩm định). |
| 2 | [`summary.json`](./summary.json) | Tổng hợp từ bảng `pipeline_runs` (`pipeline='P2'`) | Hiển thị **Header Metadata**, **Model & Prompt Badge** (`citation-decomposition-1+citation-judge-2`), **KPI Cards** (Tổng số tài liệu, cặp trích dẫn, tỷ lệ Support / NEI / Refute, Escalations). |
| 3 | [`resolved_references.json`](./resolved_references.json) | `submission_references` LEFT JOIN `reference_documents` (11 bản ghi) | Hiển thị **Tab 1: Danh mục Tài liệu Tham khảo & Đối soát Nguồn (Reference Resolution Explorer)**, bao gồm metadata từ Crossref / OpenLibrary / Web URL, điểm khớp (`resolver_match_score`), và danh sách **Ứng viên đối soát (`resolver_candidates`)**. |
| 4 | [`citation_verdicts.json`](./citation_verdicts.json) | `pipeline_results` (`subject_type='claim'`) JOIN `claims` LEFT JOIN `citation_verdicts` (5 bản ghi) | Hiển thị **Tab 2: Bảng Thẩm Định Độ Chính Xác Trích Dẫn (Citation Verification Table)** với phán quyết (`SUPPORT`, `NEI`, `REFUTE`), độ tin cậy (`confidence`), `reason_codes`, `pair_accuracy_label` và cờ `requires_review`. |
| 5 | [`atomic_claims.json`](./atomic_claims.json) | Bóc tách từ `verification_detail.atomic_claims` & `atom_assessments` (5 bản ghi) | Hiển thị trong **Accordion / Drawer "Phân Rã Khẳng Định Nguyên Tử (Claim Decomposition)"** đối sánh câu gốc trong báo cáo với từng mệnh đề nguyên tử (`atom-1`) và lập luận của AI Judge. |
| 6 | [`evidence_packs.json`](./evidence_packs.json) | Bảng `evidence_packs` (5 gói) JOIN `evidence_items` (5 đoạn trích) | Hiển thị ở **Side Panel "Đoạn Trích Tài Liệu Đối Chứng (Reference Passage / Abstract Viewer)"** chứng minh tài liệu tham khảo có hỗ trợ (`supports_atoms`) hay mâu thuẫn (`contradicts_atoms`) với khẳng định của sinh viên. |

### Sơ Đồ Kiến Trúc Hiển Thị Trên Giao Diện (FE Layout Flow)

```mermaid
flowchart TD
    subgraph TopBar["1. Header & Pipeline Run Metadata (summary.json / output.json)"]
        A1["Submission: 2387a33f...17c9 | Run ID: c82cff1b...f795 | Trạng thái: requires_review"]
        A2["Model: qwen2.5:7b | Prompt: citation-decomposition-1+citation-judge-2 | Thời gian: 21.69s"]
        A3["Banner Cảnh báo: Có 1 trích dẫn ([8] Redis/RDBMS) ở trạng thái NEI (Confidence 50%) cần Giảng viên kiểm tra!"]
    end

    subgraph KPISection["2. Khu Vực Thống Kê Tổng Quan - KPI Cards (summary.json -> metrics)"]
        B1["Tài liệu tham khảo: 11/11 Resolved (100%) | 0 Ambiguous | 0 Not Found"]
        B2["Cặp trích dẫn thẩm định: 5 Pairs (5 Atomic Claims)"]
        B3["Kết quả thẩm định: 4 SUPPORT (80%) | 1 NEI (20%) | 0 REFUTE (0%)"]
        B4["Chiến lược truy xuất: 5 Abstract-Only Exits | 0 Full-Text Escalations | 1 Low-Confidence Escalation"]
    end

    subgraph MainTabs["3. Khu Vực Nội Dung Chính (2 Chế Độ Xem / Split View)"]
        subgraph View1["Chế độ 1: Quản Lý & Phân Giải Tài Liệu Tham Khảo (resolved_references.json)"]
            C1["Bảng 11 Tài liệu ([1] -> [11]) + Nguồn phân giải (Crossref / Open Library / Web URL Metadata)"]
            C2["Drawer Chi tiết Tài liệu: DOI, Canonical URL, Abstract, Điểm khớp (resolver_match_score)"]
            C3["Danh sách Ứng viên Crossref bị loại (resolver_candidates) do dưới ngưỡng điểm"]
        end

        subgraph View2["Chế độ 2: Thẩm Định Trích Dẫn Trong Bài Nộp (citation_verdicts.json + atomic_claims.json + evidence_packs.json)"]
            D1["Cột Trái: 5 Khẳng định có gắn trích dẫn ([1], [5], [6], [8], [10]) + Verdict Badge + Confidence"]
            D2["Cột Giữa: Sơ đồ Phân rã Atomic Claim (Claim gốc -> atom-1 -> Đánh giá của AI Judge)"]
            D3["Cột Phải: Gói Bằng chứng (evidence_packs.json) hiển thị Abstract / Passage từ tài liệu gốc"]
        end
    end

    TopBar --> KPISection --> MainTabs
    D1 -. "Click Marker [1]..[10]" .-> C2
    D2 -. "Đối chiếu supporting_evidence_ids" .-> D3
```

---

## 2. Chi Tiết Cách Sử Dụng Dữ Liệu Ở Từng Khu Vực Giao Diện FE

### 2.1. Khu Vực 1: Header, Run Metadata & Thẻ Thống Kê KPI (`summary.json` & `output.json`)

#### A. Bảng Ánh Xạ Metadata Lượt Chạy (`summary.json`)

| Trường dữ liệu (JSON Path) | Giá trị thực tế trong Output P2 | Component FE đề xuất | Quy tắc hiển thị (UI Logic) |
| :--- | :--- | :--- | :--- |
| `submission_id` | `"2387a33f-cb2d-40ef-808b-291348cb17c9"` | Breadcrumb / Copy Chip | Đồng bộ với Pipeline 1 & Pipeline 3 |
| `pipeline_run_id` | `"c82cff1b-b283-4a94-9e31-b9a969d7f795"` | Run ID Badge | Hiển thị trong Popover kỹ thuật |
| `pipeline` | `"P2"` | Pipeline Tag | Nhãn `"Pipeline 2: Thẩm định Trích dẫn"` |
| `status` | `"requires_review"` | Status Badge (Warning) | Màu cam (`#F59E0B`), nhãn `"Cần Giảng viên duyệt (1 trích dẫn NEI)"` |
| `attempt_no` | `1` | Attempt Badge | `"Lần chạy #1"` |
| `model_version` | `"qwen2.5:7b"` | AI Model Badge | Icon AI + `"qwen2.5:7b"` |
| `prompt_version` | `"citation-decomposition-1+citation-judge-2"` | Pipeline Stage Tooltip | Cho biết quy trình 2 bước: Phân rã mệnh đề (`v1`) + Thẩm định trích dẫn (`v2`) |
| `started_at` | `"2026-10-30 11:53:32.109308+00:00"` | Timestamp Text | `18:53:32 30/10/2026` (giờ VN) |
| `finished_at` | `"2026-10-30 11:53:53.795479+00:00"` | Duration Pill | Thời gian chạy: **21.69 giây** |
| `created_at` (`output.json`) | `"2026-10-30T11:53:32.109308Z"` | Timestamp ISO | Dùng để đồng bộ cache ở FE |

#### B. Bảng Ánh Xạ Bộ Chỉ Số Thống Kê (`metrics` trong `summary.json` & `output.json`)

| Nhóm KPI | Trường dữ liệu | Giá trị thực tế | Cách hiển thị trên FE |
| :--- | :--- | :---: | :--- |
| **1. Phân giải Danh mục Tài liệu (`reference_resolution`)** | `total_references` / `reference_resolution.total` | **`11`** | Tổng số tài liệu trong mục "TÀI LIỆU THAM KHẢO" (Trang 36). |
| | `reference_resolution.resolved` | **`11`** | Hiển thị Progress Bar xanh lá **`11/11 (100% Đã xác thực nguồn)`**. |
| | `reference_resolution.ambiguous` | **`0`** | Badge xám `0 Mơ hồ`. |
| | `reference_resolution.not_found` | **`0`** | Badge xám `0 Không tìm thấy (Tài liệu ma / Hallucinated Ref)`. |
| | `reference_resolution.retryable_error` | **`0`** | Badge xám `0 Lỗi mạng`. |
| **2. Thẩm định Cặp Trích dẫn (`Citation Verification`)** | `total_citation_pairs_verified` / `metrics.total_pairs` | **`5`** | Tổng số câu khẳng định có trích dẫn được thẩm định. |
| | `metrics.total_atomic_claims` | **`5`** | Tổng số mệnh đề nguyên tử (`atom-1`) được tách ra. |
| | `metrics.support` | **`4`** | Thẻ KPI xanh lá: **`4 được chứng minh (SUPPORT - 80%)`**. |
| | `metrics.nei` | **`1`** | Thẻ KPI vàng/cam: **`1 chưa đủ chứng cứ (NEI - 20%)`**. |
| | `metrics.refute` | **`0`** | Thẻ KPI đỏ: **`0 mâu thuẫn (REFUTE - 0%)`**. |
| | `metrics.succeeded` / `metrics.failed` | **`4`** / **`0`** | `4` hoàn tất tự động, `0` lỗi hệ thống. |
| | `metrics.requires_review` | **`1`** | Số trích dẫn cần Giảng viên kiểm tra lại (chính là trích dẫn `[8]`). |
| **3. Hiệu năng Truy xuất (`Retrieval & Escalation`)** | `metrics.abstract_only_exits` | **`5`** | `5/5` cặp trích dẫn được kết luận ngay ở tầng **Abstract** mà không cần tải toàn văn PDF. |
| | `metrics.full_text_escalations` | **`0`** | `0` lần phải leo thang lên tầng đọc Full-Text. |
| | `metrics.low_confidence_escalations` | **`1`** | `1` lần cảnh báo độ tin cậy thấp (`confidence = 0.5` ở trích dẫn `[8]`). |
| | `total_evidence_packs` | **`5`** | `5` gói bằng chứng đối chiếu tương ứng với 5 trích dẫn. |

---

### 2.2. Khu Vực 2: Bảng Phân Giải 11 Tài Liệu Tham Khảo (`resolved_references.json` & `output.json`)

#### A. Cách hiển thị trên FE
File `resolved_references.json` cung cấp bức tranh toàn diện nhất về **Multi-Tier Reference Resolver** (`resolver_version: "multi-tier-1"`). Hệ thống phân giải tài liệu qua 3 nguồn (Providers):
1. `crossref`: Tra cứu bài báo / chương sách khoa học lấy mã **DOI** (ví dụ `[5]`, `[10]`).
2. `open_library`: Tra cứu sách chuyên khảo kinh điển lấy mã **Open Library Work Key** (ví dụ `[1]`, `[2]`, `[3]`).
3. `web_url_metadata`: Tra cứu tài liệu kỹ thuật chính thức / đặc tả RFC qua tên miền uy tín (ví dụ `[4]`, `[6]`, `[7]`, `[8]`, `[9]`, `[11]`).

**Điểm đắt giá trên UI FE (`resolver_candidates`):**
- Khi một trích dẫn là sách hoặc tài liệu web (như `[1]` Sommerville hay `[4]` OWASP), tầng Crossref vẫn tìm thử các bài báo có tên gần giống nhưng điểm khớp (`match_score`) thấp hơn ngưỡng (`resolver_reason: "candidate_score_below_threshold"`), nên hệ thống tự động chuyển sang tầng `open_library` hoặc `web_url_metadata`.
- Trên FE, khi Giảng viên bấm vào một dòng tài liệu, **Drawer Chi tiết Tài liệu** sẽ hiển thị:
  1. Thông tin chính thức đã chốt (`title`, `authors`, `publication_year`, `canonical_url`, `doc_metadata.abstract`, `doc_metadata.resolver_match_score`).
  2. Vị trí xuất hiện trong báo cáo PDF: `ref_metadata.source_block_external_id` (ví dụ `"p36-b3"` -> **Trang 36, Khối thứ 3**).
  3. Accordion phụ **"Xem các ứng viên Crossref đã loại trừ (`resolver_candidates`)"** để minh bạch hóa lý do AI chọn nguồn.

#### B. Bảng Tổng Hợp Toàn Bộ 11 Tài Liệu Tham Khảo Đã Phân Giải

| Marker | `reference_id` | `document_id` | Vị trí PDF (`source_block`) | Trích dẫn gốc trong báo cáo (`raw_citation`) | Nguồn phân giải (`provider`) | Tiêu đề chuẩn hóa (`title`) & Năm (`publication_year`) | Tác giả (`authors`) | Định danh (`doi` / `openlibrary_key` / `domain`) & `canonical_url` | Điểm khớp (`resolver_match_score`) |
| :---: | :--- | :--- | :---: | :--- | :---: | :--- | :--- | :--- | :---: |
| **`[1]`** | `9dfdeb13-2fbd-44ce-b4c1-036bcd04040b` | `aa03f4ef-13f1-4ed7-bb62-489b133be0af` | `p36-b3` (Trang 36) | `Sommerville, I. (2016). Software Engineering (10th ed.). Pearson Education.` | `open_library` | **Software engineering** (`1982`) | `Ian Sommerville`, `Sommerville, Ian.` | Key: `/works/OL2960016W`<br>URL: https://openlibrary.org/works/OL2960016W | **`1.0`** (100%) |
| **`[2]`** | `16987c6d-f328-476b-bb35-336a81c3bb3b` | `6352a445-26bf-4155-8169-aa2ac20e247a` | `p36-b4` (Trang 36) | `Martin, R. C. (2008). Clean Code: A Handbook of Agile Software Craftsmanship. Prentice Hall.` | `open_library` | **Clean Code** (`2008`) | `Robert C. Martin` | Key: `/works/OL17618370W`<br>URL: https://openlibrary.org/works/OL17618370W | **`0.85`** (85%) |
| **`[3]`** | `867e3c45-e722-4d9b-8fbf-f528082edca7` | `84b57f2d-b8a2-48b0-9a4c-4be9d3b7cd8e` | `p36-b5` (Trang 36) | `Fowler, M. (2018). Refactoring: Improving the Design of Existing Code (2nd ed.). Addison-Wesley.` | `open_library` | **Refactoring** (`1999`) | `Martin Fowler` | Key: `/works/OL16551230W`<br>URL: https://openlibrary.org/works/OL16551230W | **`0.85`** (85%) |
| **`[4]`** | `dae1c85d-b5ad-4039-aa12-65880b78ed61` | `13898312-8d6d-4e83-8939-6b9430f9f022` | `p36-b6` (Trang 36) | `OWASP Foundation. (2021). OWASP Top Ten. https://owasp.org/www-project-top-ten/` | `web_url_metadata` (`is_specification: true`) | **OWASP Foundation** (`2021`) | `OWASP Foundation` | Domain: `owasp.org`<br>URL: https://owasp.org/www-project-top-ten/ | **`0.95`** (95%) |
| **`[5]`** | `dbb931e6-c0bb-45d9-8b47-e87e4d93683f` | `88a74b41-fcfd-4ffb-b300-18099d8d54cf` | `p36-b7` (Trang 36) | `Spring Framework Documentation. https://spring.io/projects/spring-boot` | `crossref` (`book-chapter`, score `57.86`) | **Spring Boot** (`2020`) | `Adam L. Davis` (`first`) | DOI: `10.1007/978-1-4842-6144-6_15`<br>URL: https://doi.org/10.1007/978-1-4842-6144-6_15 | **`0.8564`** (85.6%) |
| **`[6]`** | `128174bd-cc98-44c4-a585-f90fb1165f9c` | `8e6672b9-986f-4e5b-85eb-96807d44bb87` | `p36-b8` (Trang 36) | `React Documentation. https://react.dev/` | `web_url_metadata` (`is_specification: false`) | **React** (`null`) | `Meta / React Core Team` | Domain: `react.dev`<br>URL: https://react.dev/ | **`0.95`** (95%) |
| **`[7]`** | `478f1a22-a5fd-4b59-8530-6fe5117a35b3` | `f77cd1b3-f4cb-4de2-998c-95d5e1db066c` | `p36-b9` (Trang 36) | `Next.js Documentation. https://nextjs.org/docs` | `web_url_metadata` (`is_specification: false`) | **Next.js Docs** (`null`) | `Vercel` | Domain: `nextjs.org`<br>URL: https://nextjs.org/docs | **`0.95`** (95%) |
| **`[8]`** | `20bf2328-5d2b-489b-a164-0b19a236060b` | `28c85c95-8310-45a3-ac2d-fdd18f279ee8` | `p36-b10` (Trang 36) | `Redis Documentation. https://redis.io/docs/` | `web_url_metadata` (`is_specification: false`) | **Docs** (`null`) | `Redis Ltd.` | Domain: `redis.io`<br>URL: https://redis.io/docs/ | **`0.95`** (95%) |
| **`[9]`** | `18a98d4b-55a2-4028-953c-f203b0f18fba` | `47ff43bc-8cf8-493a-8a1b-7a3e78417878` | `p36-b11` (Trang 36) | `MySQL Documentation. https://dev.mysql.com/doc/` | `web_url_metadata` (`is_specification: false`) | **MySQL :: MySQL Documentation** (`null`) | `dev.mysql.com` | Domain: `dev.mysql.com`<br>URL: https://dev.mysql.com/doc/ | **`0.95`** (95%) |
| **`[10]`**| `ed53dad9-d0f5-4d23-9fb5-2e51832d7ae8` | `681522ca-a4b5-4b33-acd7-c16706a12730` | `p36-b12` (Trang 36) | `Docker Documentation. https://docs.docker.com/` | `crossref` (`book-chapter`, score `39.56`) | **Docker** (`2018`) | `Kinnary Jangla` (`first`) | DOI: `10.1007/978-1-4842-3936-0_2`<br>URL: https://doi.org/10.1007/978-1-4842-3936-0_2 | **`0.85`** (85%) |
| **`[11]`**| `ae2a7057-f95c-437d-966b-265cfe09dd14` | `e67c5cce-a779-4266-b046-63e563cf2ef7` | `p36-b13` (Trang 36) | `WebSocket Protocol – RFC 6455. https://datatracker.ietf.org/doc/html/rfc6455` | `web_url_metadata` (`is_specification: true`) | **RFC 6455 - The WebSocket Protocol** (`null`) | `Internet Engineering Task Force (IETF)` | Domain: `datatracker.ietf.org`<br>URL: https://datatracker.ietf.org/doc/html/rfc6455 | **`0.95`** (95%) |

#### C. Chi Tiết Tóm Tắt (`abstract`) & Các Ứng Viên Crossref (`resolver_candidates`) Của Từng Tài Liệu

1. **Tài liệu `[1]` (`Sommerville - Software Engineering`):**
   - **Abstract:** *"Sách chuyên khảo 'Software engineering' của tác giả Ian Sommerville, Sommerville, Ian., Ian Sommerville (xuất bản năm 1982), nguồn tài liệu chuẩn mực thuộc cơ sở dữ liệu Open Library."*
   - **Lý do chuyển sang Open Library (`resolver_reason`):** `"candidate_score_below_threshold"` (`raw_search_title`: `"Software Engineering"`).
   - **3 Ứng viên Crossref bị loại (`resolver_candidates`):**
     - `10.1109/tase38018.2016` — *"2016 10th International Symposium on Theoretical Aspects of Software Engineering (TASE)"* (2016, `proceedings`, `crossref_score: 27.60`, `match_score: 0.4209`).
     - `10.1049/sej.1994.0029` — *"Software Engineering: Principles and Practice"* (1994, Ian Sommerville, `journal-article`, `crossref_score: 27.65`, `match_score: 0.2764`).
     - `10.1023/a:1018901230131` — *"Systems engineering for software engineers"* (1998, Ian Sommerville, `journal-article`, `crossref_score: 27.59`, `match_score: 0.2635`).

2. **Tài liệu `[2]` (`Robert C. Martin - Clean Code`):**
   - **Abstract:** *"Sách chuyên khảo 'Clean Code' của tác giả Robert C. Martin (xuất bản năm 2008), nguồn tài liệu chuẩn mực thuộc cơ sở dữ liệu Open Library."*
   - **3 Ứng viên Crossref bị loại (`resolver_candidates`):**
     - `10.1108/03684920910973252` — *"Clean Code: A Handbook of Agile Software Craftsmanship"* (2009, `journal-article`, `crossref_score: 56.32`, `match_score: 0.8059`).
     - `10.1093/itnow/bwp019` — *"Clean Code: A Handbook of Agile Software Craftmanship * The Mechanical Mind in History * The IT Value Stack: A Boardroom Guide to IT Leadership"* (2009, E. Pimenidis, P. Hill, J. Poxon, `crossref_score: 31.94`, `match_score: 0.2391`).
     - `10.1145/1394127.1394143` — *"Review of 'The Definitive Guide to the Xen Hypervisor'..."* (2008, Harry J. Foxwell, `crossref_score: 33.78`, `match_score: 0.2357`).

3. **Tài liệu `[3]` (`Martin Fowler - Refactoring`):**
   - **Abstract:** *"Sách chuyên khảo 'Refactoring' của tác giả Martin Fowler (xuất bản năm 1999), nguồn tài liệu chuẩn mực thuộc cơ sở dữ liệu Open Library."*
   - **3 Ứng viên Crossref bị loại (`resolver_candidates`):**
     - `10.1007/3-540-45672-4_31` — *"Refactoring: Improving the Design of Existing Code"* (2002, Martin Fowler, `book-chapter`, `crossref_score: 45.61`, `match_score: 0.7963`).
     - `10.1109/concapan.2017.8278488` — *"Refactoring improving the design of existing code"* (2017, Mauricio A. Saca - Universidad Don Bosco, El Salvador, `proceedings-article`, `crossref_score: 41.66`, `match_score: 0.7963`).
     - `10.1145/1160434.1160453` — *"Review of 'Refactoring Databases: Evolutionary Database Design by Scott Ambler and Pramodkumar Sadalage'..."* (2006, Vladan Jovanovic, `crossref_score: 40.88`, `match_score: 0.1218`).

4. **Tài liệu `[4]` (`OWASP Top Ten`):**
   - **Abstract:** *"Tài liệu chính thức 'OWASP Foundation' tại nguồn owasp.org phục vụ tham khảo kỹ thuật trong đồ án."*
   - **3 Ứng viên Crossref bị loại (`resolver_candidates`):**
     - `10.1201/9781003726692-8` — *"OWASP LLM Top Ten"* (2026, Paul Zenker, `book-chapter`, `crossref_score: 85.82`, `match_score: 0.5136`).
     - `10.7717/peerj-cs.2821/table-10` — *"Table A1: OWASP top 10:2021 list (OWASP, 2021)."* (`component`, `crossref_score: 91.73`, `match_score: 0.4243`).
     - `10.48009/1_iis_2026_147` — *"AUDITING WEB APPLICATION VULNERABILITIES USING THE OPEN WORLDWIDE APPLICATION SECURITY PROJECT (OWASP) TOP TEN"* (2026, `journal-article`, `crossref_score: 84.96`, `match_score: 0.1476`).

5. **Tài liệu `[5]` (`Spring Boot`):**
   - **Abstract:** *"Spring Boot enables developer productivity by removing the need for tons of boilerplate associated with building a Spring application. It uses conventions and “starter” dependencies, in addition to plain old Spring features like annotation scanning, to greatly simplify developing applications."*
   - **Ứng viên Crossref:** Khớp trực tiếp trên Crossref (`10.1007/978-1-4842-6144-6_15`), không có danh sách loại trừ.

6. **Tài liệu `[6]` (`React Documentation`):**
   - **Abstract:** *"React is the library for web and native user interfaces. Build user interfaces out of individual pieces called components written in JavaScript. React is designed to let you seamlessly combine components written by independent people, teams, and organizations."*
   - **3 Ứng viên Crossref bị loại (`resolver_candidates`):**
     - `10.1007/978-1-4842-8294-6_9` — *"React Back"* (2022, Hari Narayn, `book-chapter`, `crossref_score: 34.51`, `match_score: 0.4711`).
     - `10.1007/978-1-4842-8294-6_4` — *"Think React"* (2022, Hari Narayn, `book-chapter`, `crossref_score: 34.50`, `match_score: 0.4696`).
     - `10.1007/978-1-4842-8294-6_6` — *"React to Bugs"* (2022, Hari Narayn, `book-chapter`, `crossref_score: 34.36`, `match_score: 0.35`).

7. **Tài liệu `[7]` (`Next.js Documentation`):**
   - **Abstract:** *"Welcome to the Next.js Documentation."*
   - **3 Ứng viên Crossref bị loại (`resolver_candidates`):**
     - `10.1007/978-1-4842-9328-7_11` — *"Prioritize Documentation Requests"* (2023, Alejandra Quetzalli, `book-chapter`, `crossref_score: 26.33`, `match_score: 0.3614`).
     - `10.1007/978-1-4842-9328-7_9` — *"Managing OSS Docs Contributions"* (2023, Alejandra Quetzalli, `book-chapter`, `crossref_score: 26.94`, `match_score: 0.2757`).
     - `10.1007/978-1-4842-9328-7_7` — *"Integrating Docs into CI/CD Pipelines"* (2023, Alejandra Quetzalli, `book-chapter`, `crossref_score: 26.36`, `match_score: 0.1933`).

8. **Tài liệu `[8]` (`Redis Documentation`):**
   - **Abstract:** *"Tài liệu chính thức 'Docs' tại nguồn redis.io phục vụ tham khảo kỹ thuật trong đồ án."*
   - **1 Ứng viên Crossref bị loại (`resolver_candidates`):**
     - `10.21747/21833958/red17a8` — *"https://ojs.letras.up.pt/index.php/re/article/view/15582"* (2025, Isabelle Simões Marques, ORCID `0000-0002-3155-3762`, `journal-article`, `crossref_score: 42.97`, `match_score: 0.1114`).

9. **Tài liệu `[9]` (`MySQL Documentation`):**
   - **Abstract:** *"Tài liệu chính thức 'MySQL :: MySQL Documentation' tại nguồn dev.mysql.com phục vụ tham khảo kỹ thuật trong đồ án."*
   - **3 Ứng viên Crossref bị loại (`resolver_candidates`):**
     - `10.46430/phpt0025` — *"Introdução ao MySQL com R"* (2021, Jeff Blackadar, `journal-article`, `crossref_score: 40.16`, `match_score: 0.4082`).
     - `10.1007/978-1-4302-0048-2_4` — *"MySQL System Architecture"* (`book-chapter`, `crossref_score: 40.76`, `match_score: 0.3373`).
     - `10.22533/at.ed.8042225072` — *"PERSISTÊNCIA DE DADOS NO MYSQL COM ARDUINO..."* (2022, Alexandre Aprato Ferreira da Costa, `book-chapter`, `crossref_score: 40.95`, `match_score: 0.2026`).

10. **Tài liệu `[10]` (`Docker`):**
    - **Abstract:** *"In the last chapter, you saw what containers are and the differences between them and virtual machines (VMs). You also read about some of the advantages of containers and the challenges of using them."*
    - **Ứng viên Crossref:** Khớp trực tiếp trên Crossref (`10.1007/978-1-4842-3936-0_2`).

11. **Tài liệu `[11]` (`RFC 6455 - The WebSocket Protocol`):**
    - **Abstract:** *"The WebSocket Protocol (RFC 6455, )"*
    - **3 Ứng viên Crossref bị loại (`resolver_candidates`):**
      - `10.17487/rfc7760` — *"Statement of Work for Extensions to the IETF Datatracker for Author Statistics"* (2016, R. Housley, `report`, `crossref_score: 37.06`, `match_score: 0.2260`).
      - `10.17487/rfc6175` — *"Requirements to Extend the Datatracker for IETF Working Group Chairs and Authors"* (2011, E. Juskevicius, `report`, `crossref_score: 36.68`, `match_score: 0.2128`).
      - `10.17487/rfc6293` — *"Requirements for Internet-Draft Tracking by the IETF Community in the Datatracker"* (2011, P. Hoffman, `report`, `crossref_score: 36.69`, `match_score: 0.2086`).

---

### 2.3. Khu Vực 3: Chi Tiết Thẩm Định 5 Cặp Trích Dẫn, Atomic Claims & Evidence Packs (`citation_verdicts.json`, `atomic_claims.json`, `evidence_packs.json`)

#### A. Cách kết nối 3 file trên FE
Mỗi câu khẳng định trong báo cáo có gắn trích dẫn (`claim_id`) là chìa khóa (Primary Key) liên kết cả 3 file:
1. **`citation_verdicts.json`:** Cung cấp kết quả tổng thể của cặp `(claim_id, citation_marker)`: `verdict` (`SUPPORT` / `NEI`), `confidence`, `reason_codes`, `claim_type`, `pair_accuracy_label` (`true` / `null`) và `cv_requires_review`.
2. **`atomic_claims.json`:** Hiển thị cách AI tách `claim_text` thành các mệnh đề nguyên tử `atomic_claims` (`atom-1`) và kết quả chấm từng mệnh đề `atom_assessments` (kèm `supporting_evidence_ids` và `contradicting_evidence_ids`).
3. **`evidence_packs.json`:** Cung cấp gói bằng chứng (`pack_id`) gắn với `claim_id` đó, chứa đoạn văn bản thực tế (`text_snapshot`) lấy từ tài liệu tham khảo để Giảng viên đọc đối chiếu ngay trên màn hình.

#### B. Bảng Ma Trận Tổng Hợp 5 Cặp Trích Dẫn Đã Thẩm Định

| # | Marker | `claim_id` | `pipeline_result_id` | Loại (`claim_type`) | Khẳng định gốc trong Báo cáo (`claim_text`) | Phán quyết (`verdict`) | Độ tin cậy (`confidence`) | Mã lý do (`reason_codes`) | Giai đoạn (`verification_stage`) | Nhãn chính xác (`pair_accuracy_label`) | Cần GV duyệt (`requires_review`) |
| :-: | :---: | :--- | :--- | :---: | :--- | :---: | :---: | :--- | :---: | :---: | :---: |
| 1 | **`[1]`** | `205d8d19-1736-4ce1-a19b-b35cd11b6d35` | `bcdfaf01-8fd3-4379-8724-1031380956a2` | `factual` | *"Làm cơ sở cho các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai."* | **`SUPPORT`** 🟢 | `0.9` (90%) | `["CITATION_SUPPORTED"]` | `ABSTRACT` | `true` | `false` |
| 2 | **`[8]`** | `bc55cc5a-2c54-4684-9727-942a7476f39a` | `a719cb1e-843f-4a7f-8661-cef039a5e18d` | `text` | *"Database: RDBMS (ACID) + Cache (Redis)."* | **`NEI`** ⚠️ | **`0.5` (50%)** | `["CITATION_INSUFFICIENT_EVIDENCE", "LOW_CONFIDENCE"]` | `ABSTRACT` | `null` | **`true` (!)** |
| 3 | **`[5]`** | `c239f03b-ac07-44d7-8ed6-47906d606f40` | `2ccbe936-6f45-4e2f-88d4-b143e2603103` | `text` | *"Backend: RESTful API, Spring boot, xǔ lý nghiệp vụ và concurrency."* | **`SUPPORT`** 🟢 | `0.9` (90%) | `["CITATION_SUPPORTED"]` | `ABSTRACT` | `true` | `false` |
| 4 | **`[10]`**| `c4b5e1e1-0c5f-470a-8b77-ddad60634eb2` | `f52ac982-bfa7-441d-bd7e-da02ff75b007` | `implementation`| *"• Horizontal Scaling (Docker/K8s)."* | **`SUPPORT`** 🟢 | `0.9` (90%) | `["CITATION_SUPPORTED"]` | `ABSTRACT` | `true` | `false` |
| 5 | **`[6]`** | `eb05ec52-3400-4cf5-ad7c-a561b0033c50` | `8e21b498-285c-47ec-addf-6d1d7d6cc5cd` | `text` | *"Frontend: React.js / Next.js (TypeScript), SPA, Responsive UI."* | **`SUPPORT`** 🟢 | `0.9` (90%) | `["CITATION_SUPPORTED"]` | `ABSTRACT` | `true` | `false` |

---

#### C. Chi Tiết Từng Cặp Trích Dẫn (Kết Hợp `citation_verdicts.json` + `atomic_claims.json` + `evidence_packs.json`)

##### 🔹 Cặp Thẩm Định #1: Trích dẫn `[1]` (Sommerville — Software Engineering)
- **Định danh liên kết:**
  - `claim_id`: `205d8d19-1736-4ce1-a19b-b35cd11b6d35` (`is_atomic: false`, `claim_type: "factual"`)
  - `pipeline_result_id`: `bcdfaf01-8fd3-4379-8724-1031380956a2`
  - `submission_reference_id`: `9dfdeb13-2fbd-44ce-b4c1-036bcd04040b` (`marker: "[1]"`)
  - `reference_document_id`: `aa03f4ef-13f1-4ed7-bb62-489b133be0af`
- **Câu gốc trong báo cáo (`claim_text`):**
  > *"Làm cơ sở cho các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai."*
- **Phân rã Atomic Claim (`atomic_claims` & `atom_assessments`):**
  - `atom_id`: `"atom-1"` | `qualifiers`: `{}`
  - `text_content`: `"Làm cơ sở cho các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai."`
  - `verdict`: **`SUPPORT`** (`confidence: 0.9`)
  - `supporting_evidence_ids`: `["aa03f4ef-13f1-4ed7-bb62-489b133be0af"]` | `contradicting_evidence_ids`: `[]`
  - **Giải trình AI (`rationale`):** *"Sách chuyên khảo 'Software engineering' của Ian Sommerville (1982) đề cập đến việc sử dụng các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai như là một cơ sở cho quá trình phát triển phần mềm."*
- **Gói Bằng Chứng Đối Chiếu (`evidence_packs.json`):**
  - `pack_id`: `be76921c-45f4-4cf7-855b-56faf98dc22c` (`created_by`: `"pipeline-p2"`, `created_at`: `"2026-10-30 11:53:07.300044+00:00"`)
  - `coverage`: `citation_marker: "[1]"`, `atomic_claim_count: 1`, `verification_stage: "ABSTRACT"`, `used_evidence_count: 1`, `available_evidence_count: 1`
  - **Mảnh bằng chứng (`evidence_items[0]`):**
    - `item_id`: `7d0bdc27-a29f-4028-92b2-94aff66c1a0e` | `source_type`: `"other"` | `source_id`: `aa03f4ef-13f1-4ed7-bb62-489b133be0af`
    - `location`: `{"field": "abstract", "original_source_type": "reference_abstract"}` | `provenance`: `"parsed"` | `access_status`: `"abstract"`
    - `supports_atoms`: `["atom-1"]` | `contradicts_atoms`: `[]`
    - `text_snapshot`: *"Sách chuyên khảo 'Software engineering' của tác giả Ian Sommerville, Sommerville, Ian., Ian Sommerville (xuất bản năm 1982), nguồn tài liệu chuẩn mực thuộc cơ sở dữ liệu Open Library."*

---

##### 🔹 Cặp Thẩm Định #2: Trích dẫn `[8]` (Redis Documentation) — ⚠️ CẦN GIẢNG VIÊN XEM LẠI (`NEI`)
- **Định danh liên kết:**
  - `claim_id`: `bc55cc5a-2c54-4684-9727-942a7476f39a` (`is_atomic: false`, `claim_type: "text"`)
  - `pipeline_result_id`: `a719cb1e-843f-4a7f-8661-cef039a5e18d`
  - `submission_reference_id`: `20bf2328-5d2b-489b-a164-0b19a236060b` (`marker: "[8]"`)
  - `reference_document_id`: `28c85c95-8310-45a3-ac2d-fdd18f279ee8`
- **Câu gốc trong báo cáo (`claim_text`):**
  > *"Database: RDBMS (ACID) + Cache (Redis)."*
- **Phân rã Atomic Claim (`atomic_claims` & `atom_assessments`):**
  - `atom_id`: `"atom-1"` | `qualifiers`: `{}`
  - `text_content`: `"Database uses RDBMS with ACID properties."`
  - `verdict`: **`NEI` (Not Enough Information)** | `confidence`: **`0.5`**
  - `reason_codes`: `["CITATION_INSUFFICIENT_EVIDENCE", "LOW_CONFIDENCE"]`
  - `requires_review`: **`true`** | `pair_accuracy_label`: `null`
  - `supporting_evidence_ids`: `[]` | `contradicting_evidence_ids`: `[]`
  - **Giải trình AI (`rationale`):** *"Tài liệu cung cấp thông tin về nguồn tài liệu chính thức tại redis.io nhưng không đề cập đến việc sử dụng RDBMS hoặc tính chất ACID."*
  > 💡 **Ý nghĩa hiển thị trên FE:** Đây là phát hiện rất thông minh của Pipeline 2! Sinh viên viết câu *"Database: RDBMS (ACID) + Cache (Redis)"* nhưng chỉ gắn trích dẫn `[8]` (Redis Docs) mà quên gắn kèm trích dẫn `[9]` (MySQL Docs) cho vế `RDBMS (ACID)`. Vì tài liệu Redis không chứng minh cho vế `RDBMS (ACID)`, AI đánh dấu `NEI` và bật cờ `requires_review: true` để Giảng viên nhắc sinh viên bổ sung trích dẫn `[9]`.
- **Gói Bằng Chứng Đối Chiếu (`evidence_packs.json`):**
  - `pack_id`: `dbf084e1-13dd-49f5-a666-9d5d79df4dfb`
  - `coverage`: `citation_marker: "[8]"`, `atomic_claim_count: 1`, `verification_stage: "ABSTRACT"`, `used_evidence_count: 1`, `available_evidence_count: 1`
  - **Mảnh bằng chứng (`evidence_items[0]`):**
    - `item_id`: `39e761b1-4fa6-4de3-a566-bc1d4358a552` | `source_type`: `"other"` | `source_id`: `28c85c95-8310-45a3-ac2d-fdd18f279ee8`
    - `location`: `{"field": "abstract", "original_source_type": "reference_abstract"}` | `provenance`: `"parsed"` | `access_status`: `"abstract"`
    - `supports_atoms`: `[]` | `contradicts_atoms`: `[]`
    - `text_snapshot`: *"Tài liệu chính thức 'Docs' tại nguồn redis.io phục vụ tham khảo kỹ thuật trong đồ án."*

---

##### 🔹 Cặp Thẩm Định #3: Trích dẫn `[5]` (Spring Boot Documentation)
- **Định danh liên kết:**
  - `claim_id`: `c239f03b-ac07-44d7-8ed6-47906d606f40` (`is_atomic: false`, `claim_type: "text"`)
  - `pipeline_result_id`: `2ccbe936-6f45-4e2f-88d4-b143e2603103`
  - `submission_reference_id`: `dbb931e6-c0bb-45d9-8b47-e87e4d93683f` (`marker: "[5]"`)
  - `reference_document_id`: `88a74b41-fcfd-4ffb-b300-18099d8d54cf`
- **Câu gốc trong báo cáo (`claim_text`):**
  > *"Backend: RESTful API, Spring boot, xǔ lý nghiệp vụ và concurrency."*
- **Phân rã Atomic Claim (`atomic_claims` & `atom_assessments`):**
  - `atom_id`: `"atom-1"` | `qualifiers`: `{}`
  - `text_content`: `"Backend implemented using RESTful API and Spring boot framework."`
  - `verdict`: **`SUPPORT`** (`confidence: 0.9`)
  - `supporting_evidence_ids`: `["a8d23c49-984c-49c6-a6c1-cca5b0a1fa4c"]` | `contradicting_evidence_ids`: `[]`
  - **Giải trình AI (`rationale`):** *"Spring Boot được mô tả là tạo điều kiện cho việc tạo ra các ứng dụng Spring dựa trên sản phẩm độc lập với Tomcat được tích hợp sẵn, tự cấu hình và có các điểm kết nối API REST mạnh mẽ. Điều này hỗ trợ tuyên bố rằng backend được triển khai sử dụng RESTful API và Spring Boot."*
- **Gói Bằng Chứng Đối Chiếu (`evidence_packs.json`):**
  - `pack_id`: `8755b667-1b30-4160-80a0-d1277848684e`
  - `coverage`: `citation_marker: "[5]"`, `atomic_claim_count: 1`, `verification_stage: "ABSTRACT"`, `used_evidence_count: 1`, `available_evidence_count: 1`
  - **Mảnh bằng chứng (`evidence_items[0]`):**
    - `item_id`: `9dcb0391-f98f-400d-b78e-064c3cfb06a9` | `source_type`: `"reference_passage"` | `source_id`: `a8d23c49-984c-49c6-a6c1-cca5b0a1fa4c`
    - `location`: `{"page_end": 1, "block_type": "text", "page_start": 1, "section_path": []}` | `provenance`: `"retrieved"` | `access_status`: `"abstract"`
    - `supports_atoms`: `["atom-1"]` | `contradicts_atoms`: `[]`
    - `text_snapshot`: *"Spring Boot makes it easy to create stand-alone, production-grade Spring-based applications with embedded Tomcat, auto-configuration, and robust RESTful API endpoints."*

---

##### 🔹 Cặp Thẩm Định #4: Trích dẫn `[10]` (Docker Documentation)
- **Định danh liên kết:**
  - `claim_id`: `c4b5e1e1-0c5f-470a-8b77-ddad60634eb2` (`is_atomic: false`, `claim_type: "implementation"`)
  - `pipeline_result_id`: `f52ac982-bfa7-441d-bd7e-da02ff75b007`
  - `submission_reference_id`: `ed53dad9-d0f5-4d23-9fb5-2e51832d7ae8` (`marker: "[10]"`)
  - `reference_document_id`: `681522ca-a4b5-4b33-acd7-c16706a12730`
- **Câu gốc trong báo cáo (`claim_text`):**
  > *"• Horizontal Scaling (Docker/K8s)."*
- **Phân rã Atomic Claim (`atomic_claims` & `atom_assessments`):**
  - `atom_id`: `"atom-1"` | `qualifiers`: `{}`
  - `text_content`: `"Horizontal scaling can be implemented using Docker and Kubernetes."`
  - `verdict`: **`SUPPORT`** (`confidence: 0.9`)
  - `supporting_evidence_ids`: `["aeb41efb-5682-4fb5-8fbe-bdf89cd70851"]` | `contradicting_evidence_ids`: `[]`
  - **Giải trình AI (`rationale`):** *"Docker có thể gói ứng dụng và phụ thuộc của nó vào các container nhẹ, giúp thực hiện chia nhỏ ngang và triển khai microservice đồng nhất. Điều này hỗ trợ tuyên bố rằng Docker có thể được sử dụng để thực hiện chia nhỏ ngang."*
- **Gói Bằng Chứng Đối Chiếu (`evidence_packs.json`):**
  - `pack_id`: `2f286227-d3b3-435e-b376-fbf70074c324`
  - `coverage`: `citation_marker: "[10]"`, `atomic_claim_count: 1`, `verification_stage: "ABSTRACT"`, `used_evidence_count: 1`, `available_evidence_count: 1`
  - **Mảnh bằng chứng (`evidence_items[0]`):**
    - `item_id`: `7e573911-81b4-4fde-9650-54e663a1f848` | `source_type`: `"reference_passage"` | `source_id`: `aeb41efb-5682-4fb5-8fbe-bdf89cd70851`
    - `location`: `{"page_end": 1, "block_type": "text", "page_start": 1, "section_path": []}` | `provenance`: `"retrieved"` | `access_status`: `"abstract"`
    - `supports_atoms`: `["atom-1"]` | `contradicts_atoms`: `[]`
    - `text_snapshot`: *"Docker packages applications and their dependencies into lightweight containers, facilitating horizontal scaling and consistent microservice deployment."*

---

##### 🔹 Cặp Thẩm Định #5: Trích dẫn `[6]` (React Documentation)
- **Định danh liên kết:**
  - `claim_id`: `eb05ec52-3400-4cf5-ad7c-a561b0033c50` (`is_atomic: false`, `claim_type: "text"`)
  - `pipeline_result_id`: `8e21b498-285c-47ec-addf-6d1d7d6cc5cd`
  - `submission_reference_id`: `128174bd-cc98-44c4-a585-f90fb1165f9c` (`marker: "[6]"`)
  - `reference_document_id`: `8e6672b9-986f-4e5b-85eb-96807d44bb87`
- **Câu gốc trong báo cáo (`claim_text`):**
  > *"Frontend: React.js / Next.js (TypeScript), SPA, Responsive UI."*
- **Phân rã Atomic Claim (`atomic_claims` & `atom_assessments`):**
  - `atom_id`: `"atom-1"` | `qualifiers`: `{}`
  - `text_content`: `"Frontend technology stack includes React.js / Next.js (TypeScript)."`
  - `verdict`: **`SUPPORT`** (`confidence: 0.9`)
  - `supporting_evidence_ids`: `["8e6672b9-986f-4e5b-85eb-96807d44bb87"]` | `contradicting_evidence_ids`: `[]`
  - **Giải trình AI (`rationale`):** *"Chứng cứ cung cấp thông tin về React.js, một thư viện được sử dụng để xây dựng giao diện người dùng web và di động. Điều này hỗ trợ tuyên bố rằng frontend technology stack bao gồm React.js / Next.js (TypeScript)."*
- **Gói Bằng Chứng Đối Chiếu (`evidence_packs.json`):**
  - `pack_id`: `0fc9a5df-5a18-43a3-bfc3-315ea08bf61c`
  - `coverage`: `citation_marker: "[6]"`, `atomic_claim_count: 1`, `verification_stage: "ABSTRACT"`, `used_evidence_count: 1`, `available_evidence_count: 1`
  - **Mảnh bằng chứng (`evidence_items[0]`):**
    - `item_id`: `315a1760-ade5-4009-891a-c2de5f52d9e3` | `source_type`: `"other"` | `source_id`: `8e6672b9-986f-4e5b-85eb-96807d44bb87`
    - `location`: `{"field": "abstract", "original_source_type": "reference_abstract"}` | `provenance`: `"parsed"` | `access_status`: `"abstract"`
    - `supports_atoms`: `["atom-1"]` | `contradicts_atoms`: `[]`
    - `text_snapshot`: *"React is the library for web and native user interfaces. Build user interfaces out of individual pieces called components written in JavaScript. React is designed to let you seamlessly combine components written by independent people, teams, and organizations."*

---

## 3. Hướng Dẫn Tích Hợp API & TypeScript Interfaces Cho Frontend

### 3.1. Các Endpoint Kết Nối Giữa FE & BE Cho Pipeline 2
1. **Kích hoạt thẩm định trích dẫn Pipeline 2:**
   - **Endpoint:** `POST /api/v1/submissions/{submission_id}/pipelines/p2`
   - **Request Body (tuỳ chọn):**
     ```json
     {
       "force_rerun": true
     }
     ```
     *(Mặc định `force_rerun: false` áp dụng cơ chế idempotent - nếu submission đã chạy P2 thành công trước đó sẽ trả về kết quả ngay lập tức; khi cần thẩm định lại từ đầu thì truyền `true`).*
2. **Lấy kết quả thẩm định (`output.json`):**
   - **Endpoint:** `GET /api/v1/submissions/{submission_id}/pipelines/p2/results`
   - **Response Format:** Chuẩn `Pipeline2ResultResponse` bao gồm đầy đủ metadata (`model_version`, `started_at`, `finished_at`, `duration_seconds`), `metrics`, danh sách tài liệu tham khảo (`references`) và các trích dẫn kèm phán quyết (`citations`).

### 3.2. TypeScript Interfaces Gợi Ý Cho Frontend (React / Next.js)

```typescript
export type CitationVerdictType = "SUPPORT" | "REFUTE" | "NEI";
export type ResolverStatus = "resolved" | "ambiguous" | "not_found" | "unresolved";
export type VerificationStage = "ABSTRACT" | "FULL_TEXT" | "LOCAL";

export interface Pipeline2ResultResponse {
  submission_id: string;
  pipeline_run_id: string;
  status: "succeeded" | "failed" | "running" | "requires_review";
  model_version?: string | null;          // "qwen2.5:7b"
  started_at?: string | null;             // ISO datetime
  finished_at?: string | null;            // ISO datetime
  duration_seconds?: number | null;       // Thời gian thực thi: ví dụ 16.93s
  metrics: {
    total_pairs: number;
    total_atomic_claims: number;
    support: number;
    nei: number;
    refute: number;
    requires_review: number;
    succeeded: number;
    failed: number;
    abstract_only_exits: number;
    full_text_escalations: number;
    low_confidence_escalations: number;
    reference_resolution: {
      total: number;
      resolved: number;
      ambiguous: number;
      not_found: number;
      retryable_error: number;
    };
  };
  references: ResolvedReferenceDetail[];
  citations: ClaimCitationDetail[];
  created_at?: string | null;
}

export interface ResolvedReferenceDetail {
  id: string;
  marker: string;                         // "[1]", "[2]", ...
  raw_citation: string;
  resolved_status: ResolverStatus;
  doi?: string | null;
  title?: string | null;
  authors: AuthorItem[];
  publication_year?: number | null;
  canonical_url?: string | null;
  abstract?: string | null;
}

export interface ClaimCitationDetail {
  claim_id: string;
  claim_text: string;
  citation_marker: string;                // "[10]", "[5]", ...
  submission_reference_id?: string | null;
  reference_document_id?: string | null;
  verdict?: CitationVerdictType | null;   // "SUPPORT" | "REFUTE" | "NEI"
  confidence?: number | null;             // 0.0 -> 1.0
  status: "succeeded" | "requires_review" | "failed";
  verification_stage: VerificationStage;
  stage_history: VerificationStage[];
  requires_review: boolean;
  reason_codes: string[];
  rationale?: string | null;
  atomic_claims: AtomicClaimItem[];
  atom_assessments: AtomAssessmentItem[];
}

export interface AuthorItem {
  name?: string;
  given?: string;
  family?: string;
  sequence?: string;
  affiliation?: Array<{ name?: string }>;
  ORCID?: string;
}

export interface ResolverCandidate {
  doi: string | null;
  title: string;
  authors: AuthorItem[];
  abstract: string | null;
  match_score: number;
  source_kind: "paper" | "book" | "other";
  canonical_url: string;
  publication_year: number | null;
  provider_metadata: {
    provider: string;
    crossref_type: string;
    crossref_score: number;
  };
}

export interface ResolvedReferenceItem {
  reference_id: string;
  marker: string;                 // "[1]" .. "[11]"
  raw_citation: string;
  resolver_status: ResolverStatus;
  resolver_version?: string;      // "multi-tier-1"
  ref_metadata?: {
    resolver: {
      provider: "crossref" | "open_library" | "web_url_metadata";
      domain?: string;
      is_specification?: boolean;
      openlibrary_key?: string;
      raw_search_title?: string;
      crossref_type?: string;
      crossref_score?: number;
    };
    resolver_reason?: string;
    resolver_candidates?: ResolverCandidate[];
    source_block_external_id?: string; // "p36-b3" .. "p36-b13"
  };
  document_id: string | null;
  doi: string | null;
  title: string | null;
  authors: AuthorItem[];
  publication_year: number | null;
  canonical_url?: string | null;
  doc_metadata?: {
    abstract?: string;
    provider?: string;
    resolver_match_score?: number;
  };
}

export interface AtomicClaimItem {
  atom_id: string;                // "atom-1"
  qualifiers: Record<string, unknown>;
  text_content: string;
}

export interface AtomAssessmentItem {
  atom_id: string;
  verdict: CitationVerdictType;
  rationale: string;
  confidence: number;
  supporting_evidence_ids: string[];
  contradicting_evidence_ids: string[];
}

export interface CitationVerdictItem {
  pipeline_result_id?: string;
  claim_id: string;
  claim_text: string;
  claim_type?: "factual" | "text" | "implementation";
  citation_marker: string;
  submission_reference_id: string;
  reference_document_id: string;
  verdict: CitationVerdictType;
  confidence: number;
  status: "succeeded" | "requires_review" | "failed";
  verification_stage: VerificationStage;
  stage_history?: VerificationStage[];
  requires_review: boolean;
  reason_codes: string[];
  rationale: string;
  atomic_claims: AtomicClaimItem[];
  atom_assessments: AtomAssessmentItem[];
  pair_accuracy_label?: boolean | null;
}
```

### 3.3. Checklist UX/UI Quan Trọng Khi Implement Trên FE
1. **Chuẩn hóa hiển thị tên tác giả (`authors`):**
   - Trong `resolved_references.json`, mảng `authors` có 2 định dạng tùy nguồn:
     - Nguồn Open Library / Web: `{"name": "Robert C. Martin"}`
     - Nguồn Crossref: `{"given": "Adam L.", "family": "Davis", "sequence": "first"}`
   - FE nên viết hàm helper `formatAuthorName(a)`: ưu tiên `a.name || [a.given, a.family].filter(Boolean).join(" ")` và lọc trùng tên (ví dụ ở `[1]` có `"Ian Sommerville"` lặp 2 lần).
2. **Phát hiện Tài liệu tham khảo "treo" (Uncited References Warning):**
   - Bài nộp có **11 tài liệu** trong danh mục (`[1]` -> `[11]`), nhưng chỉ có **5 tài liệu** (`[1]`, `[5]`, `[6]`, `[8]`, `[10]`) thực sự được gắn với các câu khẳng định kỹ thuật được thẩm định; còn 6 tài liệu (`[2]`, `[3]`, `[4]`, `[7]`, `[9]`, `[11]`) nằm trong danh mục nhưng chưa có cặp đối soát trực tiếp. FE có thể gắn nhãn `"Chưa trích dẫn trực tiếp trong thân bài"` cho 6 mục này để hỗ trợ chấm tiêu chí `CRIT-2` và `CRIT-5` của Pipeline 1!
3. **Nút nhảy nhanh tới trang Tài liệu tham khảo trên PDF (`source_block_external_id`):**
   - Trường `ref_metadata.source_block_external_id` có dạng `"p36-b3"` -> FE parse số sau chữ `p` (`36`) để khi click vào tài liệu tham khảo sẽ nhảy thẳng tới **Trang 36** của file báo cáo PDF.

