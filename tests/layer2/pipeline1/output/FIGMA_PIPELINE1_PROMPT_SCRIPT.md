# Bộ Script Prompt Thiết Kế Figma & UI — Màn Hình "Tổng Hợp Đánh Giá Học Thuật" (Pipeline 1)

Tài liệu này chứa **toàn bộ Script Prompt thiết kế UI** (dành cho **Figma AI / FirstDraft / Make / UX Pilot / v0 / Cursor / Bolt.new**), bám sát **100% bố cục, màu sắc và phong cách thiết kế trong ảnh mẫu** (`Tab Tổng hợp — UniSystem DACN · GRADEFOLIO`), đồng thời nhúng **100% dữ liệu thực tế** từ 5 file đầu ra của Pipeline 1 trong [`FE_PIPELINE1_DATA_GUIDE.md`](./FE_PIPELINE1_DATA_GUIDE.md) (`output.json`, `summary.json`, `criteria_scores.json`, `score_runs_detail.json`, `evidence_packs.json`).

---

## 1. Hệ Thống Màu Sắc, Typography & Design Tokens (Chuẩn Theo Ảnh Mẫu Tab "Tổng Hợp")

| Nhóm Token | Tên Token | Mã màu / Giá trị | Mục đích sử dụng trên UI |
| :--- | :--- | :--- | :--- |
| **Canvas & Surface** | `bg-canvas` | `#F8FAFC` | Nền vùng nội dung chính bên phải Sidebar |
| | `bg-surface` | `#FFFFFF` | Nền Sidebar, Top Header, 5 Card chính (Điểm đề xuất, Tóm tắt, Điểm theo tiêu chí, Cần xem xét, Quyết định GV) |
| | `bg-subtle` | `#F1F5F9` | Nền thanh track của Progress Bar tiêu chí, pill phụ |
| | `border-default` | `#E5E7EB` (`1px solid`) | Viền mảnh của các Card, Sidebar, Topbar |
| **Brand (Forest Green)** | `brand-primary` | `#14532D` | Điểm số lớn `7.42`, Tab đang chọn (`Tổng hợp`), thanh Progress Bar tiêu chí, nút chính `⊙ Phê duyệt` |
| | `brand-link` | `#15803D` | Chữ liên kết `Bằng chứng ↗` ở cuối mỗi dòng tiêu chí |
| | `brand-nav-active-bg` | `#EAF5F0` | Nền mục Sidebar đang chọn (`Bài đánh giá`) |
| | `brand-callout-bg` | `#EAF6EE` (viền `#C6E7D1`) | Thẻ nhắc nhở ở đáy Sidebar (`Bằng chứng là trọng tâm`) |
| **Semantic Cards** | `strength-box-bg` | `#ECFDF5` (viền `#BBF7D0`) | Hộp **Điểm mạnh** bên trong Card `TÓM TẮT ĐÁNH GIÁ` (chữ tiêu đề `#15803D`) |
| | `improve-box-bg` | `#FFFBEB` (viền `#FDE68A`) | Hộp **Cần cải thiện** bên trong Card `TÓM TẮT ĐÁNH GIÁ` (chữ tiêu đề `#B45309`) |
| | `review-pill-bg` | `#FEF3C7` (chữ `#B45309`) | Pill `Cần xem xét` ở góc phải Tab bar và pill `Chờ giảng viên duyệt` dưới điểm tổng |
| | `alert-card-amber` | `#FFFDF5` (viền `#FDE68A`) | Thẻ cảnh báo trong cột `Cần xem xét trước khi duyệt` (chấm tròn `#F59E0B`) |
| | `alert-card-neutral` | `#F8FAFC` (viền `#E2E8F0`) | Thẻ thông tin phụ trong cột `Cần xem xét trước khi duyệt` |
| **Typography** | `font-sans` | `Inter` / `Plus Jakarta Sans` | Toàn bộ giao diện |
| | `font-mono` | `JetBrains Mono` (`12px`) | Mã UUID, `CRIT-1..CRIT-5`, công thức trọng số, `variance`, `std_dev` |
| **Border Radius** | `radius-card` | `16px` (`rounded-2xl`) | Toàn bộ 5 Card lớn trên màn hình |
| | `radius-inner` | `12px` (`rounded-xl`) | Hộp Điểm mạnh / Cần cải thiện, các thẻ cảnh báo bên phải |
| | `radius-pill` | `9999px` (`rounded-full`) | Tab switcher (`Tổng hợp`), Status pills, Progress bar |

---

## 2. Master Prompt Tổng Thể — Màn Hình Chính Tab "Tổng Hợp" (Copy Vào Figma AI / v0 / Cursor)

> **Cách dùng:** Copy toàn bộ khối prompt dưới đây dán vào công cụ tạo UI để dựng ngay màn hình chính `1440x1024px` giống hệt ảnh mẫu, sử dụng 100% số liệu thật của **Pipeline 1**.

```markdown
Design a high-precision desktop web application screen (1440x1024px) for an academic project grading platform named "UniSystem (DACN · GRADEFOLIO)". The screen is the main "Tổng hợp" (Overview / Pipeline 1: Rubric-based Scoring & Summarization) tab. Follow the exact clean, minimalist academic SaaS style from the reference mockup: white left sidebar, #F8FAFC canvas, #FFFFFF cards with 1px #E5E7EB borders, 16px rounded corners, and deep forest green (#14532D) primary accents.

### 1. LEFT SIDEBAR (Fixed width 248px, #FFFFFF background, 1px right border #E5E7EB)
- **Brand Header (Top):**
  - Green rounded square logo (graduation cap icon, #14532D) + Title "UniSystem" (18px Bold #111827) + Subtitle "DACN · GRADEFOLIO" (11px Uppercase #6B7280).
- **Section "KHÔNG GIAN GIẢNG VIÊN" (11px Uppercase #9CA3AF):**
  - **Workspace Card (#F8FAFC bg, 1px border #E5E7EB, 12px radius, 12px padding):**
    - Left badge "BK" (#DCFCE7 bg, #15803D bold) + Right text: "Khoa CSE" (14px Bold #111827) and "Học kỳ 261" (12px #6B7280).
  - **Navigation Menu:**
    1. "Tổng quan" (Grid icon, #4B5563)
    2. "Bài đánh giá" (File-text icon, ACTIVE state: pill background #EAF5F0, bold text #14532D)
    3. "Rubric" (List icon, #4B5563)
    4. "Báo cáo" (Bar-chart icon, #4B5563)
- **Section "LỚP HỌC" (11px Uppercase #9CA3AF):**
  - Green dot (#15803D) + "Đồ án chuyên ngành" (14px Bold #111827) + Subtitle "48 bài nộp" (12px #6B7280).
- **Bottom Sticky Callout Card (#EAF6EE bg, 1px border #C6E7D1, 12px radius, 14px padding):**
  - Check-circle icon (#15803D) + Title "Bằng chứng là trọng tâm" (13px Bold #14532D) + Description "Giảng viên quyết định điểm cuối cùng." (12px #166534).

### 2. TOP HEADER BAR (Height 56px, #FFFFFF background, 1px bottom border #E5E7EB, horizontal padding 32px)
- **Left Breadcrumb:** "Đồ án chuyên ngành  >  Hệ thống quản lý rạp chiếu phim (CMS)"
- **Right Controls:**
  - Technical Run Pill (#F8FAFC bg, 1px border #E5E7EB, 999px radius, 12px #4B5563):
    "Sub: 2387a33f...17c9 · Run: 94594f16...caf0 · Model: qwen2.5:7b · G-EVAL (3 runs, temp 0.3) · 2m 07s"
  - Pill Button (#F1F5F9 bg, 13px Medium #374151): "Dữ liệu minh họa"
  - User Avatar Circle (32px, #E2E8F0 bg, #1E293B bold): "LX"

### 3. MAIN CONTENT AREA (Centered container max-width 1080px, padding 32px, #F8FAFC canvas)

#### A. Page Title & Submission Info
- **H1 Title (26px Bold #111827):** "Hệ thống quản lý rạp chiếu phim (CMS) — ĐỒ ÁN TỔNG HỢP HƯỚNG CNPM (CO3013)"
- **Subtitle (13px #6B7280, margin-top 4px):**
  "Nhóm 08 · Nguyễn Văn Bảo (2433037), Nguyễn Vũ Mai Anh (2310133), Mai Trịnh Thiên Ân (2310182) · Lần nộp 01 · 30/10/2026 (16:45 - 16:47)"

#### B. Sub-Navigation Tabs & Status Row (Margin-top 18px, Flex space-between)
- **Left Pill Tabs:**
  1. "Tổng hợp" (ACTIVE: #14532D solid dark green bg, #FFFFFF 13px Bold, 999px radius, padding 7px 16px)
  2. "Trích dẫn" (Inactive: #F1F5F9 bg, #4B5563 13px Medium, 999px radius, padding 7px 16px)
  3. "Code – báo cáo" (Inactive: #F1F5F9 bg, #4B5563 13px Medium)
  4. "Tín hiệu AI" (Inactive: #F1F5F9 bg, #4B5563 13px Medium)
- **Right Status Pill:**
  - "Cần xem xét" (#FEF3C7 amber bg, #B45309 12px Bold, 999px radius, padding 6px 14px — mapped from `status: "requires_review"` & `requires_human_review: true`).

#### C. Top Bento Row (2 Cards: Left 32% width, Right 68% width, 20px gap, margin-top 20px)

1. **LEFT CARD: "ĐIỂM HỌC THUẬT ĐỀ XUẤT" (#FFFFFF bg, 1px border #E5E7EB, 16px radius, 24px padding)**
   - Label: "ĐIỂM HỌC THUẬT ĐỀ XUẤT" (11px Uppercase Bold #6B7280, letter-spacing 0.04em)
   - Big Score Display (margin-top 10px):
     - **"7.42"** (44px ExtraBold #14532D, exact value `7.417` / `74.17%`) + **"/ 10"** (18px Medium #9CA3AF)
   - Status Pill below score (margin-top 10px):
     - **"Chờ giảng viên duyệt"** (#FEF3C7 bg, #B45309 12px Bold, 999px radius, padding 5px 12px)
   - Bottom Metadata Lines (margin-top 28px, 12px #6B7280, line-height 1.6):
     - Line 1: "Rubric: v1 (0000...0005) · Đánh giá 3 lần (15 lượt CoT · 75 bằng chứng)"
     - Line 2: "Độ dao động điểm tổng: thấp (σ² TB = 0.0667 < ngưỡng 0.15)"
     - Line 3 (Warning text #B45309): "Lưu ý: CRIT-3 có phương sai σ² = 0.25 (> 0.15)"
     - Line 4 (Formula tooltip text): "(7.5×0.2) + (6.333×0.2) + (7.0×0.3) + (8.5×0.2) + (8.5×0.1) = 7.417"

2. **RIGHT CARD: "TÓM TẮT ĐÁNH GIÁ" (#FFFFFF bg, 1px border #E5E7EB, 16px radius, 24px padding)**
   - Label: "TÓM TẮT ĐÁNH GIÁ (EXECUTIVE SUMMARY)" (11px Uppercase Bold #6B7280)
   - Summary Paragraph (13.5px #1F2937, line-height 1.6, margin-top 10px — exact text from `executive_summary`):
     "Đánh giá tổng quan học thuật toàn diện về bài nộp ĐỖ ĐẦN TỔNG HỢP HƯƠNG CNPM - CO3013 cho thấy bài nộp đã thể hiện sự cố gắng đáng kể trong việc trình bày thông tin chi tiết về hệ thống quản lý rạp chiếu phim. Bài nộp cung cấp đầy đủ bối cảnh, quy trình nghiệp vụ Đặt vé, 18 nhóm RESTful API, phân tích quy trình vận hành và kiểm thử đơn vị/tích hợp, nhưng cần bổ sung trích dẫn công trình liên quan, sơ đồ minh họa kiến trúc và so sánh thực nghiệm với baseline."
     *(Include a "Xem toàn văn Executive Summary ↗" button to expand full 100% verbatim paragraph).*
   - **Two Nested Highlight Boxes (2 Columns 50% / 50%, 14px gap, margin-top 18px):**
     - **Left Box — "Điểm mạnh" (#ECFDF5 bg, 1px border #BBF7D0, 12px radius, 14px padding):**
       - Title: "Điểm mạnh" (13px Bold #15803D)
       - Text (12.5px #065F46, margin-top 4px):
         "Thiết kế kiến trúc phân tầng hiện đại (Spring Boot + React/Next.js + RDBMS + Redis), trình bày đầy đủ 18 nhóm API, quy trình nghiệp vụ Đặt vé, bảng quản lý rủi ro và kiểm thử Unit/Integration."
     - **Right Box — "Cần cải thiện" (#FFFBEB bg, 1px border #FDE68A, 12px radius, 14px padding):**
       - Title: "Cần cải thiện" (13px Bold #B45309)
       - Text (12.5px #92400E, margin-top 4px):
         "Làm rõ mục tiêu nghiên cứu cụ thể (CRIT-1), bổ sung khảo sát & trích dẫn công trình liên quan (CRIT-2), thêm sơ đồ minh họa kiến trúc To-Be (CRIT-3) và đối sánh kết quả thực nghiệm với baseline (CRIT-4)."

#### D. Middle Bento Row (2 Cards: Left 68% width, Right 32% width, 20px gap, margin-top 20px)

1. **LEFT CARD: "Điểm theo tiêu chí" (#FFFFFF bg, 1px border #E5E7EB, 16px radius, 24px padding)**
   - Card Title: "Điểm theo tiêu chí" (16px Bold #111827)
   - Subtitle: "Bấm vào bằng chứng để đối chiếu 3 lượt chấm G-EVAL và 15 dẫn chứng PDF trước khi chỉnh điểm" (12.5px #6B7280, margin-top 2px)
   - **5 Horizontal Criterion Score Rows (20px vertical gap, margin-top 20px):**
     *(Each row has: [Criterion Title + Weight] on left (34% width) | [Horizontal Progress Bar (#14532D fill on #F1F5F9 track, 8px height, 999px radius)] in middle (44% width) | [Bold Score] (8% width) | ["Bằng chứng ↗" green link (#15803D)] on right (14% width))*

     - **Row 1 (`CRIT-1`):**
       - Label: **"Đặt vấn đề & Mục tiêu đề tài"** (13px Bold #111827) + **"(20%)"** (12px #9CA3AF)
       - Progress Bar: **75% fill** (#14532D)
       - Score: **"7.5"** (13px ExtraBold #111827) | Sub-badge: `σ²=0.0`
       - Action: **"Bằng chứng ↗"** (12.5px Bold #15803D — opens Pack 1: 15 items, 8,783 chars)

     - **Row 2 (`CRIT-2`):**
       - Label: **"Tổng quan tài liệu & Cơ sở lý thuyết"** (13px Bold #111827) + **"(20%)"** (12px #9CA3AF)
       - Progress Bar: **63.33% fill** (#14532D)
       - Score: **"6.33"** (13px ExtraBold #111827, exact `6.333`) | Sub-badge: `σ²=0.083`
       - Action: **"Bằng chứng ↗"** (12.5px Bold #15803D — opens Pack 2: 15 items, 6,511 chars)

     - **Row 3 (`CRIT-3` — Highlighted with subtle amber indicator for `uncertainty_flag: true`):**
       - Label: **"Kiến trúc hệ thống & Phương pháp giải quyết ⚠️"** (13px Bold #111827) + **"(30%)"** (12px #9CA3AF)
       - Progress Bar: **70% fill** (#14532D with amber outline indicator)
       - Score: **"7.0"** (13px ExtraBold #B45309) | Sub-badge: `σ²=0.25 (!)`
       - Action: **"Bằng chứng ↗"** (12.5px Bold #15803D — opens Pack 3: 15 items, 4,625 chars)

     - **Row 4 (`CRIT-4`):**
       - Label: **"Hiện thực hóa & Đánh giá thực nghiệm"** (13px Bold #111827) + **"(20%)"** (12px #9CA3AF)
       - Progress Bar: **85% fill** (#14532D)
       - Score: **"8.5"** (13px ExtraBold #111827) | Sub-badge: `σ²=0.0`
       - Action: **"Bằng chứng ↗"** (12.5px Bold #15803D — opens Pack 4: 15 items, 8,866 chars)

     - **Row 5 (`CRIT-5`):**
       - Label: **"Trình bày & Văn phong học thuật"** (13px Bold #111827) + **"(10%)"** (12px #9CA3AF)
       - Progress Bar: **85% fill** (#14532D)
       - Score: **"8.5"** (13px ExtraBold #111827) | Sub-badge: `σ²=0.0`
       - Action: **"Bằng chứng ↗"** (12.5px Bold #15803D — opens Pack 5: 15 items, 5,742 chars)

2. **RIGHT CARD: "Cần xem xét trước khi duyệt" (#FFFFFF bg, 1px border #E5E7EB, 16px radius, 24px padding)**
   - Card Title: "Cần xem xét trước khi duyệt" (16px Bold #111827)
   - **3 Stacked Alert Sub-Cards (12px gap, margin-top 16px):**
     - **Alert Box 1 (#FFFDF5 bg, 1px border #FDE68A, 12px radius, 14px padding):**
       - Orange dot (#F59E0B) + Title: **"Dao động điểm ở CRIT-3 (Kiến trúc)"** (13px Bold #111827)
       - Subtitle (12px #6B7280, margin-top 4px): "Phương sai σ² = 0.25 (> ngưỡng 0.15) · 3 lượt chấm: 6.5 / 7.5 / 7.0 (SD = 0.50)"
     - **Alert Box 2 (#FFFDF5 bg, 1px border #FDE68A, 12px radius, 14px padding):**
       - Orange dot (#F59E0B) + Title: **"Thiếu trích dẫn & sơ đồ kiến trúc"** (13px Bold #111827)
       - Subtitle (12px #6B7280, margin-top 4px): "CRIT-2 (6.33đ): thiếu khảo sát bài báo liên quan · CRIT-3 (7.0đ): thiếu sơ đồ luồng xử lý"
     - **Alert Box 3 (#F8FAFC bg, 1px border #E2E8F0, 12px radius, 14px padding):**
       - Amber dot (#F59E0B) + Title: **"Khai báo sử dụng AI (Mục 14 - Trang 34)"** (13px Bold #111827)
       - Subtitle (12px #6B7280, margin-top 4px): "Nhóm có khai báo minh bạch việc dùng AI hỗ trợ thiết kế bối cảnh · Xem riêng"

#### E. Bottom Instructor Decision Bar (#FFFFFF bg, 1px border #E5E7EB, 16px radius, 20px 24px padding, margin-top 20px, Flex space-between align-center)
- **Left Text Block:**
  - Title: **"Quyết định của giảng viên"** (15px Bold #111827)
  - Subtitle: **"Rà soát bằng chứng, nhập nhận xét và xác nhận điểm cuối."** (13px #6B7280, margin-top 2px)
- **Right Action Buttons (10px gap):**
  - Button 1 (Outline): `#FFFFFF bg, 1px border #D1D5DB, 10px radius, padding 9px 16px, 13px Medium #374151` -> **"✎ Chỉnh điểm"**
  - Button 2 (Outline): `#FFFFFF bg, 1px border #D1D5DB, 10px radius, padding 9px 16px, 13px Medium #374151` -> **"💬 Lưu nhận xét"**
  - Button 3 (Primary Solid): `#14532D bg, 10px radius, padding 9px 18px, 13px Bold #FFFFFF` -> **"⊙ Phê duyệt"**

#### F. Footer Metadata Line (Margin-top 16px, Flex space-between, 11px Uppercase #9CA3AF, letter-spacing 0.06em)
- Left: `"GRADEFOLIO / PROPOSAL V2 — PIPELINE 1 (p1-geval-1 · qwen2.5:7b:geval-cot-2)"`
- Right: `"MOCKUP 04 / 07"`
```

---

## 3. Prompt Chi Tiết Drawer / Modal Khi Bấm "Bằng chứng ↗" Trên 5 Tiêu Chí (`criteria_scores.json` + `score_runs_detail.json` + `evidence_packs.json`)

Khi Giảng viên bấm vào nút **`Bằng chứng ↗`** ở bất kỳ dòng tiêu chí nào trong Card **"Điểm theo tiêu chí"**, một **Slide-Over Drawer / Modal 2 cột** sẽ mở ra hiển thị **100% dữ liệu chi tiết của tiêu chí đó** gồm:
1. Nhận xét đồng thuận (`consensus_rationale`), toàn bộ `strengths`, `weaknesses`, `improvement_suggestions`.
2. Chi tiết **3 lượt chấm độc lập G-EVAL (`Run #1`, `Run #2`, `Run #3`)** kèm chuỗi suy luận 4 bước `cot_steps` và `cited_evidence`.
3. Danh sách **15 mảnh bằng chứng (`evidence_items`)** trích từ báo cáo PDF (cả `text` và bảng `table` HTML) kèm nút nhảy tới đúng trang PDF (`page_no`).

Copy khối dữ liệu chuẩn TypeScript dưới đây nhúng trực tiếp vào code Frontend để đảm bảo **không thiếu bất kỳ một chữ hay một bản ghi nào** từ 5 file output của Pipeline 1:

```typescript
export const PIPELINE1_FULL_DATA = {
  // =========================================================================
  // 1. SUMMARY & RUN METADATA (summary.json & output.json)
  // =========================================================================
  submission_id: "2387a33f-cb2d-40ef-808b-291348cb17c9",
  rubric_version_id: "00000000-0000-4000-8000-000000000005",
  pipeline_run: {
    id: "94594f16-262d-44e4-8af1-994e2202caf0",
    status: "requires_review",
    code_version: "p1-geval-1",
    model_version: "qwen2.5:7b",
    prompt_version: "qwen2.5:7b:geval-cot-2",
    started_at: "2026-10-30 09:45:52.097593+00:00",
    finished_at: "2026-10-30 09:47:59.325232+00:00",
    duration_seconds: 127.23,
    duration_label: "2m 07s",
    config: {
      num_runs: 3,
      temperature: 0.3,
      scoring_method: "geval",
      variance_threshold: 0.15
    }
  },
  evaluation_summary: {
    total_raw_score: 7.417,
    total_max_score: 10.0,
    total_normalized_score: 0.7417,
    mean_variance: 0.0667,
    requires_human_review: true,
    weighted_formula: "(7.5 × 0.2) + (6.333 × 0.2) + (7.0 × 0.3) + (8.5 × 0.2) + (8.5 × 0.1) = 7.4166 ≈ 7.417"
  },
  statistics: {
    total_criteria_evaluated: 5,
    total_score_runs: 15,
    total_evidence_items: 75
  },
  executive_summary:
    "Đánh giá tổng quan học thuật toàn diện về bài nộp ĐỖ ĐẦN TỔNG HỢP HƯƠNG CNPM - CO3013 cho thấy bài nộp đã thể hiện sự cố gắng đáng kể trong việc trình bày thông tin chi tiết về hệ thống quản lý rạp chiếu phim. Trong phần Đặt vấn đề & Mục tiêu đề tài, bài nộp đã cung cấp thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, mục tiêu tài liệu và phạm vi hệ thống, nhưng mục tiêu nghiên cứu và phạm vi đề tài còn thiếu sự cụ thể và rõ ràng. Phần Tổng quan tài liệu & Cơ sở lý thuyết đã nêu rõ mục tiêu tài liệu và tổng quan hệ thống, nhưng thiếu trích dẫn từ các công trình liên quan. Kiến trúc hệ thống & Phương pháp giải quyết đã đề cập đến các chức năng chính của hệ thống và chiến lược kiểm thử, nhưng thiếu minh họa sơ đồ hoặc mô hình. Hiện thực hóa & Đánh giá thực nghiệm đã cung cấp thông tin đầy đủ về triển khai mã nguồn và kết quả thử nghiệm, nhưng chưa đề cập đến kết quả thử nghiệm thực tế hoặc so sánh với baseline. Trình bày & Văn phong học thuật đã trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ theo đúng chuẩn học thuật, nhưng có một số lỗi chính tả và định dạng không chuẩn mực. Tổng thể, bài nộp đã thể hiện sự cố gắng trong việc xây dựng một hệ thống quản lý rạp chiếu phim toàn diện, nhưng cần cải thiện về sự cụ thể và rõ ràng của mục tiêu nghiên cứu, trích dẫn từ các công trình liên quan, minh họa sơ đồ hoặc mô hình, và chi tiết về kết quả thử nghiệm thực tế.",

  // =========================================================================
  // 2. CHI TIẾT 5 TIÊU CHÍ + 15 LƯỢT CHẤM G-EVAL (criteria_scores.json + score_runs_detail.json + output.json)
  // =========================================================================
  criteria_results: [
    // -----------------------------------------------------------------------
    // TIÊU CHÍ 1: CRIT-1
    // -----------------------------------------------------------------------
    {
      criterion_code: "CRIT-1",
      criterion_id: "00000000-0000-4000-8000-000000000011",
      pipeline_result_id: "4fb9ee18-f3b4-427d-be55-06f5eeaa08b2",
      criterion_title: "Đặt vấn đề & Mục tiêu đề tài",
      short_title: "Xác định vấn đề",
      weight: 0.2,
      min_score: 0.0,
      max_score: 10.0,
      mean_raw_score: 7.5,
      mean_normalized_score: 0.75,
      weighted_contribution: 1.5,
      variance: 0.0,
      std_dev: 0.0,
      uncertainty_flag: false,
      verdict: "PASS",
      runs_count: 3,
      consensus_rationale:
        "Đánh giá đồng thuận (Điểm TB: 7.50/10 qua 3 lượt chấm G-EVAL (Độ ổn định cao, phương sai 0.000)): Bài nộp đã cung cấp thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, mục tiêu tài liệu và phạm vi hệ thống. Tuy nhiên, mục tiêu nghiên cứu và phạm vi đề tài còn thiếu sự cụ thể và rõ ràng. Các thông tin về mục tiêu tổng quát và cụ thể đã được đề cập, nhưng không thể đánh giá được tính cấp thiết và khả thi của chúng. Bằng chứng về việc phân tích nghiệp vụ, thiết kế chi tiết và kế hoạch kiểm thử cũng được trình bày đầy đủ, nhưng không thể đánh giá được tính cấp thiết của chúng. Tuy nhiên, bài nộp đã cung cấp thông tin chi tiết về phạm vi hệ thống, các chức năng và yêu cầu, điều này cho thấy sự cố gắng của sinh viên trong việc xây dựng một hệ thống quản lý rạp chiếu phim toàn diện.",
      strengths: [
        "Bài nộp đã cung cấp thông tin chi tiết về phạm vi hệ thống, các chức năng và yêu cầu",
        "Bài nộp đã trình bày đầy đủ thông tin về phân tích nghiệp vụ, thiết kế chi tiết và kế hoạch kiểm thử",
        "Bài nộp đã trình bày rõ ràng về bối cảnh nghiên cứu, lý do chọn đề tài, mục tiêu tài liệu và phạm vi hệ thống.",
        "Bài nộp đã cung cấp thông tin về bối cảnh, mục tiêu và phạm vi của hệ thống",
        "Bài nộp đã đề cập đến các chức năng và yêu cầu của hệ thống"
      ],
      weaknesses: [
        "Mục tiêu nghiên cứu và phạm vi đề tài còn thiếu sự cụ thể và rõ ràng",
        "Không thể đánh giá được tính cấp thiết và khả thi của mục tiêu nghiên cứu",
        "Mục tiêu nghiên cứu và phạm vi đề tài chưa được trình bày đầy đủ và rõ ràng.",
        "Các mục tiêu cụ thể và tính cấp thiết của đề tài không được đề cập đầy đủ",
        "Cách trình bày không rõ ràng và mạch lạc"
      ],
      improvement_suggestions: [
        "Cần khắc phục: Mục tiêu nghiên cứu và phạm vi đề tài còn thiếu sự cụ thể và rõ ràng",
        "Cần khắc phục: Không thể đánh giá được tính cấp thiết và khả thi của mục tiêu nghiên cứu",
        "Cần khắc phục: Mục tiêu nghiên cứu và phạm vi đề tài chưa được trình bày đầy đủ và rõ ràng.",
        "Cần khắc phục: Các mục tiêu cụ thể và tính cấp thiết của đề tài không được đề cập đầy đủ"
      ],
      runs: [
        {
          id: "fdfcc9fd-333d-47ab-aa38-0bd6fe4f50cb",
          run_index: 1,
          raw_score: 7.5,
          normalized_score: 0.75,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>"
          ],
          rationale:
            "Bài nộp đã cung cấp thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, mục tiêu tài liệu và phạm vi hệ thống. Tuy nhiên, mục tiêu nghiên cứu và phạm vi đề tài còn thiếu sự cụ thể và rõ ràng. Các thông tin về mục tiêu tổng quát và cụ thể đã được đề cập, nhưng không thể đánh giá được tính cấp thiết và khả thi của chúng. Bằng chứng về việc phân tích nghiệp vụ, thiết kế chi tiết và kế hoạch kiểm thử cũng được trình bày đầy đủ, nhưng không thể đánh giá được tính cấp thiết của chúng. Tuy nhiên, bài nộp đã cung cấp thông tin chi tiết về phạm vi hệ thống, các chức năng và yêu cầu, điều này cho thấy sự cố gắng của sinh viên trong việc xây dựng một hệ thống quản lý rạp chiếu phim toàn diện.",
          strengths: [
            "Bài nộp đã cung cấp thông tin chi tiết về phạm vi hệ thống, các chức năng và yêu cầu",
            "Bài nộp đã trình bày đầy đủ thông tin về phân tích nghiệp vụ, thiết kế chi tiết và kế hoạch kiểm thử"
          ],
          weaknesses: [
            "Mục tiêu nghiên cứu và phạm vi đề tài còn thiếu sự cụ thể và rõ ràng",
            "Không thể đánh giá được tính cấp thiết và khả thi của mục tiêu nghiên cứu"
          ],
          cited_evidence: []
        },
        {
          id: "c1ceb5ba-73dd-4c72-8299-c831c95453a6",
          run_index: 2,
          raw_score: 7.5,
          normalized_score: 0.75,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>"
          ],
          rationale:
            "Bài nộp đã trình bày rõ ràng về bối cảnh nghiên cứu, lý do chọn đề tài, mục tiêu tài liệu và phạm vi hệ thống. Tuy nhiên, mục tiêu nghiên cứu và phạm vi đề tài chưa được trình bày đầy đủ và rõ ràng. Các thông tin về mục tiêu nghiên cứu và phạm vi đề tài cần được bổ sung và làm rõ hơn để nâng cao chất lượng của bài nộp.",
          strengths: [
            "Bài nộp đã trình bày rõ ràng về bối cảnh nghiên cứu, lý do chọn đề tài, mục tiêu tài liệu và phạm vi hệ thống."
          ],
          weaknesses: [
            "Mục tiêu nghiên cứu và phạm vi đề tài chưa được trình bày đầy đủ và rõ ràng."
          ],
          cited_evidence: [
            "1.1 Bối cảnh nghiên cứu và lý do chọn đề tài",
            "1.2 Mục tiêu tài liệu",
            "1.3 Phạm vi hệ thống"
          ]
        },
        {
          id: "d0a4a42a-88d4-4a6b-937d-712c93e87a5f",
          run_index: 3,
          raw_score: 7.5,
          normalized_score: 0.75,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>"
          ],
          rationale:
            "Bài nộp đã đề cập đến bối cảnh nghiên cứu và lý do chọn đề tài, mục tiêu tài liệu, và phạm vi hệ thống. Tuy nhiên, các mục này không được trình bày một cách rõ ràng và mạch lạc. Các mục tiêu cụ thể và tính cấp thiết của đề tài không được đề cập đầy đủ. Điều này làm giảm mức độ rõ ràng và sức thuyết phục của bài nộp. Tuy nhiên, bài nộp đã cung cấp thông tin về các chức năng và yêu cầu của hệ thống, điều này thể hiện sự hiểu biết về đề tài.",
          strengths: [
            "Bài nộp đã cung cấp thông tin về bối cảnh, mục tiêu và phạm vi của hệ thống",
            "Bài nộp đã đề cập đến các chức năng và yêu cầu của hệ thống"
          ],
          weaknesses: [
            "Các mục tiêu cụ thể và tính cấp thiết của đề tài không được đề cập đầy đủ",
            "Cách trình bày không rõ ràng và mạch lạc"
          ],
          cited_evidence: [
            "1.1 Bối cảnh nghiên cứu và lý do chọn đề tài",
            "1.2 Mục tiêu tài liệu",
            "1.3 Phạm vi hệ thống"
          ]
        }
      ]
    },

    // -----------------------------------------------------------------------
    // TIÊU CHÍ 2: CRIT-2
    // -----------------------------------------------------------------------
    {
      criterion_code: "CRIT-2",
      criterion_id: "00000000-0000-4000-8000-000000000012",
      pipeline_result_id: "0fef8520-8336-4b01-a703-f0f2760c9a55",
      criterion_title: "Tổng quan tài liệu & Cơ sở lý thuyết",
      short_title: "Cơ sở lý thuyết",
      weight: 0.2,
      min_score: 0.0,
      max_score: 10.0,
      mean_raw_score: 6.333,
      mean_normalized_score: 0.6333,
      weighted_contribution: 1.267,
      variance: 0.0833,
      std_dev: 0.2887,
      uncertainty_flag: false,
      verdict: "PASS",
      runs_count: 3,
      consensus_rationale:
        "Đánh giá đồng thuận (Điểm TB: 6.33/10 qua 3 lượt chấm G-EVAL (Độ ổn định cao, phương sai 0.083)): Bài nộp đã cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài, nhưng chưa đầy đủ về việc khảo sát các công trình liên quan. Các bằng chứng chỉ đề cập đến một số khía cạnh của đề tài, thiếu phân tích sâu rộng và trích dẫn từ các bài báo uy tín. Tuy nhiên, bài nộp đã nêu rõ mục tiêu tài liệu và tổng quan hệ thống, cho thấy một số nỗ lực trong việc trình bày thông tin.",
      strengths: [
        "Bài nộp đã nêu rõ mục tiêu tài liệu và tổng quan hệ thống",
        "Cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài",
        "Bài nộp đã cung cấp thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, và phân tích nghiệp vụ.",
        "Các bảng và thông tin chi tiết về yêu cầu chức năng cũng được đề cập.",
        "Bài nộp đã cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài."
      ],
      weaknesses: [
        "Thiếu trích dẫn từ các công trình liên quan",
        "Phân tích điểm mạnh/yếu của các giải pháp hiện có chưa sâu sắc",
        "Bài nộp thiếu trích dẫn từ các công trình liên quan.",
        "Phân tích sâu về điểm mạnh/yếu của các giải pháp hiện có chưa được thực hiện.",
        "Chưa khảo sát sâu rộng các công trình liên quan."
      ],
      improvement_suggestions: [
        "Cần khắc phục: Thiếu trích dẫn từ các công trình liên quan",
        "Cần khắc phục: Phân tích điểm mạnh/yếu của các giải pháp hiện có chưa sâu sắc",
        "Cần khắc phục: Bài nộp thiếu trích dẫn từ các công trình liên quan.",
        "Cần khắc phục: Phân tích sâu về điểm mạnh/yếu của các giải pháp hiện có chưa được thực hiện.",
        "Cần khắc phục: Chưa khảo sát sâu rộng các công trình liên quan."
      ],
      runs: [
        {
          id: "af6df830-1c1c-4d8f-a652-6c6ee93a9a42",
          run_index: 1,
          raw_score: 6.5,
          normalized_score: 0.65,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>"
          ],
          rationale:
            "Bài nộp đã cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài, nhưng chưa đầy đủ về việc khảo sát các công trình liên quan. Các bằng chứng chỉ đề cập đến một số khía cạnh của đề tài, thiếu phân tích sâu rộng và trích dẫn từ các bài báo uy tín. Tuy nhiên, bài nộp đã nêu rõ mục tiêu tài liệu và tổng quan hệ thống, cho thấy một số nỗ lực trong việc trình bày thông tin.",
          strengths: [
            "Bài nộp đã nêu rõ mục tiêu tài liệu và tổng quan hệ thống",
            "Cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài"
          ],
          weaknesses: [
            "Thiếu trích dẫn từ các công trình liên quan",
            "Phân tích điểm mạnh/yếu của các giải pháp hiện có chưa sâu sắc"
          ],
          cited_evidence: [
            "Bài nộp đã nêu rõ mục tiêu tài liệu và tổng quan hệ thống",
            "Cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài"
          ]
        },
        {
          id: "9c59a637-5a3f-4dfe-9fef-72cc57ce108c",
          run_index: 2,
          raw_score: 6.0,
          normalized_score: 0.6,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "Tiêu chí CRIT-2 yêu cầu khảo sát các công trình liên quan, phân tích điểm mạnh/yếu của các giải pháp hiện có. Điểm tối đa là 10.0, điểm thấp nhất là 0.0.",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "Bài nộp cung cấp thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, phân tích nghiệp vụ, và các yêu cầu chức năng. Tuy nhiên, không có trích dẫn từ các công trình liên quan hoặc phân tích sâu về điểm mạnh/yếu của các giải pháp hiện có.",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "Điểm mạnh: Bài nộp đã cung cấp thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, và phân tích nghiệp vụ. Các bảng và thông tin chi tiết về yêu cầu chức năng cũng được đề cập.",
            "Thiếu sót: Bài nộp thiếu trích dẫn từ các công trình liên quan và phân tích sâu về điểm mạnh/yếu của các giải pháp hiện có.",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>",
            "Bài nộp đã cung cấp một số thông tin về bối cảnh và yêu cầu chức năng, nhưng thiếu trích dẫn từ các công trình liên quan và phân tích sâu về điểm mạnh/yếu của các giải pháp hiện có. Do đó, điểm số được gán là 6.0."
          ],
          rationale:
            "Bài nộp đã cung cấp một số thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, và phân tích nghiệp vụ. Các bảng và thông tin chi tiết về yêu cầu chức năng cũng được đề cập. Tuy nhiên, bài nộp thiếu trích dẫn từ các công trình liên quan và phân tích sâu về điểm mạnh/yếu của các giải pháp hiện có. Do đó, bài nộp được đánh giá là trung bình, đạt 6.0/10.0.",
          strengths: [
            "Bài nộp đã cung cấp thông tin về bối cảnh nghiên cứu, lý do chọn đề tài, và phân tích nghiệp vụ.",
            "Các bảng và thông tin chi tiết về yêu cầu chức năng cũng được đề cập."
          ],
          weaknesses: [
            "Bài nộp thiếu trích dẫn từ các công trình liên quan.",
            "Phân tích sâu về điểm mạnh/yếu của các giải pháp hiện có chưa được thực hiện."
          ],
          cited_evidence: [
            "--- BẰNG CHỨNG [TEXT] (Trang 4 | Mục: 1.1 Bối cảnh nghiên cứu và lý do chọn đề tài) ---",
            "--- BẰNG CHỨNG [TEXT] (Trang 4 | Mục: 1.4 Bối cảnh dự án) ---",
            "--- BẰNG CHỨNG [TEXT] (Trang 2 | Mục: Mục lục) ---",
            "--- BẰNG CHỨNG [TEXT] (Trang 4 | Mục: 1.2 Mục tiêu tài liệu) ---",
            "--- BẰNG CHỨNG [TEXT] (Trang 4 | Mục: 2 Tổng quan hệ thống) ---"
          ]
        },
        {
          id: "9bb0187d-de3e-4fcf-8901-0f657ab47d42",
          run_index: 3,
          raw_score: 6.5,
          normalized_score: 0.65,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>"
          ],
          rationale:
            "Bài nộp đã cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài, nhưng chưa khảo sát sâu rộng các công trình liên quan. Các bằng chứng chỉ đề cập đến một số khía cạnh của đề tài mà không phân tích điểm mạnh/yếu của các giải pháp hiện có. Điều này cho thấy bài nộp chỉ cung cấp thông tin cơ bản và chưa đủ để đánh giá một cách toàn diện.",
          strengths: [
            "Bài nộp đã cung cấp một số thông tin về bối cảnh nghiên cứu và lý do chọn đề tài."
          ],
          weaknesses: [
            "Chưa khảo sát sâu rộng các công trình liên quan.",
            "Chưa phân tích điểm mạnh/yếu của các giải pháp hiện có."
          ],
          cited_evidence: [
            "Ngành công nghiệp điện ảnh và giải trí đang chứng kiến sự tăng trưởng mạnh mẽ cùng với sự thay đổi trong hành vi tiêu dùng của khách hàng.",
            "Xuất phát từ thực tế trên, đề tài Cinema Management System (CMS) được lựa chọn nhằm nghiên cứu, phân tích và xây dựng một hệ thống phần mềm quản lý rập chiếu phim hiện đại, toàn diện và có khả năng triển khai trong thực tế."
          ]
        }
      ]
    },

    // -----------------------------------------------------------------------
    // TIÊU CHÍ 3: CRIT-3 (UNCERTAINTY_FLAG = TRUE, VARIANCE = 0.25)
    // -----------------------------------------------------------------------
    {
      criterion_code: "CRIT-3",
      criterion_id: "00000000-0000-4000-8000-000000000013",
      pipeline_result_id: "c7c6f448-acc0-4807-afaf-d7bda5ebcbf4",
      criterion_title: "Kiến trúc hệ thống & Phương pháp giải quyết",
      short_title: "Thiết kế & triển khai",
      weight: 0.3,
      min_score: 0.0,
      max_score: 10.0,
      mean_raw_score: 7.0,
      mean_normalized_score: 0.7,
      weighted_contribution: 2.1,
      variance: 0.25,
      std_dev: 0.5,
      uncertainty_flag: true,
      verdict: "PASS",
      runs_count: 3,
      consensus_rationale:
        "Đánh giá đồng thuận (Điểm TB: 7.00/10 qua 3 lượt chấm G-EVAL (Có độ dao động giữa các lượt chấm, phương sai 0.250)): Bài nộp đã đề cập đến kiến trúc hệ thống và phương pháp giải quyết, nhưng thiếu minh họa sơ đồ hoặc mô hình. Các thông tin về giải pháp đề xuất được trình bày một cách mạch lạc, nhưng không đầy đủ. Các chiến lược kiểm thử được đề cập, nhưng không có sơ đồ luồng xử lý. Các bước của use-case được trình bày chi tiết, nhưng không có sơ đồ luồng xử lý. Bài nộp đã nêu rõ mục đích và phạm vi của hệ thống, nhưng thiếu minh họa sơ đồ hoặc mô hình. Các điểm mạnh bao gồm việc trình bày giải pháp một cách mạch lạc và chi tiết, nhưng điểm yếu là thiếu minh họa sơ đồ hoặc mô hình.",
      strengths: [
        "Giải pháp đề xuất được trình bày một cách mạch lạc",
        "Chi tiết về các bước của use-case được nêu rõ",
        "Bài nộp đã nêu rõ các chức năng chính của hệ thống",
        "Đã đề cập đến một số công cụ kiểm thử",
        "Bài nộp đã đề cập đến chiến lược kiểm thử và luồng xử lý đặt vé"
      ],
      weaknesses: [
        "Thiếu minh họa sơ đồ hoặc mô hình",
        "Giải pháp đề xuất không đầy đủ",
        "Thiếu sơ đồ minh họa kiến trúc hệ thống",
        "Giải pháp đề xuất và luồng xử lý chưa chi tiết và mạch lạc",
        "Kiến trúc hệ thống đề xuất và giải pháp đề xuất (To-Be) không được đề cập cụ thể"
      ],
      improvement_suggestions: [
        "Cần khắc phục: Thiếu minh họa sơ đồ hoặc mô hình",
        "Cần khắc phục: Giải pháp đề xuất không đầy đủ",
        "Cần khắc phục: Thiếu sơ đồ minh họa kiến trúc hệ thống",
        "Cần khắc phục: Giải pháp đề xuất và luồng xử lý chưa chi tiết và mạch lạc",
        "Cần khắc phục: Kiến trúc hệ thống đề xuất và giải pháp đề xuất (To-Be) không được đề cập cụ thể"
      ],
      runs: [
        {
          id: "66dedc6a-e8b0-4b83-9e11-37bf6e5eacf0",
          run_index: 1,
          raw_score: 6.5,
          normalized_score: 0.65,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>"
          ],
          rationale:
            "Bài nộp đã đề cập đến kiến trúc hệ thống và phương pháp giải quyết, nhưng thiếu minh họa sơ đồ hoặc mô hình. Các thông tin về giải pháp đề xuất được trình bày một cách mạch lạc, nhưng không đầy đủ. Các chiến lược kiểm thử được đề cập, nhưng không có sơ đồ luồng xử lý. Các bước của use-case được trình bày chi tiết, nhưng không có sơ đồ luồng xử lý. Bài nộp đã nêu rõ mục đích và phạm vi của hệ thống, nhưng thiếu minh họa sơ đồ hoặc mô hình. Các điểm mạnh bao gồm việc trình bày giải pháp một cách mạch lạc và chi tiết, nhưng điểm yếu là thiếu minh họa sơ đồ hoặc mô hình.",
          strengths: [
            "Giải pháp đề xuất được trình bày một cách mạch lạc",
            "Chi tiết về các bước của use-case được nêu rõ"
          ],
          weaknesses: [
            "Thiếu minh họa sơ đồ hoặc mô hình",
            "Giải pháp đề xuất không đầy đủ"
          ],
          cited_evidence: [
            "Hệ thống CMS tập trung vào việc quản lý nghiệp vụ cốt lõi của một hoặc nhiều rạp chiếu phim, bao gồm: quản lý phim, phòng chiếu, lịch chiếu, bán vé, thanh toán, người dùng và báo cáo",
            "5 Kiến trúc hệ thống đề xuất",
            "10.2.4 Xem báo cáo chi tiết",
            "10.2.4 Xem báo cáo chi tiết",
            "Đồ án đã trình bày toàn diện quá trình phân tích, thiết kế và đề xuất giải pháp cho Hệ thống quản lý rập chiếu phim CMS"
          ]
        },
        {
          id: "69a0b542-a956-4dab-bb7a-b83bf0ca679b",
          run_index: 2,
          raw_score: 7.5,
          normalized_score: 0.75,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>"
          ],
          rationale:
            "Bài nộp đã đề cập đến một số khía cạnh của kiến trúc hệ thống và phương pháp giải quyết, nhưng chưa đầy đủ và mạch lạc. Bài nộp chỉ nêu tóm tắt về kiến trúc hệ thống, không có sơ đồ minh họa rõ ràng. Các giải pháp đề xuất và luồng xử lý được nêu, nhưng không chi tiết và mạch lạc. Các công cụ kiểm thử được đề cập, nhưng không có luồng xử lý chi tiết. Tuy nhiên, bài nộp đã nêu rõ các chức năng chính của hệ thống và một số luồng xử lý cơ bản.",
          strengths: [
            "Bài nộp đã nêu rõ các chức năng chính của hệ thống",
            "Đã đề cập đến một số công cụ kiểm thử"
          ],
          weaknesses: [
            "Thiếu sơ đồ minh họa kiến trúc hệ thống",
            "Giải pháp đề xuất và luồng xử lý chưa chi tiết và mạch lạc"
          ],
          cited_evidence: [
            "Hệ thống CMS tập trung vào việc quản lý nghiệp vụ cốt lõi của một hoặc nhiều rạp chiếu phim",
            "Kiến trúc hệ thống đề xuất",
            "Phần thiết kế dữ liệu được chia theo các phân hệ chính để dễ quản lý, mở rộng và triển khai độc lập giữa các nhóm chức năng",
            "Sau khi chạy test, báo cáo chi tiết (HTML) được tạo tại đường dẫn"
          ]
        },
        {
          id: "9299e6df-2723-4a0b-a834-1a5aeef8acfb",
          run_index: 3,
          raw_score: 7.0,
          normalized_score: 0.7,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>"
          ],
          rationale:
            "Bài nộp đã cung cấp một số thông tin về kiến trúc hệ thống và phương pháp giải quyết, nhưng chưa đầy đủ và mạch lạc. Các phần như 'Kiến trúc hệ thống đề xuất' và 'Giải pháp đề xuất (To-Be)' không được đề cập cụ thể. Tuy nhiên, bài nộp đã nêu rõ các chức năng chính của hệ thống, chiến lược kiểm thử, và luồng xử lý đặt vé. Điều này cho thấy bài nộp đã cố gắng mô tả chi tiết, nhưng cần cải thiện về mặt mạch lạc và chi tiết.",
          strengths: [
            "Bài nộp đã nêu rõ các chức năng chính của hệ thống",
            "Bài nộp đã đề cập đến chiến lược kiểm thử và luồng xử lý đặt vé"
          ],
          weaknesses: [
            "Kiến trúc hệ thống đề xuất và giải pháp đề xuất (To-Be) không được đề cập cụ thể",
            "Bài nộp thiếu sơ đồ minh họa",
            "Mạch lạc của bài nộp chưa rõ ràng"
          ],
          cited_evidence: [
            "Hệ thống CMS tập trung vào việc quản lý nghiệp vụ cốt lõi của một hoặc nhiều rạp chiếu phim",
            "5 Kiến trúc hệ thống đề xuất",
            "Phần thiết kế dữ liệu được chia theo các phân hệ chính để dễ quản lý, mở rộng và triển khai độc lập giữa các nhóm chức năng",
            "Sau khi chạy test, báo cáo chi tiết (HTML) được tạo tại đường dẫn: cms-backend/target/site/surefire-report.htm",
            "Hệ thống xử lý giao dịch qua cổng thanh toán",
            "Hệ thống xác nhận đặt vé thành công, sinh mã QR và gửi email xác nhận"
          ]
        }
      ]
    },

    // -----------------------------------------------------------------------
    // TIÊU CHÍ 4: CRIT-4
    // -----------------------------------------------------------------------
    {
      criterion_code: "CRIT-4",
      criterion_id: "00000000-0000-4000-8000-000000000014",
      pipeline_result_id: "21848657-728b-4229-9da1-9f679c2a9539",
      criterion_title: "Hiện thực hóa & Đánh giá thực nghiệm",
      short_title: "Thực nghiệm & đánh giá",
      weight: 0.2,
      min_score: 0.0,
      max_score: 10.0,
      mean_raw_score: 8.5,
      mean_normalized_score: 0.85,
      weighted_contribution: 1.7,
      variance: 0.0,
      std_dev: 0.0,
      uncertainty_flag: false,
      verdict: "PASS",
      runs_count: 3,
      consensus_rationale:
        "Đánh giá đồng thuận (Điểm TB: 8.50/10 qua 3 lượt chấm G-EVAL (Độ ổn định cao, phương sai 0.000)): Bài nộp cung cấp đầy đủ thông tin về triển khai mã nguồn và kết quả thử nghiệm, bao gồm cả thông tin về kiểm thử đơn vị và tích hợp. Tuy nhiên, bài nộp chưa đề cập đến kết quả thử nghiệm thực tế hoặc so sánh với baseline, điều này làm giảm mức độ chi tiết và độ sâu của bằng chứng. Các phần khác như thiết kế API và phân tích quy trình vận hành cũng được trình bày rõ ràng.",
      strengths: [
        "Bài nộp cung cấp thông tin đầy đủ về triển khai mã nguồn và kiểm thử tích hợp",
        "Thông tin về phân tích quy trình vận hành và quản trị trạng thái được trình bày chi tiết",
        "Hệ thống được xây dựng trên kiến thức phân tầng hiện đại",
        "Các yêu cầu phi chức năng về hiệu năng, bảo mật, khả năng mở rộng và trải nghiệm người dùng được thiết kế kỹ lưỡng",
        "Đã thực hiện kiểm thử đơn vị và tích hợp"
      ],
      weaknesses: [
        "Bài nộp chưa đề cập đến kết quả thử nghiệm thực tế hoặc so sánh với baseline",
        "Cần cung cấp thêm thông tin về kết quả thử nghiệm và đánh giá hiệu suất của hệ thống",
        "Vẫn chưa đề cập đến việc so sánh kết quả thực nghiệm với baseline",
        "Một số thông tin chi tiết về quy trình kiểm thử và kết quả kiểm thử chưa được cung cấp",
        "Thiếu phân tích sâu sắc về kết quả thử nghiệm"
      ],
      improvement_suggestions: [
        "Cần khắc phục: Bài nộp chưa đề cập đến kết quả thử nghiệm thực tế hoặc so sánh với baseline",
        "Cần khắc phục: Cần cung cấp thêm thông tin về kết quả thử nghiệm và đánh giá hiệu suất của hệ thống",
        "Cần khắc phục: Vẫn chưa đề cập đến việc so sánh kết quả thực nghiệm với baseline",
        "Cần khắc phục: Một số thông tin chi tiết về quy trình kiểm thử và kết quả kiểm thử chưa được cung cấp",
        "Cần khắc phục: Thiếu phân tích sâu sắc về kết quả thử nghiệm"
      ],
      runs: [
        {
          id: "2f4e873e-0482-4650-b245-b914ab468387",
          run_index: 1,
          raw_score: 8.5,
          normalized_score: 0.85,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>"
          ],
          rationale:
            "Bài nộp cung cấp đầy đủ thông tin về triển khai mã nguồn và kết quả thử nghiệm, bao gồm cả thông tin về kiểm thử đơn vị và tích hợp. Tuy nhiên, bài nộp chưa đề cập đến kết quả thử nghiệm thực tế hoặc so sánh với baseline, điều này làm giảm mức độ chi tiết và độ sâu của bằng chứng. Các phần khác như thiết kế API và phân tích quy trình vận hành cũng được trình bày rõ ràng.",
          strengths: [
            "Bài nộp cung cấp thông tin đầy đủ về triển khai mã nguồn và kiểm thử tích hợp",
            "Thông tin về phân tích quy trình vận hành và quản trị trạng thái được trình bày chi tiết"
          ],
          weaknesses: [
            "Bài nộp chưa đề cập đến kết quả thử nghiệm thực tế hoặc so sánh với baseline",
            "Cần cung cấp thêm thông tin về kết quả thử nghiệm và đánh giá hiệu suất của hệ thống"
          ],
          cited_evidence: []
        },
        {
          id: "bcd923d7-abcc-4cbc-9829-09940ca1a8fc",
          run_index: 2,
          raw_score: 8.5,
          normalized_score: 0.85,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>"
          ],
          rationale:
            "Bài nộp đã trình bày đầy đủ thông tin về quá trình phân tích, thiết kế và đề xuất giải pháp cho Hệ thống quản lý rập chiếu phim CMS. Các yêu cầu nghiệp vụ và phi chức năng đều được đề cập, cùng với việc triển khai mã nguồn và thực nghiệm. Tuy nhiên, bài nộp chưa đề cập đến việc so sánh kết quả thực nghiệm với baseline, điều này làm giảm mức độ chi tiết và chất lượng của bài nộp.",
          strengths: [
            "Hệ thống được xây dựng trên kiến thức phân tầng hiện đại",
            "Các yêu cầu phi chức năng về hiệu năng, bảo mật, khả năng mở rộng và trải nghiệm người dùng được thiết kế kỹ lưỡng",
            "Đã thực hiện kiểm thử đơn vị và tích hợp",
            "Thông tin về quy trình vận hành và quản trị trạng thái được cung cấp chi tiết"
          ],
          weaknesses: [
            "Vẫn chưa đề cập đến việc so sánh kết quả thực nghiệm với baseline",
            "Một số thông tin chi tiết về quy trình kiểm thử và kết quả kiểm thử chưa được cung cấp"
          ],
          cited_evidence: []
        },
        {
          id: "1e5a4189-7c28-46fa-becf-92ea21fed18e",
          run_index: 3,
          raw_score: 8.5,
          normalized_score: 0.85,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>"
          ],
          rationale:
            "Bài nộp đã cung cấp đầy đủ thông tin về quá trình triển khai mã nguồn và các thử nghiệm thực nghiệm. Tuy nhiên, việc trình bày và phân tích chi tiết kết quả thử nghiệm còn hạn chế. Các bảng kiểm thử đơn vị và tích hợp đều được trình bày chi tiết, nhưng thiếu phân tích sâu sắc về kết quả. Các biện pháp quản lý rủi ro và phân quyền thực thi cũng được đề cập, nhưng không có thông tin về việc thực hiện các biện pháp này trong quá trình triển khai.",
          strengths: [
            "Cung cấp đầy đủ thông tin về quá trình triển khai mã nguồn",
            "Có các bảng kiểm thử đơn vị và tích hợp chi tiết"
          ],
          weaknesses: [
            "Thiếu phân tích sâu sắc về kết quả thử nghiệm",
            "Không có thông tin về việc thực hiện các biện pháp quản lý rủi ro và phân quyền thực thi"
          ],
          cited_evidence: []
        }
      ]
    },

    // -----------------------------------------------------------------------
    // TIÊU CHÍ 5: CRIT-5
    // -----------------------------------------------------------------------
    {
      criterion_code: "CRIT-5",
      criterion_id: "00000000-0000-4000-8000-000000000015",
      pipeline_result_id: "001b5898-ee46-4498-8795-1b6327330f9e",
      criterion_title: "Trình bày & Văn phong học thuật",
      short_title: "Trình bày báo cáo",
      weight: 0.1,
      min_score: 0.0,
      max_score: 10.0,
      mean_raw_score: 8.5,
      mean_normalized_score: 0.85,
      weighted_contribution: 0.85,
      variance: 0.0,
      std_dev: 0.0,
      uncertainty_flag: false,
      verdict: "PASS",
      runs_count: 3,
      consensus_rationale:
        "Đánh giá đồng thuận (Điểm TB: 8.50/10 qua 3 lượt chấm G-EVAL (Độ ổn định cao, phương sai 0.000)): Bài nộp này trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ theo đúng chuẩn học thuật. Tuy nhiên, có một số lỗi chính tả và định dạng không chuẩn mực. Các bảng được trình bày rõ ràng, nhưng cần chú thích thêm để tăng độ hiểu rõ.",
      strengths: [
        "Bài nộp trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ theo đúng chuẩn học thuật.",
        "Dữ liệu được trình bày rõ ràng và dễ hiểu.",
        "Bài nộp trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ một cách rõ ràng",
        "Các bảng được trình bày trong định dạng bảng và được chú thích rõ ràng",
        "Bài nộp cung cấp thông tin chi tiết về API, quy trình nghiệp vụ và phân công nhiệm vụ"
      ],
      weaknesses: [
        "Có một số lỗi chính tả và định dạng không chuẩn mực.",
        "Một số trích dẫn không rõ ràng và cần thêm chú thích.",
        "Có nhiều trích dẫn không liên quan và lặp lại, gây rối mắt",
        "Các bảng không được chú thích chi tiết về mục đích và cách sử dụng",
        "Định dạng văn bản không nhất quán, có nhiều trích dẫn không chính xác"
      ],
      improvement_suggestions: [
        "Cần khắc phục: Có một số lỗi chính tả và định dạng không chuẩn mực.",
        "Cần khắc phục: Một số trích dẫn không rõ ràng và cần thêm chú thích.",
        "Cần khắc phục: Có nhiều trích dẫn không liên quan và lặp lại, gây rối mắt",
        "Cần khắc phục: Các bảng không được chú thích chi tiết về mục đích và cách sử dụng",
        "Cần khắc phục: Định dạng văn bản không nhất quán, có nhiều trích dẫn không chính xác"
      ],
      runs: [
        {
          id: "85bb4fc8-e10f-4539-9565-e23e36361073",
          run_index: 1,
          raw_score: 8.5,
          normalized_score: 0.85,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>"
          ],
          rationale:
            "Bài nộp này trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ theo đúng chuẩn học thuật. Tuy nhiên, có một số lỗi chính tả và định dạng không chuẩn mực. Các bảng được trình bày rõ ràng, nhưng cần chú thích thêm để tăng độ hiểu rõ.",
          strengths: [
            "Bài nộp trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ theo đúng chuẩn học thuật.",
            "Dữ liệu được trình bày rõ ràng và dễ hiểu."
          ],
          weaknesses: [
            "Có một số lỗi chính tả và định dạng không chuẩn mực.",
            "Một số trích dẫn không rõ ràng và cần thêm chú thích."
          ],
          cited_evidence: [
            "Bảng API được trình bày (Trang 23 | Mục: 9.3.2 Các nhóm API chính)",
            "Quy trình nghiệp vụ Đặt vé được trình bày (Trang 14 | Mục: 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow))",
            "Phân công nhiệm vụ được trình bày (Trang 32 | Mục: 12.1 Phân công nhiệm vụ)"
          ]
        },
        {
          id: "81d89224-c42b-4148-8bdb-6893e0973982",
          run_index: 2,
          raw_score: 8.5,
          normalized_score: 0.85,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>"
          ],
          rationale:
            "Bài nộp này trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ một cách rõ ràng. Các bảng được trình bày trong định dạng bảng và được chú thích rõ ràng. Tuy nhiên, có nhiều trích dẫn không liên quan và lặp lại, gây rối mắt. Các bảng cũng không được chú thích chi tiết về mục đích và cách sử dụng.",
          strengths: [
            "Bài nộp trình bày các bảng API, quy trình nghiệp vụ và phân công nhiệm vụ một cách rõ ràng",
            "Các bảng được trình bày trong định dạng bảng và được chú thích rõ ràng"
          ],
          weaknesses: [
            "Có nhiều trích dẫn không liên quan và lặp lại, gây rối mắt",
            "Các bảng không được chú thích chi tiết về mục đích và cách sử dụng"
          ],
          cited_evidence: [
            "--- BẰNG CHỨNG [TABLE] (Trang 23 | Mục: 9.3.2 Các nhóm API chính)",
            "--- BẰNG CHỨNG [TABLE] (Trang 14 | Mục: 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow))",
            "--- BẰNG CHỨNG [TABLE] (Trang 32 | Mục: 12.1 Phân công nhiệm vụ)"
          ]
        },
        {
          id: "aae8331f-e551-4ec4-8475-359c8952cf49",
          run_index: 3,
          raw_score: 8.5,
          normalized_score: 0.85,
          cot_steps: [
            "<Bước 1: Phân tích yêu cầu tiêu chí và thang điểm>",
            "<Bước 2: Đối chiếu sự hiện diện và mức độ sâu sắc của bằng chứng trong bài nộp>",
            "<Bước 3: Xác định điểm mạnh cụ thể và các thiếu sót>",
            "<Bước 4: Tổng hợp nhận định chất lượng và quyết định điểm số>"
          ],
          rationale:
            "Bài nộp này trình bày một cách chi tiết và đầy đủ các bảng biểu, API, quy trình nghiệp vụ và phân công nhiệm vụ. Tuy nhiên, có một số điểm cần cải thiện về định dạng văn bản và trích dẫn không chính xác.",
          strengths: [
            "Bài nộp cung cấp thông tin chi tiết về API, quy trình nghiệp vụ và phân công nhiệm vụ",
            "Sử dụng bảng biểu để trình bày thông tin một cách rõ ràng và dễ hiểu"
          ],
          weaknesses: [
            "Định dạng văn bản không nhất quán, có nhiều trích dẫn không chính xác",
            "Trích dẫn không rõ ràng, thiếu thông tin về nguồn gốc"
          ],
          cited_evidence: [
            "--- BẰNG CHỨNG [TABLE] (Trang 23 | Mục: 9.3.2 Các nhóm API chính) ---",
            "--- BẰNG CHỨNG [TABLE] (Trang 14 | Mục: 8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow)) ---",
            "--- BẰNG CHỨNG [TABLE] (Trang 32 | Mục: 12.1 Phân công nhiệm vụ) ---"
          ]
        }
      ]
    }
  ],

  // =========================================================================
  // 3. TOÀN BỘ 5 GÓI BẰNG CHỨNG & 75 EVIDENCE ITEMS (evidence_packs.json)
  // =========================================================================
  evidence_packs: {
    "CRIT-1": {
      pack_id: "0afa8fb8-670d-4792-b469-16af253d7674",
      rubric_criterion_id: "00000000-0000-4000-8000-000000000011",
      created_at: "2026-10-30 09:45:52.383581+00:00",
      coverage: { criterion_code: "CRIT-1", evidence_count: 15, scoring_method: "geval", synthesized_length: 8783 },
      items: [
        { item_id: "0128a149-58fe-484e-967e-8677fa6c0994", block_type: "text", page_no: 3, section_title: "Mục lục", retrieval_score: 0.6136, text_snapshot: "9 Thiết Kế Chi Tiết ... 9.1 Class Diagram (17) ... 9.2 Mô tả thực thể chi tiết (9.2.1 Cinema, 9.2.2 Movie, 9.2.3 Screening & Booking, 9.2.4 Staff & Customer, 9.2.5 Products) ... 9.3 Thiết kế API (21) ... 9.4 Thiết kế giao diện UI/UX (24) ... 9.5 Sơ đồ tuần tự Sequence Diagrams (29) ... 10 Kế hoạch kiểm thử (10.1 Chiến lược, 10.2 Test Cases mẫu: Unit, Integration, Performance & Security, Xem báo cáo chi tiết) ... 11 Quản lý rủi ro ... 12 Kế hoạch dự án (12.1 Phân công, 12.2 Tiến độ, 12.3 Công cụ) ... 13 Mã nguồn dự án ... 14 Khai báo sử dụng AI trong dự án (14.1–14.4) ... 15 Kết luận và hướng phát triển ... TÀI LIỆU THAM KHẢO" },
        { item_id: "7d64dc0b-b03b-4634-af9b-297c2f09da0b", block_type: "table", page_no: 14, section_title: "8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow)", retrieval_score: 0.5318, text_snapshot: "<table><thead><tr><th>Quy tắc</th><th>Mô tả chi tiết</th></tr></thead><tbody><tr><td>Độ tuổi xem phim</td><td>Hệ thống bắt buộc hiển thị cảnh báo và yêu cầu xác nhận độ tuổi đối với các phim gắn nhãn T13, T16, T18. Nhân viên sẽ kiểm tra CCCD khi soát vé.</td></tr><tr><td>Hủy vé và Hoàn tiền</td><td>Khách hàng chỉ được phép hủy vé trước giờ chiếu ít nhất 60 phút. Tiền sẽ được hoàn lại dưới dạng điểm thành viên hoặc hoàn về tài khoản gốc tùy chính sách rạp.</td></tr><tr><td>Tích lũy điểm</td><td>Điểm thành viên được tính dựa trên tổng giá trị hóa đơn (sau khi trừ khuyến mãi). Tỷ lệ tích điểm mặc định là 5% cho khách hàng thường và 10% cho khách hàng VIP.</td></tr><tr><td>Xác thực vé (Check-in)</td><td>Mỗi vé tương ứng với một mã QR duy nhất. Sau khi mã QR đã được nhân viên quét xác nhận vào phòng, trạng thái vé sẽ chuyển thành 'Used' và không thể sử dụng lại.</td></tr></tbody></table>" },
        { item_id: "7daec4e7-a142-4c72-9c72-9762082d3d00", block_type: "table", page_no: 23, section_title: "9.3.2 Các nhóm API chính", retrieval_score: 0.4636, text_snapshot: "<table><thead><tr><th>Nhóm Endpoint</th><th>Chức năng chính</th></tr></thead><tbody><tr><td>/auth, /users</td><td>Xác thực JWT, đăng ký, đăng nhập, phân quyền RBAC</td></tr><tr><td>/movies, /catalogs</td><td>Quản lý danh mục phim, thể loại, định dạng 2D/3D</td></tr><tr><td>/branches, /rooms, /seats</td><td>Quản lý chi nhánh rạp, phòng chiếu, sơ đồ ghế (Standard, VIP, Sweetbox)</td></tr><tr><td>/showtimes, /orders, /payments</td><td>Quản lý lịch chiếu, đặt vé giữ ghế, thanh toán VNPay/Momo/ZaloPay</td></tr><tr><td>/food-drinks, /coupons</td><td>Quản lý combo bắp nước, mã giảm giá khuyến mãi</td></tr><tr><td>/customers, /employees, /work-shifts</td><td>Quản lý khách hàng, nhân viên, ca làm việc</td></tr><tr><td>/statistics, /files, /system-settings</td><td>Báo cáo thống kê doanh thu, upload media, cấu hình hệ thống</td></tr></tbody></table>" },
        { item_id: "134a91cf-f9bc-48d4-ae8a-1eebc0b11a58", block_type: "text", page_no: 4, section_title: "1.1 Bối cảnh nghiên cứu và lý do chọn đề tài", retrieval_score: 0.4318, text_snapshot: "Ngành công nghiệp điện ảnh và giải trí đang chứng kiến sự tăng trưởng mạnh mẽ cùng với sự thay đổi trong hành vi tiêu dùng của khách hàng. Người xem ngày càng có xu hướng tìm kiếm, đặt vé và thanh toán trực tuyến thay vì mua vé trực tiếp tại quây. Tuy nhiên, tại nhiều rạp chiếu phim, đặc biệt là các rạp quy mô vừa và nhỏ, hệ thống quản lý vẫn còn mang tính thủ công hoặc sử dụng các phần mềm rời rạc, thiếu tính đồng bộ." },
        { item_id: "0b17035c-828e-4fd8-81df-9ef551a919e8", block_type: "text", page_no: 4, section_title: "1.1 Bối cảnh nghiên cứu và lý do chọn đề tài", retrieval_score: 0.4318, text_snapshot: "Xuất phát từ thực tế trên, đề tài Cinema Management System (CMS) được lựa chọn nhằm nghiên cứu, phân tích và xây dựng một hệ thống phần mềm quản lý rập chiếu phim hiện đại, toàn diện và có khả năng triển khai trong thực tế." },
        { item_id: "38d6cd0a-6ca9-45b9-85fd-fe39cc5f90ba", block_type: "text", page_no: 13, section_title: "8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow)", retrieval_score: 0.4318, text_snapshot: "Quy trình đặt vế được thiết kế nhằm tối ưu hóa trải nghiệm người dùng và đảm bảo tính toàn vện dữ liệu trong môi trường đa người dùng." },
        { item_id: "43b3e4bb-a398-4c5e-a1f9-54820838a607", block_type: "text", page_no: 2, section_title: "Mục lục", retrieval_score: 0.6591, text_snapshot: "1 Giới thiệu chung (1.1–1.4) ... 2 Tổng quan hệ thống (2.1–2.2) ... 3 Mục tiêu dự án (Project Goals 3.1–3.2) ... 4 Phân tích nghiệp vụ (4.1 As-Is, 4.2 To-Be) ... 5 Kiến trúc hệ thống đề xuất (5.1–5.2) ... 6 Yêu cầu chức năng (6.1–6.4) ... 7 Yêu cầu phi chức năng (7.1–7.6) ... 8 Use-case (8.1 Customer, 8.2 Staff and Manager, 8.3 Admin)." },
        { item_id: "866bc552-7278-486c-a6e1-cb2331648ff0", block_type: "text", page_no: 4, section_title: "1.1 Bối cảnh nghiên cứu và lý do chọn đề tài", retrieval_score: 0.3864, text_snapshot: "1.1 Bối cảnh nghiên cứu và lý do chọn đề tài" },
        { item_id: "d7720999-cf59-437e-87fb-687fd6f15fff", block_type: "text", page_no: 34, section_title: "14.2 Phạm vi đóng góp", retrieval_score: 0.3864, text_snapshot: "10. Hỗ trợ thiết kế bối cảnh (backgrounds). Các hình ảnh này đã được nhóm phát triển tinh chỉnh và biên tập lại để đảm bảo tính thẩm mỹ và phong cách nghệ thuật đồng nhất của trò chơi." },
        { item_id: "7088470d-5d20-4ed3-8e83-419b306f4c56", block_type: "text", page_no: 4, section_title: "1.1 Bối cảnh nghiên cứu và lý do chọn đề tài", retrieval_score: 0.3409, text_snapshot: "Những hạn chế phổ biến bao gồm: khó kiểm soát số lượng ghế trống theo thời gian thực, dễ xảy ra trùng lịch chiếu, báo cáo doanh thu chậm và thiếu dữ liệu hỗ trợ ra quyết định. Điều này không chỉ làm giảm hiệu quả vận hành mà còn ảnh hưởng tiêu cực đến trải nghiệm khách hàng." },
        { item_id: "9cd322d3-1e6e-446e-b206-b39cd9116db8", block_type: "text", page_no: 4, section_title: "1.2 Mục tiêu tài liệu", retrieval_score: 0.3409, text_snapshot: "1.2 Mục tiêu tài liệu" },
        { item_id: "f8996044-8ae9-4ac2-9d8e-58caa9a083d3", block_type: "text", page_no: 4, section_title: "1.2 Mục tiêu tài liệu", retrieval_score: 0.3409, text_snapshot: "Mô tả đầy đủ bối cảnh, mục tiêu và phạm vi của hệ thống." },
        { item_id: "05b70e0f-588c-4091-aff3-f553d908c294", block_type: "text", page_no: 4, section_title: "1.2 Mục tiêu tài liệu", retrieval_score: 0.3409, text_snapshot: "Làm cơ sở cho các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai." },
        { item_id: "6f18a084-912e-46db-88e0-f16151b9d2d4", block_type: "text", page_no: 4, section_title: "1.2 Mục tiêu tài liệu", retrieval_score: 0.3409, text_snapshot: "• Phục vụ đánh giá học phần, đồ án môn học." },
        { item_id: "cb8a977c-0198-456e-afc5-6809a795506e", block_type: "text", page_no: 4, section_title: "1.3 Phạm vi hệ thống", retrieval_score: 0.3409, text_snapshot: "Hệ thống CMS tập trung vào việc quản lý nghiệp vụ cốt lõi của một hoặc nhiều rạp chiếu phim, bao gồm: quản lý phim, phòng chiếu, lịch chiếu, bán vé, thanh toán, người dùng và báo cáo. Các chức năng ngoài phạm vi như sản xuất phim hoặc phân phối phim không được xem xét trong đề tài này." }
      ]
    },

    "CRIT-2": {
      pack_id: "8b913c2a-a0d1-4190-95c5-87d6b12cc7ff",
      rubric_criterion_id: "00000000-0000-4000-8000-000000000012",
      created_at: "2026-10-30 09:45:52.383581+00:00",
      coverage: { criterion_code: "CRIT-2", evidence_count: 15, scoring_method: "geval", synthesized_length: 6511 },
      items: [
        { item_id: "a1f6305a-9cc6-41ea-ba62-7a7883ec91df", block_type: "text", page_no: 4, section_title: "2 Tổng quan hệ thống", retrieval_score: 0.3125, text_snapshot: "2 Tổng quan hệ thống" },
        { item_id: "d9632508-0355-4d20-950f-aef3b7e61e97", block_type: "text", page_no: 4, section_title: "1.1 Bối cảnh nghiên cứu và lý do chọn đề tài", retrieval_score: 0.4062, text_snapshot: "Ngành công nghiệp điện ảnh và giải trí đang chứng kiến sự tăng trưởng mạnh mẽ cùng với sự thay đổi trong hành vi tiêu dùng của khách hàng. Người xem ngày càng có xu hướng tìm kiếm, đặt vé và thanh toán trực tuyến thay vì mua vé trực tiếp tại quây. Tuy nhiên, tại nhiều rạp chiếu phim, đặc biệt là các rạp quy mô vừa và nhỏ, hệ thống quản lý vẫn còn mang tính thủ công hoặc sử dụng các phần mềm rời rạc, thiếu tính đồng bộ." },
        { item_id: "49be944e-37d9-4278-8981-19e15efbb236", block_type: "table", page_no: 14, section_title: "8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow)", retrieval_score: 0.5062, text_snapshot: "<table><thead><tr><th>Quy tắc nghiệp vụ</th><th>Chi tiết</th></tr></thead><tbody><tr><td>Độ tuổi xem phim</td><td>Cảnh báo và xác nhận độ tuổi T13, T16, T18; kiểm tra CCCD khi soát vé.</td></tr><tr><td>Hủy vé & Hoàn tiền</td><td>Hủy trước giờ chiếu ít nhất 60 phút; hoàn điểm thành viên hoặc tài khoản gốc.</td></tr><tr><td>Tích lũy điểm</td><td>5% cho khách hàng thường, 10% cho khách hàng VIP.</td></tr><tr><td>Xác thực vé (Check-in)</td><td>Quét mã QR duy nhất, chuyển trạng thái thành 'Used'.</td></tr></tbody></table>" },
        { item_id: "c5928953-afe5-4a9a-9cf2-fdee14e52eac", block_type: "text", page_no: 4, section_title: "1.1 Bối cảnh nghiên cứu và lý do chọn đề tài", retrieval_score: 0.375, text_snapshot: "Xuất phát từ thực tế trên, đề tài Cinema Management System (CMS) được lựa chọn nhằm nghiên cứu, phân tích và xây dựng một hệ thống phần mềm quản lý rập chiếu phim hiện đại, toàn diện và có khả năng triển khai trong thực tế." },
        { item_id: "43f589af-a0bf-44b8-9018-6ab98bfe02dd", block_type: "text", page_no: 4, section_title: "1.4 Bối cảnh dự án", retrieval_score: 0.375, text_snapshot: "Trong bối cảnh số hóa mạnh mẽ của ngành công nghiệp giải trí, các rập chiếu phim đang đối mặt với nhiều hạn chế từ phương thức quản lý truyền thống như bán vẻ thù công, quản lý lịch chiếu bằng bằng tính rời rạc và thiếu khả năng phân tích dữ liệu theo thời gian thực. Những vấn đề này dẫn đến sai sót vận hành, giảm trải nghiệm khác hàng và hạn chế khả năng mở rộng kinh doanh. Dự án Cinema Management System (CMS) được xây dựng nhằm phát triển một hệ thống phần mềm quản lý rập chiếu phim toàn diện, hiện đại, hỗ trợ vận hành đa cơ sở, tối ưu hóa quy trình nghiệp vụ và nâng cao trải nghiệm người dùng." },
        { item_id: "c6a3ad70-8337-44be-8b4d-0e24d31ed46a", block_type: "table", page_no: 31, section_title: "10.2.2 Integration Test (Kiểm thử tích hợp)", retrieval_score: 0.35, text_snapshot: "<table><thead><tr><th>Mã TC</th><th>Kịch bản</th><th>Kết quả mong đợi</th><th>Trạng thái</th></tr></thead><tbody><tr><td>TC-INTEG-01</td><td>GET /api/v1/movies</td><td>Trả về 200 OK và JSON hợp lệ</td><td>Pass</td></tr><tr><td>TC-INTEG-02</td><td>POST /api/v1/movies (Admin)</td><td>Trả về 201 Created</td><td>Pass</td></tr><tr><td>TC-INTEG-03</td><td>Truy cập API bảo mật không token</td><td>Trả về 401 Unauthorized</td><td>Pass</td></tr></tbody></table>" },
        { item_id: "95fafe4e-c879-40cc-9195-9b145937bd4a", block_type: "table", page_no: 32, section_title: "12.1 Phân công nhiệm vụ", retrieval_score: 0.35, text_snapshot: "<table><thead><tr><th>Thành viên</th><th>MSSV</th><th>Nhiệm vụ</th></tr></thead><tbody><tr><td>Nguyễn Văn Bảo</td><td>2433037</td><td>Triển khai Backend API, Thiết kế Database, Thiết kế giao diện Dashboard, Mockup FE/API</td></tr><tr><td>Nguyễn Vũ Mai Anh</td><td>2310133</td><td>Thiết kế Database, Mockup FE theo figma Dashboard, Mockup API Dashboard</td></tr><tr><td>Mai Trịnh Thiên Ân</td><td>2310182</td><td>Thiết kế giao diện Customer, Mockup FE theo figma Dashboard, Mockup API Dashboard</td></tr></tbody></table>" },
        { item_id: "a0322afa-219a-4d30-baa4-69fb1899e16d", block_type: "text", page_no: 2, section_title: "Mục lục", retrieval_score: 0.3438, text_snapshot: "Nội dung Mục lục từ Mục 1 Giới thiệu chung đến 8.3 Use-case diagram and Use-case scenario Admin." },
        { item_id: "a4b0ea84-ec87-4695-8d9a-077eed2cfe60", block_type: "text", page_no: 4, section_title: "1.1 Bối cảnh nghiên cứu và lý do chọn đề tài", retrieval_score: 0.3438, text_snapshot: "Những hạn chế phổ biến bao gồm: khó kiểm soát số lượng ghế trống theo thời gian thực, dễ xảy ra trùng lịch chiếu, báo cáo doanh thu chậm và thiếu dữ liệu hỗ trợ ra quyết định. Điều này không chỉ làm giảm hiệu quả vận hành mà còn ảnh hưởng tiêu cực đến trải nghiệm khách hàng." },
        { item_id: "37854ed6-5b0e-4ced-b133-1e94cd847612", block_type: "text", page_no: 5, section_title: "3.1 Mục tiêu tổng quát", retrieval_score: 0.3438, text_snapshot: "Xây dựng một hệ thống quản lý rập chiếu phim ổn định, bảo mật, dễ sử dụng và có khả năng mở rộng, thay thế hoàn toàn các quy trình thủ công truyền thống." },
        { item_id: "79a4c895-9943-4ede-9615-5cf817ffd073", block_type: "text", page_no: 13, section_title: "8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow)", retrieval_score: 0.3438, text_snapshot: "Quy trình đặt vế được thiết kế nhằm tối ưu hóa trải nghiệm người dùng và đảm bảo tính toàn vện dữ liệu trong môi trường đa người dùng." },
        { item_id: "d54f8e20-47ef-4a24-a20e-ce40c2f0d7c5", block_type: "text", page_no: 15, section_title: "8.2.1 Phân tích quy trình vận hành", retrieval_score: 0.3438, text_snapshot: "8.2.1 Phân tích quy trình vận hành" },
        { item_id: "0c7b19d0-00b1-4f5e-ab65-e4ec5d448095", block_type: "text", page_no: 18, section_title: "9.2.1 Phân hệ Cinema (Quản lý Rap)", retrieval_score: 0.3438, text_snapshot: "- phoneNumbers: Danh sách các số điện thoại liên lạc (thuộc tính đa trị)." },
        { item_id: "89728e0c-839f-4819-94a6-fa6029e08c6a", block_type: "text", page_no: 36, section_title: "TÀI LIỆU THAM KHẢO", retrieval_score: 0.3438, text_snapshot: "TÀI LIỆU THAM KHẢO" },
        { item_id: "441ff5ba-6247-4d7e-8592-583c591c3789", block_type: "text", page_no: 4, section_title: "1.2 Mục tiêu tài liệu", retrieval_score: 0.3125, text_snapshot: "1.2 Mục tiêu tài liệu" }
      ]
    },

    "CRIT-3": {
      pack_id: "8189b0ae-cc6b-4cd9-ace0-f71d50f8e8bb",
      rubric_criterion_id: "00000000-0000-4000-8000-000000000013",
      created_at: "2026-10-30 09:45:52.383581+00:00",
      coverage: { criterion_code: "CRIT-3", evidence_count: 15, scoring_method: "geval", synthesized_length: 4625 },
      items: [
        { item_id: "5340f243-8f13-4bd2-aae4-568874efb905", block_type: "text", page_no: 18, section_title: "9.2 Mô tả thực thể chi tiết", retrieval_score: 0.3269, text_snapshot: "9.2 Mô tả thực thể chi tiết" },
        { item_id: "f43a5c84-ca66-487a-993c-abe9dd70efb6", block_type: "text", page_no: 4, section_title: "1.3 Phạm vi hệ thống", retrieval_score: 0.4038, text_snapshot: "Hệ thống CMS tập trung vào việc quản lý nghiệp vụ cốt lõi của một hoặc nhiều rạp chiếu phim, bao gồm: quản lý phim, phòng chiếu, lịch chiếu, bán vé, thanh toán, người dùng và báo cáo. Các chức năng ngoài phạm vi như sản xuất phim hoặc phân phối phim không được xem xét trong đề tài này." },
        { item_id: "d051dde1-15ab-47dd-837f-c2b15c35d77f", block_type: "text", page_no: 6, section_title: "5 Kiến trúc hệ thống đề xuất", retrieval_score: 0.4038, text_snapshot: "5 Kiến trúc hệ thống đề xuất" },
        { item_id: "fcc2fc0f-f1da-4728-8c64-25ee02bb0a8f", block_type: "table", page_no: 31, section_title: "10.1 Chiến lược kiểm thử", retrieval_score: 0.3885, text_snapshot: "<table><thead><tr><th>Loại kiểm thử</th><th>Phạm vi</th><th>Công cụ</th></tr></thead><tbody><tr><td>Unit Test</td><td>Service & Repository</td><td>JUnit 5, Mockito</td></tr><tr><td>Integration Test</td><td>API Endpoints, DB</td><td>Spring Boot Test</td></tr><tr><td>Performance Test</td><td>Load & Stress test</td><td>Apache JMeter</td></tr><tr><td>Security Test</td><td>OWASP Top 10</td><td>OWASP ZAP</td></tr></tbody></table>" },
        { item_id: "2afaf198-7fbf-4141-832f-4d75165c500f", block_type: "text", page_no: 6, section_title: "4.2 Giải pháp đề xuất (To-Be)", retrieval_score: 0.3654, text_snapshot: "4.2 Giải pháp đề xuất (To-Be)" },
        { item_id: "63b18f71-da55-40e7-af33-522c9f673d8d", block_type: "text", page_no: 18, section_title: "9 Thiết Kế Chi Tiết", retrieval_score: 0.3654, text_snapshot: "9 Thiết Kế Chi Tiết" },
        { item_id: "db485908-59b9-45e8-a6cd-d1a4d6ec6c91", block_type: "text", page_no: 5, section_title: "2.1 Mô tả hệ thống", retrieval_score: 0.3269, text_snapshot: "Trường Đại Học Bách Khoa Tp. Hồ Chí Minh Khoa Khoa Học và Kỹ Thuật Máy Tính" },
        { item_id: "9d0371dd-3293-4d51-a3a6-733e6555c79d", block_type: "text", page_no: 6, section_title: "5.1 Tổng quan kiến trúc", retrieval_score: 0.3269, text_snapshot: "5.1 Tổng quan kiến trúc" },
        { item_id: "4a7c1645-3414-483e-a6a9-5ce762050944", block_type: "text", page_no: 18, section_title: "9.2 Mô tả thực thể chi tiết", retrieval_score: 0.3269, text_snapshot: "Phần thiết kế dữ liệu được chia theo các phân hệ chính để dễ quản lý, mở rộng và triển khai độc lập giữa các nhóm chức năng." },
        { item_id: "1bf35cea-0136-4d32-b5fc-a52aa3f1bebe", block_type: "text", page_no: 32, section_title: "10.2.4 Xem báo cáo chi tiết", retrieval_score: 0.3269, text_snapshot: "10.2.4 Xem báo cáo chi tiết" },
        { item_id: "a50bff5c-924d-4654-a1fd-7d103942f2af", block_type: "text", page_no: 32, section_title: "10.2.4 Xem báo cáo chi tiết", retrieval_score: 0.3269, text_snapshot: "Sau khi chạy test, báo cáo chi tiết (HTML) được tạo tại đường dẫn: cms-backend/target/site/surefire-report.htm" },
        { item_id: "d42fec0d-278a-4aea-a6aa-e81282f6034c", block_type: "text", page_no: 35, section_title: "15.1 Kết luận", retrieval_score: 0.3077, text_snapshot: "Đồ án đã trình bày toàn diện quá trình phân tích, thiết kế và đề xuất giải pháp cho Hệ thống quản lý rập chiếu phim CMS. Hệ thống được xây dựng trên kiến thức phân tầng hiện đại (Spring Boot + React/Next.js + RDBMS + Redis), đáp ứng đầy đủ các yêu cầu nghiệp vụ cốt lôi: quản lý phim, lịch chiếu, phòng chiếu, đặt vẻ trực tuyến, thanh toán điện tử và báo cáo doanh thu. Các yêu cầu phi chức năng về hiệu năng, bảo mật, khả năng mở rộng và trải nghiệm người dùng đều được thiết kế bám sát các tiêu chuẩn công nghiệp (OWASP, WCAG 2.1, JWT/RBAC)..." },
        { item_id: "7b460f56-bf38-4802-96ff-99ab2f23b043", block_type: "table", page_no: 12, section_title: "7.6 Bảo trì & hỗ trợ (Maintainability)", retrieval_score: 0.2923, text_snapshot: "<table><thead><tr><th> thành phần Use-case Đặt vé</th><th>Chi tiết</th></tr></thead><tbody><tr><td>Main Steps (11 bước)</td><td>Chọn phim → Hiển thị suất chiếu → Chọn suất chiếu → Hiển thị sơ đồ ghế (Standard, VIP, Sweetbox) → Chọn ghế & Tiếp tục → Hiển thị combo bắp nước → Chọn dịch vụ & mã giảm giá → Tính tổng tiền → Chọn phương thức thanh toán (VNPay, Momo, ZaloPay, thẻ tín dụng) → Xử lý giao dịch → Sinh mã QR & gửi email.</td></tr><tr><td>Post conditions</td><td>Vé lưu hệ thống gắn mã QR, xem trong 'Vé của tôi', ghi nhận doanh thu.</td></tr><tr><td>Exception flow</td><td>EF5a (Ghế đã được đặt), EF8a (Thanh toán thất bại), EF9a (Hết thời gian giữ ghế 5-10 phút).</td></tr><tr><td>Alternative flow</td><td>AF7a (Mã giảm giá không hợp lệ hoặc hết hạn).</td></tr></tbody></table>" },
        { item_id: "568d4cd3-90dc-4ef6-bc60-42db2e58371a", block_type: "text", page_no: 1, section_title: "Hệ thống rap phim CMS", retrieval_score: 0.2885, text_snapshot: "Hệ thống rap phim CMS" },
        { item_id: "75994c65-1f76-4d9f-a312-99266c59f64b", block_type: "text", page_no: 1, section_title: "Hệ thống rap phim CMS", retrieval_score: 0.2885, text_snapshot: "TP. HỒ CHÍ MINH, 2026" }
      ]
    },

    "CRIT-4": {
      pack_id: "7f458105-cc73-43c8-b7b0-315e0ed8b972",
      rubric_criterion_id: "00000000-0000-4000-8000-000000000014",
      created_at: "2026-10-30 09:45:52.383581+00:00",
      coverage: { criterion_code: "CRIT-4", evidence_count: 15, scoring_method: "geval", synthesized_length: 8866 },
      items: [
        { item_id: "773134c4-018a-4b7a-be86-1908a08b011a", block_type: "text", page_no: 35, section_title: "15.1 Kết luận", retrieval_score: 0.6346, text_snapshot: "Đoạn tổng kết công nghệ (Spring Boot + React/Next.js + RDBMS + Redis) và tiêu chuẩn công nghiệp (OWASP, WCAG 2.1, JWT/RBAC)." },
        { item_id: "241acc98-bb38-4bfc-9c50-c419bc873e11", block_type: "table", page_no: 31, section_title: "10.2.1 Unit Test (Kiểm thử đơn vị)", retrieval_score: 0.5038, text_snapshot: "<table><thead><tr><th>Mã TC</th><th>Kịch bản</th><th>Kết quả</th><th>Trạng thái</th></tr></thead><tbody><tr><td>TC-UNIT-01</td><td>Lấy danh sách phim thành công</td><td>Trả về List&lt;MovieResponse&gt; đầy đủ</td><td>Pass</td></tr><tr><td>TC-UNIT-02</td><td>Lấy phim theo ID không tồn tại</td><td>Ném lỗi AppException (404)</td><td>Pass</td></tr><tr><td>TC-UNIT-03</td><td>Xóa phim tồn tại</td><td>Xóa trong DB và đồng bộ Elasticsearch</td><td>Pass</td></tr><tr><td>TC-UNIT-04</td><td>Xóa phim không tồn tại</td><td>Ném lỗi 404, không gọi xóa DB</td><td>Pass</td></tr></tbody></table>" },
        { item_id: "7065be6c-5ed8-49b3-a650-62a3acd2beba", block_type: "table", page_no: 32, section_title: "Quản lý rủi ro", retrieval_score: 0.5038, text_snapshot: "<table><thead><tr><th>Rủi ro</th><th>Biện pháp giảm thiểu</th></tr></thead><tbody><tr><td>Race condition khi đặt ghế đồng thời</td><td>Sử dụng Redis distributed lock và transaction database.</td></tr><tr><td>Tấn công SQL Injection / XSS</td><td>Sử dụng prepared statement, validate input, thoát ký tự đầu ra.</td></tr><tr><td>Gián đoạn cổng thanh toán</td><td>Tích hợp nhiều cổng dự phòng (VNPay, Momo, ZaloPay), retry và rollback.</td></tr><tr><td>Trễ tiến độ phát triển</td><td>Áp dụng Scrum, theo dõi tiến độ qua Trello / Jira hàng tuần.</td></tr><tr><td>Mất dữ liệu</td><td>Backup hàng ngày, replication database, lưu trữ off-site.</td></tr></tbody></table>" },
        { item_id: "207c50cd-30bf-4a22-9b49-22a18d7166d8", block_type: "text", page_no: 18, section_title: "9.2 Mô tả thực thể chi tiết", retrieval_score: 0.4808, text_snapshot: "Phần thiết kế dữ liệu được chia theo các phân hệ chính để dễ quản lý, mở rộng và triển khai độc lập giữa các nhóm chức năng." },
        { item_id: "d873546e-0659-4584-a16a-c250d10f2061", block_type: "table", page_no: 31, section_title: "10.2.2 Integration Test (Kiểm thử tích hợp)", retrieval_score: 0.4654, text_snapshot: "<table><thead><tr><th>Mã TC</th><th>Endpoint</th><th>Kết quả</th></tr></thead><tbody><tr><td>TC-INTEG-01</td><td>GET /api/v1/movies</td><td>200 OK (Pass)</td></tr><tr><td>TC-INTEG-02</td><td>POST /api/v1/movies (Admin)</td><td>201 Created (Pass)</td></tr><tr><td>TC-INTEG-03</td><td>Truy cập không token</td><td>401 Unauthorized (Pass)</td></tr></tbody></table>" },
        { item_id: "abe8b7d9-2641-4030-bbd7-13ff7e575e86", block_type: "text", page_no: 15, section_title: "8.2.3 Quản trị trạng thái và bảo toàn giao dịch", retrieval_score: 0.4423, text_snapshot: "• Phân quyền thực thi: Quy trình này chỉ dành cho vai trò quản lý nhằm ngăn người dùng không đủ quyền can thiệp vào kế hoạch vận hành của chi nhánh." },
        { item_id: "d19769f3-82e1-4058-bd67-3578e2ff8168", block_type: "table", page_no: 32, section_title: "12.1 Phân công nhiệm vụ", retrieval_score: 0.4269, text_snapshot: "<table><thead><tr><th>Thành viên</th><th>MSSV</th><th>Vai trò</th></tr></thead><tbody><tr><td>Nguyễn Văn Bảo</td><td>2433037</td><td>Backend API, DB, Dashboard</td></tr><tr><td>Nguyễn Vũ Mai Anh</td><td>2310133</td><td>DB, Mockup FE/API Dashboard</td></tr><tr><td>Mai Trịnh Thiên Ân</td><td>2310182</td><td>UI Customer, Mockup FE/API</td></tr></tbody></table>" },
        { item_id: "961054f9-79a1-43de-baaa-8c6060f7c3a2", block_type: "text", page_no: 3, section_title: "Mục lục", retrieval_score: 0.4231, text_snapshot: "Nội dung Mục lục từ Mục 9 Thiết Kế Chi Tiết đến TÀI LIỆU THAM KHẢO." },
        { item_id: "5d45bf63-d793-4ba7-93f5-b6443d2bf522", block_type: "table", page_no: 23, section_title: "9.3.2 Các nhóm API chính", retrieval_score: 0.4077, text_snapshot: "Bảng HTML 18 nhóm API chính (/auth -> /system-settings)." },
        { item_id: "3c6e00a3-f8e2-4abf-adee-d0f0a515df70", block_type: "text", page_no: 4, section_title: "1.2 Mục tiêu tài liệu", retrieval_score: 0.4038, text_snapshot: "Làm cơ sở cho các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai." },
        { item_id: "ad34b9e3-b813-4d35-a29c-6698ca4e55a2", block_type: "text", page_no: 15, section_title: "8.2.1 Phân tích quy trình vận hành", retrieval_score: 0.4038, text_snapshot: "Đồng bộ hóa hạ tầng: Quy trình quản lý phụ thuộc vào cấu trúc phòng chiếu và sơ đồ ghế đã được thiết lập sẵn, bảo đảm mọi suất chiếu đều có không gian vật lý tương ứng." },
        { item_id: "e7cb7d73-1727-4e12-8d36-dc2c4601ff2c", block_type: "text", page_no: 34, section_title: "14 Khai báo sử dụng AI trong dự án", retrieval_score: 0.4038, text_snapshot: "Trong quá trình thực hiện đồ án, nhóm có sử dụng công cụ Trí tuệ Nhân tạo (AI) như một nguồn hỗ trợ. Việc sử dụng AI được khai báo minh bạch và cụ thể như sau:" },
        { item_id: "f5ef2846-8134-42ab-82e5-c1db227f2dc7", block_type: "table", page_no: 31, section_title: "10.1 Chiến lược kiểm thử", retrieval_score: 0.3885, text_snapshot: "Bảng HTML Chiến lược kiểm thử: Unit Test, Integration Test, Performance Test, Security Test." },
        { item_id: "05f01afc-1438-4a6c-8b75-3ec6d8b2fdbe", block_type: "text", page_no: 15, section_title: "8.2.3 Quản trị trạng thái và bảo toàn giao dịch", retrieval_score: 0.3654, text_snapshot: "Khóa dữ liệu vận hành: Ngay khi suất chiếu phát sinh vẻ bán đầu tiên, hệ thống sẽ khóa các thông tin trọng yếu của suất chiếu để bảo toàn tính nhất quán cho đơn hàng." },
        { item_id: "b60d7b01-dfbd-4c10-a894-2a965f32c217", block_type: "text", page_no: 16, section_title: "8.2.3 Quản trị trạng thái và bảo toàn giao dịch", retrieval_score: 0.3654, text_snapshot: "Cấp nhất hiện thị thời gian thực: Mọi thay đổi của lịch chiếu phải được phản hồi ngay lên giao diện đặt vẻ của khách hàng và giao diện bán vẻ của nhân viên tại quầy." }
      ]
    },

    "CRIT-5": {
      pack_id: "0a0bfce6-5ced-4627-bd2e-4b09d6cd25dc",
      rubric_criterion_id: "00000000-0000-4000-8000-000000000015",
      created_at: "2026-10-30 09:45:52.383581+00:00",
      coverage: { criterion_code: "CRIT-5", evidence_count: 15, scoring_method: "geval", synthesized_length: 5742 },
      items: [
        { item_id: "4d58eef5-5385-4ac2-858a-33e354b0eb59", block_type: "table", page_no: 23, section_title: "9.3.2 Các nhóm API chính", retrieval_score: 0.5687, text_snapshot: "Bảng HTML 18 nhóm API chính (/auth -> /system-settings)." },
        { item_id: "f57010ca-b673-4ca5-ad84-42262182f1e1", block_type: "table", page_no: 14, section_title: "8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow)", retrieval_score: 0.475, text_snapshot: "Bảng HTML 4 quy tắc nghiệp vụ: Độ tuổi xem phim, Hủy vé và Hoàn tiền, Tích lũy điểm, Xác thực vé (Check-in)." },
        { item_id: "8e9b12b2-fb27-4f79-b50f-5e33c737d928", block_type: "table", page_no: 32, section_title: "12.1 Phân công nhiệm vụ", retrieval_score: 0.4125, text_snapshot: "Bảng HTML Phân công nhiệm vụ 3 thành viên." },
        { item_id: "1d209419-851f-4ca4-9cd6-eb2f2f2c54b0", block_type: "text", page_no: 14, section_title: "8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow)", retrieval_score: 0.3438, text_snapshot: "8.1.3 Bảng quy tắc nghiệp vụ (Business Rules)" },
        { item_id: "ee61a16d-e793-4d21-970c-ef487d6a41f6", block_type: "text", page_no: 19, section_title: "9.2.1.4 SystemSetting (Cấu hình hệ thống)", retrieval_score: 0.3438, text_snapshot: "- currency, currencyFormat: Đơn vị và định dạng tiền tệ." },
        { item_id: "7e8948c2-f255-4807-bcd0-452ffd1095f7", block_type: "text", page_no: 33, section_title: "12.3 Công cụ và quy trình làm việc", retrieval_score: 0.3438, text_snapshot: "12.3 Công cụ và quy trình làm việc" },
        { item_id: "d31d2380-31e9-43b9-a2fd-600fce98260e", block_type: "text", page_no: 7, section_title: "5.2 Mô hình phân tầng", retrieval_score: 0.3125, text_snapshot: "Trường Đại Học Bách Khoa Tp. Hồ Chí Minh Khoa Khoa Học và Kỹ Thuật Máy Tính" },
        { item_id: "b1af741a-4659-43f0-8502-3c3a4fe8c7e2", block_type: "text", page_no: 13, section_title: "8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow)", retrieval_score: 0.3125, text_snapshot: "8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow)" },
        { item_id: "db2b9347-d10b-4f56-bdda-d19ee3e79359", block_type: "text", page_no: 13, section_title: "8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow)", retrieval_score: 0.3125, text_snapshot: "Quy trình đặt vế được thiết kế nhằm tối ưu hóa trải nghiệm người dùng và đảm bảo tính toàn vện dữ liệu trong môi trường đa người dùng." },
        { item_id: "3885236b-f0c8-4838-ab74-4790dbee937b", block_type: "text", page_no: 13, section_title: "8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow)", retrieval_score: 0.3125, text_snapshot: "Hệ thống cho phép người dùng lọc phim theo chi nhánh rạp, ngày chiếu và định dạng (2D/3D)." },
        { item_id: "da6efa14-32f7-4b42-956a-3328d0179a4c", block_type: "text", page_no: 14, section_title: "8.1.2 Quy trình nghiệp vụ Đặt vé (Booking Workflow)", retrieval_score: 0.3125, text_snapshot: "Trường Đại Học Bách Khoa Tp. Hồ Chí Minh Khoa Khoa Học và Kỹ Thuật Máy Tính" },
        { item_id: "d3a6fbfa-87a0-471c-b6ec-8c5daeb19164", block_type: "text", page_no: 15, section_title: "8.2.1 Phân tích quy trình vận hành", retrieval_score: 0.3125, text_snapshot: "8.2.1 Phân tích quy trình vận hành" },
        { item_id: "a31f2a56-f355-4105-93a6-0b569bf5d13b", block_type: "text", page_no: 15, section_title: "8.2.1 Phân tích quy trình vận hành", retrieval_score: 0.3125, text_snapshot: "Ràng buộc với thực thể phim: Lịch chiếu chỉ được khởi tạo thành công nếu ngày chiếu năm trong khoảng thời gian công chiếu của phim." },
        { item_id: "490a626c-b1c6-4ea0-8d55-24ca19b023d9", block_type: "text", page_no: 15, section_title: "8.2.1 Phân tích quy trình vận hành", retrieval_score: 0.3125, text_snapshot: "Đồng bộ hóa hạ tầng: Quy trình quản lý phụ thuộc vào cấu trúc phòng chiếu và sơ đồ ghế đã được thiết lập sẵn, bảo đảm mọi suất chiếu đều có không gian vật lý tương ứng." },
        { item_id: "49926b76-6c10-430a-8d64-de825d041caa", block_type: "text", page_no: 22, section_title: "9.3.1 Quy ước API", retrieval_score: 0.3125, text_snapshot: "RESTful API, dữ liệu trao đổi ở định dạng JSON." }
      ]
    }
  }
};
```

