# UniSystem Backend

> FastAPI backend cho hệ thống tự động đánh giá đồ án sinh viên **UniSystem** (Đồ án Chuyên ngành CO4029).
> Cung cấp quản lý học vụ, tiếp nhận bài nộp (PDF + source ZIP), **Layer 1** (OCR + Claims + Code Graph) và **4 pipeline phân tích Layer 2 (P1–P4)** có truy vết bằng chứng.

---

## Mục lục

- [Tổng quan](#tổng-quan)
- [Kiến trúc](#kiến-trúc)
- [Yêu cầu](#yêu-cầu)
- [Quick Start](#quick-start)
- [Cấu hình](#cấu-hình)
- [Chạy đầy đủ Layer 1](#chạy-đầy-đủ-layer-1)
- [Seed dữ liệu test](#seed-dữ-liệu-test)
- [Test API](#test-api)
- [Layer 1 — Luồng xử lý](#layer-1--luồng-xử-lý)
- [Xử lý lỗi](#xử-lý-lỗi)
- [Kiểm tra & Linting](#kiểm-tra--linting)
- [Quy ước phát triển](#quy-ước-phát-triển)

---

## Tổng quan

UniSystem Backend cung cấp 61 REST API nghiệp vụ (12 controller) + `/health` trên cổng `8000` để:

1. Quản lý học vụ (khóa học, đề án, nhóm tối đa 3 sinh viên, Rubric chuẩn CSE 10 tiêu chí hoặc tùy chỉnh) và tiếp nhận bài nộp (PDF báo cáo + ZIP mã nguồn lên Cloudinary có SHA-256).
2. Stream PDF báo cáo trực tiếp từ cache/Cloudinary qua `GET /api/v1/submissions/{submission_id}/report-pdf` phục vụ đối chiếu song song trên Frontend.
3. Chạy **Layer 1 (`L1`)** — song song nhánh PDF (`PaddleOCR-VL-1.6` + trích xuất claims & tài liệu tham khảo) và nhánh mã nguồn (`graphifyy 0.9.55` AST code graph có provenance).
4. Chạy **Layer 2 (`P1`–`P4`)**:
   - **Pipeline 1 (`P1`):** Chấm điểm theo Rubric bằng G-EVAL đa lượt ($N=3$), tính phương sai và gắn cờ rà soát (`requires_review`), kèm sinh câu hỏi phản biện.
   - **Pipeline 2 (`P2`):** Phân giải tài liệu tham khảo thác nước 3 tầng (Crossref $\rightarrow$ Open Library $\rightarrow$ Web/RFC Metadata bằng `BeautifulSoup4`), tách mệnh đề nguyên tử, leo thang bằng chứng BM25 và thẩm định trích dẫn (`SUPPORT` / `REFUTE` / `NEI`) có chống bịa UUID.
   - **Pipeline 3 (`P3`):** Đối soát tính nhất quán Code–Báo cáo (Tầng 1 AST phát hiện mâu thuẫn framework/optimizer kèm `MismatchWitness`, Tầng 2 truy hồi song ngữ + LLM judge, trích xuất điểm nhấn kiến trúc PageRank bằng `networkx` và dựng đồ thị trực quan; Tầng 3 Docker sandbox hiện là stub an toàn).
   - **Pipeline 4 (`P4`):** Nguyên mẫu tín hiệu văn phong AI chưa hiệu chuẩn (lọc Tier 1 tách bạch `total_blocks`, `excluded_blocks`, `eligible_blocks` và `analyzed_segments` + stylometry + LLM audit chọn lọc), cưỡng chế tuyệt đối `academic_score_effect = 0.0` (chỉ tham khảo vấn đáp, không cộng/trừ điểm hay kết luận vi phạm).

> **Phạm vi hiện tại (ĐACN):** Các pipeline chạy trực tiếp qua FastAPI (chưa tách hàng đợi worker Redis nền); Layer 3 (tổng hợp điểm cuối, lưu `human_overrides`, xuất PDF/CSV) đã có schema 5 bảng trong PostgreSQL và chuyển hiện thực sang giai đoạn ĐATN.

---

## Kiến trúc

### Cấu trúc thư mục

```
Backend/
├── db/migrations/
│   └── 001_initial_schema.sql   # DDL PostgreSQL (33 bảng)
├── src/app/
│   ├── main.py                  # FastAPI app, routers, health check
│   ├── dependencies.py          # Composition root — nối service/repo/adapter
│   ├── controllers/             # HTTP routes & request/response
│   ├── services/                # Business logic & Pipeline orchestrators
│   │   ├── common/              # Submission, upload, cache lifecycle
│   │   ├── layer1/              # L1: OCR layout, claims LLM, code graph, references
│   │   ├── layer2/              # L2: 4 pipelines phân tích độc lập
│   │   │   ├── pipeline1/       # P1: Chấm điểm Rubric & G-EVAL
│   │   │   ├── pipeline2/       # P2: Thẩm định trích dẫn (Citation Verification)
│   │   │   ├── pipeline3/       # P3: Đối soát Code - Báo cáo (Graphify + CASCADE)
│   │   │   └── pipeline4/       # P4: Tín hiệu văn bản AI (Binoculars/VietBinoculars)
│   │   └── layer3/              # L3: Tổng hợp evidence, rule & collaborative judge
│   ├── adapters/                # PaddleOCR-VL, LLM HTTP, ZIP, Graphify CLI
│   ├── repositories/            # ORM + Cloudinary storage
│   ├── models/                  # SQLAlchemy ORM models
│   ├── schemas/                 # Pydantic DTOs
│   ├── core/                    # Settings, DB session, error codes
│   └── workers/                 # (chưa có queue consumer)
├── tests/
├── .env.example
├── docker-compose.yml           # Redis, Qdrant, API container
├── Dockerfile
├── requirements.txt
├── requirements-ocr.txt         # PaddleOCR (cài riêng)
└── pyproject.toml
```

### Luồng phụ thuộc

```
HTTP → Controller → Service → Repository → PostgreSQL / Cloudinary
                        └──→ Adapter   → PaddleOCR-VL (local) / LLM / ZIP / Graphify
```

### Trách nhiệm các tầng

| Tầng | Trách nhiệm |
|------|-------------|
| **Controller** | Parse request, validate schema, gọi service, trả HTTP response |
| **Service** | Business logic, kiểm tra tiền điều kiện, điều phối thứ tự xử lý |
| **Repository** | Đọc/ghi ORM; upload/download Cloudinary |
| **Adapter** | Bọc công cụ ngoài (OCR, LLM, Docker, ZIP) — dễ swap khi test |
| **Model** | SQLAlchemy mapping; phải khớp migration SQL |
| **Schema** | Pydantic DTO cho HTTP I/O và dữ liệu nội bộ L1 |
| **dependencies.py** | Khởi tạo toàn bộ dependency — controller không tự `new` |

> **Tại sao có Adapter?** Service không chứa chi tiết HTTP, Docker hay SDK. Swap công cụ hoặc dùng fake adapter trong test mà không ảnh hưởng business logic.

### Thứ tự đọc code

1. [`main.py`](src/app/main.py) → [`submission_controller.py`](src/app/controllers/submission_controller.py)
2. [`dependencies.py`](src/app/dependencies.py)
3. [`layer1_service.py`](src/app/services/layer1_service.py)
4. Ba service con: report preprocessing, claim extraction, source code preprocessing
5. Các adapter tương ứng → schemas → repositories

---

## Yêu cầu

| Công cụ | Phiên bản |
|---------|-----------|
| Python | 3.12+ |
| Docker Desktop (Linux containers) | mới nhất |
| Docker Compose | V2+ |
| PostgreSQL | 16 (local hoặc container) |
| curl.exe | hỗ trợ `--fail-with-body` |

---

## Quick Start

> **Shell**: PowerShell, chạy tại thư mục `Backend/`.

### 1. Tạo môi trường (cài sạch từ `pyproject.toml` hoặc `requirements.txt`)

**Cách 1 — Dùng `uv` (khuyên dùng để tái lập môi trường sạch từ `pyproject.toml`):**

```powershell
uv run --extra dev pytest -q
```

**Cách 2 — Dùng `python -m venv` + `pip`:**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
# Cài trực tiếp toàn bộ runtime + dev dependencies từ pyproject.toml:
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
# (Hoặc dùng file pin phiên bản: pip install -r requirements.txt && pip install -e . --no-deps)

# Tạo .env từ template (chỉ lần đầu)
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

> Gọi trực tiếp Python trong `.venv` — không cần `activate` hay đổi `ExecutionPolicy`.
> Toàn bộ thư viện runtime (bao gồm `beautifulsoup4` cho `WebReferenceAdapter` ở Pipeline 2, `networkx` cho `CodeHighlightService` ở Pipeline 3 và `graphifyy==0.9.55` cố định phiên bản cho Layer 1) đã được khai báo đầy đủ trong `pyproject.toml` và `requirements.txt`.

### 2. Khởi chạy API

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir src --reload
```

### 3. Kiểm tra health

```powershell
curl.exe -i http://localhost:8000/health
# Kỳ vọng: HTTP 200  {"status": "ok"}
```

| URL | Mô tả |
|-----|-------|
| `http://localhost:8000/health` | Health check |
| `http://localhost:8000/docs` | Swagger UI |
| `http://localhost:8000/openapi.json` | OpenAPI schema |

> Health check chỉ xác nhận app đang chạy, **không** ping DB, Cloudinary, OCR hay Docker.
> Sau khi sửa `.env`, phải restart API vì `Settings` được cache.

---

## Cấu hình

Nguồn gốc các biến: [`config.py`](src/app/core/config.py) và mẫu đầy đủ tại [`.env.example`](.env.example). Sao chép `.env.example` thành `.env` rồi điền thông tin tương ứng (không commit `.env`):

```dotenv
# ── 1. Hệ thống chung & CSDL/Cache (khớp docker-compose.yml) ──
APP_ENV=local
APP_NAME=UniSystem API
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/unisystem
DOCKER_DATABASE_URL=postgresql+asyncpg://postgres:password@host.docker.internal:5432/unisystem
REDIS_URL=redis://localhost:6379/0

# ── 2. Cloudinary (Lưu PDF, ZIP, Code Graph) ──────────────────
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
CLOUDINARY_FOLDER=dacn
CLOUDINARY_DELIVERY_TYPE=authenticated
MAX_REPORT_BYTES=52428800
MAX_SOURCE_BYTES=209715200

# ── 3. OCR (colab | paddle_official | local) ──────────────────
OCR_PROVIDER=colab
OCR_COLAB_URL=https://your-ocr-tunnel.trycloudflare.com
OCR_PIPELINE_VERSION=v1.6
# Nếu dùng OCR_PROVIDER=paddle_official thì cấu hình PADDLEOCR_ACCESS_TOKEN

# ── 4. AI LLM dùng chung cho L1 & P1..P4 (local | colab) ──────
LLM_PROVIDER=local
LLM_LOCAL_URL=http://localhost:11434/v1/
LLM_LOCAL_MODEL=qwen2.5:7b
LLM_LOCAL_API_KEY=ollama
# Nếu chuyển sang LLM_PROVIDER=colab:
LLM_COLAB_URL=https://your-llm-tunnel.trycloudflare.com
LLM_COLAB_MODEL=qwen2.5:14b
LLM_COLAB_API_KEY=ollama

# Tham số tinh chỉnh từng pipeline
CLAIM_MAX_INPUT_CHARS=24000
RUBRIC_GEVAL_RUNS=3
RUBRIC_VARIANCE_THRESHOLD=0.15
RUBRIC_MAX_EVIDENCE_BLOCKS=10
RUBRIC_JUDGE_MAX_INPUT_CHARS=6000
RUBRIC_MAX_ITEM_CHARS=800
CITATION_JUDGE_MAX_INPUT_CHARS=24000
CITATION_JUDGE_MAX_EVIDENCE_ITEMS=12
CITATION_JUDGE_MAX_ATOMIC_CLAIMS=8
CITATION_JUDGE_CONFIDENCE_THRESHOLD=0.8
CODE_JUDGE_MAX_CARDS=6
CODE_JUDGE_CONCURRENCY=2

# ── 5. Graphify CLI (khóa cứng v0.9.55) ───────────────────────
GRAPHIFY_VERSION=0.9.55
GRAPHIFY_TIMEOUT_SECONDS=1800
GRAPHIFY_MAX_WORKERS=4

# ── 6. Multi-Tier Reference Resolver (P2) ─────────────────────
ACADEMIC_CONTACT_EMAIL=your-email@example.com
CROSSREF_BASE_URL=https://api.crossref.org
REFERENCE_RESOLVER_VERSION=multi-tier-1
ENABLE_BOOK_RESOLVER=true
ENABLE_WEB_RESOLVER=true
ENABLE_OPEN_ACCESS_ENRICHMENT=true

# ── 7. Kết nối UniSystem-Auth (phải khớp JWT_SECRET_KEY) ──────
AUTH_SERVICE_URL=http://localhost:8001
AUTH_VERIFY_REMOTE=false
AUTH_ENFORCED=false
JWT_SECRET_KEY=unisystem-dev-jwt-secret-key-change-in-production-32b
JWT_ALGORITHM=HS256
JWT_ISSUER=unisystem-api
```

### Contract của từng dependency

| Dependency | Yêu cầu |
|------------|---------|
| **Cloudinary** | Upload/download raw asset `authenticated`; lưu `object_uri`; verify SHA-256 & kích thước khi tải |
| **OCR (official API)** | `POST /api/v2/ocr/jobs` bằng multipart, sau đó poll `GET /jobs/{jobId}` mỗi 5 giây |
| **OCR output** | Tải JSONL từ `resultUrl.jsonUrl`; lấy `layoutParsingResults[].prunedResult.parsing_res_list` |
| **LLM** | Base URL + `chat/completions`; `response_format=json_object`; model cấu hình qua env |
| **LLM output** | `choices[0].finish_reason == "stop"`; `message.content` là JSON theo `ExtractedClaim` schema |
| **Citation LLM** | Cùng OpenAI-compatible contract; tách atomic claim và trả verdict cho từng atom, chỉ dùng evidence được cung cấp |
| **Code LLM (P3)** | Dịch thuật ngữ song ngữ (VI->EN) cho BM25 retriever và thực hiện đối soát ngữ nghĩa Tầng 2 với thẻ bằng chứng code |
| **Graphify CLI** | Chạy `python -m graphify extract <source> --code-only --out <output>`; đọc `graphify-out/graph.json` |

> PDF được gửi lên dịch vụ PaddleOCR của Baidu. Không dùng cách này cho tài liệu không được phép đưa ra dịch vụ bên ngoài.

#### Biến đã lỗi thời (có thể xóa khỏi `.env`)

`PARSER_URL`, `PARSER_API_KEY`, `PARSER_VERSION`, `PADDLEOCR_VERSION` — không còn dùng cho OCR.
`PARSER_MAX_RESPONSE_BYTES` giới hạn kích thước `graph.json`; Graphify dùng timeout riêng.

---

## Chạy đầy đủ Layer 1

### Cấu hình PaddleOCR Official API

Luồng submit kiểm tra checksum PDF rồi gửi `fileUrl` là link Cloudinary có chữ ký,
có thời hạn bằng tổng timeout request + timeout poll + 5 phút. Nếu PaddleOCR trả
HTTP 408 khi tải URL, backend upload nguyên PDF bằng multipart theo mẫu chính thức.
Chỉ khi upload nguyên file vẫn lỗi sau các lần retry, backend mới tách PDF thành từng
trang, upload lần lượt và ghép kết quả theo thứ tự ban đầu. Không ghi link có chữ ký
vào log. Giới hạn từ nhà cung cấp: PDF tối đa 200 MB/1000 trang; một ảnh tối đa 10 MB.

Đặt `PADDLEOCR_UPLOAD_MODE=pages` để bỏ qua hai bước thử URL/nguyên PDF và chạy
thẳng fallback nhiều trang song song. Cấu hình này phù hợp với mạng đã xác nhận hai
cách gửi nguyên tài liệu đều thất bại.

1. Đăng nhập AI Studio và lấy token tại [Access Token](https://aistudio.baidu.com/account/accessToken).
2. Dán token vào `PADDLEOCR_ACCESS_TOKEN` trong `.env`. Không commit `.env` hoặc gửi token lên Git.
3. Cài dependency thông thường bằng `pip install -r requirements.txt`, sau đó restart API.

Backend dùng `requests.Session` đúng theo mẫu chính thức và chạy toàn bộ upload/poll trong threadpool để không chặn event loop của FastAPI. Request multipart gửi `model=PaddleOCR-VL-1.6` và `optionalPayload` giống mẫu. Máy local không tải model và không cần cài `paddleocr` hay `paddlepaddle`; tốc độ phụ thuộc kích thước PDF, hàng đợi và quota của dịch vụ.

#### Tùy chọn chạy local

Nếu cần giữ tài liệu hoàn toàn trên máy, đặt `OCR_PROVIDER=local`, cài `pip install -r requirements-ocr.txt`, rồi cấu hình `OCR_DEVICE=cpu` hoặc `gpu:0`. Lần đầu local vẫn phải tải model và CPU có thể rất chậm.

### Chuẩn bị Graphify CLI

```powershell
# Đã được khai báo trong requirements.txt
pip install -r requirements.txt
python -m graphify --version
```

Backend tải ZIP vào thư mục tạm, giải nén an toàn, chỉ sao chép các file source được
hỗ trợ sang thư mục lọc, rồi chạy Graphify với `--code-only`. Kết quả được đọc từ
`graphify-out/graph.json`; backend không thực thi chương trình của sinh viên.

---

## Seed dữ liệu test

Database mới chỉ có schema, chưa có seed. API tạo submission cần: project `open`, rubric `published`, user thuộc group.

> Chạy **một lần** trên database local dev. Chạy lại an toàn (`ON CONFLICT DO NOTHING`).

```powershell
$psql   = "psql"          # hoặc đường dẫn đầy đủ tới psql.exe
$dbUser = "postgres"      # thay theo cấu hình local
$dbName = "unisystem"     # thay theo DATABASE_URL

@'
BEGIN;
INSERT INTO users (id, email, display_name)
VALUES ('00000000-0000-4000-8000-000000000001', 'local-test@example.test', 'Local Test')
ON CONFLICT DO NOTHING;

INSERT INTO courses (id, code, name, term, created_by)
VALUES ('00000000-0000-4000-8000-000000000002', 'DACN-LOCAL', 'Local course', 'HK261',
        '00000000-0000-4000-8000-000000000001')
ON CONFLICT DO NOTHING;

INSERT INTO course_memberships (course_id, user_id, role)
VALUES ('00000000-0000-4000-8000-000000000002', '00000000-0000-4000-8000-000000000001', 'student')
ON CONFLICT DO NOTHING;

INSERT INTO projects (id, course_id, title, status, created_by)
VALUES ('00000000-0000-4000-8000-000000000003', '00000000-0000-4000-8000-000000000002',
        'Local project', 'open', '00000000-0000-4000-8000-000000000001')
ON CONFLICT DO NOTHING;

INSERT INTO project_groups (id, project_id, name)
VALUES ('00000000-0000-4000-8000-000000000004', '00000000-0000-4000-8000-000000000003', 'Local group')
ON CONFLICT DO NOTHING;

INSERT INTO group_members (group_id, project_id, user_id)
VALUES ('00000000-0000-4000-8000-000000000004', '00000000-0000-4000-8000-000000000003',
        '00000000-0000-4000-8000-000000000001')
ON CONFLICT DO NOTHING;

INSERT INTO rubric_versions (id, project_id, version_no, status, policy_version, published_at, created_by)
VALUES ('00000000-0000-4000-8000-000000000005', '00000000-0000-4000-8000-000000000003',
        1, 'published', '1.0', now(), '00000000-0000-4000-8000-000000000001')
ON CONFLICT DO NOTHING;
COMMIT;
'@ | & $psql -h localhost -p 5432 -U $dbUser -d $dbName -W -v ON_ERROR_STOP=1
```

---

## Test API

> Dùng `curl.exe` (không phải alias `curl` của PowerShell). Cần `curl.exe --version` hỗ trợ `--fail-with-body`.
> Giữ cùng terminal để dùng lại biến `$sid`.

### Bước 1 — Tạo submission

```powershell
$base = 'http://localhost:8000'
$body = @{
    project_id           = '00000000-0000-4000-8000-000000000003'
    group_id             = '00000000-0000-4000-8000-000000000004'
    submitted_by_user_id = '00000000-0000-4000-8000-000000000001'
    rubric_version_id    = '00000000-0000-4000-8000-000000000005'
    attempt_no           = 1
} | ConvertTo-Json -Compress

$result = $body | curl.exe -sS --fail-with-body -X POST "$base/api/v1/submissions" `
    -H 'Content-Type: application/json' --data-binary '@-'
if ($LASTEXITCODE -ne 0) { throw $result }

$submission = $result | ConvertFrom-Json
$sid        = $submission.id
$submission
```

Kỳ vọng: **HTTP 201**, `status=uploaded`. Mỗi bộ `(project, group, attempt_no)` là duy nhất — tăng `attempt_no` cho lần test tiếp.

> Endpoint hỗ trợ `Idempotency-Key` header: cùng key + body → trả submission cũ.

### Bước 2 — Upload & đăng ký artifact

> Giới hạn: PDF 50 MiB, ZIP 200 MiB (+ quota giải nén).

```powershell
$files = @(
    @{ kind = 'report_pdf';     path = 'E:/path/to/report.pdf'; mime = 'application/pdf' },
    @{ kind = 'source_archive'; path = 'E:/path/to/source.zip'; mime = 'application/zip' }
)

foreach ($item in $files) {
    # 1. Upload file lên Cloudinary
    $result = curl.exe -sS --fail-with-body -X POST "$base/api/v1/submissions/$sid/files" `
        -F "kind=$($item.kind)" -F "file=@$($item.path);type=$($item.mime)"
    if ($LASTEXITCODE -ne 0) { throw $result }
    $upload = $result | ConvertFrom-Json

    # 2. Đăng ký artifact vào DB (bắt buộc — L1 tìm file qua DB)
    $artifact = @{
        kind       = $upload.kind
        version_no = 1
        object_uri = $upload.object_uri   # giữ nguyên, không thay bằng secure_url
        media_type = $upload.media_type
        byte_size  = $upload.byte_size
        sha256     = $upload.sha256
        metadata   = @{}
    } | ConvertTo-Json -Compress

    $result = $artifact | curl.exe -sS --fail-with-body -X POST "$base/api/v1/submissions/$sid/artifacts" `
        -H 'Content-Type: application/json' --data-binary '@-'
    if ($LASTEXITCODE -ne 0) { throw $result }
    $result
}
```

> Upload và đăng ký artifact là **hai bước riêng**. Quên bước 2 → L1 báo `artifact_not_found`.
> Để cập nhật file: tăng `version_no`; L1 luôn dùng `version_no` lớn nhất.

### Bước 3 — Trigger Layer 1

```powershell
curl.exe -i --max-time 1800 -X POST "$base/api/v1/submissions/$sid/submit"
```

Kỳ vọng: **HTTP 200**, `pipeline=L1`, `status=succeeded`, kèm metadata run. Response không chứa toàn bộ claims/graph.

#### Kiểm tra kết quả trong DB

```powershell
& $psql -h localhost -p 5432 -U $dbUser -d $dbName -W -c `
    'SELECT id, submission_id, pipeline, status, finished_at FROM pipeline_runs ORDER BY started_at DESC LIMIT 5;'

& $psql -h localhost -p 5432 -U $dbUser -d $dbName -W -c `
    'SELECT submission_id, count(*) FROM claims GROUP BY submission_id;'

& $psql -h localhost -p 5432 -U $dbUser -d $dbName -W -c `
    'SELECT * FROM code_graph_snapshots LIMIT 5;'
```

> Claims có thể rỗng nếu báo cáo không có claim phù hợp.
> Graph có thể ở trạng thái `partial` — `L1 succeeded` không đảm bảo mọi quan hệ code đã được giải quyết.

---

## Layer 1 — Luồng xử lý

```
POST /submissions
  └─ Kiểm tra project=open, rubric=published, user thuộc group
  └─ Tạo submission (status: uploaded)

POST /submissions/{id}/files  +  /artifacts  (mỗi file)
  └─ Upload Cloudinary → lưu metadata vào DB

POST /submissions/{id}/submit
  ├─ Lock submission (yêu cầu status=uploaded)
  ├─ Lấy PDF/ZIP phiên bản mới nhất → tính input fingerprint
  ├─ Tạo pipeline_run (L1=running, submission=processing)
  │
  ├─ [PDF]   Tải từ Cloudinary → verify checksum/size/signature
  ├─ [OCR]   PaddleOCR Official API(PDF) → sections, blocks (text/table/figure/equation/citation)
  ├─ [LLM]   Gom text theo section → trích xuất claims → kiểm tra span/context/citation
  │
  ├─ [ZIP]   Tải từ Cloudinary → verify checksum/size → giải nén an toàn → inventory
  ├─ [Graph] Graphify CLI local → chuẩn hóa nodes/edges + provenance
  ├─ [Store] graph.json → Cloudinary
  │
  ├─ Lưu sections, blocks, claims, graph_snapshot vào DB
  ├─ Tính output fingerprint → run=succeeded
  └─ Commit DB → trả pipeline_run
```

**Provenance code:** `EXTRACTED` | `INFERRED` | `AMBIGUOUS`

## Các Pipeline Layer 2 (`P1`–`P4`)

Sau khi Layer 1 hoàn tất (`status=succeeded`), có thể kích hoạt và đọc kết quả từng pipeline qua REST API:

| Pipeline | Kích hoạt (`POST`) | Xem kết quả (`GET`) | Ghi chú phạm vi |
|---|---|---|---|
| **P1 – Rubric G-EVAL** | `/api/v1/submissions/{sid}/pipelines/p1` | `/api/v1/submissions/{sid}/pipelines/p1/results` | Chấm đa lượt ($N=3$), tính phương sai, cờ `uncertainty_flag` (chưa hiệu chuẩn ngưỡng) |
| **P2 – Thẩm định trích dẫn** | `/api/v1/submissions/{sid}/pipelines/p2` | `/api/v1/submissions/{sid}/pipelines/p2/results` | Phân giải 3 tầng (Crossref / Open Library / Web-RFC), tách atomic claim, leo thang BM25, chống bịa UUID |
| **P3 – Code–Báo cáo** | `/api/v1/submissions/{sid}/pipelines/p3` | `/api/v1/submissions/{sid}/pipelines/p3/results` và `/graph` | Tầng 1 AST + Tầng 2 song ngữ + PageRank highlights; Tầng 3 Docker sandbox ở dạng stub |
| **P4 – Tín hiệu văn phong AI** | `/api/v1/submissions/{sid}/pipelines/p4` | `/api/v1/submissions/{sid}/pipelines/p4/results` | Nguyên mẫu heuristic chưa hiệu chuẩn (`academic_score_effect = 0`); tách bạch `total_blocks`, `excluded_blocks`, `eligible_blocks`, `analyzed_segments` |

### Giới hạn hiện tại (phạm vi ĐACN)

| Vấn đề | Chi tiết |
|---------|----------|
| Hàng đợi nền & Layer 3 | Các pipeline chạy trực tiếp trong HTTP request; worker Redis nền và dịch vụ tổng hợp Layer 3 (`human_overrides`, export PDF/CSV) để sang ĐATN. |
| Kiểm chứng chất lượng | Bộ 44/44 unit/API tests kiểm chứng logic & hợp đồng API bằng mock/fixture; đánh giá định lượng diện rộng trên tập dữ liệu có nhãn độc lập (`TP/FP/FN/NEI`, tương quan giảng viên) thực hiện ở ĐATN. |
| Tín hiệu chưa hiệu chuẩn | Ngưỡng `uncertainty_flag` (P1) và nguyên mẫu heuristic P4 chưa được hiệu chuẩn theo miền; P4 sẽ thay bằng mô hình chuyên biệt (`Binoculars`/`VietBinoculars`) ở ĐATN. |
| Auth mặc định local | `AUTH_ENFORCED=false` mặc định cho dev/test local; khi bật `AUTH_ENFORCED=true`, API yêu cầu Bearer JWT hợp lệ từ `UniSystem-Auth`. |

---

## Xử lý lỗi

Error response có dạng:

```json
{"errorCode": 40300, "code": "forbidden", "message": "Forbidden"}
```

Validation error có thêm trường `details`. Exception không có handler → HTTP 500, xem log API. Mapping đầy đủ: [`error_codes.py`](src/app/core/error_codes.py).

### Bảng lỗi thường gặp

| Triệu chứng | Nguyên nhân & Cách xử lý |
|-------------|---------------------------|
| `ModuleNotFoundError: app` | Chạy `pip install -e . --no-deps` hoặc thêm `--app-dir src` vào lệnh uvicorn |
| `DB connection refused` | Kiểm tra PostgreSQL đang chạy, port 5432, `DATABASE_URL` trong `.env` |
| `relation does not exist` | Chạy migration (`001_initial_schema.sql`) trên đúng DB — API không tự tạo bảng |
| `409` Project không mở / Rubric chưa publish | Chạy seed hoặc kiểm tra status trong DB |
| `403` User không thuộc group | Kiểm tra `group_members` và `submitted_by_user_id` |
| `409 duplicate_resource` | `attempt_no` hoặc `version_no` đã tồn tại — tăng lên |
| `404 artifact_not_found` | Thiếu bước đăng ký `/artifacts` sau khi upload |
| `503` Cloudinary credentials | Điền đủ Cloudinary env và restart API |
| `503` Claim LLM endpoint/model | Kiểm tra `CLAIM_LLM_URL` và `CLAIM_LLM_MODEL` |
| `503` PaddleOCR access token is not configured | Điền `PADDLEOCR_ACCESS_TOKEN` trong `.env`, sau đó restart API |
| Log PaddleOCR báo `401/403` (API trả `502 parser_error`) | Token sai, hết hạn hoặc tài khoản không có quyền/quota; tạo lại token trong AI Studio |
| OCR timeout | Tăng `PADDLEOCR_POLL_TIMEOUT_SECONDS` hoặc kiểm tra trạng thái dịch vụ và kích thước PDF |
| `503` Local OCR dependencies | Chỉ áp dụng khi `OCR_PROVIDER=local`; cài `requirements-ocr.txt` trong đúng `.venv` |
| `502 parser_error` | Lỗi inference OCR, LLM JSON/model, quota, hoặc Graphify CLI/version — xem log |
| `502 storage_error` | Kiểm tra Cloudinary, quyền `raw authenticated`, `object_uri` |
| `413 payload_too_large` | File vượt giới hạn upload hoặc quota giải nén |
| `409` sau submit thành công | Submission đang `processing` — tạo attempt mới |
| Sửa `.env` không có tác dụng (Docker) | `docker compose up -d --force-recreate api`; kiểm tra `DOCKER_DATABASE_URL` |

---

## Kiểm tra & Linting

```powershell
# Chạy 44/44 unit/API tests trên môi trường sạch bằng uv
uv run --python 3.12 --extra dev pytest -q

# Chạy kiểm tra kiểu tĩnh nghiêm ngặt mypy trên toàn bộ 126 tệp nguồn (kỳ vọng: 0 lỗi)
uv run --python 3.12 --extra dev mypy src

# Hoặc chạy trong .venv cục bộ
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m ruff check src tests
.\.venv\Scripts\python.exe -m mypy src
```

> Lưu ý: `paddleocr` là dependency tùy chọn (`[ocr-local]`) nên đã được khai báo trong `[tool.mypy.overrides]` của `pyproject.toml`.
> Về các tệp JSON mẫu nằm trong `tests/layer1/output/` và `tests/layer2/*/output/`, xem ghi chú tại [`tests/layer2/README.md`](tests/layer2/README.md) (`pipeline4/output/output.json` đã đồng bộ bản ẩn danh mới `191/368/42`; các tệp JSON cũ hơn là snapshot lịch sử tham khảo cấu trúc).

> Test bao gồm: cấu trúc, ORM, upload, adapter OCR/service với fake/mock.
> **Pass test ≠ pipeline end-to-end hoạt động.** Cần chạy [Test API](#test-api) với OCR, LLM, Graphify thật để xác nhận tích hợp.

---

## Quy ước phát triển

- **Business logic** → `services/`; **ORM queries** → `repositories/`; **tích hợp công cụ** → `adapters/`
- Thay schema DB → viết migration SQL mới + cập nhật ORM model tương ứng
- Thay config hoặc contract tích hợp → cập nhật `README.md` và `.env.example`
- **Không commit** `.env`, `.venv`, `__pycache__`, cache Python — `.gitignore` đã bỏ qua
- `__pycache__` có thể xóa tự do; Python tạo lại khi import. Không xóa file `.py` nguồn
- DB session tạo theo request trong [`database.py`](src/app/core/database.py): commit khi thành công, rollback khi exception
- Migration SQL là nguồn tạo schema duy nhất — API không tự tạo bảng
