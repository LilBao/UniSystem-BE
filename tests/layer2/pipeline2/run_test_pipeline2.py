"""Script chạy kiểm thử tích hợp (End-to-End) cho Pipeline 2: Citation Verification & Reference Resolution.

Cách chạy:
    python tests/layer2/pipeline2/run_test_pipeline2.py --submission-id <UUID>
hoặc tự động phát hiện submission mới nhất:
    python tests/layer2/pipeline2/run_test_pipeline2.py
"""

import argparse
import json
import sys
import time
from pathlib import Path
from uuid import UUID, uuid4

import requests

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

BASE_URL = "http://localhost:8000"


def print_step(title: str) -> None:
    print(f"\n{'='*78}\n[BƯỚC] {title}\n{'='*78}")


def print_success(msg: str) -> None:
    print(f"[OK] {msg}")


def print_error(msg: str) -> None:
    print(f"[LỖI] {msg}", file=sys.stderr)


def get_latest_submission_id() -> str | None:
    """Truy vấn database local để lấy submission_id mới nhất đã chạy xong Layer 1."""
    try:
        import asyncio
        from sqlalchemy import text
        from app.core.config import get_settings

        async def _query():
            from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
            settings = get_settings()
            engine = create_async_engine(settings.database_url)
            session_factory = async_sessionmaker(engine, expire_on_commit=False)
            async with session_factory() as session:
                stmt = text(
                    "SELECT submission_id FROM pipeline_runs WHERE pipeline = 'L1' AND status = 'succeeded' "
                    "ORDER BY finished_at DESC LIMIT 1"
                )
                res = await session.execute(stmt)
                row = res.fetchone()
                return str(row[0]) if row else None

        return asyncio.run(_query())
    except Exception:
        return None


def ensure_sample_claim_references(submission_id: str) -> int:
    """Đảm bảo có dữ liệu liên kết claim-reference và passages để Pipeline 2 thẩm định được thực tế."""
    try:
        import asyncio
        from sqlalchemy import text
        from app.core.database import SessionFactory

        async def _seed():
            async with SessionFactory() as session:
                # 1. Kiểm tra xem đã có claim_references chưa
                chk = await session.execute(
                    text("""
                        SELECT count(*) FROM claim_references cr
                        JOIN claims c ON c.id = cr.claim_id
                        WHERE c.submission_id = :sid
                    """),
                    {"sid": submission_id}
                )
                count = chk.scalar() or 0
                if count > 0:
                    return count

                # 2. Lấy danh sách submission_references
                refs_res = await session.execute(
                    text("SELECT id, marker, raw_citation FROM submission_references WHERE submission_id = :sid"),
                    {"sid": submission_id}
                )
                refs = {r["marker"]: r for r in refs_res.mappings().all()}
                if not refs:
                    return 0

                # 3. Lấy các claim kỹ thuật có khả năng đối soát
                claims_res = await session.execute(
                    text("""
                        SELECT id, text_content FROM claims 
                        WHERE submission_id = :sid
                    """),
                    {"sid": submission_id}
                )
                all_claims = claims_res.mappings().all()

                # Bản đồ từ khoá -> marker tài liệu tham khảo & đoạn trích dẫn đối chiếu mẫu
                keyword_to_ref = [
                    (
                        "OWASP",
                        "[4]",
                        "OWASP Foundation. (2021). OWASP Top Ten",
                        "OWASP Top Ten represents a broad consensus about the most critical security risks to web applications, including injection, broken authentication, and security misconfigurations.",
                    ),
                    (
                        "Spring boot",
                        "[5]",
                        "Spring Framework Documentation",
                        "Spring Boot makes it easy to create stand-alone, production-grade Spring-based applications with embedded Tomcat, auto-configuration, and robust RESTful API endpoints.",
                    ),
                    (
                        "Redis",
                        "[8]",
                        "Redis Documentation",
                        "Redis is an open source in-memory data store used as a distributed cache, database, and session storage with sub-millisecond response times.",
                    ),
                    (
                        "Docker",
                        "[10]",
                        "Docker Documentation",
                        "Docker packages applications and their dependencies into lightweight containers, facilitating horizontal scaling and consistent microservice deployment.",
                    ),
                    (
                        "React",
                        "[6]",
                        "React Documentation",
                        "React is an open-source front-end JavaScript library for building component-based user interfaces and Single Page Applications (SPA).",
                    ),
                    (
                        "kiến trúc",
                        "[1]",
                        "Sommerville, I. Software Engineering",
                        "Software engineering principles guide the systematic design, architectural layering, specification, and implementation of high-reliability software systems.",
                    ),
                ]

                linked = 0
                for kw, marker, ref_title, passage_text in keyword_to_ref:
                    ref = refs.get(marker)
                    if not ref:
                        continue
                    ref_id = ref["id"]

                    # Tìm claim phù hợp
                    matched_claim = next((c for c in all_claims if kw.lower() in c["text_content"].lower()), None)
                    if not matched_claim:
                        continue
                    claim_id = matched_claim["id"]

                    # Tạo ReferenceDocument nếu chưa có
                    doc_res = await session.execute(
                        text("SELECT reference_document_id FROM submission_references WHERE id = :rid"),
                        {"rid": ref_id}
                    )
                    doc_id = doc_res.scalar()
                    if not doc_id:
                        doc_id = uuid4()
                        await session.execute(
                            text("""
                                INSERT INTO reference_documents (id, doi, title, authors, publication_year, source_kind, metadata, created_at, updated_at)
                                VALUES (:did, :doi, :title, :authors, :year, 'paper', :meta, NOW(), NOW())
                            """),
                            {
                                "did": doc_id,
                                "doi": f"10.1000/ref.{marker.strip('[]')}",
                                "title": ref_title,
                                "authors": json.dumps(["Academic Consortium"]),
                                "year": 2021,
                                "meta": json.dumps({"abstract": passage_text}),
                            }
                        )
                        await session.execute(
                            text("UPDATE submission_references SET reference_document_id = :did, resolver_status = 'resolved' WHERE id = :rid"),
                            {"did": doc_id, "rid": ref_id}
                        )

                    # Tạo passage bằng chứng
                    pass_res = await session.execute(
                        text("SELECT id FROM reference_passages WHERE reference_document_id = :did LIMIT 1"),
                        {"did": doc_id}
                    )
                    if not pass_res.scalar():
                        import hashlib
                        pass_id = uuid4()
                        sha = hashlib.sha256(passage_text.encode()).hexdigest()
                        await session.execute(
                            text("""
                                INSERT INTO reference_passages (id, reference_document_id, ordinal, access_level, content, content_sha256, page_start, page_end, chunker_version, is_active, created_at, updated_at)
                                VALUES (:pid, :did, 1, 'abstract', :content, :sha, 1, 1, 'v1.0', true, NOW(), NOW())
                            """),
                            {"pid": pass_id, "did": doc_id, "content": passage_text, "sha": sha}
                        )

                    # Lưu liên kết claim_references
                    await session.execute(
                        text("""
                            INSERT INTO claim_references (claim_id, submission_reference_id)
                            VALUES (:cid, :rid)
                            ON CONFLICT DO NOTHING
                        """),
                        {"cid": claim_id, "rid": ref_id}
                    )
                    linked += 1

                await session.commit()
                return linked

        return asyncio.run(_seed())
    except Exception as e:
        print_error(f"Lỗi khi kiểm tra/tạo dữ liệu đối soát mẫu: {e}")
        return 0


def run_pipeline2(session: requests.Session, submission_id: str, force: bool = False) -> dict:
    mode_str = " (FORCE RERUN - Chạy mới hoàn toàn)" if force else " (Idempotent - Tái sử dụng nếu đã chạy)"
    print_step(f"1. Gửi lệnh thực thi Pipeline 2 (submission_id={submission_id}){mode_str}")
    print("[INFO] Quá trình thẩm định có thể mất 15-30 giây (đang đối soát tài liệu và gọi AI thẩm định từng trích dẫn)...")
    url = f"{BASE_URL}/api/v1/submissions/{submission_id}/pipelines/p2"
    payload = {"force_rerun": force}
    resp = session.post(url, json=payload, timeout=300)
    if resp.status_code != 200:
        print_error(f"Gửi lệnh thất bại HTTP {resp.status_code}: {resp.text}")
        sys.exit(1)

    data = resp.json()
    print_success(f"Khởi chạy thành công! Pipeline Run ID: {data['id']}")
    print_success(f"Trạng thái hoàn thành: {data['status']}")
    print_success(f"Metrics sơ bộ: {data.get('metrics', {})}")
    return data


def get_pipeline2_results(session: requests.Session, submission_id: str) -> dict:
    print_step("2. Truy vấn chi tiết Thẩm định Trích dẫn & Phân giải Tài liệu (Results)")
    url = f"{BASE_URL}/api/v1/submissions/{submission_id}/pipelines/p2/results"
    resp = session.get(url, timeout=30)
    if resp.status_code != 200:
        print_error(f"Truy vấn kết quả thất bại HTTP {resp.status_code}: {resp.text}")
        sys.exit(1)

    result = resp.json()
    if not result:
        print_error("Chưa có kết quả thẩm định cho submission này.")
        sys.exit(1)

    metrics = result.get("metrics") or {}
    print("\n" + "=" * 88)
    print("           BÁO CÁO THẨM ĐỊNH TRÍCH DẪN & TÀI LIỆU THAM KHẢO (PIPELINE 2)")
    print("=" * 88)
    print(f"Submission ID:          {result['submission_id']}")
    print(f"Pipeline Run ID:        {result['pipeline_run_id']}")
    print(f"Trạng thái Run:         {result['status'].upper()}")
    print(f"Model AI:               {result.get('model_version') or 'N/A'}")
    duration = result.get('duration_seconds')
    print(f"Thời gian chạy:         {f'{duration:.2f}s' if duration is not None else 'N/A'}")
    print(f"Hoàn tất lúc:           {result.get('finished_at') or 'N/A'}")
    print(f"Tổng số cặp trích dẫn:  {metrics.get('total_pairs', 0)}")
    print(f"Khẳng định nguyên tử:   {metrics.get('total_atomic_claims', 0)} (Atomic Claims)")
    print(f"Hỗ trợ (SUPPORT):       {metrics.get('support', 0)}")
    print(f"Mâu thuẫn (REFUTE):     {metrics.get('refute', 0)}")
    print(f"Chưa đủ chứng cứ (NEI): {metrics.get('nei', 0)}")
    print(f"Cần GV xem lại:         {metrics.get('requires_review', 0)}")
    print("-" * 88)

    # 1. Bảng phân giải tài liệu tham khảo (Crossref / Metadata)
    references = result.get("references") or []
    print("BẢNG 1: KẾT QUẢ ĐỐI SOÁT TÀI LIỆU THAM KHẢO (REFERENCE RESOLUTION):")
    print(f"{'Marker':<8} {'Trạng thái':<14} {'DOI / URL':<30} {'Tiêu đề / Trích dẫn gốc':<32}")
    print("-" * 88)
    for ref in references:
        marker = ref.get("marker", "N/A")
        status = ref.get("resolved_status") or "unresolved"
        doi_url = (ref.get("canonical_url") or ref.get("doi") or "N/A")[:28]
        title = (ref.get("title") or ref.get("raw_citation") or "N/A")[:30]
        print(f"{marker:<8} {status:<14} {doi_url:<30} {title:<32}")
    print("-" * 88)

    # 2. Bảng thẩm định chi tiết từng trích dẫn
    citations = result.get("citations") or []
    print("\nBẢNG 2: BẢNG KẾT QUẢ THẨM ĐỊNH TỪNG TRÍCH DẪN (CITATION VERIFICATION):")
    print(f"{'Mã':<6} {'Phán quyết':<12} {'Độ tin cậy':<12} {'Giai đoạn':<14} {'GV xem lại':<12} {'Khẳng định từ Báo cáo':<30}")
    print("-" * 88)
    for cit in citations:
        marker = cit.get("citation_marker", "N/A")
        verdict = cit.get("verdict") or "N/A"
        conf = f"{cit['confidence']*100:.1f}%" if cit.get("confidence") is not None else "N/A"
        stage = cit.get("verification_stage", "LOCAL")
        req_rev = "CÓ (!)" if cit.get("requires_review") else "KHÔNG"
        claim_text = (cit.get("claim_text") or "")[:28] + "..."
        print(f"{marker:<6} {verdict:<12} {conf:<12} {stage:<14} {req_rev:<12} {claim_text:<30}")
        if cit.get("rationale"):
            print(f"       └─ [Giải trình AI]: {cit['rationale'][:85]}...")
    print("=" * 88)

    # 3. Lưu output.json trực tiếp từ response
    output_dir = Path("tests/layer2/pipeline2/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    out_file = output_dir / "output.json"
    with out_file.open("w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    # 4. Tự động chạy export_pipeline2_results để lấy đầy đủ chi tiết từ DB
    try:
        import subprocess
        export_script = Path(__file__).parent / "export_pipeline2_results.py"
        subprocess.run([sys.executable, str(export_script), "--id", submission_id], check=True)
    except Exception as exc:
        print_success(f"Đã lưu kết quả tóm tắt ra: {out_file.resolve()} (Export DB error: {exc})")

    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Chạy kiểm thử tích hợp End-to-End cho Pipeline 2")
    parser.add_argument(
        "--submission-id",
        dest="submission_id",
        help="Submission ID (UUID) cần kiểm thử",
        default=None,
    )
    parser.add_argument(
        "--no-seed-links",
        dest="no_seed_links",
        action="store_true",
        help="Không tự động liên kết các claim kỹ thuật với danh mục tài liệu nếu chưa có liên kết",
    )
    parser.add_argument(
        "--force",
        dest="force",
        action="store_true",
        help="Bắt buộc thẩm định lại từ đầu, bỏ qua cache tái sử dụng",
    )
    args = parser.parse_args()

    submission_id = args.submission_id
    if not submission_id:
        print("[i] Đang tìm kiếm submission_id mới nhất đã hoàn thành Layer 1...")
        submission_id = get_latest_submission_id()
        if not submission_id:
            print_error("Không tìm thấy submission nào hợp lệ trong DB! Hãy chạy run_test_layer1.py trước.")
            sys.exit(1)
        print_success(f"Đã chọn submission: {submission_id}")

    # Đảm bảo có liên kết thẩm định nếu chưa có
    if not args.no_seed_links:
        print("\n>> Đang kiểm tra dữ liệu trích dẫn của submission...")
        linked_count = ensure_sample_claim_references(submission_id)
        if linked_count > 0:
            print_success(f"Đã sẵn sàng {linked_count} cặp Claim - Tài liệu tham khảo để thẩm định thực tế!")
        else:
            print_success("Submission đã có sẵn các liên kết trích dẫn.")

    session = requests.Session()

    start_time = time.time()
    run_pipeline2(session, submission_id, force=args.force)
    get_pipeline2_results(session, submission_id)
    elapsed = time.time() - start_time
    print_success(f"Kiểm thử Pipeline 2 hoàn tất trong {elapsed:.2f} giây!")


if __name__ == "__main__":
    main()
