# Bộ Script Prompt Thiết Kế Figma — Màn Hình "Kiểm Định Trích Dẫn" (Pipeline 2)

Tài liệu này chứa **toàn bộ Script Prompt thiết kế UI trên Figma** (dành cho **Figma AI / FirstDraft / Make / UX Pilot / v0 / Galileo AI**), bám sát **100% bố cục, màu sắc và phong cách thiết kế trong ảnh mẫu** (`Kiểm định trích dẫn - UniSystem DACN · GRADEFOLIO`), đồng thời nhúng **100% dữ liệu thực tế** từ 6 file đầu ra của Pipeline 2 trong [`FE_PIPELINE2_DATA_GUIDE.md`](./FE_PIPELINE2_DATA_GUIDE.md).

---

## 1. Hệ Thống Màu Sắc, Typography & Design Tokens (Chuẩn Theo Ảnh Mẫu)

Khi thiết lập **Variables / Styles** trong Figma hoặc đưa vào Prompt, sử dụng đúng hệ màu và thông số sau:

| Nhóm Token | Tên Token | Mã màu / Giá trị | Mục đích sử dụng trên UI |
| :--- | :--- | :--- | :--- |
| **Canvas & Surface** | `bg-canvas` | `#F8FAFC` | Nền vùng nội dung chính bên phải Sidebar |
| | `bg-surface` | `#FFFFFF` | Nền Sidebar, Top Header, các thẻ KPI, cột Danh sách Claim & cột Đối chiếu |
| | `bg-subtle` | `#F1F5F9` | Nền thanh chuyển Tab, chip lọc mặc định, hộp Kết luận AI Judge |
| | `border-default` | `#E5E7EB` (`1px solid`) | Viền mảnh của các Card, Sidebar, Topbar, Divider |
| **Brand (Forest Green)** | `brand-primary` | `#14532D` | Nút chính (`✓ Đánh dấu đã xem`), Tab đang chọn (`Trích dẫn`) |
| | `brand-nav-active-bg` | `#EAF5F0` | Nền mục Sidebar đang chọn (`Bài đánh giá`) |
| | `brand-callout-bg` | `#EAF6EE` (viền `#C6E7D1`) | Thẻ nhắc nhở ở đáy Sidebar (`Bằng chứng là trọng tâm`) |
| | `claim-selected-bg` | `#F0FDF4` (viền `#15803D` `1.5px`) | Thẻ Claim đang được chọn trong cột `Danh sách claim` |
| **Verdict: `SUPPORT`** | `support-text` | `#15803D` | Số KPI `04`, chữ trong Badge `SUPPORT`, icon tài liệu PDF |
| | `support-badge-bg` | `#DCFCE7` | Nền pill badge `SUPPORT` |
| | `support-quote-bg` | `#F0FDF4` (viền `#BBF7D0`) | Nền hộp trích dẫn Claim khi phán quyết là `SUPPORT` |
| **Verdict: `REFUTE`** | `refute-text` | `#B91C1C` | Số KPI `00`, chữ trong Badge `REFUTE` |
| | `refute-badge-bg` | `#FEE2E2` | Nền pill badge `REFUTE` |
| | `refute-quote-bg` | `#FEF2F2` (viền `#FECACA`) | Nền hộp trích dẫn Claim khi phán quyết là `REFUTE` |
| **Verdict: `NEI`** | `nei-text` | `#B45309` | Số KPI `01`, chữ trong Badge `NEI` và `Cần xem xét` |
| | `nei-badge-bg` | `#FEF3C7` | Nền pill badge `NEI`, pill `Cần xem xét` |
| | `nei-quote-bg` | `#FFFBEB` (viền `#FDE68A`) | Nền hộp trích dẫn Claim khi phán quyết là `NEI` (`[8]`) |
| **Typography** | `font-sans` | `Inter` / `Plus Jakarta Sans` | Toàn bộ tiêu đề, nhãn, bảng, badge, nút bấm |
| | `font-serif-italic` | `Newsreader` / `Lora` / `Georgia` (*Italic*) | Câu trích dẫn nguyên văn trong hộp `CLAIM TRONG BÁO CÁO` |
| | `font-mono` | `JetBrains Mono` (`12px`) | Mã UUID, `atom-1`, `DOI`, `source_block` (`p36-b3`..`p36-b13`), `reason_codes` |
| **Border Radius** | `radius-card` | `16px` | Các Card lớn (KPI, Danh sách claim, Đối chiếu bằng chứng) |
| | `radius-inner` | `12px` | Item trong danh sách claim, hộp Quote, hộp Kết luận |
| | `radius-pill` | `9999px` | Badge `SUPPORT` / `NEI` / `REFUTE`, Tab switcher, Filter chips |

---

## 2. Master Prompt Tổng Thể (Copy Vào Figma AI / UX Pilot / v0 / FirstDraft)

> **Cách dùng:** Copy toàn bộ khối code dưới đây dán vào công cụ tạo UI để dựng ngay màn hình chính kích thước `1440x1024px` giống hệt ảnh mẫu, sử dụng dữ liệu thật của **Pipeline 2**.

```markdown
Design a high-precision desktop web application screen (1440x1024px) for an academic project grading platform named "UniSystem (DACN · GRADEFOLIO)". The screen is "Kiểm định trích dẫn" (Pipeline 2: Citation Verification & Reference Resolution). Follow a clean, minimalist academic SaaS style with a white sidebar, #F8FAFC canvas, subtle #E5E7EB 1px borders, 16px rounded white cards, and deep forest green (#14532D) primary accents.

### 1. LEFT SIDEBAR (Fixed width 248px, #FFFFFF background, 1px right border #E5E7EB)
- **Brand Header (Top):**
  - Green rounded square logo (graduation cap icon, #14532D) + Title "UniSystem" (18px Bold #111827) + Subtitle "DACN · GRADEFOLIO" (11px Uppercase #6B7280).
- **Section "KHÔNG GIAN GIẢNG VIÊN" (11px Uppercase #9CA3AF, letter-spacing 0.05em):**
  - **Workspace Card (#F8FAFC bg, 1px border #E5E7EB, 12px radius, 12px padding):**
    - Left circle badge "BK" (#DCFCE7 bg, #15803D bold text) + Right text: "Khoa CSE" (14px Bold #111827) and "Học kỳ 261" (12px #6B7280).
  - **Navigation Menu (Vertical list, 4px gap):**
    1. "Tổng quan" (Grid icon, #4B5563)
    2. "Bài đánh giá" (File-text icon, ACTIVE state: pill background #EAF5F0, bold text #14532D)
    3. "Rubric" (Sliders/List icon, #4B5563)
    4. "Báo cáo" (Bar-chart icon, #4B5563)
- **Section "LỚP HỌC" (11px Uppercase #9CA3AF):**
  - Green dot (#15803D) + "Đồ án chuyên ngành" (14px Bold #111827) + Subtitle "48 bài nộp" (12px #6B7280).
- **Bottom Sticky Callout Card (#EAF6EE bg, 1px border #C6E7D1, 12px radius, 14px padding):**
  - Check-circle icon (#15803D) + Title "Bằng chứng là trọng tâm" (13px Bold #14532D) + Description "Giảng viên quyết định điểm cuối cùng." (12px #166534).

### 2. TOP HEADER BAR (Height 56px, #FFFFFF background, 1px bottom border #E5E7EB, horizontal padding 32px)
- **Left Breadcrumb:** "Đồ án chuyên ngành  >  Kiểm định trích dẫn" ("Kiểm định trích dẫn" in 14px Bold #111827).
- **Right Controls:**
  - Technical Run Chip (#F8FAFC bg, 1px border #E5E7EB, 999px radius): "Sub: 2387a33f...17c9 · Run #1: c82cff1b...f795 · Model: qwen2.5:7b · 21.69s"
  - Pill Button (#F1F5F9 bg, 13px Medium #374151): "Dữ liệu thực tế P2"
  - User Avatar Circle (32px, #E2E8F0 bg, #1E293B bold): "LX"

### 3. MAIN CONTENT AREA (Centered container max-width 1120px, padding 32px, #F8FAFC canvas)
- **Page Title Block:**
  - H1: "Kiểm định trích dẫn" (28px Bold #111827).
  - Subtitle (14px #6B7280): "Nhóm 08 / Hệ thống gợi ý học phần · Kiểm tra từng claim với tài liệu được viện dẫn (Prompt: citation-decomposition-1+citation-judge-2 · 30/10/2026 18:53:32)."

- **Sub-Navigation Tabs & Review Status Bar (Margin-top 20px, Flex space-between):**
  - **Left Segmented Pill Tabs (#F1F5F9 container, 4px padding, 999px radius):**
    - "Tổng hợp" (13px Medium #4B5563, padding 8px 16px)
    - "Trích dẫn" (ACTIVE: #14532D solid dark green fill, #FFFFFF bold text, 999px radius, padding 8px 18px)
    - "Code – báo cáo" (13px Medium #4B5563)
    - "Tín hiệu AI" (13px Medium #4B5563)
  - **Right Status Badge:**
    - Pill "Cần xem xét (1 trích dẫn NEI)" (#FEF3C7 amber bg, #B45309 13px Bold, matching `status: "requires_review"`).

- **KPI Summary Row (4 Cards in a row, 16px gap, margin-top 20px, #FFFFFF bg, 1px border #E5E7EB, 16px radius, 20px padding):**
  1. **Card 1 (SUPPORT):**
     - Left Number: "04" (32px ExtraBold #15803D)
     - Right Label: "Được hỗ trợ" (14px Bold #111827) + Sub-label "SUPPORT · 80% (4/5 cặp)" (12px #6B7280)
  2. **Card 2 (REFUTE):**
     - Left Number: "00" (32px ExtraBold #B91C1C)
     - Right Label: "Bị phản bác" (14px Bold #111827) + Sub-label "REFUTE · 0% (0/5 cặp)" (12px #6B7280)
  3. **Card 3 (NEI):**
     - Left Number: "01" (32px ExtraBold #B45309)
     - Right Label: "Chưa đủ bằng chứng" (14px Bold #111827) + Sub-label "NEI · 20% (Cần duyệt [8])" (12px #6B7280)
  4. **Card 4 (REFERENCE RESOLUTION & RETRIEVAL):**
     - Left Number: "11/11" (28px ExtraBold #0F766E)
     - Right Label: "Tài liệu xác thực" (14px Bold #111827) + Sub-label "100% Resolved · 5 Abstract Exits" (12px #6B7280)

- **Main 2-Column Split Workspace (Margin-top 20px, 20px gap):**

  - **LEFT COLUMN (Width 38%): "Danh sách claim" Card (#FFFFFF bg, 1px border #E5E7EB, 16px radius, 20px padding)**
    - Header: "Danh sách claim" (16px Bold #111827).
    - Filter Chips Row (8px gap, margin-top 12px):
      - Chip 1 (Active filter): "Cần xem xét: 1" (#FEF3C7 bg, #B45309 bold, 999px radius)
      - Chip 2: "Tất cả: 5" (#F1F5F9 bg, #374151 medium, 999px radius)
      - Chip 3: "Được hỗ trợ: 4" (#DCFCE7 bg, #15803D medium, 999px radius)
    - **Vertical List of 5 Verified Claims (12px gap, margin-top 16px):**
      - **Card Item 1 (SELECTED / ACTIVE — #F0FDF4 bg, 1.5px solid #15803D border, 12px radius, 14px padding):**
        - Title: "[8] Database & Cache (claim_type: text)" (14px Bold #111827)
        - Claim Text: "Database: RDBMS (ACID) + Cache (Redis)." (13px #374151, margin-top 4px)
        - Badges Row (margin-top 10px, 6px gap):
          - Pill "NEI" (#FEF3C7 bg, #B45309 11px Bold)
          - Pill "Confidence: 50%" (#F1F5F9 bg, #4B5563 11px)
          - Pill "requires_review" (#FEE2E2 bg, #B91C1C 11px)
      - **Card Item 2 (#FFFFFF bg, 1px border #E5E7EB, 12px radius, 14px padding):**
        - Title: "[1] Cơ sở thiết kế & triển khai (claim_type: factual)" (14px Bold #111827)
        - Claim Text: "Làm cơ sở cho các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai." (13px #4B5563)
        - Badges Row: Pill "SUPPORT" (#DCFCE7 bg, #15803D 11px Bold) + Pill "Confidence: 90%"
      - **Card Item 3 (#FFFFFF bg, 1px border #E5E7EB, 12px radius, 14px padding):**
        - Title: "[5] Kiến trúc Backend (claim_type: text)" (14px Bold #111827)
        - Claim Text: "Backend: RESTful API, Spring boot, xǔ lý nghiệp vụ và concurrency." (13px #4B5563)
        - Badges Row: Pill "SUPPORT" (#DCFCE7 bg, #15803D 11px Bold) + Pill "Confidence: 90%"
      - **Card Item 4 (#FFFFFF bg, 1px border #E5E7EB, 12px radius, 14px padding):**
        - Title: "[10] Hạ tầng Container & Mở rộng (claim_type: implementation)" (14px Bold #111827)
        - Claim Text: "• Horizontal Scaling (Docker/K8s)." (13px #4B5563)
        - Badges Row: Pill "SUPPORT" (#DCFCE7 bg, #15803D 11px Bold) + Pill "Confidence: 90%"
      - **Card Item 5 (#FFFFFF bg, 1px border #E5E7EB, 12px radius, 14px padding):**
        - Title: "[6] Công nghệ Frontend (claim_type: text)" (14px Bold #111827)
        - Claim Text: "Frontend: React.js / Next.js (TypeScript), SPA, Responsive UI." (13px #4B5563)
        - Badges Row: Pill "SUPPORT" (#DCFCE7 bg, #15803D 11px Bold) + Pill "Confidence: 90%"

  - **RIGHT COLUMN (Width 62%): "Đối chiếu bằng chứng" Card (#FFFFFF bg, 1px border #E5E7EB, 16px radius, 24px padding)**
    - **Card Header Row (Flex space-between):**
      - Left Title: "Đối chiếu bằng chứng" (16px Bold #111827)
      - Right Verdict Badge: Pill "NEI" (#FEF3C7 bg, #B45309 12px ExtraBold, padding 6px 14px)
    - **Block 1: "CLAIM TRONG BÁO CÁO" (11px Uppercase #6B7280, margin-top 16px):**
      - Tinted Quote Box (#FFFBEB bg, 1px border #FDE68A, 10px radius, 16px padding, margin-top 8px):
        - Original Claim Quote (Serif Italic 15px #111827): "Database: RDBMS (ACID) + Cache (Redis)."
        - Atomic Claim Decomposition Sub-box (margin-top 8px, #FEF3C7/60 bg, 6px radius, 8px padding, 12px #92400E):
          - "Phân rã mệnh đề nguyên tử (atom-1): Database uses RDBMS with ACID properties. (is_atomic: false | pair_accuracy_label: null)"
      - Source PDF Link Row (margin-top 10px, 13px Bold #15803D with green document icon):
        - "bao-cao-nhom-08.pdf · Trang 36 · Khối p36-b10 · Trích dẫn [8] (claim_id: bc55cc5a-2c54-4684-9727-942a7476f39a)"
    - **Divider Line (1px solid #F1F5F9, margin 20px 0).**
    - **Block 2: "BẰNG CHỨNG TỪ TÀI LIỆU GỐC" (11px Uppercase #6B7280):**
      - Extracted Passage / Abstract Text (14px #1F2937, line-height 1.6, margin-top 8px):
        - "Tài liệu chính thức 'Docs' tại nguồn redis.io phục vụ tham khảo kỹ thuật trong đồ án."
      - Reference Source Metadata Row (margin-top 10px, 12px #4B5563 with book icon):
        - "Nguồn [8] · Tầng: ABSTRACT (access_status: abstract · provenance: parsed) · Redis Documentation (Redis Ltd. · https://redis.io/docs/) · Điểm khớp: 95% (web_url_metadata)"
    - **Block 3: AI Judge Conclusion Box (#F8FAFC bg, 1px border #E2E8F0, 10px radius, 16px padding, margin-top 20px):**
      - Bold Conclusion Line (14px Bold #111827):
        - "Kết luận (atom-1): Tài liệu cung cấp thông tin về nguồn tài liệu chính thức tại redis.io nhưng không đề cập đến việc sử dụng RDBMS hoặc tính chất ACID."
      - Sub-details Line (12px #6B7280, margin-top 6px):
        - "Độ tin cậy: Thấp (0.5 / 50%) · Đã đối chiếu Abstract · Mã lý do: CITATION_INSUFFICIENT_EVIDENCE, LOW_CONFIDENCE · Phát hiện: Sinh viên quên gắn kèm trích dẫn [9] (MySQL Docs) cho vế RDBMS (ACID)."
    - **Helper Footnote (12px #6B7280, margin-top 16px):**
      - "NEI hoặc độ tin cậy thấp → truy hồi toàn văn hoặc mở danh mục 11 tài liệu tham khảo để kiểm tra lại."
    - **Action Buttons Row (Flex, 12px gap, margin-top 20px):**
      - Button 1 (Primary): "#14532D solid dark green bg, #FFFFFF 13px Bold, 10px radius, padding 10px 18px" -> "✓ Đánh dấu đã xem"
      - Button 2 (Secondary): "#FFFFFF bg, 1px border #D1D5DB, #111827 13px Medium, 10px radius, padding 10px 18px" -> "💬 Thêm nhận xét"
      - Button 3 (Tertiary): "#F8FAFC bg, 1px border #E5E7EB, #0F766E 13px Medium, 10px radius, padding 10px 16px" -> "📚 Xem 11 tài liệu & Ứng viên Crossref"
```

---

## 3. Prompt Chi Tiết 5 Variants Của Khung "Đối Chiếu Bằng Chứng" (Đầy Đủ 5 Cặp Trích Dẫn Thực Tế)

Sử dụng prompt dưới đây để tạo **Component Set (5 Variants)** cho cột bên phải (`Đối chiếu bằng chứng`) tương ứng khi Giảng viên click lần lượt vào 5 claim `[8]`, `[1]`, `[5]`, `[10]`, `[6]` ở cột trái:

```markdown
Create a Figma Component Set named "Evidence_Comparison_Panel" with 5 Variants corresponding to the 5 verified citation claims in Pipeline 2 (`citation_verdicts.json` + `atomic_claims.json` + `evidence_packs.json`):

====================================================================
VARIANT 1: Claim [8] — Redis Documentation (Verdict: NEI | Cần xem xét)
====================================================================
- Header Badge: `NEI` (Amber bg #FEF3C7, text #B45309)
- Metadata:
  - `pipeline_result_id`: `a719cb1e-843f-4a7f-8661-cef039a5e18d`
  - `claim_id`: `bc55cc5a-2c54-4684-9727-942a7476f39a`
  - `submission_reference_id`: `20bf2328-5d2b-489b-a164-0b19a236060b` (`marker: "[8]"`)
  - `reference_document_id`: `28c85c95-8310-45a3-ac2d-fdd18f279ee8`
  - `claim_type`: `"text"` | `is_atomic`: `false` | `status`: `"requires_review"`
  - `confidence`: `0.5` (50%) | `pair_accuracy_label`: `null` | `requires_review`: `true`
  - `reason_codes`: `["CITATION_INSUFFICIENT_EVIDENCE", "LOW_CONFIDENCE"]`
- CLAIM TRONG BÁO CÁO (Box bg #FFFBEB, border #FDE68A):
  - Quote: "Database: RDBMS (ACID) + Cache (Redis)."
  - Atomic Claim (`atom-1`): "Database uses RDBMS with ACID properties." (`qualifiers: {}`)
  - PDF Link: `bao-cao-nhom-08.pdf · Trang 36 · Khối p36-b10 · [8]`
- BẰNG CHỨNG TỪ TÀI LIỆU GỐC (`pack_id: dbf084e1-13dd-49f5-a666-9d5d79df4dfb`):
  - Evidence Item (`item_id: 39e761b1-4fa6-4de3-a566-bc1d4358a552`):
    - `text_snapshot`: "Tài liệu chính thức 'Docs' tại nguồn redis.io phục vụ tham khảo kỹ thuật trong đồ án."
    - `source_type`: `"other"` | `location`: `{"field": "abstract", "original_source_type": "reference_abstract"}`
    - `provenance`: `"parsed"` | `access_status`: `"abstract"`
    - `supports_atoms`: `[]` | `contradicts_atoms`: `[]`
  - Source Line: `Nguồn [8] · Tầng: ABSTRACT · Redis Documentation (Redis Ltd. - https://redis.io/docs/) · Điểm khớp: 95%`
- KẾT LUẬN AI JUDGE:
  - Headline: "Kết luận: Tài liệu cung cấp thông tin về nguồn tài liệu chính thức tại redis.io nhưng không đề cập đến việc sử dụng RDBMS hoặc tính chất ACID."
  - Subline: "Độ tin cậy: 50% (Thấp) · Đã đối chiếu Abstract · Cần Giảng viên kiểm tra (Sinh viên viết gộp RDBMS + Redis nhưng quên gắn kèm trích dẫn [9] MySQL Docs)."

====================================================================
VARIANT 2: Claim [1] — Sommerville Software Engineering (Verdict: SUPPORT)
====================================================================
- Header Badge: `SUPPORT` (Green bg #DCFCE7, text #15803D)
- Metadata:
  - `pipeline_result_id`: `bcdfaf01-8fd3-4379-8724-1031380956a2`
  - `claim_id`: `205d8d19-1736-4ce1-a19b-b35cd11b6d35`
  - `submission_reference_id`: `9dfdeb13-2fbd-44ce-b4c1-036bcd04040b` (`marker: "[1]"`)
  - `reference_document_id`: `aa03f4ef-13f1-4ed7-bb62-489b133be0af`
  - `claim_type`: `"factual"` | `is_atomic`: `false` | `status`: `"succeeded"`
  - `confidence`: `0.9` (90%) | `pair_accuracy_label`: `true` | `requires_review`: `false`
  - `reason_codes`: `["CITATION_SUPPORTED"]`
- CLAIM TRONG BÁO CÁO (Box bg #F0FDF4, border #BBF7D0):
  - Quote: "Làm cơ sở cho các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai."
  - Atomic Claim (`atom-1`): "Làm cơ sở cho các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai."
  - PDF Link: `bao-cao-nhom-08.pdf · Trang 36 · Khối p36-b3 · [1]`
- BẰNG CHỨNG TỪ TÀI LIỆU GỐC (`pack_id: be76921c-45f4-4cf7-855b-56faf98dc22c`):
  - Evidence Item (`item_id: 7d0bdc27-a29f-4028-92b2-94aff66c1a0e`):
    - `text_snapshot`: "Sách chuyên khảo 'Software engineering' của tác giả Ian Sommerville, Sommerville, Ian., Ian Sommerville (xuất bản năm 1982), nguồn tài liệu chuẩn mực thuộc cơ sở dữ liệu Open Library."
    - `source_type`: `"other"` | `location`: `{"field": "abstract", "original_source_type": "reference_abstract"}`
    - `provenance`: `"parsed"` | `access_status`: `"abstract"`
    - `supports_atoms`: `["atom-1"]` (`supporting_evidence_ids: ["aa03f4ef-13f1-4ed7-bb62-489b133be0af"]`)
  - Source Line: `Nguồn [1] · Tầng: ABSTRACT · Software engineering (Ian Sommerville, 1982 - Open Library /works/OL2960016W) · Điểm khớp: 100%`
- KẾT LUẬN AI JUDGE:
  - Headline: "Kết luận: Sách chuyên khảo 'Software engineering' của Ian Sommerville (1982) đề cập đến việc sử dụng các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai như là một cơ sở cho quá trình phát triển phần mềm."
  - Subline: "Độ tin cậy: Cao (90%) · Đã đối chiếu Abstract · Mã lý do: CITATION_SUPPORTED"

====================================================================
VARIANT 3: Claim [5] — Spring Boot Documentation (Verdict: SUPPORT)
====================================================================
- Header Badge: `SUPPORT` (Green bg #DCFCE7, text #15803D)
- Metadata:
  - `pipeline_result_id`: `2ccbe936-6f45-4e2f-88d4-b143e2603103`
  - `claim_id`: `c239f03b-ac07-44d7-8ed6-47906d606f40`
  - `submission_reference_id`: `dbb931e6-c0bb-45d9-8b47-e87e4d93683f` (`marker: "[5]"`)
  - `reference_document_id`: `88a74b41-fcfd-4ffb-b300-18099d8d54cf`
  - `claim_type`: `"text"` | `is_atomic`: `false` | `status`: `"succeeded"`
  - `confidence`: `0.9` (90%) | `pair_accuracy_label`: `true` | `requires_review`: `false`
  - `reason_codes`: `["CITATION_SUPPORTED"]`
- CLAIM TRONG BÁO CÁO (Box bg #F0FDF4, border #BBF7D0):
  - Quote: "Backend: RESTful API, Spring boot, xǔ lý nghiệp vụ và concurrency."
  - Atomic Claim (`atom-1`): "Backend implemented using RESTful API and Spring boot framework."
  - PDF Link: `bao-cao-nhom-08.pdf · Trang 36 · Khối p36-b7 · [5]`
- BẰNG CHỨNG TỪ TÀI LIỆU GỐC (`pack_id: 8755b667-1b30-4160-80a0-d1277848684e`):
  - Evidence Item (`item_id: 9dcb0391-f98f-400d-b78e-064c3cfb06a9`):
    - `text_snapshot`: "Spring Boot makes it easy to create stand-alone, production-grade Spring-based applications with embedded Tomcat, auto-configuration, and robust RESTful API endpoints."
    - `source_type`: `"reference_passage"` | `source_id`: `a8d23c49-984c-49c6-a6c1-cca5b0a1fa4c`
    - `location`: `{"page_start": 1, "page_end": 1, "block_type": "text", "section_path": []}`
    - `provenance`: `"retrieved"` | `access_status`: `"abstract"` | `supports_atoms`: `["atom-1"]`
  - Source Line: `Nguồn [5] · Tầng: ABSTRACT (Trang 1) · Spring Boot (Adam L. Davis, 2020 - DOI: 10.1007/978-1-4842-6144-6_15) · Điểm khớp: 85.64%`
- KẾT LUẬN AI JUDGE:
  - Headline: "Kết luận: Spring Boot được mô tả là tạo điều kiện cho việc tạo ra các ứng dụng Spring dựa trên sản phẩm độc lập với Tomcat được tích hợp sẵn, tự cấu hình và có các điểm kết nối API REST mạnh mẽ. Điều này hỗ trợ tuyên bố rằng backend được triển khai sử dụng RESTful API và Spring Boot."
  - Subline: "Độ tin cậy: Cao (90%) · Đã đối chiếu Abstract · Mã lý do: CITATION_SUPPORTED"

====================================================================
VARIANT 4: Claim [10] — Docker Documentation (Verdict: SUPPORT)
====================================================================
- Header Badge: `SUPPORT` (Green bg #DCFCE7, text #15803D)
- Metadata:
  - `pipeline_result_id`: `f52ac982-bfa7-441d-bd7e-da02ff75b007`
  - `claim_id`: `c4b5e1e1-0c5f-470a-8b77-ddad60634eb2`
  - `submission_reference_id`: `ed53dad9-d0f5-4d23-9fb5-2e51832d7ae8` (`marker: "[10]"`)
  - `reference_document_id`: `681522ca-a4b5-4b33-acd7-c16706a12730`
  - `claim_type`: `"implementation"` | `is_atomic`: `false` | `status`: `"succeeded"`
  - `confidence`: `0.9` (90%) | `pair_accuracy_label`: `true` | `requires_review`: `false`
  - `reason_codes`: `["CITATION_SUPPORTED"]`
- CLAIM TRONG BÁO CÁO (Box bg #F0FDF4, border #BBF7D0):
  - Quote: "• Horizontal Scaling (Docker/K8s)."
  - Atomic Claim (`atom-1`): "Horizontal scaling can be implemented using Docker and Kubernetes."
  - PDF Link: `bao-cao-nhom-08.pdf · Trang 36 · Khối p36-b12 · [10]`
- BẰNG CHỨNG TỪ TÀI LIỆU GỐC (`pack_id: 2f286227-d3b3-435e-b376-fbf70074c324`):
  - Evidence Item (`item_id: 7e573911-81b4-4fde-9650-54e663a1f848`):
    - `text_snapshot`: "Docker packages applications and their dependencies into lightweight containers, facilitating horizontal scaling and consistent microservice deployment."
    - `source_type`: `"reference_passage"` | `source_id`: `aeb41efb-5682-4fb5-8fbe-bdf89cd70851`
    - `location`: `{"page_start": 1, "page_end": 1, "block_type": "text", "section_path": []}`
    - `provenance`: `"retrieved"` | `access_status`: `"abstract"` | `supports_atoms`: `["atom-1"]`
  - Source Line: `Nguồn [10] · Tầng: ABSTRACT (Trang 1) · Docker (Kinnary Jangla, 2018 - DOI: 10.1007/978-1-4842-3936-0_2) · Điểm khớp: 85%`
- KẾT LUẬN AI JUDGE:
  - Headline: "Kết luận: Docker có thể gói ứng dụng và phụ thuộc của nó vào các container nhẹ, giúp thực hiện chia nhỏ ngang và triển khai microservice đồng nhất. Điều này hỗ trợ tuyên bố rằng Docker có thể được sử dụng để thực hiện chia nhỏ ngang."
  - Subline: "Độ tin cậy: Cao (90%) · Đã đối chiếu Abstract · Mã lý do: CITATION_SUPPORTED"

====================================================================
VARIANT 5: Claim [6] — React Documentation (Verdict: SUPPORT)
====================================================================
- Header Badge: `SUPPORT` (Green bg #DCFCE7, text #15803D)
- Metadata:
  - `pipeline_result_id`: `8e21b498-285c-47ec-addf-6d1d7d6cc5cd`
  - `claim_id`: `eb05ec52-3400-4cf5-ad7c-a561b0033c50`
  - `submission_reference_id`: `128174bd-cc98-44c4-a585-f90fb1165f9c` (`marker: "[6]"`)
  - `reference_document_id`: `8e6672b9-986f-4e5b-85eb-96807d44bb87`
  - `claim_type`: `"text"` | `is_atomic`: `false` | `status`: `"succeeded"`
  - `confidence`: `0.9` (90%) | `pair_accuracy_label`: `true` | `requires_review`: `false`
  - `reason_codes`: `["CITATION_SUPPORTED"]`
- CLAIM TRONG BÁO CÁO (Box bg #F0FDF4, border #BBF7D0):
  - Quote: "Frontend: React.js / Next.js (TypeScript), SPA, Responsive UI."
  - Atomic Claim (`atom-1`): "Frontend technology stack includes React.js / Next.js (TypeScript)."
  - PDF Link: `bao-cao-nhom-08.pdf · Trang 36 · Khối p36-b8 · [6]`
- BẰNG CHỨNG TỪ TÀI LIỆU GỐC (`pack_id: 0fc9a5df-5a18-43a3-bfc3-315ea08bf61c`):
  - Evidence Item (`item_id: 315a1760-ade5-4009-891a-c2de5f52d9e3`):
    - `text_snapshot`: "React is the library for web and native user interfaces. Build user interfaces out of individual pieces called components written in JavaScript. React is designed to let you seamlessly combine components written by independent people, teams, and organizations."
    - `source_type`: `"other"` | `location`: `{"field": "abstract", "original_source_type": "reference_abstract"}`
    - `provenance`: `"parsed"` | `access_status`: `"abstract"` | `supports_atoms`: `["atom-1"]`
  - Source Line: `Nguồn [6] · Tầng: ABSTRACT · React (Meta / React Core Team - https://react.dev/) · Điểm khớp: 95%`
- KẾT LUẬN AI JUDGE:
  - Headline: "Kết luận: Chứng cứ cung cấp thông tin về React.js, một thư viện được sử dụng để xây dựng giao diện người dùng web và di động. Điều này hỗ trợ tuyên bố rằng frontend technology stack bao gồm React.js / Next.js (TypeScript)."
  - Subline: "Độ tin cậy: Cao (90%) · Đã đối chiếu Abstract · Mã lý do: CITATION_SUPPORTED"
```

---

## 4. Prompt Khối Bảng & Drawer: Danh Mục 11 Tài Liệu Tham Khảo & Ứng Viên Crossref Bị Loại (`resolved_references.json`)

Copy prompt này để tạo **Khối Mở Rộng (Bottom Section hoặc Slide-over Drawer)** hiển thị trọn bộ **11 tài liệu tham khảo (`[1]` -> `[11]`)**, cảnh báo **6 tài liệu "treo" chưa được trích dẫn trực tiếp trong thân bài**, cùng **danh sách ứng viên Crossref bị loại (`resolver_candidates`)**:

```markdown
Design an expandable bottom card or right Slide-Over Drawer (width 960px, #FFFFFF bg, 16px radius) titled "Danh mục 11 Tài liệu Tham khảo & Đối soát Nguồn (Multi-Tier Reference Resolver: multi-tier-1)".

### 1. HEADER & METRICS BAR
- Title: "Danh mục Tài liệu Tham khảo & Đối soát Nguồn (Trang 36 PDF)"
- Status Chips Row:
  - "11/11 Đã xác thực nguồn (100% Resolved)" (#DCFCE7 green pill)
  - "0 Ambiguous · 0 Not Found · 0 Retryable Error" (#F1F5F9 grey pill)
  - "5 Tài liệu có gắn Claim ([1], [5], [6], [8], [10])" (#DCFCE7 green pill)
  - "6 Tài liệu chưa viện dẫn trong thân bài ([2], [3], [4], [7], [9], [11])" (#FEF3C7 amber warning pill)

### 2. FULL 11-ROW REFERENCE RESOLUTION TABLE
Columns: [Marker & Block] | [Trích dẫn gốc trong báo cáo (raw_citation)] | [Nguồn phân giải & Định danh] | [Tiêu đề chuẩn hóa, Tác giả, Năm & Abstract] | [Điểm khớp & Trạng thái]

1. **[1] · p36-b3**
   - `reference_id`: `9dfdeb13-2fbd-44ce-b4c1-036bcd04040b` | `document_id`: `aa03f4ef-13f1-4ed7-bb62-489b133be0af`
   - Raw: "Sommerville, I. (2016). Software Engineering (10th ed.). Pearson Education."
   - Provider: `open_library` (`resolver_reason: "candidate_score_below_threshold"`, `raw_search_title: "Software Engineering"`)
   - Key & URL: `/works/OL2960016W` · https://openlibrary.org/works/OL2960016W
   - Resolved Title & Author: **Software engineering** (`1982`) — `Ian Sommerville`
   - Abstract: "Sách chuyên khảo 'Software engineering' của tác giả Ian Sommerville, Sommerville, Ian., Ian Sommerville (xuất bản năm 1982), nguồn tài liệu chuẩn mực thuộc cơ sở dữ liệu Open Library."
   - Match Score: **100% (`1.0`)** | Badge: `Đã viện dẫn · SUPPORT`
   - **Rejected Crossref Candidates (`resolver_candidates` - 3 items):**
     - `10.1109/tase38018.2016` — "2016 10th International Symposium on Theoretical Aspects of Software Engineering (TASE)" (`2016`, `proceedings`, `crossref_score: 27.60`, `match_score: 0.4209`)
     - `10.1049/sej.1994.0029` — "Software Engineering: Principles and Practice" (`1994`, Ian Sommerville, `journal-article`, `crossref_score: 27.65`, `match_score: 0.2764`)
     - `10.1023/a:1018901230131` — "Systems engineering for software engineers" (`1998`, Ian Sommerville, `journal-article`, `crossref_score: 27.59`, `match_score: 0.2635`)

2. **[2] · p36-b4**
   - `reference_id`: `16987c6d-f328-476b-bb35-336a81c3bb3b` | `document_id`: `6352a445-26bf-4155-8169-aa2ac20e247a`
   - Raw: "Martin, R. C. (2008). Clean Code: A Handbook of Agile Software Craftsmanship. Prentice Hall."
   - Provider: `open_library` (`resolver_reason: "candidate_score_below_threshold"`)
   - Key & URL: `/works/OL17618370W` · https://openlibrary.org/works/OL17618370W
   - Resolved Title & Author: **Clean Code** (`2008`) — `Robert C. Martin`
   - Abstract: "Sách chuyên khảo 'Clean Code' của tác giả Robert C. Martin (xuất bản năm 2008), nguồn tài liệu chuẩn mực thuộc cơ sở dữ liệu Open Library."
   - Match Score: **85% (`0.85`)** | Badge: `Chưa trích dẫn trực tiếp trong thân bài`
   - **Rejected Crossref Candidates (`resolver_candidates` - 3 items):**
     - `10.1108/03684920910973252` — "Clean Code: A Handbook of Agile Software Craftsmanship" (`2009`, `journal-article`, `crossref_score: 56.32`, `match_score: 0.8059`)
     - `10.1093/itnow/bwp019` — "Clean Code: A Handbook of Agile Software Craftmanship * The Mechanical Mind in History * The IT Value Stack: A Boardroom Guide to IT Leadership" (`2009`, E. Pimenidis, P. Hill, J. Poxon, `crossref_score: 31.94`, `match_score: 0.2391`)
     - `10.1145/1394127.1394143` — "Review of 'The Definitive Guide to the Xen Hypervisor'..." (`2008`, Harry J. Foxwell, `crossref_score: 33.78`, `match_score: 0.2357`)

3. **[3] · p36-b5**
   - `reference_id`: `867e3c45-e722-4d9b-8fbf-f528082edca7` | `document_id`: `84b57f2d-b8a2-48b0-9a4c-4be9d3b7cd8e`
   - Raw: "Fowler, M. (2018). Refactoring: Improving the Design of Existing Code (2nd ed.). Addison-Wesley."
   - Provider: `open_library` (`resolver_reason: "candidate_score_below_threshold"`)
   - Key & URL: `/works/OL16551230W` · https://openlibrary.org/works/OL16551230W
   - Resolved Title & Author: **Refactoring** (`1999`) — `Martin Fowler`
   - Abstract: "Sách chuyên khảo 'Refactoring' của tác giả Martin Fowler (xuất bản năm 1999), nguồn tài liệu chuẩn mực thuộc cơ sở dữ liệu Open Library."
   - Match Score: **85% (`0.85`)** | Badge: `Chưa trích dẫn trực tiếp trong thân bài`
   - **Rejected Crossref Candidates (`resolver_candidates` - 3 items):**
     - `10.1007/3-540-45672-4_31` — "Refactoring: Improving the Design of Existing Code" (`2002`, Martin Fowler, `book-chapter`, `crossref_score: 45.61`, `match_score: 0.7963`)
     - `10.1109/concapan.2017.8278488` — "Refactoring improving the design of existing code" (`2017`, Mauricio A. Saca - Universidad Don Bosco, `proceedings-article`, `crossref_score: 41.66`, `match_score: 0.7963`)
     - `10.1145/1160434.1160453` — "Review of 'Refactoring Databases: Evolutionary Database Design by Scott Ambler and Pramodkumar Sadalage'..." (`2006`, Vladan Jovanovic, `crossref_score: 40.88`, `match_score: 0.1218`)

4. **[4] · p36-b6**
   - `reference_id`: `dae1c85d-b5ad-4039-aa12-65880b78ed61` | `document_id`: `13898312-8d6d-4e83-8939-6b9430f9f022`
   - Raw: "OWASP Foundation. (2021). OWASP Top Ten. https://owasp.org/www-project-top-ten/"
   - Provider: `web_url_metadata` (`is_specification: true`, `domain: "owasp.org"`)
   - URL: https://owasp.org/www-project-top-ten/
   - Resolved Title & Author: **OWASP Foundation** (`2021`) — `OWASP Foundation`
   - Abstract: "Tài liệu chính thức 'OWASP Foundation' tại nguồn owasp.org phục vụ tham khảo kỹ thuật trong đồ án."
   - Match Score: **95% (`0.95`)** | Badge: `Chưa trích dẫn trực tiếp trong thân bài`
   - **Rejected Crossref Candidates (`resolver_candidates` - 3 items):**
     - `10.1201/9781003726692-8` — "OWASP LLM Top Ten" (`2026`, Paul Zenker, `book-chapter`, `crossref_score: 85.82`, `match_score: 0.5136`)
     - `10.7717/peerj-cs.2821/table-10` — "Table A1: OWASP top 10:2021 list (OWASP, 2021)." (`component`, `crossref_score: 91.73`, `match_score: 0.4243`)
     - `10.48009/1_iis_2026_147` — "AUDITING WEB APPLICATION VULNERABILITIES USING THE OPEN WORLDWIDE APPLICATION SECURITY PROJECT (OWASP) TOP TEN" (`2026`, `journal-article`, `crossref_score: 84.96`, `match_score: 0.1476`)

5. **[5] · p36-b7**
   - `reference_id`: `dbb931e6-c0bb-45d9-8b47-e87e4d93683f` | `document_id`: `88a74b41-fcfd-4ffb-b300-18099d8d54cf`
   - Raw: "Spring Framework Documentation. https://spring.io/projects/spring-boot"
   - Provider: `crossref` (`book-chapter`, `crossref_score: 57.86`)
   - DOI & URL: `10.1007/978-1-4842-6144-6_15` · https://doi.org/10.1007/978-1-4842-6144-6_15
   - Resolved Title & Author: **Spring Boot** (`2020`) — `Adam L. Davis` (`sequence: "first"`)
   - Abstract: "Spring Boot enables developer productivity by removing the need for tons of boilerplate associated with building a Spring application. It uses conventions and “starter” dependencies, in addition to plain old Spring features like annotation scanning, to greatly simplify developing applications."
   - Match Score: **85.64% (`0.8564`)** | Badge: `Đã viện dẫn · SUPPORT`
   - **Rejected Crossref Candidates:** Khớp trực tiếp trên Crossref (`0` ứng viên bị loại).

6. **[6] · p36-b8**
   - `reference_id`: `128174bd-cc98-44c4-a585-f90fb1165f9c` | `document_id`: `8e6672b9-986f-4e5b-85eb-96807d44bb87`
   - Raw: "React Documentation. https://react.dev/"
   - Provider: `web_url_metadata` (`is_specification: false`, `domain: "react.dev"`)
   - URL: https://react.dev/
   - Resolved Title & Author: **React** (`null`) — `Meta / React Core Team`
   - Abstract: "React is the library for web and native user interfaces. Build user interfaces out of individual pieces called components written in JavaScript. React is designed to let you seamlessly combine components written by independent people, teams, and organizations."
   - Match Score: **95% (`0.95`)** | Badge: `Đã viện dẫn · SUPPORT`
   - **Rejected Crossref Candidates (`resolver_candidates` - 3 items):**
     - `10.1007/978-1-4842-8294-6_9` — "React Back" (`2022`, Hari Narayn, `book-chapter`, `crossref_score: 34.51`, `match_score: 0.4711`)
     - `10.1007/978-1-4842-8294-6_4` — "Think React" (`2022`, Hari Narayn, `book-chapter`, `crossref_score: 34.50`, `match_score: 0.4696`)
     - `10.1007/978-1-4842-8294-6_6` — "React to Bugs" (`2022`, Hari Narayn, `book-chapter`, `crossref_score: 34.36`, `match_score: 0.35`)

7. **[7] · p36-b9**
   - `reference_id`: `478f1a22-a5fd-4b59-8530-6fe5117a35b3` | `document_id`: `f77cd1b3-f4cb-4de2-998c-95d5e1db066c`
   - Raw: "Next.js Documentation. https://nextjs.org/docs"
   - Provider: `web_url_metadata` (`is_specification: false`, `domain: "nextjs.org"`)
   - URL: https://nextjs.org/docs
   - Resolved Title & Author: **Next.js Docs** (`null`) — `Vercel`
   - Abstract: "Welcome to the Next.js Documentation."
   - Match Score: **95% (`0.95`)** | Badge: `Chưa trích dẫn trực tiếp trong thân bài`
   - **Rejected Crossref Candidates (`resolver_candidates` - 3 items):**
     - `10.1007/978-1-4842-9328-7_11` — "Prioritize Documentation Requests" (`2023`, Alejandra Quetzalli, `book-chapter`, `crossref_score: 26.33`, `match_score: 0.3614`)
     - `10.1007/978-1-4842-9328-7_9` — "Managing OSS Docs Contributions" (`2023`, Alejandra Quetzalli, `book-chapter`, `crossref_score: 26.94`, `match_score: 0.2757`)
     - `10.1007/978-1-4842-9328-7_7` — "Integrating Docs into CI/CD Pipelines" (`2023`, Alejandra Quetzalli, `book-chapter`, `crossref_score: 26.36`, `match_score: 0.1933`)

8. **[8] · p36-b10**
   - `reference_id`: `20bf2328-5d2b-489b-a164-0b19a236060b` | `document_id`: `28c85c95-8310-45a3-ac2d-fdd18f279ee8`
   - Raw: "Redis Documentation. https://redis.io/docs/"
   - Provider: `web_url_metadata` (`is_specification: false`, `domain: "redis.io"`)
   - URL: https://redis.io/docs/
   - Resolved Title & Author: **Docs** (`null`) — `Redis Ltd.`
   - Abstract: "Tài liệu chính thức 'Docs' tại nguồn redis.io phục vụ tham khảo kỹ thuật trong đồ án."
   - Match Score: **95% (`0.95`)** | Badge: `Đã viện dẫn · NEI (Cần GV duyệt)`
   - **Rejected Crossref Candidates (`resolver_candidates` - 1 item):**
     - `10.21747/21833958/red17a8` — "https://ojs.letras.up.pt/index.php/re/article/view/15582" (`2025`, Isabelle Simões Marques, ORCID `0000-0002-3155-3762`, `journal-article`, `crossref_score: 42.97`, `match_score: 0.1114`)

9. **[9] · p36-b11**
   - `reference_id`: `18a98d4b-55a2-4028-953c-f203b0f18fba` | `document_id`: `47ff43bc-8cf8-493a-8a1b-7a3e78417878`
   - Raw: "MySQL Documentation. https://dev.mysql.com/doc/"
   - Provider: `web_url_metadata` (`is_specification: false`, `domain: "dev.mysql.com"`)
   - URL: https://dev.mysql.com/doc/
   - Resolved Title & Author: **MySQL :: MySQL Documentation** (`null`) — `dev.mysql.com`
   - Abstract: "Tài liệu chính thức 'MySQL :: MySQL Documentation' tại nguồn dev.mysql.com phục vụ tham khảo kỹ thuật trong đồ án."
   - Match Score: **95% (`0.95`)** | Badge: `Chưa trích dẫn (Gợi ý gắn bổ sung vào Claim [8])`
   - **Rejected Crossref Candidates (`resolver_candidates` - 3 items):**
     - `10.46430/phpt0025` — "Introdução ao MySQL com R" (`2021`, Jeff Blackadar, `journal-article`, `crossref_score: 40.16`, `match_score: 0.4082`)
     - `10.1007/978-1-4302-0048-2_4` — "MySQL System Architecture" (`book-chapter`, `crossref_score: 40.76`, `match_score: 0.3373`)
     - `10.22533/at.ed.8042225072` — "PERSISTÊNCIA DE DADOS NO MYSQL COM ARDUINO..." (`2022`, Alexandre Aprato Ferreira da Costa, `book-chapter`, `crossref_score: 40.95`, `match_score: 0.2026`)

10. **[10] · p36-b12**
    - `reference_id`: `ed53dad9-d0f5-4d23-9fb5-2e51832d7ae8` | `document_id`: `681522ca-a4b5-4b33-acd7-c16706a12730`
    - Raw: "Docker Documentation. https://docs.docker.com/"
    - Provider: `crossref` (`book-chapter`, `crossref_score: 39.56`)
    - DOI & URL: `10.1007/978-1-4842-3936-0_2` · https://doi.org/10.1007/978-1-4842-3936-0_2
    - Resolved Title & Author: **Docker** (`2018`) — `Kinnary Jangla` (`sequence: "first"`)
    - Abstract: "In the last chapter, you saw what containers are and the differences between them and virtual machines (VMs). You also read about some of the advantages of containers and the challenges of using them."
    - Match Score: **85% (`0.85`)** | Badge: `Đã viện dẫn · SUPPORT`
    - **Rejected Crossref Candidates:** Khớp trực tiếp trên Crossref (`0` ứng viên bị loại).

11. **[11] · p36-b13**
    - `reference_id`: `ae2a7057-f95c-437d-966b-265cfe09dd14` | `document_id`: `e67c5cce-a779-4266-b046-63e563cf2ef7`
    - Raw: "WebSocket Protocol – RFC 6455. https://datatracker.ietf.org/doc/html/rfc6455"
    - Provider: `web_url_metadata` (`is_specification: true`, `domain: "datatracker.ietf.org"`)
    - URL: https://datatracker.ietf.org/doc/html/rfc6455
    - Resolved Title & Author: **RFC 6455 - The WebSocket Protocol** (`null`) — `Internet Engineering Task Force (IETF)`
    - Abstract: "The WebSocket Protocol (RFC 6455, )"
    - Match Score: **95% (`0.95`)** | Badge: `Chưa trích dẫn trực tiếp trong thân bài`
    - **Rejected Crossref Candidates (`resolver_candidates` - 3 items):**
      - `10.17487/rfc7760` — "Statement of Work for Extensions to the IETF Datatracker for Author Statistics" (`2016`, R. Housley, `report`, `crossref_score: 37.06`, `match_score: 0.2260`)
      - `10.17487/rfc6175` — "Requirements to Extend the Datatracker for IETF Working Group Chairs and Authors" (`2011`, E. Juskevicius, `report`, `crossref_score: 36.68`, `match_score: 0.2128`)
      - `10.17487/rfc6293` — "Requirements for Internet-Draft Tracking by the IETF Community in the Datatracker" (`2011`, P. Hoffman, `report`, `crossref_score: 36.69`, `match_score: 0.2086`)
```

