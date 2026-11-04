"""Script chạy kiểm thử tích hợp (End-to-End) cho Pipeline 3: Code-Report Consistency Verification.

Cách chạy:
    python tests/layer2/pipeline3/run_test_pipeline3.py --submission-id <UUID>
hoặc tự động phát hiện submission mới nhất:
    python tests/layer2/pipeline3/run_test_pipeline3.py
"""

import argparse
import json
import sys
import time
from pathlib import Path
from uuid import UUID

import requests

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

BASE_URL = "http://localhost:8000"


def print_step(title: str) -> None:
    print(f"\n{'='*82}\n[BƯỚC] {title}\n{'='*82}")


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


def run_pipeline3(session: requests.Session, submission_id: str) -> dict:
    print_step(f"1. Gửi lệnh thực thi Pipeline 3 (submission_id={submission_id})")
    url = f"{BASE_URL}/api/v1/submissions/{submission_id}/pipelines/p3"
    resp = session.post(url, timeout=300)
    if resp.status_code != 200:
        print_error(f"Gửi lệnh thất bại HTTP {resp.status_code}: {resp.text}")
        sys.exit(1)

    data = resp.json()
    print_success(f"Khởi chạy thành công! Pipeline Run ID: {data['id']}")
    print_success(f"Trạng thái hoàn thành: {data['status']}")
    metrics = data.get("metrics") or {}
    print_success(
        f"Metrics sơ bộ: Tổng {metrics.get('total_claims', 0)} claims | "
        f"Khớp: {metrics.get('consistent_count', 0)} | "
        f"Mâu thuẫn: {metrics.get('inconsistent_count', 0)} | "
        f"Một phần: {metrics.get('partial_count', 0)} | "
        f"Chưa đủ chứng cứ: {metrics.get('nei_count', 0)}"
    )
    return data


def get_pipeline3_results(session: requests.Session, submission_id: str) -> dict:
    print_step("2. Truy vấn chi tiết Thẩm định Tính Nhất Quán Mã Nguồn & Báo Cáo (Results)")
    url = f"{BASE_URL}/api/v1/submissions/{submission_id}/pipelines/p3/results"
    resp = session.get(url, timeout=30)
    if resp.status_code != 200:
        print_error(f"Truy vấn kết quả thất bại HTTP {resp.status_code}: {resp.text}")
        sys.exit(1)

    result = resp.json()
    if not result:
        print_error("Chưa có kết quả thẩm định cho submission này.")
        sys.exit(1)

    metrics = result.get("metrics") or {}
    print("\n" + "=" * 92)
    print("       BÁO CÁO THẨM ĐỊNH TÍNH NHẤT QUÁN MÃ NGUỒN - BÁO CÁO (PIPELINE 3)")
    print("=" * 92)
    print(f"Submission ID:            {result['submission_id']}")
    print(f"Pipeline Run ID:          {result['pipeline_run_id']}")
    print(f"Trạng thái Run:           {result['status'].upper()}")
    print(f"Tổng số khẳng định kỹ thuật: {metrics.get('total_claims', 0)}")
    print(f"Nhất quán (CONSISTENT):   {metrics.get('consistent_count', 0)}")
    print(f"Bất nhất quán (INCONSISTENT): {metrics.get('inconsistent_count', 0)}")
    print(f"Nhất quán một phần (PARTIAL): {metrics.get('partial_count', 0)}")
    print(f"Chưa đủ chứng cứ (NEI):   {metrics.get('nei_count', 0)}")
    print(f"Cần GV xem lại:           {metrics.get('requires_review_count', 0)}")
    print(f"Mâu thuẫn phát hiện:      {metrics.get('mismatches_found', 0)} (Mismatches)")
    print(f"Điểm nhấn code quan trọng:{len(result.get('important_highlights', []))} (Important Highlights)")
    print("-" * 92)

    # 1. Bảng đối soát từng khẳng định với Code
    claims = result.get("claims") or []
    print("BẢNG 1: KẾT QUẢ ĐỐI SOÁT TỪNG KHẲNG ĐỊNH VỚI MÃ NGUỒN (CODE CONSISTENCY):")
    print(f"{'Loại':<14} {'Phán quyết':<14} {'Độ tin cậy':<12} {'Giai đoạn':<12} {'GV xem lại':<12} {'Khẳng định từ Báo cáo':<30}")
    print("-" * 92)
    for c in claims:
        ctype = c.get("claim_type", "implementation")[:12]
        verdict = c.get("verdict") or "N/A"
        conf = f"{c['confidence']*100:.1f}%" if c.get("confidence") is not None else "N/A"
        stage = c.get("verification_stage", "STRUCTURAL")
        req_rev = "CÓ (!)" if c.get("requires_review") else "KHÔNG"
        claim_text = (c.get("claim_text") or "")[:28] + "..."
        print(f"{ctype:<14} {verdict:<14} {conf:<12} {stage:<12} {req_rev:<12} {claim_text:<30}")
        if c.get("rationale"):
            print(f"       └─ [Giải trình AI]: {c['rationale'][:85]}...")
        ev_locs = c.get("evidence_locations") or []
        if ev_locs:
            first_ev = ev_locs[0]
            loc_str = f"{first_ev.get('path', '')}:{first_ev.get('start_line', '')}-{first_ev.get('end_line', '')}"
            print(f"       └─ [Vết Code]: {loc_str}")
    print("-" * 92)

    # 2. Bảng điểm nhấn Code quan trọng (Important Code Highlights)
    highlights = result.get("important_highlights") or []
    if highlights:
        print("\nBẢNG 2: ĐIỂM NHẤN CODE QUAN TRỌNG TRONG DỰ ÁN (IMPORTANT HIGHLIGHTS):")
        print(f"{'Phân loại':<20} {'Mức độ':<10} {'Điểm':<8} {'Vị trí file / dòng':<34} {'Tiêu đề':<20}")
        print("-" * 92)
        for h in highlights[:10]:
            kind = h.get("kind", "N/A")[:18]
            sev = h.get("severity", "INFO")
            score = f"{h.get('importance_score', 0.0):.2f}"
            loc = h.get("location") or {}
            loc_str = f"{loc.get('path', '')[:24]}:{loc.get('start_line', '')}-{loc.get('end_line', '')}"
            title = (h.get("title") or "")[:22]
            print(f"{kind:<20} {sev:<10} {score:<8} {loc_str:<34} {title:<20}")
        print("-" * 92)

    # 3. Bảng mâu thuẫn giữa code và báo cáo (Mismatch Witnesses)
    mismatches = result.get("mismatch_witnesses") or []
    if mismatches:
        print("\nBẢNG 3: DANH SÁCH MÂU THUẪN GIỮA MÃ NGUỒN VÀ BÁO CÁO (MISMATCH WITNESSES):")
        for i, m in enumerate(mismatches, 1):
            print(f"  [{i}] Khẳng định: {m.get('claim_text', '')}")
            loc = m.get("code_location") or {}
            print(f"      Vị trí code: {loc.get('path')}:{loc.get('start_line')}-{loc.get('end_line')}")
            print(f"      Báo cáo kỳ vọng: {m.get('expected_behavior', '')}")
            print(f"      Thực tế trong code: {m.get('actual_behavior', '')}")
            print(f"      Giải trình: {m.get('rationale', '')}\n")
        print("-" * 92)
    else:
        print("\n[i] Không phát hiện mâu thuẫn trực tiếp (No Mismatches Detected).")

    # 4. Lưu output.json trực tiếp từ response
    output_dir = Path("tests/layer2/pipeline3/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    out_file = output_dir / "output.json"
    with out_file.open("w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    # 5. Tự động chạy export_pipeline3_results để lấy đầy đủ chi tiết từ DB
    try:
        import subprocess
        export_script = Path(__file__).parent / "export_pipeline3_results.py"
        subprocess.run([sys.executable, str(export_script), "--id", submission_id], check=True)
    except Exception as exc:
        print_success(f"Đã lưu kết quả tóm tắt ra: {out_file.resolve()} (Export DB error: {exc})")

    return result


def get_pipeline3_graph(session: requests.Session, submission_id: str) -> None:
    print_step("3. Kiểm tra Visual Graph phục vụ Frontend React Flow / Cytoscape")
    url = f"{BASE_URL}/api/v1/submissions/{submission_id}/pipelines/p3/graph"
    resp = session.get(url, timeout=30)
    if resp.status_code == 200:
        data = resp.json()
        metrics = data.get("metrics") or {}
        print_success("Truy vấn Visual Graph thành công!")
        print(f"  - Tổng số Nodes đồ thị:    {metrics.get('total_nodes', 0)}")
        print(f"  - Tổng số Edges đồ thị:    {metrics.get('total_edges', 0)}")
        print(f"  - Số Node quan trọng:      {metrics.get('important_nodes_count', 0)}")
        print(f"  - Số Node có Mismatch:     {metrics.get('mismatched_nodes_count', 0)}")
        print(f"  - Điểm nhất quán đồ thị:   {metrics.get('consistency_score', 0.0):.2f}")
    else:
        print_error(f"Truy vấn Visual Graph thất bại HTTP {resp.status_code}: {resp.text}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Chạy kiểm thử tích hợp End-to-End cho Pipeline 3")
    parser.add_argument(
        "--submission-id",
        dest="submission_id",
        type=str,
        default=None,
        help="UUID của submission cần kiểm thử (nếu không cung cấp sẽ tự tìm)",
    )
    args = parser.parse_args()

    start_time = time.time()
    session = requests.Session()

    submission_id = args.submission_id
    if not submission_id:
        print("[i] Đang tìm kiếm submission_id mới nhất đã hoàn thành Layer 1...")
        submission_id = get_latest_submission_id()
        if not submission_id:
            print_error("Không tìm thấy submission nào hợp lệ trong DB! Hãy chạy run_test_layer1.py trước.")
            sys.exit(1)
        print_success(f"Đã chọn submission: {submission_id}")

    # 1. Kích hoạt Pipeline 3
    run_pipeline3(session, submission_id)

    # 2. Lấy kết quả thẩm định chi tiết & xuất file JSON
    get_pipeline3_results(session, submission_id)

    # 3. Lấy Visual Graph
    get_pipeline3_graph(session, submission_id)

    elapsed = time.time() - start_time
    print(f"\n[OK] Kiểm thử Pipeline 3 hoàn tất trong {elapsed:.2f} giây!\n")


if __name__ == "__main__":
    main()

