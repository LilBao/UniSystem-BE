"""Script truy vấn cơ sở dữ liệu và xuất toàn bộ kết quả Pipeline 2 (Citation Verification) ra thư mục output.

Cách chạy:
    python tests/layer2/pipeline2/export_pipeline2_results.py
hoặc chỉ định submission_id cụ thể:
    python tests/layer2/pipeline2/export_pipeline2_results.py --id <UUID_SUBMISSION>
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

OUTPUT_DIR = Path("tests/layer2/pipeline2/output")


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


async def export_pipeline2(target_submission_id: str | None = None) -> None:
    print("\n" + "=" * 75)
    print("  XUẤT DỮ LIỆU KẾT QUẢ PIPELINE 2 (CITATION VERIFICATION) RA JSON")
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
                WHERE pr.pipeline = 'P2'
                ORDER BY pr.finished_at DESC NULLS LAST LIMIT 1
                """
            )
            sub_res = await session.execute(sid_query)
            sub = sub_res.mappings().first()
            if not sub:
                # Nếu chưa chạy P2, tìm submission mới nhất đã xong L1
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
                print(f"[i] Chưa tìm thấy lượt chạy P2, lấy submission mới nhất từ Layer 1: {sub['id']}")
            submission_id = sub["id"]

        print(f">> Đang xuất dữ liệu cho Submission ID: {submission_id}")

        # 2. Lấy thông tin Pipeline Run P2
        run_query = text(
            """
            SELECT * FROM pipeline_runs 
            WHERE submission_id = :sid AND pipeline = 'P2'
            ORDER BY started_at DESC LIMIT 1
            """
        )
        run_res = await session.execute(run_query, {"sid": submission_id})
        run_data = dict(run_res.mappings().first() or {})

        if not run_data:
            print(f"[!] Submission {submission_id} chưa chạy Pipeline 2! Vui lòng chạy run_test_pipeline2.py trước.")
            return

        run_id = run_data.get("id")

        # 3. Lấy danh sách tài liệu tham khảo đã phân giải (SubmissionReference + ReferenceDocument)
        ref_query = text(
            """
            SELECT sr.id as reference_id, sr.marker, sr.raw_citation, sr.resolver_status,
                   sr.resolver_version, sr.metadata as ref_metadata,
                   rd.id as document_id, rd.doi, rd.title, rd.authors, rd.publication_year,
                   rd.canonical_url, rd.metadata as doc_metadata
            FROM submission_references sr
            LEFT JOIN reference_documents rd ON rd.id = sr.reference_document_id
            WHERE sr.submission_id = :sid
            ORDER BY sr.marker
            """
        )
        ref_res = await session.execute(ref_query, {"sid": submission_id})
        resolved_references = [dict(row) for row in ref_res.mappings().all()]

        # 4. Lấy kết quả thẩm định trích dẫn (PipelineResult + Claim + CitationVerdict)
        crit_query = text(
            """
            SELECT pr.id as pipeline_result_id, pr.subject_id as claim_id, pr.status, 
                   pr.verdict, pr.confidence, pr.reason_codes, pr.result as verification_detail,
                   c.text_content as claim_text, c.claim_type, c.is_atomic,
                   cv.pair_accuracy_label, cv.requires_review as cv_requires_review
            FROM pipeline_results pr
            JOIN claims c ON c.id = pr.subject_id
            LEFT JOIN citation_verdicts cv ON cv.pipeline_result_id = pr.id
            WHERE pr.pipeline_run_id = :run_id AND pr.subject_type = 'claim'
            ORDER BY pr.created_at
            """
        )
        crit_res = await session.execute(crit_query, {"run_id": run_id})
        citation_verdicts = [dict(row) for row in crit_res.mappings().all()]

        # 5. Bóc tách các Atomic Claims & Đánh giá phân rã
        atomic_claims_list = []
        for cv in citation_verdicts:
            detail = cv.get("verification_detail") or {}
            atoms = detail.get("atomic_claims") or []
            assessments = detail.get("atom_assessments") or []
            if atoms or assessments:
                atomic_claims_list.append({
                    "claim_id": cv["claim_id"],
                    "claim_text": cv["claim_text"],
                    "citation_marker": detail.get("citation_marker"),
                    "verdict": cv["verdict"],
                    "atomic_claims": atoms,
                    "atom_assessments": assessments,
                    "rationale": detail.get("rationale"),
                })

        # 6. Lấy Evidence Packs và Evidence Items
        packs_query = text(
            """
            SELECT ep.id as pack_id, ep.claim_id, ep.coverage, ep.created_by, ep.created_at,
                   ei.id as item_id, ei.source_type, ei.source_id, ei.text_snapshot, 
                   ei.location, ei.provenance, ei.retrieval_score, ei.supports_atoms,
                   ei.contradicts_atoms, ei.access_status
            FROM evidence_packs ep
            LEFT JOIN evidence_items ei ON ei.evidence_pack_id = ep.id
            WHERE ep.pipeline_run_id = :run_id
            ORDER BY ep.created_at, ei.id
            """
        )
        packs_res = await session.execute(packs_query, {"run_id": run_id})
        packs_map: dict[str, dict[str, Any]] = {}
        for row in packs_res.mappings().all():
            pid = str(row["pack_id"])
            if pid not in packs_map:
                packs_map[pid] = {
                    "pack_id": row["pack_id"],
                    "claim_id": row["claim_id"],
                    "coverage": row["coverage"],
                    "created_by": row["created_by"],
                    "created_at": row["created_at"],
                    "evidence_items": [],
                }
            if row["item_id"]:
                packs_map[pid]["evidence_items"].append({
                    "item_id": row["item_id"],
                    "source_type": row["source_type"],
                    "source_id": row["source_id"],
                    "text_snapshot": row["text_snapshot"],
                    "location": row["location"],
                    "provenance": row["provenance"],
                    "retrieval_score": row["retrieval_score"],
                    "supports_atoms": row["supports_atoms"],
                    "contradicts_atoms": row["contradicts_atoms"],
                    "access_status": row["access_status"],
                })
        evidence_packs = list(packs_map.values())

        # 7. Tạo summary tổng hợp & fe_output
        duration_seconds = (
            round((run_data["finished_at"] - run_data["started_at"]).total_seconds(), 2)
            if (run_data.get("started_at") and run_data.get("finished_at"))
            else None
        )

        summary = {
            "submission_id": submission_id,
            "pipeline_run_id": run_id,
            "pipeline": "P2",
            "status": run_data.get("status"),
            "attempt_no": run_data.get("attempt_no"),
            "model_version": run_data.get("model_version"),
            "prompt_version": run_data.get("prompt_version"),
            "started_at": run_data.get("started_at"),
            "finished_at": run_data.get("finished_at"),
            "duration_seconds": duration_seconds,
            "metrics": run_data.get("metrics") or {},
            "total_references": len(resolved_references),
            "total_citation_pairs_verified": len(citation_verdicts),
            "total_evidence_packs": len(evidence_packs),
        }

        # Cấu trúc output.json chuẩn theo schema Pipeline2DetailResult dành cho FE
        fe_output = {
            "submission_id": submission_id,
            "pipeline_run_id": run_id,
            "status": run_data.get("status"),
            "model_version": run_data.get("model_version"),
            "started_at": run_data.get("started_at"),
            "finished_at": run_data.get("finished_at"),
            "duration_seconds": duration_seconds,
            "metrics": run_data.get("metrics") or {},
            "references": [
                {
                    "id": ref["reference_id"],
                    "marker": ref["marker"],
                    "raw_citation": ref["raw_citation"],
                    "resolved_status": ref["resolver_status"],
                    "doi": ref.get("doi"),
                    "title": ref.get("title"),
                    "authors": ref.get("authors") or [],
                    "publication_year": ref.get("publication_year"),
                    "canonical_url": ref.get("canonical_url"),
                    "abstract": (ref.get("doc_metadata") or {}).get("abstract") if isinstance(ref.get("doc_metadata"), dict) else None,
                }
                for ref in resolved_references
            ],
            "citations": [
                {
                    "claim_id": cv["claim_id"],
                    "claim_text": cv["claim_text"],
                    "citation_marker": (cv.get("verification_detail") or {}).get("citation_marker", ""),
                    "submission_reference_id": (cv.get("verification_detail") or {}).get("submission_reference_id"),
                    "reference_document_id": (cv.get("verification_detail") or {}).get("reference_document_id"),
                    "verdict": cv.get("verdict"),
                    "confidence": cv.get("confidence"),
                    "status": cv.get("status"),
                    "verification_stage": (cv.get("verification_detail") or {}).get("verification_stage", "LOCAL"),
                    "stage_history": (cv.get("verification_detail") or {}).get("verification_stages", []),
                    "requires_review": (cv.get("verification_detail") or {}).get("requires_review", False),
                    "reason_codes": cv.get("reason_codes") or [],
                    "rationale": (cv.get("verification_detail") or {}).get("rationale"),
                    "atomic_claims": (cv.get("verification_detail") or {}).get("atomic_claims", []),
                    "atom_assessments": (cv.get("verification_detail") or {}).get("atom_assessments", []),
                }
                for cv in citation_verdicts
            ],
            "created_at": run_data.get("started_at"),
        }

        # Lưu các file ra thư mục output
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        print("\n>> Đang ghi các file JSON ra thư mục tests/layer2/pipeline2/output/:")
        save_json(OUTPUT_DIR / "summary.json", summary)
        save_json(OUTPUT_DIR / "output.json", fe_output)
        save_json(OUTPUT_DIR / "resolved_references.json", resolved_references)
        save_json(OUTPUT_DIR / "citation_verdicts.json", citation_verdicts)
        save_json(OUTPUT_DIR / "atomic_claims.json", atomic_claims_list)
        save_json(OUTPUT_DIR / "evidence_packs.json", evidence_packs)

        print("\n" + "=" * 75)
        print(f"[OK] Xuất thành công toàn bộ dữ liệu Pipeline 2 ra: {OUTPUT_DIR.resolve()}")
        print("=" * 75)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export Pipeline 2 database results to JSON")
    parser.add_argument("--id", dest="target_id", help="Target Submission ID (UUID)", default=None)
    args = parser.parse_args()

    asyncio.run(export_pipeline2(args.target_id))
