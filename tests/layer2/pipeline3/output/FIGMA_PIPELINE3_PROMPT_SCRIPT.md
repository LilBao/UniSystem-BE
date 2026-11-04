# Bộ Script Prompt Thiết Kế Figma & UI — Màn Hình "Đối Chiếu Code – Báo Cáo" (Pipeline 3)

Tài liệu này chứa **toàn bộ Script Prompt thiết kế UI** (dành cho **Figma AI / FirstDraft / Make / UX Pilot / v0 / Cursor / Bolt.new**), bám sát **100% hệ thống thiết kế (Design System) trong bộ ảnh mẫu `UniSystem (DACN · GRADEFOLIO)`** cho tab **`Code – báo cáo` (Pipeline 3: Code-Report Consistency Verification)**, đồng thời nhúng **100% dữ liệu thực tế** từ 7 file đầu ra của Pipeline 3 trong [`FE_PIPELINE3_DATA_GUIDE.md`](./FE_PIPELINE3_DATA_GUIDE.md) (`summary.json`, `code_consistency_verdicts.json`, `important_highlights.json`, `mismatch_witnesses.json`, `visual_graph.json`, `evidence_packs.json`, `output.json`).

---

## 1. Hệ Thống Màu Sắc, Typography & Design Tokens (Đồng Bộ Chuẩn Gradefolio)

| Nhóm Token | Tên Token | Mã màu / Giá trị | Mục đích sử dụng trên UI Pipeline 3 |
| :--- | :--- | :--- | :--- |
| **Canvas & Surface** | `bg-canvas` | `#F8FAFC` | Nền vùng nội dung chính bên phải Sidebar |
| | `bg-surface` | `#FFFFFF` | Nền Sidebar, Top Header, 4 thẻ KPI, cột Danh sách 17 Claim, cột Đối chiếu Code, bảng 15 Core Features & khung Đồ thị |
| | `bg-subtle` | `#F1F5F9` | Nền thanh chuyển Tab, chip lọc mặc định, hộp Kết luận AI Judge |
| | `bg-code-dark` | `#0F172A` (viền `#1E293B`) | Nền khung hiển thị đường dẫn file `.java`, snippet & dòng code (`start_line`–`end_line`) |
| | `border-default` | `#E5E7EB` (`1px solid`) | Viền mảnh của các Card, Sidebar, Topbar, Divider |
| **Brand (Forest Green)** | `brand-primary` | `#14532D` | Nút chính (`✓ Đánh dấu đã xem`, `⊙ Phê duyệt`), Tab đang chọn (`Code – báo cáo`) |
| | `brand-nav-active-bg` | `#EAF5F0` | Nền mục Sidebar đang chọn (`Bài đánh giá`) |
| | `brand-callout-bg` | `#EAF6EE` (viền `#C6E7D1`) | Thẻ nhắc nhở ở đáy Sidebar (`Bằng chứng là trọng tâm`) |
| | `claim-selected-bg` | `#F0FDF4` (viền `#15803D` `1.5px`) | Thẻ Claim đang được chọn trong cột `Danh sách claim kỹ thuật` |
| **Verdict: `CONSISTENT`** | `consistent-text` | `#15803D` | Số KPI `13`, chữ trong Badge `CONSISTENT`, cạnh `verifies_against` (`VERIFIED`) trên đồ thị |
| | `consistent-badge-bg` | `#DCFCE7` | Nền pill badge `CONSISTENT`, badge tầng kiến trúc đã có (`controller`, `service`, `repository`, `entity`) |
| | `consistent-quote-bg` | `#F0FDF4` (viền `#BBF7D0`) | Nền hộp trích dẫn Claim khi phán quyết là `CONSISTENT` |
| **Verdict: `INCONSISTENT`** | `inconsistent-text` | `#B91C1C` | Số KPI `00`, chữ trong Badge `INCONSISTENT` / `PARTIAL` |
| | `inconsistent-badge-bg`| `#FEE2E2` | Nền pill badge `INCONSISTENT` |
| **Verdict: `NEI`** | `nei-text` | `#B45309` | Số KPI `04`, chữ trong Badge `NEI` và `Cần xem xét` |
| | `nei-badge-bg` | `#FEF3C7` | Nền pill badge `NEI`, pill `Cần xem xét` |
| | `nei-quote-bg` | `#FFFBEB` (viền `#FDE68A`) | Nền hộp trích dẫn Claim khi phán quyết là `NEI` (Claims `#3`, `#6`, `#9`, `#16`) |
| **Graph & Architecture** | `feature-accent` | `#0F766E` (nền `#CCFBF1`) | Số KPI `15`, cụm `cluster_group` (`CORE_FEATURE`), PageRank `importance_score` bar |
| | `layer-infra-bg` | `#E0E7FF` (chữ `#3730A3`) | Badge tầng `infrastructure` (`feat_user`, `feat_jwt`) |
| **Typography** | `font-sans` | `Inter` / `Plus Jakarta Sans` | Toàn bộ tiêu đề, nhãn, bảng, badge, nút bấm |
| | `font-serif-italic` | `Newsreader` / `Lora` (*Italic*) | Câu trích dẫn nguyên văn trong hộp `CLAIM KỸ THUẬT TRONG BÁO CÁO` |
| | `font-mono` | `JetBrains Mono` (`12px`) | Đường dẫn file `.java`, dòng `L1-L112`, UUID, `evidence_pack_id`, `node_id` |

---

## 2. Master Prompt Tổng Thể — Màn Hình Tab "Code – báo cáo" (Copy Vào Figma AI / UX Pilot / v0 / Cursor)

> **Cách dùng:** Copy toàn bộ khối prompt dưới đây dán vào công cụ tạo UI để dựng ngay màn hình chính `1440x1280px` theo đúng chuẩn **Gradefolio** (kết hợp bố cục Master–Detail giống màn hình Kiểm định trích dẫn + Khối Kiến trúc 15 Core Features & Đồ thị Tri thức 1,597 Nodes), sử dụng 100% số liệu thật của **Pipeline 3**.

```markdown
Design a high-precision desktop web application screen (1440x1280px) for an academic project grading platform named "UniSystem (DACN · GRADEFOLIO)". The screen is the "Code – báo cáo" tab (Pipeline 3: Code-Report Consistency Verification). Follow the exact clean, minimalist academic SaaS style from the reference Gradefolio mockups: white left sidebar, #F8FAFC canvas, #FFFFFF cards with 1px #E5E7EB borders, 16px rounded corners, and deep forest green (#14532D) primary accents.

### 1. LEFT SIDEBAR (Fixed width 248px, #FFFFFF background, 1px right border #E5E7EB)
- **Brand Header (Top):**
  - Green rounded square logo (graduation cap icon, #14532D) + Title "UniSystem" (18px Bold #111827) + Subtitle "DACN · GRADEFOLIO" (11px Uppercase #6B7280).
- **Section "KHÔNG GIAN GIẢNG VIÊN" (11px Uppercase #9CA3AF):**
  - **Workspace Card (#F8FAFC bg, 1px border #E5E7EB, 12px radius, 12px padding):**
    - Left circle badge "BK" (#DCFCE7 bg, #15803D bold text) + Right text: "Khoa CSE" (14px Bold #111827) and "Học kỳ 261" (12px #6B7280).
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
- **Left Breadcrumb:** "Đồ án chuyên ngành  >  Đối chiếu Code – Báo cáo"
- **Right Controls:**
  - Technical Run Chip (#F8FAFC bg, 1px border #E5E7EB, 999px radius, 12px #4B5563):
    "Sub: 2387a33f...17c9 · Run: 98b787c6...9408 · Model: qwen2.5:7b · Prompt: code-term-expansion-1+code-judge-2 · 84.90s"
  - Pill Button (#F1F5F9 bg, 13px Medium #374151): "Dữ liệu thực tế P3"
  - User Avatar Circle (32px, #E2E8F0 bg, #1E293B bold): "LX"

### 3. MAIN CONTENT AREA (Centered container max-width 1120px, padding 32px, #F8FAFC canvas)

#### A. Page Title & Submission Info
- **H1 Title (28px Bold #111827):** "Đối chiếu tính nhất quán Code – Báo cáo"
- **Subtitle (13.5px #6B7280, margin-top 4px):**
  "Nhóm 08 / Hệ thống quản lý rạp chiếu phim (CMS Backend Spring Boot) · Kiểm chứng 17 khẳng định kỹ thuật trong báo cáo với 1,565 thực thể mã nguồn AST (30/10/2026 19:25:22 -> 19:26:47)."

#### B. Sub-Navigation Tabs & Review Status Bar (Margin-top 18px, Flex space-between)
- **Left Segmented Pill Tabs (#F1F5F9 container, 4px padding, 999px radius):**
  1. "Tổng hợp" (13px Medium #4B5563, padding 8px 16px)
  2. "Trích dẫn" (13px Medium #4B5563, padding 8px 16px)
  3. "Code – báo cáo" (ACTIVE: #14532D solid dark green fill, #FFFFFF bold text, 999px radius, padding 8px 18px)
  4. "Tín hiệu AI" (13px Medium #4B5563, padding 8px 16px)
- **Right Status Badge:**
  - Pill "Cần xem xét (4 claim NEI)" (#FEF3C7 amber bg, #B45309 13px Bold, mapped from `status: "requires_review"` & `requires_review_count: 4`).

#### C. KPI Summary Row (4 Cards in a row, 16px gap, margin-top 20px, #FFFFFF bg, 1px border #E5E7EB, 16px radius, 20px padding)
1. **Card 1 (CONSISTENT):**
   - Left Number: **"13"** (32px ExtraBold #15803D)
   - Right Label: **"Nhất quán mã nguồn"** (14px Bold #111827) + Sub-label `"CONSISTENT · 76.47% (13/17 claims · 205 vị trí code)"` (12px #6B7280)
2. **Card 2 (INCONSISTENT / MISMATCH):**
   - Left Number: **"00"** (32px ExtraBold #15803D)
   - Right Label: **"Mâu thuẫn / Sai lệch"** (14px Bold #111827) + Sub-label `"0 INCONSISTENT · 0 PARTIAL · 0 Mismatch Witnesses"` (12px #15803D)
3. **Card 3 (NEI / REQUIRES REVIEW):**
   - Left Number: **"04"** (32px ExtraBold #B45309)
   - Right Label: **"Chưa đủ bằng chứng code"** (14px Bold #111827) + Sub-label `"NEI · 23.53% (FE repo #3, SLA #6/#16, K8s #9)"` (12px #6B7280)
4. **Card 4 (CORE FEATURES & AST GRAPH):**
   - Left Number: **"15"** (32px ExtraBold #0F766E)
   - Right Label: **"Cụm tính năng cốt lõi"** (14px Bold #111827) + Sub-label `"CORE_FEATURE · 1,597 Nodes (564 Important) · 4,858 Edges"` (12px #6B7280)

#### D. Zero-Mismatch Verified Callout Banner (Margin-top 16px, #ECFDF5 bg, 1px border #A7F3D0, 12px radius, 12px 18px padding, Flex space-between)
- Left: Check-circle icon (#15803D) + **"Xác nhận 0 Mâu thuẫn (Zero Mismatch Witnesses):"** (13px Bold #065F46) + `"Toàn bộ 13/17 khẳng định tìm thấy bằng chứng trong source code đều nhất quán (CONSISTENT), không phát hiện khai khống tính năng. 4 khẳng định NEI là các tuyên bố về Frontend repo riêng hoặc chỉ tiêu hiệu năng/hạ tầng runtime."` (13px #047857)
- Right: View Mode Switcher Pills: **"Đối chiếu Claim – Code (17)"** (Active) | **"15 Cụm Tính năng (AST)"** | **"Đồ thị Tri thức (1,597 Nodes)"**

#### E. Main 2-Column Master–Detail Workspace (Margin-top 20px, 20px gap)

- **LEFT COLUMN (Width 38%): "Danh sách claim kỹ thuật" Card (#FFFFFF bg, 1px border #E5E7EB, 16px radius, 20px padding)**
  - Header: **"Danh sách claim kỹ thuật (17)"** (16px Bold #111827)
  - Filter Chips Row (8px gap, margin-top 12px):
    - Chip 1: `"Cần xem xét (NEI): 4"` (#FEF3C7 bg, #B45309 bold, 999px radius)
    - Chip 2 (Active): `"Tất cả: 17"` (#14532D bg, #FFFFFF bold, 999px radius)
    - Chip 3: `"Nhất quán: 13"` (#DCFCE7 bg, #15803D medium, 999px radius)
  - **Scrollable List of 17 Technical Claims (10px gap, margin-top 16px):**
    - **Item #5 (SELECTED / ACTIVE — #F0FDF4 bg, 1.5px solid #15803D border, 12px radius, 14px padding):**
      - Top row: `"[Claim #5 · text]"` (11px Mono #15803D) + Right Badge: `"CONSISTENT · 95%"` (#DCFCE7 bg, #15803D 11px Bold)
      - Claim Text: `"Database: RDBMS (ACID) + Cache (Redis)."` (13.5px Bold #111827, margin-top 4px)
      - Footer meta: `"📦 Pack 9666a64a · 57 vị trí code trên 6 files .java · STRUCTURAL → SEMANTIC"` (11.5px #4B5563)
    - **Item #3 (NEI Warning — #FFFBEB bg, 1px solid #FDE68A border, 12px radius, 12px padding):**
      - Top row: `"[Claim #3 · text]"` + Right Badge: `"NEI · 50% · Cần xem xét"` (#FEF3C7 bg, #B45309 11px Bold)
      - Claim Text: `"Frontend: React.js / Next.js (TypeScript), SPA, Responsive UI."`
      - Footer meta: `"0 vị trí code trong cms-backend (Repo chỉ chứa Backend Java)"`
    - **Item #14 (#FFFFFF bg, 1px border #E5E7EB, 12px radius, 12px padding):**
      - Top row: `"[Claim #14 · factual]"` + Right Badge: `"CONSISTENT · 95%"`
      - Claim Text: `"Cơ chế xác thực: Bearer JWT Token trong header Authorization."`
      - Footer meta: `"📦 Pack 25ddb6be · 31 vị trí code trên 6 files .java"`
    - **Item #15 (#FFFFFF bg, 1px border #E5E7EB, 12px radius, 12px padding):**
      - Top row: `"[Claim #15 · factual]"` + Right Badge: `"CONSISTENT · 95%"`
      - Claim Text: `"HTTP Status Code sử dụng thống nhất: 200 OK, 201 Created, 400, 401, 403, 404, 500."`
      - Footer meta: `"📦 Pack cf8d5836 · 57 vị trí code trên 6 files .java"`
    - **Item #8 (#FFFFFF bg, 1px border #E5E7EB, 12px radius, 12px padding):**
      - Top row: `"[Claim #8 · implementation]"` + Right Badge: `"CONSISTENT · 85%"`
      - Claim Text: `"• Hỗ trợ multi-cinema."`
      - Footer meta: `"📦 Pack b5bd47a7 · 20 vị trí code trên 4 files .java"`
    - *(Plus remaining 12 items: #1, #2, #4, #6 NEI, #7, #9 NEI, #10, #11, #12, #13, #16 NEI, #17).*

- **RIGHT COLUMN (Width 62%): "Đối chiếu bằng chứng mã nguồn" Card (#FFFFFF bg, 1px border #E5E7EB, 16px radius, 24px padding)**
  - **Card Header Row (Flex space-between):**
    - Left Title: **"Đối chiếu bằng chứng mã nguồn"** (16px Bold #111827) + Sub-chip `"Stage: STRUCTURAL → SEMANTIC (LLM_JUDGE)"`
    - Right Verdict Badge: Pill **"CONSISTENT · 95%"** (#DCFCE7 bg, #15803D 12px ExtraBold, padding 6px 14px)
  - **Block 1: "CLAIM KỸ THUẬT TRONG BÁO CÁO" (11px Uppercase #6B7280, margin-top 16px):**
    - Tinted Quote Box (#F0FDF4 bg, 1px border #BBF7D0, 10px radius, 16px padding, margin-top 8px):
      - Quote (Serif Italic 15px #111827): `"Database: RDBMS (ACID) + Cache (Redis)."`
      - Technical IDs Line (11.5px Mono #166534, margin-top 6px):
        `"claim_id: bc55cc5a-2c54-4684-9727-942a7476f39a · result_id: a8d5b6e7-8a37-478b-951a-259baf990d54 · reason_codes: [LLM_JUDGE_CONSISTENT]"`
  - **Block 2: "BẰNG CHỨNG TỪ MÃ NGUỒN (EVIDENCE PACK: 9666a64a-c48d-48eb-bcfc-905d467518f6)" (11px Uppercase #6B7280, margin-top 20px):**
    - Coverage Summary Bar (#F8FAFC bg, 8px radius, 10px 14px padding, 12px #374151):
      `"Độ phủ gói bằng chứng: 57 code_node items trên 6 files · retrieval_score: 0.95 · usage: support · mismatch_count: 0 · Cạnh đồ thị: edge_match_bc55_code_4 → RedisConfig (class)"`
    - **Grouped Code File Accordions (6 files, dark code header #0F172A text #F8FAFC, 8px radius, margin-top 10px):**
      1. `📄 cms-backend/src/main/java/com/cms/config/RedisConfig.java` — **5 vị trí** (`Lines: 1, 19, 22, 27, 47`)
      2. `📄 cms-backend/src/main/java/com/cms/service/movie/MovieServiceImpl.java` — **12 vị trí** (`Lines: 24, 37, 71, 79, 88, 104, 112, 119, 127, 137, 155, 172`)
      3. `📄 cms-backend/src/main/java/com/cms/service/products/MerchandiseServiceImpl.java` — **8 vị trí** (`Lines: 1, 18, 26, 35, 44, 52, 60, 70`)
      4. `📄 cms-backend/src/main/java/com/cms/service/cinema/BranchServiceImpl.java` — **10 vị trí** (`Lines: 1, 21, 30, 40, 58, 66, 75, 82, 90, 99`)
      5. `📄 cms-backend/src/main/java/com/cms/service/products/FoodDrinkServiceImpl.java` — **10 vị trí** (`Lines: 1, 19, 27, 31, 39, 47, 55, 62, 73, 86`)
      6. `📄 cms-backend/src/main/java/com/cms/service/screening/ShowtimeServiceImpl.java` — **12 vị trí** (`Lines: 1, 30, 41, 62, 86, 93, 101, 109, 117, 126, 154, 198`)
  - **Block 3: AI Judge Conclusion Box (#F8FAFC bg, 1px border #E2E8F0, 10px radius, 16px padding, margin-top 20px):**
    - Bold Conclusion Line (13.5px Bold #111827):
      `"Kết luận AI Judge: Bằng chứng code từ các file f1, f2, f3, f4, f5, f6 đều sử dụng RedisCacheManager và StringRedisTemplate, cho thấy hệ thống sử dụng RDBMS (ACID) kết hợp với Redis làm cache. Các file này bao gồm RedisConfig.java (f1), các service như MovieServiceImpl.java (f2), MerchandiseServiceImpl.java (f3), BranchServiceImpl.java (f4), FoodDrinkServiceImpl.java (f5), và ShowtimeServiceImpl.java (f6). Điều này chứng tỏ rằng hệ thống đã được thiết kế để sử dụng cả RDBMS và Redis Cache."`
    - Sub-details Line (12px #6B7280, margin-top 6px):
      `"Độ tin cậy: Cao (95%) · Đã kiểm chứng qua 2 giai đoạn: STRUCTURAL (AST/Call Graph) + SEMANTIC (LLM_JUDGE) · requires_review: false"`
  - **Action Buttons Row (Flex, 12px gap, margin-top 20px):**
    - Primary Button (#14532D bg, #FFFFFF bold): **"✓ Đánh dấu đã xem"**
    - Secondary Button (#FFFFFF bg, 1px border #D1D5DB): **"💬 Thêm nhận xét"**
    - Tertiary Button (#F0FDF4 bg, 1px border #BBF7D0, #15803D bold): **"🕸️ Xem trên Đồ thị Tri thức (edge_match_bc55_code_4)"**

#### F. Bottom Expandable Section: 15 Core Feature Clusters & Interactive Knowledge Graph Preview (2 Cards side-by-side 50% / 50%, margin-top 20px)
- **Left Card: "Kiến trúc 15 Cụm Tính năng Cốt lõi (important_highlights.json)"**
  - Layer Matrix Table for 15 `CORE_FEATURE` clusters ranked by PageRank `importance_score`:
    `#1 Movie (18.73%, 7 files, 55 nodes)`, `#2 Employee (15.81%, 5 files, 47 nodes)`, `#3 Customer (15.65%, 5 files, 42 nodes)`, `#4 Showtime (15.45%, 6 files, 51 nodes)`, `#5 Order (14.98%, 5 files, 45 nodes)`, `#6 Payment (14.56%, 8 files, 39 nodes)`, `#7 Branch (13.82%)`, `#8 Seat (13.40%)`, `#9 Food (13.07%)`, `#10 User (12.97%)`, `#11 Jwt (12.87%)`, `#12 Screen (12.63%)`, `#13 Work (11.85%)`, `#14 Merchandise (11.71%)`, `#15 Review (11.28%)`.
- **Right Card: "Đồ thị Tri thức Code – Báo cáo (visual_graph.json)"**
  - Interactive React Flow / Cytoscape canvas preview showing 17 `claim_node` (left) connected via 13 green animated `verifies_against` (`VERIFIED`) edges to target `code_node` classes (`MembershipRepository`, `ERType.fromLabel`, `CmsApplication`, `RedisConfig`, `MovieRepository`, `SwaggerConfig`, `ApiResponse`, `JwtTokenBlacklist`, `CatalogController`, `SecurityConfig`) grouped inside 15 `cluster_group` containers.

#### G. Bottom Instructor Decision Bar (#FFFFFF bg, 1px border #E5E7EB, 16px radius, 20px 24px padding, margin-top 20px, Flex space-between)
- Left: **"Quyết định của giảng viên"** + `"Rà soát 4 khẳng định NEI (#3 Frontend repo, #6/#16 SLA benchmark, #9 Docker/K8s) và xác nhận kết quả đối chiếu mã nguồn."`
- Right Buttons: **"✎ Chỉnh điểm"** | **"💬 Lưu nhận xét"** | **"⊙ Phê duyệt"** (#14532D)
```

---

## 3. Toàn Bộ Dữ Liệu Thực Tế Nhúng Trực Tiếp Vào Code (`PIPELINE3_FULL_DATA`)

Copy nguyên vẹn khối dữ liệu TypeScript dưới đây vào dự án Frontend hoặc đưa kèm vào Prompt trong **Cursor / Bolt / v0 / Claude** để render đầy đủ **100% dữ liệu từ 7 file output của Pipeline 3** (bao gồm `summary`, toàn bộ `17 consistency_verdicts` kèm `205 evidence_items` và `13 evidence_pack_id`, toàn bộ `15 important_highlights` kèm `member_paths` và `components`, `mismatch_witnesses: []`, và thống kê chi tiết `visual_graph` cùng `13 cạnh verifies_against`):

```typescript
export const PIPELINE3_FULL_DATA = {
  // =========================================================================
  // 1. SUMMARY & METRICS (summary.json)
  // =========================================================================
  summary: {
    submission_id: "2387a33f-cb2d-40ef-808b-291348cb17c9",
    pipeline_run_id: "98b787c6-0818-4f29-9ff5-e32c527b9408",
    pipeline_type: "code_consistency",
    status: "requires_review",
    model_version: "qwen2.5:7b",
    prompt_version: "code-term-expansion-1+code-judge-2",
    started_at: "2026-10-30 12:25:22.437099+00:00",
    finished_at: "2026-10-30 12:26:47.332940+00:00",
    duration_seconds: 84.9,
    metrics: {
      total_claims: 17,
      consistent_count: 13,
      inconsistent_count: 0,
      partial_count: 0,
      nei_count: 4,
      requires_review_count: 4,
      mismatches_found: 0,
      important_highlights_count: 15
    }
  },

  // =========================================================================
  // 2. MISMATCH WITNESSES (mismatch_witnesses.json)
  // =========================================================================
  mismatch_witnesses: [],

  // =========================================================================
  // 3. 17 CODE CONSISTENCY VERDICTS + 13 EVIDENCE PACKS + 205 CODE ITEMS
  //    (code_consistency_verdicts.json + evidence_packs.json)
  // =========================================================================
  consistency_verdicts: [
    {
      order: 1,
      claim_id: "c1c11870-116f-4f49-bfd6-0d24097fdc0d",
      pipeline_result_id: "fd4df2e2-a28b-4acf-8c43-d3152ac9d078",
      evidence_pack_id: "01fdac6e-67e2-4d05-bf80-801a48a8e1d4",
      claim_type: "factual",
      claim_text:
        "Xuất phát từ thực tế trên, đề tài Cinema Management System (CMS) được lựa chọn nhằm nghiên cứu, phân tích và xây dựng một hệ thống phần mềm quản lý rập chiếu phim hiện đại, toàn diện và có khả năng triển khai trong thực tế.",
      verdict: "CONSISTENT",
      confidence: 0.95,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_CONSISTENT"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: false,
      rationale:
        "Bằng chứng code từ các file f1, f2, f3, f4, f5 và f6 đều hỗ trợ khẳng định về tính năng của hệ thống CMS. Các file code này đều liên quan đến quản lý rạp chiếu phim, bao gồm việc quản lý thành viên, thanh toán, thực phẩm và đồ uống, cũng như các tính năng quản lý doanh thu. Các phương thức và lớp trong code đều thể hiện tính toàn diện và khả năng triển khai trong thực tế của hệ thống CMS.",
      coverage: { stages: ["STRUCTURAL", "SEMANTIC"], verification_stage: "SEMANTIC", evidence_count: 6, mismatch_count: 0 },
      evidence_items: [
        { evidence_item_id: "9d1f57a6-152e-49aa-9855-26af987763be", source_uri: "cms-backend/src/main/java/com/cms/repository/customer/MembershipRepository.java", start_line: 1, end_line: 12, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "ecef3754-157e-42de-a2dd-846909054d01", source_uri: "cms-backend/src/main/java/com/cms/repository/booking/PaymentRepository.java", start_line: 1, end_line: 16, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "841c7893-1d17-41af-baa9-57ae0a0c6247", source_uri: "cms-backend/src/main/java/com/cms/repository/products/FoodDrinkRepository.java", start_line: 1, end_line: 12, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "e93a8c5d-f8ce-4573-b9c9-cb5ba22c8d78", source_uri: "cms-backend/src/main/java/com/cms/repository/booking/OrderRepository.java", start_line: 1, end_line: 112, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "b8fd77af-621e-4661-b261-9e578a55634a", source_uri: "cms-backend/src/main/java/com/cms/service/products/FoodDrinkServiceImpl.java", start_line: 1, end_line: 86, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "03ea954c-eea3-437b-9179-223b380a7d42", source_uri: "cms-backend/src/main/java/com/cms/entity/cinema/SystemSetting.java", start_line: 1, end_line: 6, retrieval_score: 0.95, usage: "support" }
      ]
    },
    {
      order: 2,
      claim_id: "205d8d19-1736-4ce1-a19b-b35cd11b6d35",
      pipeline_result_id: "6091675a-a607-40b9-b0aa-4e613ad980dc",
      evidence_pack_id: "7c01a724-867e-4314-b3ca-8d7ca016db0d",
      claim_type: "factual",
      claim_text: "Làm cơ sở cho các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai.",
      verdict: "CONSISTENT",
      confidence: 0.95,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_CONSISTENT"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: false,
      rationale:
        "Bằng chứng code từ các file f1, f2, f3, f4, f5, f6 cho thấy các giai đoạn thiết kế kiến trúc, thiết kế chi tiết và triển khai đã được thực hiện. File f1 (ERType.java) chứa các lớp và phương thức liên quan đến thiết kế kiến trúc. File f2 (BranchServiceImpl.java) và f3 (BranchRepository.java) chứa các phương thức và phương thức tìm kiếm liên quan đến thiết kế chi tiết. File f4 (JwtAuthenticationFilter.java), f5 (SSEServiceImpl.java) và f6 (UserServiceImpl.java) chứa các phương thức liên quan đến triển khai.",
      coverage: { stages: ["STRUCTURAL", "SEMANTIC"], verification_stage: "SEMANTIC", evidence_count: 6, mismatch_count: 0 },
      evidence_items: [
        { evidence_item_id: "f141eec6-02c1-4c1f-957d-b664a3415c67", source_uri: "cms-backend/src/main/java/com/cms/enums/ERType.java", start_line: 1, end_line: 36, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "87b186e0-cb49-435c-bbb6-a4a11fa3c317", source_uri: "cms-backend/src/main/java/com/cms/service/cinema/BranchServiceImpl.java", start_line: 1, end_line: 99, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "250b62ee-58dd-4111-97ff-295ea68b5a75", source_uri: "cms-backend/src/main/java/com/cms/repository/cinema/BranchRepository.java", start_line: 1, end_line: 13, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "5e97c199-847b-450f-8e3e-2295a1d7d81f", source_uri: "cms-backend/src/main/java/com/cms/security/jwt/JwtAuthenticationFilter.java", start_line: 1, end_line: 72, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "a52a4da1-4d23-45bc-be22-7f8ba59fc1fa", source_uri: "cms-backend/src/main/java/com/cms/service/sse/SSEServiceImpl.java", start_line: 1, end_line: 25, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "0c688430-c4c6-4a21-a673-f9c4c018bdd6", source_uri: "cms-backend/src/main/java/com/cms/service/user/UserServiceImpl.java", start_line: 1, end_line: 22, retrieval_score: 0.95, usage: "support" }
      ]
    },
    {
      order: 3,
      claim_id: "eb05ec52-3400-4cf5-ad7c-a561b0033c50",
      pipeline_result_id: "494579d4-2515-4e76-89ad-3f6e908fac1c",
      evidence_pack_id: null,
      claim_type: "text",
      claim_text: "Frontend: React.js / Next.js (TypeScript), SPA, Responsive UI.",
      verdict: "NEI",
      confidence: 0.5,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_NEI"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: true,
      rationale:
        "Bằng chứng code cung cấp không liên quan đến việc sử dụng React.js / Next.js (TypeScript), SPA, và Responsive UI. Các file code được cung cấp chủ yếu liên quan đến các lớp enum và repository, không có bằng chứng về việc sử dụng frontend framework như đề cập trong báo cáo.",
      pedagogical_note: "Source code nộp kèm chỉ chứa thư mục cms-backend (Java Spring Boot), không bao gồm repository Frontend.",
      coverage: null,
      evidence_items: []
    },
    {
      order: 4,
      claim_id: "c239f03b-ac07-44d7-8ed6-47906d606f40",
      pipeline_result_id: "190a0f5e-cbfd-4a9f-bcfb-740b04bb7778",
      evidence_pack_id: "589250c7-3edb-40bd-8094-2161183c70ef",
      claim_type: "text",
      claim_text: "Backend: RESTful API, Spring boot, xǔ lý nghiệp vụ và concurrency.",
      verdict: "CONSISTENT",
      confidence: 0.95,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_CONSISTENT"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: false,
      rationale:
        "Code cung cấp bằng chứng cho thấy backend sử dụng Spring Boot và RESTful API. Các class như CmsApplication.java, BranchRepository.java, MovieControllerIT.java, EmailServiceImpl.java, SwaggerConfig.java và JwtConfig.java đều được phát hiện và hỗ trợ khẳng định. CmsApplication.java sử dụng @SpringBootApplication, SwaggerConfig.java cung cấp cấu hình cho API, MovieControllerIT.java kiểm thử API, EmailServiceImpl.java sử dụng @Async cho xử lý đồng thời, và JwtConfig.java cung cấp cấu hình cho JWT. Điều này cho thấy backend đã xử lý nghiệp vụ và concurrency.",
      coverage: { stages: ["STRUCTURAL", "SEMANTIC"], verification_stage: "SEMANTIC", evidence_count: 6, mismatch_count: 0 },
      evidence_items: [
        { evidence_item_id: "1c319608-8ec3-4807-a291-c47c4277382f", source_uri: "cms-backend/src/main/java/com/cms/CmsApplication.java", start_line: 1, end_line: 17, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "655fd66a-7879-48a7-b5a9-2501f10f5a15", source_uri: "cms-backend/src/main/java/com/cms/repository/cinema/BranchRepository.java", start_line: 1, end_line: 13, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "bf5f2f6e-6365-44a4-9815-f395eb203c40", source_uri: "cms-backend/src/test/java/com/cms/controller/MovieControllerIT.java", start_line: 1, end_line: 36, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "bd62ed52-fb09-4c6b-907f-9e2e7b9e8840", source_uri: "cms-backend/src/main/java/com/cms/service/email/EmailServiceImpl.java", start_line: 1, end_line: 110, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "72c874a1-5563-4af6-9ec0-1827956b0c94", source_uri: "cms-backend/src/main/java/com/cms/config/SwaggerConfig.java", start_line: 1, end_line: 14, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "b8d7876f-92c1-48dd-a90f-4d3a17a68c1d", source_uri: "cms-backend/src/main/java/com/cms/config/JwtConfig.java", start_line: 1, end_line: 10, retrieval_score: 0.95, usage: "support" }
      ]
    },
    {
      order: 5,
      claim_id: "bc55cc5a-2c54-4684-9727-942a7476f39a",
      pipeline_result_id: "a8d5b6e7-8a37-478b-951a-259baf990d54",
      evidence_pack_id: "9666a64a-c48d-48eb-bcfc-905d467518f6",
      claim_type: "text",
      claim_text: "Database: RDBMS (ACID) + Cache (Redis).",
      verdict: "CONSISTENT",
      confidence: 0.95,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_CONSISTENT"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: false,
      rationale:
        "Bằng chứng code từ các file f1, f2, f3, f4, f5, f6 đều sử dụng RedisCacheManager và StringRedisTemplate, cho thấy hệ thống sử dụng RDBMS (ACID) kết hợp với Redis làm cache. Các file này bao gồm RedisConfig.java (f1), các service như MovieServiceImpl.java (f2), MerchandiseServiceImpl.java (f3), BranchServiceImpl.java (f4), FoodDrinkServiceImpl.java (f5), và ShowtimeServiceImpl.java (f6). Điều này chứng tỏ rằng hệ thống đã được thiết kế để sử dụng cả RDBMS và Redis Cache.",
      coverage: { stages: ["STRUCTURAL", "SEMANTIC"], verification_stage: "SEMANTIC", evidence_count: 57, mismatch_count: 0 },
      grouped_files: [
        {
          source_uri: "cms-backend/src/main/java/com/cms/config/RedisConfig.java",
          count: 5,
          items: [
            { evidence_item_id: "3203e4c3-ba54-4284-9563-235a17f96763", line: 1 },
            { evidence_item_id: "3adb0cd6-d82a-4289-925f-03dc58d159c1", line: 19 },
            { evidence_item_id: "4138ec72-8cd5-4901-8370-baf315c84286", line: 22 },
            { evidence_item_id: "64dd5727-3ea3-49fb-945b-d27b15261e3c", line: 27 },
            { evidence_item_id: "6ec67b8f-cc74-425b-bc03-27dc574a978d", line: 47 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/service/movie/MovieServiceImpl.java",
          count: 12,
          items: [
            { evidence_item_id: "3abdf7d0-4b53-40b8-badb-e109c5ca0d6d", line: 24 },
            { evidence_item_id: "ef28e6a1-9cdd-4cc4-ab65-cc97d8c0fbc1", line: 37 },
            { evidence_item_id: "b8ba67b6-756e-4145-9f7e-fa57dbe85bf1", line: 71 },
            { evidence_item_id: "4055ffb6-49ff-43d8-ab88-8c7ea61eb5ee", line: 79 },
            { evidence_item_id: "1590e52c-ddca-4aad-ac6d-01975f300438", line: 88 },
            { evidence_item_id: "1f5ac50a-42ac-4f4c-ab2f-e607f4709d18", line: 104 },
            { evidence_item_id: "30a2c369-d11c-4801-be46-400751442c15", line: 112 },
            { evidence_item_id: "b8f7fa5d-a621-48fd-ab76-e161dd8c7939", line: 119 },
            { evidence_item_id: "7a6f888a-8ea0-4208-8c03-82080d34abc7", line: 127 },
            { evidence_item_id: "ff8acb37-17b6-4e35-bd8c-53c39c94938b", line: 137 },
            { evidence_item_id: "e7cd34eb-dde3-4806-b50f-7bc1116ab8b9", line: 155 },
            { evidence_item_id: "cb73daf3-acf9-4223-9b0d-39c9125f001b", line: 172 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/service/products/MerchandiseServiceImpl.java",
          count: 8,
          items: [
            { evidence_item_id: "99092f80-7f04-43bf-b6ef-2a8aa98f2273", line: 1 },
            { evidence_item_id: "a5079165-b7d6-47ed-945a-c4a55bd4fea9", line: 18 },
            { evidence_item_id: "65f18a73-d335-40a6-b026-173914168d93", line: 26 },
            { evidence_item_id: "5bd6ecfc-dd71-4fbf-97c7-f0a0faa7b5dd", line: 35 },
            { evidence_item_id: "bd445aa8-ad4f-44b3-8b4a-61773f219fad", line: 44 },
            { evidence_item_id: "77652932-cac3-4662-8823-f91cdc73eed1", line: 52 },
            { evidence_item_id: "7a5f0692-418b-410e-a47f-8030a5a002c5", line: 60 },
            { evidence_item_id: "e2e2baa7-fd63-430b-b791-da5bba22fefe", line: 70 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/service/cinema/BranchServiceImpl.java",
          count: 10,
          items: [
            { evidence_item_id: "cdfe5998-28a7-4874-b1b3-d0d7e4d2dd17", line: 1 },
            { evidence_item_id: "9c31e63e-76b3-4e28-8fe1-0f6a85b3494f", line: 21 },
            { evidence_item_id: "75e584c4-6152-4bc2-98aa-a3a21f041838", line: 30 },
            { evidence_item_id: "7629337d-6ea6-457d-b4aa-3e485af6fb2a", line: 40 },
            { evidence_item_id: "60f43174-3b0a-4660-9c97-c7b7203b5041", line: 58 },
            { evidence_item_id: "f3b1f00f-8de3-48a4-9da3-6537edd47d47", line: 66 },
            { evidence_item_id: "6b0aad7f-cb4d-4cd4-9c76-695f0d358d8e", line: 75 },
            { evidence_item_id: "763fe26e-7859-4f0b-9c6c-9b865f3ebee7", line: 82 },
            { evidence_item_id: "33a57e1f-ddd2-47b7-a413-7396c7686452", line: 90 },
            { evidence_item_id: "bfe1d787-0db3-4c5f-bb8d-4ec274002889", line: 99 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/service/products/FoodDrinkServiceImpl.java",
          count: 10,
          items: [
            { evidence_item_id: "6488a545-6837-43b8-9a5a-9fbbc9a659f1", line: 1 },
            { evidence_item_id: "0bb704d8-0a8f-425d-8b6a-8f25a0b1ec76", line: 19 },
            { evidence_item_id: "466c8f72-f3e7-45b3-aca6-1957038cd914", line: 27 },
            { evidence_item_id: "5e9c545d-ce4c-4df8-9a46-00b1ddeb96d7", line: 31 },
            { evidence_item_id: "06104d06-5b10-4912-8e1c-147aff05f464", line: 39 },
            { evidence_item_id: "38c98d71-be4e-4512-84c9-d0c1eb4f0168", line: 47 },
            { evidence_item_id: "aeba4af7-2f92-478d-9fe8-9e2938ca3b41", line: 55 },
            { evidence_item_id: "4d300bac-ebd8-48db-a04c-ceacbad633f8", line: 62 },
            { evidence_item_id: "b60defe9-f98b-4680-97c4-528fea03acde", line: 73 },
            { evidence_item_id: "df3a3fbc-e776-4842-b0c7-0896a2435e74", line: 86 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/service/screening/ShowtimeServiceImpl.java",
          count: 12,
          items: [
            { evidence_item_id: "b06e2a2e-fd7e-44a5-aafd-cb86652eca35", line: 1 },
            { evidence_item_id: "3e25f3e9-dd14-4f22-966e-de48aeea49cd", line: 30 },
            { evidence_item_id: "bc1e13e4-194f-4b85-b57d-36b03cd8ecc2", line: 41 },
            { evidence_item_id: "2784ff4a-5fb4-4fe0-9854-1d00fb2fb41f", line: 62 },
            { evidence_item_id: "9b817727-a2b2-4307-ae3b-77acf182b4d8", line: 86 },
            { evidence_item_id: "4a3253ed-5a0a-42ef-9a95-b27664d02a83", line: 93 },
            { evidence_item_id: "20a1806b-0f28-4354-8a65-8474938ac05a", line: 101 },
            { evidence_item_id: "554621ca-bee5-4c4f-acdd-7f143f834122", line: 109 },
            { evidence_item_id: "cf685afa-e47d-4e2e-83f5-8b96bf6558c3", line: 117 },
            { evidence_item_id: "d403dcd9-cfac-463f-866d-18f1cc49192b", line: 126 },
            { evidence_item_id: "1398f687-2162-4925-a2ca-d9cf94910349", line: 154 },
            { evidence_item_id: "db56589a-7557-4606-afa9-1e26f1adf9f6", line: 198 }
          ]
        }
      ]
    },
    {
      order: 6,
      claim_id: "8ed9770e-4ccd-48d7-84b6-019135a6aa8b",
      pipeline_result_id: "d0935e8e-5733-494b-8f20-d2dc45520756",
      evidence_pack_id: null,
      claim_type: "factual",
      claim_text: "95% request < 500ms.",
      verdict: "NEI",
      confidence: 0.5,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_NEI"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: true,
      rationale:
        "Bằng chứng code cung cấp không đủ thông tin để xác định 95% request < 500ms. Các file code được cung cấp chủ yếu liên quan đến xử lý yêu cầu và thao tác dữ liệu, nhưng không có thông tin về thời gian phản hồi cụ thể. Do đó, không đủ cơ sở để kết luận tính nhất quán giữa báo cáo và mã nguồn.",
      pedagogical_note: "Chỉ tiêu SLA / latency runtime cần đối chiếu qua kết quả benchmark JMeter thay vì mã nguồn tĩnh.",
      coverage: null,
      evidence_items: []
    },
    {
      order: 7,
      claim_id: "b9731258-cae8-4e95-a332-9a16c8575685",
      pipeline_result_id: "dc078cd1-97fa-43a0-982f-cde7de87b852",
      evidence_pack_id: "eb588b89-e1ba-4b7a-b748-021c7c192f38",
      claim_type: "factual",
      claim_text: "• Chống SQLi, XSS, CSRF.",
      verdict: "CONSISTENT",
      confidence: 0.95,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_CONSISTENT"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: false,
      rationale:
        "Bằng chứng code từ các file f1, f2, f3, f4, f6 đều chứa các từ khóa liên quan đến việc chống SQLi, XSS, CSRF. Các phương thức như findByCustomerCUserId(), findByOrderCustomerCUserId(), findByOrder_OrderId() được sử dụng trong các lớp repository, cho thấy việc sử dụng các phương thức an toàn để truy vấn cơ sở dữ liệu. Đồng thời, các phương thức trong CustomerController.java cũng sử dụng các phương thức an toàn để xử lý yêu cầu từ phía khách hàng, giảm thiểu nguy cơ CSRF.",
      coverage: { stages: ["STRUCTURAL", "SEMANTIC"], verification_stage: "SEMANTIC", evidence_count: 5, mismatch_count: 0 },
      evidence_items: [
        { evidence_item_id: "b20132bd-0e96-4c6e-a8c8-13fe45c6109d", source_uri: "cms-backend/src/main/java/com/cms/repository/customer/MembershipRepository.java", start_line: 12, end_line: 12, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "87c67ca6-c451-4dc8-be5d-4da0ce503bdd", source_uri: "cms-backend/src/main/java/com/cms/repository/booking/PaymentRepository.java", start_line: 12, end_line: 12, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "c08ddaf4-34fa-4463-afa4-35fef19d14c3", source_uri: "cms-backend/src/main/java/com/cms/repository/booking/OrderRepository.java", start_line: 1, end_line: 1, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "1a97d95f-b353-4612-9d6b-e0894174d19e", source_uri: "cms-backend/src/main/java/com/cms/service/payment/PaymentServiceImpl.java", start_line: 195, end_line: 195, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "cf6165d0-e347-4f2a-8d6f-92bee97dd6f5", source_uri: "cms-backend/src/main/java/com/cms/controller/CustomerController.java", start_line: 60, end_line: 60, retrieval_score: 0.95, usage: "support" }
      ]
    },
    {
      order: 8,
      claim_id: "18b8f68d-8c8c-4756-88f3-0c6d5fb42b78",
      pipeline_result_id: "8d2d2ffa-38a8-413b-ac1d-68458aaddc24",
      evidence_pack_id: "b5bd47a7-8766-411e-b804-b320d036a07a",
      claim_type: "implementation",
      claim_text: "• Hỗ trợ multi-cinema.",
      verdict: "CONSISTENT",
      confidence: 0.85,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_CONSISTENT"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: false,
      rationale:
        "Bằng chứng code từ các file f1, f2, f3, f5 đều chứa từ khóa 'multi' hoặc 'multi-cinema', cho thấy hệ thống hỗ trợ nhiều rạp chiếu phim (multi-cinema). File f1, f3, f5 đều có các phương thức liên quan đến việc xử lý và quản lý nội dung của nhiều rạp, trong khi f2 và f3 cũng chứa các phương thức upload liên quan đến nội dung đa rạp.",
      coverage: { stages: ["STRUCTURAL", "SEMANTIC"], verification_stage: "SEMANTIC", evidence_count: 20, mismatch_count: 0 },
      grouped_files: [
        {
          source_uri: "cms-backend/src/main/java/com/cms/repository/movie/MovieRepository.java",
          count: 8,
          items: [
            { evidence_item_id: "8078b590-a3f4-4fae-a912-089c89caf130", line: 1 },
            { evidence_item_id: "ba52aba0-e811-4be1-b67f-6f4b6fb1c3fc", line: 12 },
            { evidence_item_id: "50cd615c-5ff0-4586-b0e4-978f8a452d15", line: 15 },
            { evidence_item_id: "edca7b81-d974-493c-8b77-56cde1b3329d", line: 17 },
            { evidence_item_id: "c80a51a9-f752-46ee-902e-a81aa582feec", line: 20 },
            { evidence_item_id: "08517f4a-aaef-4df0-9ec3-9dbff6a96269", line: 23 },
            { evidence_item_id: "1cc151be-5ae5-40ee-a081-fb4babdc89b2", line: 30 },
            { evidence_item_id: "bac14725-5222-4fc1-8e62-fe59502f2100", line: 33 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/service/file/FileService.java",
          count: 4,
          items: [
            { evidence_item_id: "fe3dda34-aeb5-4bf9-9dfa-72212dfce464", line: 1 },
            { evidence_item_id: "44a0bcc8-d99d-4123-a161-1da85f0aade0", line: 8 },
            { evidence_item_id: "7fa8dc91-f53c-4b20-bdc1-c7854af2a037", line: 9 },
            { evidence_item_id: "a7cb2dde-13cc-4572-a7d1-f3b5ed01b9bf", line: 10 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/service/file/FileServiceImpl.java",
          count: 4,
          items: [
            { evidence_item_id: "b098394b-11c2-4b3a-b0db-f427bca71a5b", line: 1 },
            { evidence_item_id: "f002c7e8-2f54-47c3-8951-7c95843e838a", line: 14 },
            { evidence_item_id: "e71d6556-99a3-4ffd-b2e5-0379677b0eb0", line: 19 },
            { evidence_item_id: "0dd141e0-43f7-4080-a74a-9209c628c4da", line: 40 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/controller/FileController.java",
          count: 4,
          items: [
            { evidence_item_id: "d44bf419-dafd-454d-9f0a-82109735ccf8", line: 1 },
            { evidence_item_id: "18699417-84f2-4e59-945f-341b8b9c58f7", line: 17 },
            { evidence_item_id: "73442cf2-ec45-4d7f-8a51-3b62f079f735", line: 24 },
            { evidence_item_id: "7266d8bd-030a-4c1a-8011-68b8bc0c3cc5", line: 43 }
          ]
        }
      ]
    },
    {
      order: 9,
      claim_id: "c4b5e1e1-0c5f-470a-8b77-ddad60634eb2",
      pipeline_result_id: "fc393788-3749-4976-bf9d-bc492c837bcb",
      evidence_pack_id: null,
      claim_type: "implementation",
      claim_text: "• Horizontal Scaling (Docker/K8s).",
      verdict: "NEI",
      confidence: 0.5,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_NEI"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: true,
      rationale:
        "Bằng chứng code không cung cấp thông tin về việc triển khai horizontal scaling bằng Docker/K8s. Các file code chỉ đề cập đến JWT authentication và enum ERType, không có thông tin liên quan đến horizontal scaling.",
      pedagogical_note: "Không tìm thấy manifest Kubernetes Deployment / HPA trong AST mã nguồn Java.",
      coverage: null,
      evidence_items: []
    },
    {
      order: 10,
      claim_id: "1b3edaf4-edd5-49bb-9975-f4ec9445873f",
      pipeline_result_id: "3d97a08c-56d3-4226-a0b5-7561abc5fff3",
      evidence_pack_id: "4aa1bdf7-e006-46d0-8df9-617ddd10555f",
      claim_type: "implementation",
      claim_text: "• RESTful API tích hợp bên thứ ba.",
      verdict: "CONSISTENT",
      confidence: 0.9,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_CONSISTENT"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: false,
      rationale:
        "Bằng chứng code cho thấy có RESTful API được tích hợp, cụ thể là trong file SwaggerConfig.java có cấu hình Swagger cho API, và trong file MovieControllerIT.java có các test case cho các API liên quan đến Movie. Ngoài ra, file MomoStrategy.java cũng sử dụng RestTemplate, cho thấy có sự tích hợp với bên thứ ba thông qua API RESTful.",
      coverage: { stages: ["STRUCTURAL", "SEMANTIC"], verification_stage: "SEMANTIC", evidence_count: 4, mismatch_count: 0 },
      evidence_items: [
        { evidence_item_id: "b0ed553f-a31b-4894-aa37-c54a5c69df01", source_uri: "cms-backend/src/main/java/com/cms/config/SwaggerConfig.java", start_line: 14, end_line: 14, retrieval_score: 0.9, usage: "support" },
        { evidence_item_id: "aafe44af-2706-4c19-89f8-76a8983649af", source_uri: "cms-backend/src/test/java/com/cms/service/movie/MovieServiceImplTest.java", start_line: 67, end_line: 67, retrieval_score: 0.9, usage: "support" },
        { evidence_item_id: "c7e8a41e-2cab-47c3-9d9d-8bfeefc5da89", source_uri: "cms-backend/src/test/java/com/cms/controller/MovieControllerIT.java", start_line: 28, end_line: 28, retrieval_score: 0.9, usage: "support" },
        { evidence_item_id: "99813c0e-f4ae-4efb-89ab-5cecf158fdcf", source_uri: "cms-backend/src/main/java/com/cms/service/payment/MomoStrategy.java", start_line: 110, end_line: 110, retrieval_score: 0.9, usage: "support" }
      ]
    },
    {
      order: 11,
      claim_id: "cf70314e-3502-4523-aee0-5119f5bd09b6",
      pipeline_result_id: "67e83ff0-a5bb-4d10-af80-64c67069267a",
      evidence_pack_id: "e8bae688-ba5d-47ce-9ec2-52c9fd64fb11",
      claim_type: "factual",
      claim_text: "cinemaName, cinemaAddress, cinemaPhone: Thông tin thương hiệu chung.",
      verdict: "CONSISTENT",
      confidence: 0.95,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_CONSISTENT"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: false,
      rationale:
        "Thông tin thương hiệu chung như cinemaName, cinemaAddress, cinemaPhone xuất hiện trong nhiều repository và service, chứng tỏ chúng được sử dụng như thông tin thương hiệu chung. Các repository như MembershipRepository, BranchRepository, PaymentRepository và các service như BranchService, BranchServiceImpl, OrderRepository đều sử dụng các thuộc tính này.",
      coverage: { stages: ["STRUCTURAL", "SEMANTIC"], verification_stage: "SEMANTIC", evidence_count: 6, mismatch_count: 0 },
      evidence_items: [
        { evidence_item_id: "783bb0a9-d668-4f5f-ab8e-2b654fec673d", source_uri: "cms-backend/src/main/java/com/cms/repository/customer/MembershipRepository.java", start_line: 12, end_line: 12, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "e8269542-afd4-4734-956d-e63c62c34291", source_uri: "cms-backend/src/main/java/com/cms/repository/cinema/BranchRepository.java", start_line: 1, end_line: 1, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "1e43fda9-fba6-4533-b92b-8ee0eeec0136", source_uri: "cms-backend/src/main/java/com/cms/repository/booking/PaymentRepository.java", start_line: 12, end_line: 12, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "222b43b5-9283-4c8f-8c37-2ef037510ba2", source_uri: "cms-backend/src/main/java/com/cms/service/cinema/BranchService.java", start_line: 13, end_line: 13, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "e5f45bcf-a359-49d8-a17a-6cb655c29fd7", source_uri: "cms-backend/src/main/java/com/cms/service/cinema/BranchServiceImpl.java", start_line: 30, end_line: 30, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "2261746a-0ed5-4545-9bcf-01831d971487", source_uri: "cms-backend/src/main/java/com/cms/repository/booking/OrderRepository.java", start_line: 1, end_line: 1, retrieval_score: 0.95, usage: "support" }
      ]
    },
    {
      order: 12,
      claim_id: "e5f96452-6035-4a5a-a7b8-17c6fbe491c4",
      pipeline_result_id: "eea32b41-54f8-42ce-9912-9e1b650bf7fb",
      evidence_pack_id: "14898735-b255-461b-809f-c74a605e8314",
      claim_type: "factual",
      claim_text: "RESTful API, dữ liệu trao đổi ở định dạng JSON.",
      verdict: "CONSISTENT",
      confidence: 0.95,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_CONSISTENT"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: false,
      rationale:
        "Bằng chứng code cho thấy API được thiết kế theo chuẩn RESTful và sử dụng định dạng JSON. Class ApiResponse.java (f1) và SwaggerConfig.java (f2) đều sử dụng JSON. Các test case (f3, f4) cũng xác nhận việc sử dụng JSON trong các phản hồi API.",
      coverage: { stages: ["STRUCTURAL", "SEMANTIC"], verification_stage: "SEMANTIC", evidence_count: 4, mismatch_count: 0 },
      evidence_items: [
        { evidence_item_id: "73b4d4a4-a3e0-4160-a6de-882771dffe23", source_uri: "cms-backend/src/main/java/com/cms/common/response/ApiResponse.java", start_line: 1, end_line: 54, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "ae34397b-edc5-427d-808f-5901154a549c", source_uri: "cms-backend/src/main/java/com/cms/config/SwaggerConfig.java", start_line: 1, end_line: 14, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "51655f60-5d68-4cbb-9d57-591e0c89ca43", source_uri: "cms-backend/src/test/java/com/cms/service/movie/MovieServiceImplTest.java", start_line: 1, end_line: 89, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "248d74ef-2829-4895-96e5-f9acaac8c5f2", source_uri: "cms-backend/src/test/java/com/cms/controller/MovieControllerIT.java", start_line: 1, end_line: 36, retrieval_score: 0.95, usage: "support" }
      ]
    },
    {
      order: 13,
      claim_id: "8994ceef-4181-4717-a46e-094990037b6b",
      pipeline_result_id: "b4ae196f-f090-4ad4-8814-71272df112d2",
      evidence_pack_id: "dc10931e-d442-4a00-88c1-42921e520f45",
      claim_type: "factual",
      claim_text: "Base URL chuẩn:/api/v1.",
      verdict: "CONSISTENT",
      confidence: 0.95,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_CONSISTENT"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: false,
      rationale:
        "Bằng chứng từ file SwaggerConfig.java (f1) cho thấy base URL được cấu hình là /api/v1, phù hợp với khẳng định.",
      coverage: { stages: ["STRUCTURAL", "SEMANTIC"], verification_stage: "SEMANTIC", evidence_count: 1, mismatch_count: 0 },
      evidence_items: [
        { evidence_item_id: "5a192c24-3329-4cf5-a945-04123e958951", source_uri: "cms-backend/src/main/java/com/cms/config/SwaggerConfig.java", start_line: 1, end_line: 14, retrieval_score: 0.95, usage: "support" }
      ]
    },
    {
      order: 14,
      claim_id: "cbaeeecf-991d-48c7-9ad3-4846a36922a5",
      pipeline_result_id: "ad73cbe8-9f6e-4aa0-b997-6089dfc92614",
      evidence_pack_id: "25ddb6be-f712-40f5-9e96-b97113bbd66e",
      claim_type: "factual",
      claim_text: "Cơ chế xác thực: Bearer JWT Token trong header Authorization.",
      verdict: "CONSISTENT",
      confidence: 0.95,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_CONSISTENT"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: false,
      rationale:
        "Bằng chứng code từ các file f1, f2, f3, f4, f5, f6 đều hỗ trợ cơ chế xác thực bằng Bearer JWT Token trong header Authorization. Các file này chứa các phương thức như .parseClaims(), .validateToken(), .generateAccessToken(), .generateRefreshToken() và .blacklistToken() đều liên quan đến việc xử lý và xác thực JWT Token. Đặc biệt, file f4 (JwtAuthenticationFilter) có phương thức .doFilterInternal() kiểm tra JWT Token từ header Authorization, chứng minh cơ chế xác thực được mô tả.",
      coverage: { stages: ["STRUCTURAL", "SEMANTIC"], verification_stage: "SEMANTIC", evidence_count: 31, mismatch_count: 0 },
      grouped_files: [
        {
          source_uri: "cms-backend/src/main/java/com/cms/security/jwt/JwtTokenBlacklist.java",
          count: 3,
          items: [
            { evidence_item_id: "8cce02f0-6856-4847-89ee-98b028fd0b74", line: 28 },
            { evidence_item_id: "b209ec63-40fb-4fc5-8634-f3c5f5bf5c8b", line: 46 },
            { evidence_item_id: "54559d2e-ed00-4f26-a42d-208824e1d5ad", line: 60 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/security/jwt/JwtTokenProvider.java",
          count: 12,
          items: [
            { evidence_item_id: "1b0eb525-4c91-41ca-9252-b9b6c74adbbb", line: 1 },
            { evidence_item_id: "fbb7c3a8-52f5-4fea-9bc9-23e48a43ccb4", line: 18 },
            { evidence_item_id: "a2c8a01a-c8ba-4e39-8f30-2eba441ca000", line: 35 },
            { evidence_item_id: "ce37a35e-5578-4fe1-a199-324f8c397370", line: 44 },
            { evidence_item_id: "ead217c4-ab45-4f8e-a345-511139e7da7b", line: 68 },
            { evidence_item_id: "2883a143-84e3-42a6-a7ee-a688b765c4be", line: 86 },
            { evidence_item_id: "be15d328-cbb4-48fc-95e1-0f60459494b8", line: 98 },
            { evidence_item_id: "85680ef1-8ffb-4673-b6fb-ec9a5b6797c6", line: 105 },
            { evidence_item_id: "a8fe80bb-d6ea-4ac1-ba41-69c87a23f116", line: 112 },
            { evidence_item_id: "4aad2f5d-8804-4748-bf6b-0941c6bcf424", line: 121 },
            { evidence_item_id: "6a8bd403-7460-4fdc-8511-091ecc81abcf", line: 142 },
            { evidence_item_id: "78b01f54-e7a7-4db0-98c7-d32de4485af7", line: 154 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/auth/service/AuthService.java",
          count: 3,
          items: [
            { evidence_item_id: "4de59197-2e31-4bc2-8e8a-39c2caa9a0ac", line: 1 },
            { evidence_item_id: "1ce9a734-0a99-45a1-ab65-fd6780aa6e33", line: 65 },
            { evidence_item_id: "6c0a1e45-f106-4a4b-b3eb-089cb813a876", line: 125 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/security/jwt/JwtAuthenticationFilter.java",
          count: 2,
          items: [
            { evidence_item_id: "264e800d-11e8-4a40-94b5-de3e8e634ef2", line: 1 },
            { evidence_item_id: "e55dd2c0-e4f6-42ea-ada2-4ccdb73e7060", line: 23 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/auth/strategy/LocalAuthStrategy.java",
          count: 5,
          items: [
            { evidence_item_id: "46248624-1f86-4049-ba80-75c112f51483", line: 51 },
            { evidence_item_id: "c477c60c-16dd-4372-a305-d0b8065c578f", line: 56 },
            { evidence_item_id: "b2b22cb2-c290-4073-bd32-9205f82d431c", line: 84 },
            { evidence_item_id: "8c326887-5d1c-4d36-88a0-97848b26c402", line: 110 },
            { evidence_item_id: "40bcda15-687a-4347-873f-6a78439095c2", line: 146 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/auth/strategy/GoogleAuthStrategy.java",
          count: 6,
          items: [
            { evidence_item_id: "4871f5f7-d96e-4456-a3a3-33d2eb3537ee", line: 40 },
            { evidence_item_id: "d2503dc4-f9a6-4b82-bcf0-1aaf0ecbee54", line: 59 },
            { evidence_item_id: "d1b701c1-54de-4e60-85e9-53560c376dfb", line: 64 },
            { evidence_item_id: "9139cdd6-6816-4e1f-9677-f189626befb1", line: 108 },
            { evidence_item_id: "f6dcf644-1c87-4a74-9b90-f9c418f6e1d2", line: 141 },
            { evidence_item_id: "78690ba8-4b66-4962-8c66-806d53ab582f", line: 181 }
          ]
        }
      ]
    },
    {
      order: 15,
      claim_id: "6249fe14-6465-47d0-86ad-e8d9a8c9801d",
      pipeline_result_id: "a2a32268-2e50-435c-ad8c-4057ecd3a8f5",
      evidence_pack_id: "cf8d5836-b4cb-43bb-80af-da355210bebe",
      claim_type: "factual",
      claim_text:
        "HTTP Status Code sử dụng thống nhất: 200 OK, 201 Created, 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 500 Internal Server Error.",
      verdict: "CONSISTENT",
      confidence: 0.95,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_CONSISTENT"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: false,
      rationale:
        "Bằng chứng code từ các file f1, f2, f3, f4, f5, f6 đều sử dụng HTTP Status Code thống nhất như 200 OK, 201 Created, 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 500 Internal Server Error. Các method trong các class đều gọi đến các method của ResponseEntity để trả về các trạng thái HTTP tương ứng, do đó khẳng định kỹ thuật là nhất quán.",
      coverage: { stages: ["STRUCTURAL", "SEMANTIC"], verification_stage: "SEMANTIC", evidence_count: 57, mismatch_count: 0 },
      grouped_files: [
        {
          source_uri: "cms-backend/src/main/java/com/cms/controller/CatalogController.java",
          count: 11,
          items: [
            { evidence_item_id: "02957d80-1741-42e3-a58a-ccb5f06e4352", line: 1 },
            { evidence_item_id: "744f030c-c837-4a06-8512-d6b8e4e9db67", line: 20 },
            { evidence_item_id: "08b717eb-136c-4600-9044-df334721ff8e", line: 32 },
            { evidence_item_id: "06e7ada5-6859-42ab-8ba3-a4a957fa0a63", line: 38 },
            { evidence_item_id: "85d3fa7a-a11e-4f3a-8c04-5e1b5c981185", line: 48 },
            { evidence_item_id: "cc0e0e25-0dc2-4ec4-bd39-71d49646d861", line: 56 },
            { evidence_item_id: "b1af8b7e-a790-4a81-a71d-824235b2a359", line: 62 },
            { evidence_item_id: "57759b9a-99bb-43a8-805f-e96e99564392", line: 72 },
            { evidence_item_id: "3946b45d-1dd8-451d-a5d4-54f10e669ad0", line: 80 },
            { evidence_item_id: "edb71b08-8520-4c79-b26f-362a09a8412e", line: 86 },
            { evidence_item_id: "d0495a48-7274-4af1-b44b-2212458bf8cb", line: 96 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/common/exception/AppException.java",
          count: 8,
          items: [
            { evidence_item_id: "39c2ebe5-27ac-4097-9aaa-1772245840c2", line: 1 },
            { evidence_item_id: "2b503b56-27e6-4b44-9e10-6035fd4c95ae", line: 6 },
            { evidence_item_id: "1645cfbd-2564-41ef-bc06-55c74a9387c0", line: 11 },
            { evidence_item_id: "cd77b661-52e7-40a0-be2c-276eebbfc12c", line: 25 },
            { evidence_item_id: "9388d877-d044-45de-a056-d13c1879de08", line: 30 },
            { evidence_item_id: "b863f054-21f8-44e9-be12-4d4c1b8df8e8", line: 34 },
            { evidence_item_id: "d4ad44ba-3362-46d6-8de0-1ae4cae6718b", line: 38 },
            { evidence_item_id: "dffc8a52-69dd-4fbc-8472-d100caa87b86", line: 42 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/service/booking/OrderServiceImpl.java",
          count: 10,
          items: [
            { evidence_item_id: "36b0f3f9-7ecb-4bf6-b632-68d0780528fa", line: 1 },
            { evidence_item_id: "5145bf47-f36e-4f39-bdb2-2fd1cbd09e8b", line: 42 },
            { evidence_item_id: "a276554c-8649-441c-ab27-5f55e33b72df", line: 54 },
            { evidence_item_id: "a2ea4387-7d45-4b6c-b3d6-cb7a81f15370", line: 63 },
            { evidence_item_id: "daf13fda-8fa6-452f-a64d-8a7a449f960b", line: 71 },
            { evidence_item_id: "2b2f1461-7f7e-473d-a780-776531653483", line: 81 },
            { evidence_item_id: "84d020f9-e5ba-4b1d-9ac1-bfec1eab3241", line: 209 },
            { evidence_item_id: "37fb45b3-4427-4d68-ac1c-9e1863fa43b5", line: 218 },
            { evidence_item_id: "f48d2530-5eea-44ff-b15a-8fd9c4c1e861", line: 231 },
            { evidence_item_id: "0ba1abaa-f8bd-454b-bc5b-de75e98d997f", line: 285 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/service/staff/EmployeeServiceImpl.java",
          count: 12,
          items: [
            { evidence_item_id: "0a086bdc-2802-442b-b763-62b5d412512b", line: 1 },
            { evidence_item_id: "6236b4a8-2561-4ce0-9109-25651ddb7770", line: 27 },
            { evidence_item_id: "8307e61a-24ea-4449-9347-349047967114", line: 38 },
            { evidence_item_id: "4afa4710-1523-4cac-9a98-965da19c9fb0", line: 52 },
            { evidence_item_id: "ae35dc83-e1d3-4c4f-a11d-7b850d61e62c", line: 66 },
            { evidence_item_id: "a4fef0ee-7b2e-4fc3-b8f0-062d24e18bd0", line: 73 },
            { evidence_item_id: "f00d639c-a632-4805-8ce4-ffab763cbeb8", line: 119 },
            { evidence_item_id: "50ecd5b2-7028-492c-90e0-793aad421f73", line: 168 },
            { evidence_item_id: "e307ffdc-82da-4a0a-8a1a-d70af80cb29c", line: 176 },
            { evidence_item_id: "43a12013-277d-4102-ad83-6c97833d1e81", line: 184 },
            { evidence_item_id: "ebbe239f-799a-429d-a932-ef968b874062", line: 192 },
            { evidence_item_id: "f8fef4f0-d654-4004-9118-fdcd07701fba", line: 222 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/controller/ReviewController.java",
          count: 4,
          items: [
            { evidence_item_id: "5f672535-88c3-43df-8857-3a1072f5f28f", line: 1 },
            { evidence_item_id: "fb5956c4-9d6a-4fcb-ad5e-3795517ae186", line: 19 },
            { evidence_item_id: "e849c547-3668-4b6a-bd30-798c255a69e1", line: 27 },
            { evidence_item_id: "8ac3a271-29a8-4e00-8ff2-9548f54ec655", line: 43 }
          ]
        },
        {
          source_uri: "cms-backend/src/main/java/com/cms/service/screening/ShowtimeServiceImpl.java",
          count: 12,
          items: [
            { evidence_item_id: "d85ce7b7-c81f-4600-92b9-5248cd4ba0ca", line: 1 },
            { evidence_item_id: "a71fe9bb-15c5-4535-ac95-a29ace39ad91", line: 30 },
            { evidence_item_id: "8595f0ed-b631-44f0-89e2-cf9d542b3799", line: 41 },
            { evidence_item_id: "6d8d4819-3f20-4124-a663-c4ae7acb139d", line: 62 },
            { evidence_item_id: "7bdf6c0b-0509-4b6e-99e3-0848229ccfd0", line: 86 },
            { evidence_item_id: "d478e923-4b63-4918-b972-cfa8b668e498", line: 93 },
            { evidence_item_id: "a15fe3db-0bb2-45e7-a12f-2781882200d9", line: 101 },
            { evidence_item_id: "b7b2fa0a-02b6-4881-82d3-ab850b4f6b47", line: 109 },
            { evidence_item_id: "360d21a8-40fc-44d4-bac8-bc9a22558d95", line: 117 },
            { evidence_item_id: "c3a83579-f1f3-4abb-b745-6bcde8215541", line: 126 },
            { evidence_item_id: "31e231f3-d4cf-49ca-a21e-90528310ee32", line: 154 },
            { evidence_item_id: "3684c8e2-8464-47ee-8a53-051a18e3a119", line: 198 }
          ]
        }
      ]
    },
    {
      order: 16,
      claim_id: "0477485f-9c22-4dca-b5f2-1e5093dc06ee",
      pipeline_result_id: "3a3912a4-1f7d-40e1-b222-3ec246685424",
      evidence_pack_id: null,
      claim_type: "factual",
      claim_text: "Mục tiêu xử lý 500 request/giấy cho các API xem lịch chiếu.",
      verdict: "NEI",
      confidence: 0.5,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_NEI"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: true,
      rationale:
        "Bằng chứng code cung cấp không đủ thông tin để xác nhận việc xử lý 500 request/giây cho các API xem lịch chiếu. Các file code chỉ đề cập đến các phương thức xử lý yêu cầu và chiến lược thanh toán, nhưng không có thông tin về khả năng xử lý số lượng yêu cầu cụ thể. Cần thêm thông tin về cấu hình và kiểm thử hệ thống để xác nhận tính năng này.",
      pedagogical_note: "Chỉ tiêu throughput 500 req/s cần kiểm chứng qua báo cáo Load Test (Apache JMeter).",
      coverage: null,
      evidence_items: []
    },
    {
      order: 17,
      claim_id: "4c9c4d58-d45f-454c-9814-d5e5413ea376",
      pipeline_result_id: "64611998-e551-4f20-99cf-fdb3ec278043",
      evidence_pack_id: "8b593f7a-91bf-465a-b4d4-4deb3722ae1c",
      claim_type: "factual",
      claim_text: "Đã cấu hình CORS, CSRF (vô hiệu hóa cho Stateless API) và bộ lọc JWT cho mọi request.",
      verdict: "CONSISTENT",
      confidence: 0.95,
      status: "succeeded",
      reason_codes: ["LLM_JUDGE_CONSISTENT"],
      escalation_history: ["STRUCTURAL", "SEMANTIC"],
      db_stage: "LLM_JUDGE",
      requires_review: false,
      rationale:
        "Bằng chứng từ các file code cho thấy đã cấu hình CORS, CSRF và JWT. File SecurityConfig.java (f2) đã cấu hình CORS, CSRF và JWT. File JwtConfig.java (f3) chứa cấu hình JWT. Không tìm thấy code mâu thuẫn với khẳng định.",
      coverage: { stages: ["STRUCTURAL", "SEMANTIC"], verification_stage: "SEMANTIC", evidence_count: 2, mismatch_count: 0 },
      evidence_items: [
        { evidence_item_id: "bf769e28-1067-4ef1-b078-79f7e39b1a78", source_uri: "cms-backend/src/main/java/com/cms/config/SecurityConfig.java", start_line: 122, end_line: 122, retrieval_score: 0.95, usage: "support" },
        { evidence_item_id: "b79dd402-d51f-4331-b915-c40f44f269ae", source_uri: "cms-backend/src/main/java/com/cms/config/JwtConfig.java", start_line: 10, end_line: 10, retrieval_score: 0.95, usage: "support" }
      ]
    }
  ],

  // =========================================================================
  // 4. 15 CORE FEATURE CLUSTERS (important_highlights.json)
  // =========================================================================
  important_highlights: [
    {
      rank: 1,
      id: "feat_movie",
      feature_key: "movie",
      kind: "CORE_FEATURE",
      title: "Feature: Movie",
      importance_score: 0.1873,
      layers: ["controller", "entity", "repository", "service"],
      files_count: 7,
      nodes_count: 55,
      anchor_location: "cms-backend/src/main/java/com/cms/controller/MovieController.java:17",
      components: ["MovieController", "MovieService", "MovieServiceImpl", "MovieDocument", "Movie", "MovieRepository", "MovieSearchRepository"],
      description: "Tính năng 'Movie' bao gồm các tầng: controller, entity, repository, service (7 files, 55 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/controller/MovieController.java",
        "cms-backend/src/main/java/com/cms/entity/movie/Movie.java",
        "cms-backend/src/main/java/com/cms/entity/search/MovieDocument.java",
        "cms-backend/src/main/java/com/cms/repository/movie/MovieRepository.java",
        "cms-backend/src/main/java/com/cms/repository/search/MovieSearchRepository.java",
        "cms-backend/src/main/java/com/cms/service/movie/MovieService.java",
        "cms-backend/src/main/java/com/cms/service/movie/MovieServiceImpl.java"
      ]
    },
    {
      rank: 2,
      id: "feat_employee",
      feature_key: "employee",
      kind: "CORE_FEATURE",
      title: "Feature: Employee",
      importance_score: 0.1581,
      layers: ["controller", "entity", "repository", "service"],
      files_count: 5,
      nodes_count: 47,
      anchor_location: "cms-backend/src/main/java/com/cms/controller/EmployeeController.java:21",
      components: ["EmployeeController", "EmployeeService", "EmployeeServiceImpl", "Employee", "EmployeeRepository"],
      description: "Tính năng 'Employee' bao gồm các tầng: controller, entity, repository, service (5 files, 47 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/controller/EmployeeController.java",
        "cms-backend/src/main/java/com/cms/entity/staff/Employee.java",
        "cms-backend/src/main/java/com/cms/repository/staff/EmployeeRepository.java",
        "cms-backend/src/main/java/com/cms/service/staff/EmployeeService.java",
        "cms-backend/src/main/java/com/cms/service/staff/EmployeeServiceImpl.java"
      ]
    },
    {
      rank: 3,
      id: "feat_customer",
      feature_key: "customer",
      kind: "CORE_FEATURE",
      title: "Feature: Customer",
      importance_score: 0.1565,
      layers: ["controller", "entity", "repository", "service"],
      files_count: 5,
      nodes_count: 42,
      anchor_location: "cms-backend/src/main/java/com/cms/controller/CustomerController.java:21",
      components: ["CustomerController", "CustomerService", "CustomerServiceImpl", "Customer", "CustomerRepository"],
      description: "Tính năng 'Customer' bao gồm các tầng: controller, entity, repository, service (5 files, 42 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/controller/CustomerController.java",
        "cms-backend/src/main/java/com/cms/entity/customer/Customer.java",
        "cms-backend/src/main/java/com/cms/repository/customer/CustomerRepository.java",
        "cms-backend/src/main/java/com/cms/service/customer/CustomerService.java",
        "cms-backend/src/main/java/com/cms/service/customer/CustomerServiceImpl.java"
      ]
    },
    {
      rank: 4,
      id: "feat_showtime",
      feature_key: "showtime",
      kind: "CORE_FEATURE",
      title: "Feature: Showtime",
      importance_score: 0.1545,
      layers: ["controller", "entity", "repository", "service"],
      files_count: 6,
      nodes_count: 51,
      anchor_location: "cms-backend/src/main/java/com/cms/controller/ShowtimeController.java:21",
      components: ["ShowtimeController", "ShowtimeService", "ShowtimeCleanupTask", "ShowtimeServiceImpl", "Showtime", "ShowtimeRepository"],
      description: "Tính năng 'Showtime' bao gồm các tầng: controller, entity, repository, service (6 files, 51 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/controller/ShowtimeController.java",
        "cms-backend/src/main/java/com/cms/entity/screening/Showtime.java",
        "cms-backend/src/main/java/com/cms/repository/screening/ShowtimeRepository.java",
        "cms-backend/src/main/java/com/cms/service/screening/ShowtimeCleanupTask.java",
        "cms-backend/src/main/java/com/cms/service/screening/ShowtimeService.java",
        "cms-backend/src/main/java/com/cms/service/screening/ShowtimeServiceImpl.java"
      ]
    },
    {
      rank: 5,
      id: "feat_order",
      feature_key: "order",
      kind: "CORE_FEATURE",
      title: "Feature: Order",
      importance_score: 0.1498,
      layers: ["controller", "entity", "repository", "service"],
      files_count: 5,
      nodes_count: 45,
      anchor_location: "cms-backend/src/main/java/com/cms/controller/OrderController.java:20",
      components: ["OrderController", "OrderService", "OrderServiceImpl", "Order", "OrderRepository"],
      description: "Tính năng 'Order' bao gồm các tầng: controller, entity, repository, service (5 files, 45 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/controller/OrderController.java",
        "cms-backend/src/main/java/com/cms/entity/booking/Order.java",
        "cms-backend/src/main/java/com/cms/repository/booking/OrderRepository.java",
        "cms-backend/src/main/java/com/cms/service/booking/OrderService.java",
        "cms-backend/src/main/java/com/cms/service/booking/OrderServiceImpl.java"
      ]
    },
    {
      rank: 6,
      id: "feat_payment",
      feature_key: "payment",
      kind: "CORE_FEATURE",
      title: "Feature: Payment",
      importance_score: 0.1456,
      layers: ["controller", "entity", "repository", "service"],
      files_count: 8,
      nodes_count: 39,
      anchor_location: "cms-backend/src/main/java/com/cms/controller/PaymentController.java:26",
      components: ["PaymentController", "PaymentStrategy", "PaymentService", "PaymentServiceImpl", "Payment", "PaymentHistory", "PaymentHistoryRepository", "PaymentRepository"],
      description: "Tính năng 'Payment' bao gồm các tầng: controller, entity, repository, service (8 files, 39 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/controller/PaymentController.java",
        "cms-backend/src/main/java/com/cms/entity/booking/Payment.java",
        "cms-backend/src/main/java/com/cms/entity/booking/PaymentHistory.java",
        "cms-backend/src/main/java/com/cms/repository/booking/PaymentHistoryRepository.java",
        "cms-backend/src/main/java/com/cms/repository/booking/PaymentRepository.java",
        "cms-backend/src/main/java/com/cms/service/payment/PaymentService.java",
        "cms-backend/src/main/java/com/cms/service/payment/PaymentServiceImpl.java",
        "cms-backend/src/main/java/com/cms/service/payment/PaymentStrategy.java"
      ]
    },
    {
      rank: 7,
      id: "feat_branch",
      feature_key: "branch",
      kind: "CORE_FEATURE",
      title: "Feature: Branch",
      importance_score: 0.1382,
      layers: ["controller", "entity", "repository", "service"],
      files_count: 5,
      nodes_count: 38,
      anchor_location: "cms-backend/src/main/java/com/cms/controller/BranchController.java:22",
      components: ["BranchController", "BranchService", "BranchServiceImpl", "Branch", "BranchRepository"],
      description: "Tính năng 'Branch' bao gồm các tầng: controller, entity, repository, service (5 files, 38 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/controller/BranchController.java",
        "cms-backend/src/main/java/com/cms/entity/cinema/Branch.java",
        "cms-backend/src/main/java/com/cms/repository/cinema/BranchRepository.java",
        "cms-backend/src/main/java/com/cms/service/cinema/BranchService.java",
        "cms-backend/src/main/java/com/cms/service/cinema/BranchServiceImpl.java"
      ]
    },
    {
      rank: 8,
      id: "feat_seat",
      feature_key: "seat",
      kind: "CORE_FEATURE",
      title: "Feature: Seat",
      importance_score: 0.134,
      layers: ["controller", "entity", "repository", "service"],
      files_count: 6,
      nodes_count: 35,
      anchor_location: "cms-backend/src/main/java/com/cms/controller/SeatController.java:17",
      components: ["SeatController", "SeatWebSocketController", "SeatService", "SeatServiceImpl", "Seat", "SeatRepository"],
      description: "Tính năng 'Seat' bao gồm các tầng: controller, entity, repository, service (6 files, 35 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/controller/SeatController.java",
        "cms-backend/src/main/java/com/cms/controller/SeatWebSocketController.java",
        "cms-backend/src/main/java/com/cms/entity/cinema/Seat.java",
        "cms-backend/src/main/java/com/cms/repository/cinema/SeatRepository.java",
        "cms-backend/src/main/java/com/cms/service/cinema/SeatService.java",
        "cms-backend/src/main/java/com/cms/service/cinema/SeatServiceImpl.java"
      ]
    },
    {
      rank: 9,
      id: "feat_food",
      feature_key: "food",
      kind: "CORE_FEATURE",
      title: "Feature: Food",
      importance_score: 0.1307,
      layers: ["controller", "entity", "repository", "service"],
      files_count: 5,
      nodes_count: 34,
      anchor_location: "cms-backend/src/main/java/com/cms/controller/FoodDrinkController.java:17",
      components: ["FoodDrinkController", "FoodDrinkService", "FoodDrinkServiceImpl", "FoodDrink", "FoodDrinkRepository"],
      description: "Tính năng 'Food' bao gồm các tầng: controller, entity, repository, service (5 files, 34 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/controller/FoodDrinkController.java",
        "cms-backend/src/main/java/com/cms/entity/products/FoodDrink.java",
        "cms-backend/src/main/java/com/cms/repository/products/FoodDrinkRepository.java",
        "cms-backend/src/main/java/com/cms/service/products/FoodDrinkService.java",
        "cms-backend/src/main/java/com/cms/service/products/FoodDrinkServiceImpl.java"
      ]
    },
    {
      rank: 10,
      id: "feat_user",
      feature_key: "user",
      kind: "CORE_FEATURE",
      title: "Feature: User",
      importance_score: 0.1297,
      layers: ["controller", "infrastructure", "service"],
      files_count: 5,
      nodes_count: 23,
      anchor_location: "cms-backend/src/main/java/com/cms/controller/UserController.java:15",
      components: ["UserController", "UserService", "UserPrincipalService", "UserServiceImpl", "UserPrincipal"],
      description: "Tính năng 'User' bao gồm các tầng: controller, infrastructure, service (5 files, 23 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/controller/UserController.java",
        "cms-backend/src/main/java/com/cms/security/UserPrincipal.java",
        "cms-backend/src/main/java/com/cms/security/UserPrincipalService.java",
        "cms-backend/src/main/java/com/cms/service/user/UserService.java",
        "cms-backend/src/main/java/com/cms/service/user/UserServiceImpl.java"
      ]
    },
    {
      rank: 11,
      id: "feat_jwt",
      feature_key: "jwt",
      kind: "CORE_FEATURE",
      title: "Feature: Jwt",
      importance_score: 0.1287,
      layers: ["infrastructure"],
      files_count: 4,
      nodes_count: 25,
      anchor_location: "cms-backend/src/main/java/com/cms/security/jwt/JwtTokenProvider.java:18",
      components: ["JwtTokenProvider", "JwtTokenBlacklist", "JwtAuthenticationFilter", "JwtConfig"],
      description: "Tính năng 'Jwt' bao gồm các tầng: infrastructure (4 files, 25 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/config/JwtConfig.java",
        "cms-backend/src/main/java/com/cms/security/jwt/JwtAuthenticationFilter.java",
        "cms-backend/src/main/java/com/cms/security/jwt/JwtTokenBlacklist.java",
        "cms-backend/src/main/java/com/cms/security/jwt/JwtTokenProvider.java"
      ]
    },
    {
      rank: 12,
      id: "feat_screen",
      feature_key: "screen",
      kind: "CORE_FEATURE",
      title: "Feature: Screen",
      importance_score: 0.1263,
      layers: ["controller", "entity", "repository", "service"],
      files_count: 5,
      nodes_count: 29,
      anchor_location: "cms-backend/src/main/java/com/cms/controller/ScreenRoomController.java:15",
      components: ["ScreenRoomController", "ScreenRoomService", "ScreenRoomServiceImpl", "ScreenRoom", "ScreenRoomRepository"],
      description: "Tính năng 'Screen' bao gồm các tầng: controller, entity, repository, service (5 files, 29 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/controller/ScreenRoomController.java",
        "cms-backend/src/main/java/com/cms/entity/cinema/ScreenRoom.java",
        "cms-backend/src/main/java/com/cms/repository/cinema/ScreenRoomRepository.java",
        "cms-backend/src/main/java/com/cms/service/cinema/ScreenRoomService.java",
        "cms-backend/src/main/java/com/cms/service/cinema/ScreenRoomServiceImpl.java"
      ]
    },
    {
      rank: 13,
      id: "feat_work",
      feature_key: "work",
      kind: "CORE_FEATURE",
      title: "Feature: Work",
      importance_score: 0.1185,
      layers: ["controller", "entity", "repository", "service"],
      files_count: 5,
      nodes_count: 29,
      anchor_location: "cms-backend/src/main/java/com/cms/controller/WorkShiftController.java:21",
      components: ["WorkShiftController", "WorkShiftService", "WorkShiftServiceImpl", "WorkShift", "WorkShiftRepository"],
      description: "Tính năng 'Work' bao gồm các tầng: controller, entity, repository, service (5 files, 29 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/controller/WorkShiftController.java",
        "cms-backend/src/main/java/com/cms/entity/staff/WorkShift.java",
        "cms-backend/src/main/java/com/cms/repository/staff/WorkShiftRepository.java",
        "cms-backend/src/main/java/com/cms/service/staff/WorkShiftService.java",
        "cms-backend/src/main/java/com/cms/service/staff/WorkShiftServiceImpl.java"
      ]
    },
    {
      rank: 14,
      id: "feat_merchandise",
      feature_key: "merchandise",
      kind: "CORE_FEATURE",
      title: "Feature: Merchandise",
      importance_score: 0.1171,
      layers: ["controller", "entity", "repository", "service"],
      files_count: 5,
      nodes_count: 29,
      anchor_location: "cms-backend/src/main/java/com/cms/controller/MerchandiseController.java:17",
      components: ["MerchandiseController", "MerchandiseService", "MerchandiseServiceImpl", "Merchandise", "MerchandiseRepository"],
      description: "Tính năng 'Merchandise' bao gồm các tầng: controller, entity, repository, service (5 files, 29 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/controller/MerchandiseController.java",
        "cms-backend/src/main/java/com/cms/entity/products/Merchandise.java",
        "cms-backend/src/main/java/com/cms/repository/products/MerchandiseRepository.java",
        "cms-backend/src/main/java/com/cms/service/products/MerchandiseService.java",
        "cms-backend/src/main/java/com/cms/service/products/MerchandiseServiceImpl.java"
      ]
    },
    {
      rank: 15,
      id: "feat_review",
      feature_key: "review",
      kind: "CORE_FEATURE",
      title: "Feature: Review",
      importance_score: 0.1128,
      layers: ["controller", "entity", "repository", "service"],
      files_count: 5,
      nodes_count: 24,
      anchor_location: "cms-backend/src/main/java/com/cms/controller/ReviewController.java:19",
      components: ["ReviewController", "ReviewService", "ReviewServiceImpl", "Review", "ReviewRepository"],
      description: "Tính năng 'Review' bao gồm các tầng: controller, entity, repository, service (5 files, 24 methods/classes).",
      member_paths: [
        "cms-backend/src/main/java/com/cms/controller/ReviewController.java",
        "cms-backend/src/main/java/com/cms/entity/movie/Review.java",
        "cms-backend/src/main/java/com/cms/repository/movie/ReviewRepository.java",
        "cms-backend/src/main/java/com/cms/service/movie/ReviewService.java",
        "cms-backend/src/main/java/com/cms/service/movie/ReviewServiceImpl.java"
      ]
    }
  ],

  // =========================================================================
  // 5. VISUAL KNOWLEDGE GRAPH BREAKDOWN & 13 VERIFIES_AGAINST EDGES (visual_graph.json)
  // =========================================================================
  visual_graph: {
    run_id: "98b787c6-0818-4f29-9ff5-e32c527b9408",
    submission_id: "2387a33f-cb2d-40ef-808b-291348cb17c9",
    metrics: {
      total_nodes: 1597,
      total_edges: 4858,
      consistency_score: 0.7647,
      important_nodes_count: 564,
      mismatched_edges_count: 0,
      mismatched_nodes_count: 0
    },
    node_breakdown_by_type: {
      claim_node: { total: 17, consistent: 13, unsupported_nei: 4 },
      cluster_group: { total: 15 },
      code_node: { total: 1565 }
    },
    node_breakdown_by_kind: {
      METHOD: 571,
      ENTITY: 555,
      CLASS: 221,
      MODULE: 216,
      CLAIM: 17,
      FEATURE: 15,
      FUNCTION: 1,
      PACKAGE: 1
    },
    node_breakdown_by_role: {
      component: 536,
      service: 377,
      boilerplate: 240,
      controller: 173,
      repository: 114,
      infrastructure: 71,
      entity: 54,
      claim: 17,
      feature_group: 15
    },
    edge_breakdown_by_relation: {
      references: 2301,
      imports: 1017,
      calls: 597,
      declares: 571,
      contains: 222,
      case_of: 47,
      inherits: 30,
      implements: 30,
      depends_on: 30,
      verifies_against: 13
    },
    verifies_against_edges: [
      { edge_id: "edge_match_c1c1_code_1", claim_order: 1, source: "claim_c1c11870-116f-4f49-bfd6-0d24097fdc0d", target: "code_113d9a53fb8fdafd717810bc3ecdb8f3838a1b184e10444f10cd85a9087e3ede", target_label: "MembershipRepository (class)", location: "cms-backend/src/main/java/com/cms/repository/customer/MembershipRepository.java:9", label: "VERIFIED" },
      { edge_id: "edge_match_205d_code_4", claim_order: 2, source: "claim_205d8d19-1736-4ce1-a19b-b35cd11b6d35", target: "code_4bda753069efb2a394207e28ee947eb3ce137e9e4330f1616fe2e61fcf1c6456", target_label: "fromLabel() (function)", location: "cms-backend/src/main/java/com/cms/enums/ERType.java:19", label: "VERIFIED" },
      { edge_id: "edge_match_c239_code_4", claim_order: 4, source: "claim_c239f03b-ac07-44d7-8ed6-47906d606f40", target: "code_4acb53a0c56b6f1cbd67189e0eae0b3de724beabff388ac4ab67bdfd024a0540", target_label: "CmsApplication (class)", location: "cms-backend/src/main/java/com/cms/CmsApplication.java:11", label: "VERIFIED" },
      { edge_id: "edge_match_bc55_code_4", claim_order: 5, source: "claim_bc55cc5a-2c54-4684-9727-942a7476f39a", target: "code_4460f383958103207555da5f918bc7f53b5aad3b8c2a3563c85264869830a88b", target_label: "RedisConfig (class)", location: "cms-backend/src/main/java/com/cms/config/RedisConfig.java:19", label: "VERIFIED" },
      { edge_id: "edge_match_b973_code_1", claim_order: 7, source: "claim_b9731258-cae8-4e95-a332-9a16c8575685", target: "code_113d9a53fb8fdafd717810bc3ecdb8f3838a1b184e10444f10cd85a9087e3ede", target_label: "MembershipRepository (class)", location: "cms-backend/src/main/java/com/cms/repository/customer/MembershipRepository.java:9", label: "VERIFIED" },
      { edge_id: "edge_match_18b8_code_c", claim_order: 8, source: "claim_18b8f68d-8c8c-4756-88f3-0c6d5fb42b78", target: "code_cf6848884f0b4b5d601aef34f75e95cd8d3aa43e4f48eb967849167baa27c83e", target_label: "MovieRepository (class)", location: "cms-backend/src/main/java/com/cms/repository/movie/MovieRepository.java:12", label: "VERIFIED" },
      { edge_id: "edge_match_1b3e_code_e", claim_order: 10, source: "claim_1b3edaf4-edd5-49bb-9975-f4ec9445873f", target: "code_e831f5cb09d45560ba64a46e8dcf6c170cc578ad11b0a23865c8a88b15c8af9f", target_label: "SwaggerConfig (class)", location: "cms-backend/src/main/java/com/cms/config/SwaggerConfig.java:11", label: "VERIFIED" },
      { edge_id: "edge_match_cf70_code_1", claim_order: 11, source: "claim_cf70314e-3502-4523-aee0-5119f5bd09b6", target: "code_113d9a53fb8fdafd717810bc3ecdb8f3838a1b184e10444f10cd85a9087e3ede", target_label: "MembershipRepository (class)", location: "cms-backend/src/main/java/com/cms/repository/customer/MembershipRepository.java:9", label: "VERIFIED" },
      { edge_id: "edge_match_e5f9_code_8", claim_order: 12, source: "claim_e5f96452-6035-4a5a-a7b8-17c6fbe491c4", target: "code_8c7e2305d3bb37da21c31565294466263e337eb6c75586cbf5185231dbc1e66d", target_label: "ApiResponse (class)", location: "cms-backend/src/main/java/com/cms/common/response/ApiResponse.java:12", label: "VERIFIED" },
      { edge_id: "edge_match_8994_code_e", claim_order: 13, source: "claim_8994ceef-4181-4717-a46e-094990037b6b", target: "code_e831f5cb09d45560ba64a46e8dcf6c170cc578ad11b0a23865c8a88b15c8af9f", target_label: "SwaggerConfig (class)", location: "cms-backend/src/main/java/com/cms/config/SwaggerConfig.java:11", label: "VERIFIED" },
      { edge_id: "edge_match_cbae_code_6", claim_order: 14, source: "claim_cbaeeecf-991d-48c7-9ad3-4846a36922a5", target: "code_6f9bb7bbd2d8d6c78f76558a97ad5f538b7f9d08828469f3e68bc42b8fe1494c", target_label: "JwtTokenBlacklist (class)", location: "cms-backend/src/main/java/com/cms/security/jwt/JwtTokenBlacklist.java:14", label: "VERIFIED" },
      { edge_id: "edge_match_6249_code_8", claim_order: 15, source: "claim_6249fe14-6465-47d0-86ad-e8d9a8c9801d", target: "code_8c4e739dc99b3ef758b1af571861d557c267f4d6a0250121d6229c114996404f", target_label: "CatalogController (class)", location: "cms-backend/src/main/java/com/cms/controller/CatalogController.java:20", label: "VERIFIED" },
      { edge_id: "edge_match_4c9c_code_7", claim_order: 17, source: "claim_4c9c4d58-d45f-454c-9814-d5e5413ea376", target: "code_743b74df9ddad2a8434f0f2d1764ab32f46251326b92cb1b7543dc474f580c93", target_label: "SecurityConfig (class)", location: "cms-backend/src/main/java/com/cms/config/SecurityConfig.java:29", label: "VERIFIED" }
    ]
  }
};
```

