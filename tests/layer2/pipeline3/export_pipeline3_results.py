"""Script truy vấn cơ sở dữ liệu và xuất toàn bộ kết quả Pipeline 3 (Code-Report Consistency Verification) ra thư mục output.

Cách chạy:
    python tests/layer2/pipeline3/export_pipeline3_results.py
hoặc chỉ định submission_id cụ thể:
    python tests/layer2/pipeline3/export_pipeline3_results.py --id <UUID_SUBMISSION>
"""

import argparse
import asyncio
import json
import sys
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any
from uuid import UUID

from sqlalchemy import text

from app.core.database import SessionFactory

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

OUTPUT_DIR = Path("tests/layer2/pipeline3/output")


def custom_json_serializer(obj: Any) -> Any:
    """Xử lý các kiểu dữ liệu đặc thù của Postgres (UUID, datetime, Decimal) sang JSON."""
    if isinstance(obj, (UUID, datetime, date)):
        return str(obj)
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError(f"Type {type(obj)} is not JSON serializable")


def save_json(filepath: Path, data: Any) -> None:
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with filepath.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=custom_json_serializer)
    print(f"  [+] Đã lưu: {filepath.relative_to(Path.cwd()) if filepath.is_relative_to(Path.cwd()) else filepath}")


async def export_pipeline3(target_submission_id: str | None = None) -> None:
    print("\n" + "=" * 75)
    print("  XUẤT DỮ LIỆU KẾT QUẢ PIPELINE 3 (CODE-REPORT CONSISTENCY) RA JSON")
    print("=" * 75)

    async with SessionFactory() as session:
        # 1. Tìm submission_id cần xuất
        if target_submission_id:
            sid_query = text("SELECT id, status FROM submissions WHERE id = :sid")
            sub_res = await session.execute(sid_query, {"sid": target_submission_id})
            sub = sub_res.mappings().first()
            if not sub:
                print(f"[!] Không tìm thấy submission với ID: {target_submission_id}")
                return
            submission_id = sub["id"]
        else:
            sid_query = text(
                """
                SELECT s.id, s.status 
                FROM submissions s
                JOIN pipeline_runs pr ON pr.submission_id = s.id
                WHERE pr.pipeline = 'P3'
                ORDER BY pr.finished_at DESC NULLS LAST LIMIT 1
                """
            )
            sub_res = await session.execute(sid_query)
            sub = sub_res.mappings().first()
            if not sub:
                # Nếu chưa chạy P3, tìm submission mới nhất đã xong L1
                l1_query = text(
                    """
                    SELECT s.id, s.status 
                    FROM submissions s
                    JOIN pipeline_runs pr ON pr.submission_id = s.id
                    WHERE pr.pipeline = 'L1' AND pr.status = 'succeeded'
                    ORDER BY pr.finished_at DESC LIMIT 1
                    """
                )
                l1_res = await session.execute(l1_query)
                sub = l1_res.mappings().first()
                if not sub:
                    print("[!] Chưa có submission nào trong cơ sở dữ liệu!")
                    return
                print(f"[i] Chưa tìm thấy lượt chạy P3, lấy submission mới nhất từ Layer 1: {sub['id']}")
            submission_id = sub["id"]

        print(f">> Đang xuất dữ liệu cho Submission ID: {submission_id}")

        # 2. Lấy thông tin lượt chạy Pipeline 3 mới nhất
        run_query = text(
            """
            SELECT id, submission_id, pipeline, status, attempt_no, code_version, 
                   model_version, prompt_version, started_at, finished_at, metrics
            FROM pipeline_runs
            WHERE submission_id = :sid AND pipeline = 'P3'
            ORDER BY started_at DESC LIMIT 1
            """
        )
        run_res = await session.execute(run_query, {"sid": str(submission_id)})
        run_row = run_res.mappings().first()
        if not run_row:
            print(f"[!] Submission {submission_id} chưa có dữ liệu chạy Pipeline 3!")
            return

        run_id = run_row["id"]
        run_metrics = run_row["metrics"] or {}

        # 3. Truy vấn các phán quyết tính nhất quán mã nguồn (Code Consistency Verdicts)
        verdicts_query = text(
            """
            SELECT 
                pr.id AS pipeline_result_id,
                pr.subject_id AS claim_id,
                c.claim_type,
                c.text_content AS claim_text,
                pr.verdict,
                pr.confidence,
                pr.status,
                pr.reason_codes,
                pr.escalation_history,
                pr.result,
                ccv.verification_stage AS db_stage,
                ccv.requires_review
            FROM pipeline_results pr
            JOIN claims c ON c.id = pr.subject_id
            LEFT JOIN code_consistency_verdicts ccv ON ccv.pipeline_result_id = pr.id
            WHERE pr.pipeline_run_id = :run_id AND pr.subject_type = 'claim'
            ORDER BY c.created_at
            """
        )
        verdicts_res = await session.execute(verdicts_query, {"run_id": str(run_id)})
        verdict_rows = [dict(r) for r in verdicts_res.mappings().all()]

        # 4. Truy vấn bằng chứng liên kết (Evidence Items & Packs)
        evidence_query = text(
            """
            SELECT 
                ep.id AS evidence_pack_id,
                ep.claim_id,
                ep.coverage,
                ei.id AS evidence_item_id,
                ei.source_type,
                ei.source_uri,
                ei.location,
                ei.retrieval_score,
                pre.pipeline_result_id,
                pre.usage
            FROM evidence_packs ep
            JOIN evidence_items ei ON ei.evidence_pack_id = ep.id
            LEFT JOIN pipeline_result_evidence pre ON pre.evidence_item_id = ei.id
            WHERE ep.pipeline_run_id = :run_id
            ORDER BY ep.created_at, ei.created_at
            """
        )
        ev_res = await session.execute(evidence_query, {"run_id": str(run_id)})
        evidence_rows = [dict(r) for r in ev_res.mappings().all()]

        # Nhóm bằng chứng theo claim_id để gán vào từng verdict
        ev_by_claim: dict[str, list[dict[str, Any]]] = {}
        for ev in evidence_rows:
            cid = str(ev["claim_id"])
            ev_by_claim.setdefault(cid, []).append({
                "evidence_item_id": ev["evidence_item_id"],
                "source_uri": ev["source_uri"],
                "location": ev["location"],
                "retrieval_score": ev["retrieval_score"],
                "usage": ev["usage"],
            })

        all_mismatch_witnesses: list[dict[str, Any]] = []
        for v in verdict_rows:
            cid = str(v["claim_id"])
            v["evidence_items"] = ev_by_claim.get(cid, [])
            res_dict = v.get("result") or {}
            mismatches = res_dict.get("mismatch_witnesses") or []
            v["mismatch_witnesses"] = mismatches
            all_mismatch_witnesses.extend(mismatches)

        # 5. Trích xuất Important Code Highlights và Visual Graph từ metrics
        important_highlights = run_metrics.get("important_highlights", [])
        visual_graph = run_metrics.get("visual_graph", {})

        # 6. Tổng hợp dữ liệu
        summary_data = {
            "submission_id": str(submission_id),
            "pipeline_run_id": str(run_id),
            "pipeline": "P3",
            "status": run_row["status"],
            "model_version": run_row["model_version"],
            "prompt_version": run_row["prompt_version"],
            "started_at": run_row["started_at"],
            "finished_at": run_row["finished_at"],
            "metrics": {
                "total_claims": run_metrics.get("total_claims", len(verdict_rows)),
                "consistent_count": run_metrics.get("consistent_count", 0),
                "inconsistent_count": run_metrics.get("inconsistent_count", 0),
                "partial_count": run_metrics.get("partial_count", 0),
                "nei_count": run_metrics.get("nei_count", 0),
                "requires_review_count": run_metrics.get("requires_review_count", 0),
                "mismatches_found": len(all_mismatch_witnesses),
                "important_highlights_count": len(important_highlights),
            },
        }

        full_output = {
            "summary": summary_data,
            "consistency_verdicts": verdict_rows,
            "important_highlights": important_highlights,
            "mismatch_witnesses": all_mismatch_witnesses,
            "visual_graph": visual_graph,
            "evidence_packs": evidence_rows,
        }

        # 7. Ghi các file JSON
        print(f"\n>> Đang ghi các file JSON ra thư mục {OUTPUT_DIR}/:")
        save_json(OUTPUT_DIR / "summary.json", summary_data)
        save_json(OUTPUT_DIR / "code_consistency_verdicts.json", verdict_rows)
        save_json(OUTPUT_DIR / "important_highlights.json", important_highlights)
        save_json(OUTPUT_DIR / "mismatch_witnesses.json", all_mismatch_witnesses)
        save_json(OUTPUT_DIR / "visual_graph.json", visual_graph)
        save_json(OUTPUT_DIR / "evidence_packs.json", evidence_rows)
        save_json(OUTPUT_DIR / "output.json", full_output)

        print("\n" + "=" * 75)
        print(f"[OK] Xuất thành công toàn bộ dữ liệu Pipeline 3 ra: {OUTPUT_DIR.resolve()}")
        print("=" * 75)


def main() -> None:
    parser = argparse.ArgumentParser(description="Xuất kết quả Pipeline 3 (Code-Report Consistency) ra JSON")
    parser.add_argument("--id", "--submission-id", dest="submission_id", type=str, help="UUID của submission cần xuất")
    args = parser.parse_args()

    asyncio.run(export_pipeline3(args.submission_id))


if __name__ == "__main__":
    main()

