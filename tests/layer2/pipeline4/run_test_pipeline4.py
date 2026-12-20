"""Script chạy kiểm thử tích hợp (End-to-End) cho Pipeline 4: AI Text Signals (Hybrid).

Cách chạy:
    python tests/layer2/pipeline4/run_test_pipeline4.py --submission-id <UUID> --force
"""

import argparse
import json
import sys
import time
from pathlib import Path

import requests

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

BASE_URL = "http://localhost:8000"


def main() -> None:
    parser = argparse.ArgumentParser(description="Chạy kiểm thử tích hợp cho Pipeline 4")
    parser.add_argument(
        "--submission-id",
        type=str,
        default="2387a33f-cb2d-40ef-808b-291348cb17c9",
        help="UUID của submission cần kiểm thử",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Bỏ qua cache, ép chạy lại Pipeline 4",
    )
    parser.add_argument(
        "--no-llm",
        action="store_true",
        help="Chỉ chạy Stylometry (bỏ qua tầng thẩm định LLM)",
    )
    args = parser.parse_args()

    t0 = time.time()
    print(f"[1] Gửi lệnh chạy Pipeline 4 (submission_id={args.submission_id}, force={args.force})")
    resp = requests.post(
        f"{BASE_URL}/api/v1/submissions/{args.submission_id}/pipelines/p4",
        json={"force_rerun": args.force, "use_llm_audit": not args.no_llm},
        timeout=180,
    )
    if resp.status_code != 200:
        print(f"[LỖI] HTTP {resp.status_code}: {resp.text}", file=sys.stderr)
        sys.exit(1)

    run_data = resp.json()
    print(f"[OK] Run ID: {run_data['id']} | Status: {run_data['status']}")

    print("[2] Truy vấn kết quả chi tiết Pipeline 4...")
    res = requests.get(
        f"{BASE_URL}/api/v1/submissions/{args.submission_id}/pipelines/p4/results",
        timeout=30,
    )
    if res.status_code != 200:
        print(f"[LỖI] HTTP {res.status_code}: {res.text}", file=sys.stderr)
        sys.exit(1)

    detail = res.json()
    out_dir = Path(__file__).resolve().parent / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "output.json"
    out_file.write_text(json.dumps(detail, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"[OK] Level: {detail['level']} | Score: {detail['raw_score']} | "
        f"Confidence: {detail['confidence']} | Language: {detail['language']}"
    )
    print(
        f"[OK] Total blocks: {detail['eligibility']['total_blocks']} | "
        f"Eligible blocks: {detail['eligibility']['eligible_blocks']} | "
        f"Excluded blocks: {detail['eligibility']['excluded_blocks']} | "
        f"Analyzed segments: {detail['eligibility'].get('analyzed_segments', len(detail['segments']))} | "
        f"Words: {detail['eligibility']['analyzed_word_count']}"
    )
    print(f"[OK] Đã xuất JSON tại: {out_file} ({time.time() - t0:.2f}s)")


if __name__ == "__main__":
    main()
