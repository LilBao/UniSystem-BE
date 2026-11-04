import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.evaluation_model import (
    CodeConsistencyVerdict as CodeConsistencyVerdictModel,
)
from app.models.evaluation_model import (
    EvidenceItem,
    EvidencePack,
    PipelineResult,
    PipelineResultEvidence,
)
from app.models.layer1_model import Claim, CodeGraphSnapshot
from app.models.pipeline_model import PipelineRun
from app.models.submission_model import Artifact
from app.schemas.code_graph_schema import CodeGraph
from app.schemas.p3_schema import (
    ClaimCodeConsistencyDetail,
    CodeConsistencyResult,
    CodeConsistencyVerdict,
    CodeHighlightItem,
    MismatchWitness,
    P3WorkItem,
    Pipeline3DetailResult,
    VerificationStage,
    VisualGraphResponse,
)


class P3Repository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_work_items(self, submission_id: UUID) -> list[P3WorkItem]:
        """Lấy danh sách các claim cần kiểm chứng tính nhất quán với code."""
        statement = (
            select(Claim).where(Claim.submission_id == submission_id).order_by(Claim.created_at)
        )
        claims = list((await self.session.scalars(statement)).all())
        
        tech_keywords = {
            "api", "restful", "jwt", "token", "auth", "cors", "csrf", "spring", "docker",
            "k8s", "redis", "database", "rdbms", "cinema", "frontend", "backend", "react",
            "controller", "service", "repository", "model", "scaling", "multi-cinema", "status code",
            "request", "json", "endpoint", "architecture", "kiến trúc"
        }

        def is_code_relevant(c: Claim) -> bool:
            if c.claim_type == "implementation":
                return True
            txt = c.text_content.lower()
            return any(kw in txt for kw in tech_keywords)

        relevant_claims = [c for c in claims if is_code_relevant(c)]
        selected_claims = relevant_claims if relevant_claims else claims

        return [
            P3WorkItem(
                claim_id=claim.id,
                text_content=claim.text_content,
                is_atomic=claim.is_atomic,
                is_central=claim.is_central,
                impact=claim.impact,
                testability=claim.testability,
                risk=claim.risk,
                qualifiers=claim.qualifiers,
                source_span=claim.source_span,
                source_block_id=claim.source_block_id,
            )
            for claim in selected_claims
        ]

    async def get_latest_graph_snapshot(self, submission_id: UUID) -> CodeGraphSnapshot | None:
        """Lấy CodeGraphSnapshot mới nhất do Layer 1 trích xuất."""
        statement = (
            select(CodeGraphSnapshot)
            .where(CodeGraphSnapshot.submission_id == submission_id)
            .order_by(CodeGraphSnapshot.created_at.desc())
            .limit(1)
        )
        return (await self.session.scalars(statement)).one_or_none()

    async def load_code_graph(self, snapshot: CodeGraphSnapshot | None) -> CodeGraph:
        """Tải dữ liệu CodeGraph từ Artifact."""
        if snapshot is None:
            return CodeGraph(nodes=[], edges=[])

        statement = select(Artifact).where(Artifact.id == snapshot.graph_artifact_id)
        artifact = (await self.session.scalars(statement)).one_or_none()
        if artifact is None or not artifact.object_uri:
            return CodeGraph(nodes=[], edges=[])

        cache_path = Path(".cache/artifacts") / artifact.sha256
        if not cache_path.is_file() and artifact.object_uri.startswith("cloudinary://"):
            from app.core.config import get_settings
            from app.repositories.artifact_repository import ArtifactRepository
            try:
                repo = ArtifactRepository(self.session, get_settings())
                cache_path.parent.mkdir(parents=True, exist_ok=True)
                await repo.download_to(artifact, cache_path, max_bytes=100 * 1024 * 1024)
            except Exception:
                pass

        file_path = Path(artifact.object_uri)
        for candidate in (cache_path, file_path):
            if candidate.is_file():
                try:
                    data = json.loads(candidate.read_text(encoding="utf-8"))
                    return CodeGraph.model_validate(data)
                except Exception:
                    pass

        return CodeGraph(nodes=[], edges=[])

    async def save_result(
        self,
        submission_id: UUID,
        pipeline_run_id: UUID,
        snapshot_id: UUID | None,
        work_item: P3WorkItem,
        result: CodeConsistencyResult,
    ) -> None:
        """Lưu trữ kết quả kiểm chứng vào Database.

        Bao gồm: EvidencePack, EvidenceItem, PipelineResult, CodeConsistencyVerdict.
        """
        pack = EvidencePack(
            id=uuid4(),
            submission_id=submission_id,
            claim_id=work_item.claim_id,
            rubric_criterion_id=None,
            pipeline_run_id=pipeline_run_id,
            coverage={
                "verification_stage": result.verification_stage.value,
                "stages": [s.value for s in result.stage_history],
                "evidence_count": len(result.evidence_locations),
                "mismatch_count": len(result.mismatch_witnesses),
            },
            created_by="pipeline-p3",
        )
        self.session.add(pack)
        await self.session.flush()

        evidence_models: list[EvidenceItem] = []
        for loc in result.evidence_locations:
            evidence_id = uuid4()
            evidence_models.append(
                EvidenceItem(
                    id=evidence_id,
                    evidence_pack_id=pack.id,
                    source_type="code_node",
                    source_id=snapshot_id,
                    source_uri=loc.path,
                    text_snapshot=None,
                    location={
                        "path": loc.path,
                        "start_line": loc.start_line,
                        "end_line": loc.end_line,
                    },
                    provenance="extracted",
                    retrieval_score=result.confidence,
                    rerank_score=None,
                    supports_atoms=[],
                    contradicts_atoms=[],
                    access_status="local",
                    content_sha256=None,
                )
            )
        self.session.add_all(evidence_models)
        await self.session.flush()

        pipeline_result = PipelineResult(
            id=uuid4(),
            pipeline_run_id=pipeline_run_id,
            subject_type="claim",
            subject_id=work_item.claim_id,
            status="succeeded",
            verdict=result.verdict.value,
            confidence=Decimal(str(result.confidence)),
            reason_codes=result.reason_codes,
            escalation_history=[s.value for s in result.stage_history],
            result={
                "verification_stage": result.verification_stage.value,
                "requires_review": result.requires_review,
                "rationale": result.rationale,
                "mismatch_witnesses": [
                    w.model_dump(mode="json") for w in result.mismatch_witnesses
                ],
            },
        )
        self.session.add(pipeline_result)
        await self.session.flush()

        # Liên kết bằng chứng
        usage = (
            "support"
            if result.verdict == CodeConsistencyVerdict.CONSISTENT
            else (
                "contradict" if result.verdict == CodeConsistencyVerdict.INCONSISTENT else "context"
            )
        )
        links = [
            PipelineResultEvidence(
                pipeline_result_id=pipeline_result.id,
                evidence_item_id=ev.id,
                usage=usage,
            )
            for ev in evidence_models
        ]
        self.session.add_all(links)

        # Map VerificationStage to DB check constraint ('EXTRACTED', 'LLM_JUDGE', 'EXECUTION')
        stage_map = {
            VerificationStage.STRUCTURAL: "EXTRACTED",
            VerificationStage.SEMANTIC: "LLM_JUDGE",
            VerificationStage.SKIPPED_TIER3: "EXECUTION",
        }
        db_stage = stage_map.get(result.verification_stage, "LLM_JUDGE")

        # Map PARTIAL to AMBIGUOUS to satisfy code_consistency_verdicts check constraint
        db_verdict = (
            "AMBIGUOUS"
            if result.verdict == CodeConsistencyVerdict.PARTIAL
            else result.verdict.value
        )

        # Lưu CodeConsistencyVerdict Model
        self.session.add(
            CodeConsistencyVerdictModel(
                id=uuid4(),
                pipeline_result_id=pipeline_result.id,
                claim_id=work_item.claim_id,
                graph_snapshot_id=snapshot_id,
                verdict=db_verdict,
                verification_stage=db_stage,
                confidence=Decimal(str(result.confidence)),
                requires_review=result.requires_review,
            )
        )
        await self.session.flush()

    async def get_visual_graph(
        self,
        submission_id: UUID,
        filter_mode: str = "all",
        min_importance: float = 0.0,
    ) -> VisualGraphResponse | None:
        """Lấy dữ liệu visual graph đã lưu từ pipeline run mới nhất."""
        statement = (
            select(PipelineRun)
            .where(
                PipelineRun.submission_id == submission_id,
                PipelineRun.pipeline == "P3",
                PipelineRun.status.in_(("succeeded", "partial", "requires_review")),
            )
            .order_by(PipelineRun.finished_at.desc())
            .limit(1)
        )
        run = (await self.session.scalars(statement)).one_or_none()
        if run is None or not run.metrics:
            return None

        cached_graph = run.metrics.get("visual_graph")
        if not cached_graph or not isinstance(cached_graph, dict):
            return None

        try:
            response = VisualGraphResponse.model_validate(cached_graph)
            return response.filtered(filter_mode=filter_mode, min_importance=min_importance)
        except Exception:
            return None

    async def get_latest_detail_result(
        self, submission_id: UUID
    ) -> Pipeline3DetailResult | None:
        """Truy vấn kết quả Pipeline 3 chi tiết mới nhất của submission."""
        run_stmt = (
            select(PipelineRun)
            .where(
                PipelineRun.submission_id == submission_id,
                PipelineRun.pipeline == "P3",
            )
            .order_by(PipelineRun.started_at.desc())
        )
        run = (await self.session.scalars(run_stmt)).first()
        if not run:
            return None

        # 1. Truy vấn PipelineResults cho từng claim
        pr_stmt = (
            select(PipelineResult, Claim)
            .join(Claim, Claim.id == PipelineResult.subject_id)
            .where(
                PipelineResult.pipeline_run_id == run.id,
                PipelineResult.subject_type == "claim",
            )
            .order_by(Claim.created_at)
        )
        rows = list((await self.session.execute(pr_stmt)).all())

        # 2. Truy vấn EvidenceItems theo pipeline_result
        pr_ids = [pr.id for pr, _ in rows]
        evidence_by_pr: dict[UUID, list[dict[str, Any]]] = defaultdict(list)
        if pr_ids:
            ev_stmt = (
                select(PipelineResultEvidence.pipeline_result_id, EvidenceItem)
                .join(EvidenceItem, EvidenceItem.id == PipelineResultEvidence.evidence_item_id)
                .where(PipelineResultEvidence.pipeline_result_id.in_(pr_ids))
            )
            for pr_id, ev in (await self.session.execute(ev_stmt)).all():
                evidence_by_pr[pr_id].append({
                    "id": str(ev.id),
                    "path": ev.source_uri or (ev.location or {}).get("path", ""),
                    "start_line": (ev.location or {}).get("start_line", 1),
                    "end_line": (ev.location or {}).get("end_line", 1),
                    "source_type": ev.source_type,
                    "retrieval_score": float(ev.retrieval_score) if ev.retrieval_score else None,
                })

        claims_detail: list[ClaimCodeConsistencyDetail] = []
        all_mismatches: list[MismatchWitness] = []

        for pr, claim in rows:
            res_dict = pr.result if isinstance(pr.result, dict) else {}
            raw_mismatches = res_dict.get("mismatch_witnesses", [])
            mismatch_objs = []
            for mw in raw_mismatches:
                try:
                    obj = MismatchWitness.model_validate(mw)
                    mismatch_objs.append(obj)
                    all_mismatches.append(obj)
                except Exception:
                    pass

            claims_detail.append(
                ClaimCodeConsistencyDetail(
                    claim_id=claim.id,
                    claim_text=claim.text_content,
                    claim_type=claim.claim_type,
                    verdict=pr.verdict,
                    confidence=float(pr.confidence) if pr.confidence is not None else 0.0,
                    verification_stage=res_dict.get("verification_stage", "STRUCTURAL"),
                    requires_review=res_dict.get("requires_review", False),
                    rationale=res_dict.get("rationale") or "",
                    reason_codes=pr.reason_codes or [],
                    evidence_locations=evidence_by_pr.get(pr.id, []),
                    mismatch_witnesses=mismatch_objs,
                )
            )

        # 3. Lấy important_highlights từ run.metrics
        metrics = run.metrics or {}
        raw_highlights = metrics.get("important_highlights", [])
        highlights_objs = []
        for h in raw_highlights:
            try:
                highlights_objs.append(CodeHighlightItem.model_validate(h))
            except Exception:
                pass

        return Pipeline3DetailResult(
            submission_id=submission_id,
            pipeline_run_id=run.id,
            status=run.status,
            metrics=metrics,
            claims=claims_detail,
            important_highlights=highlights_objs,
            mismatch_witnesses=all_mismatches,
            created_at=run.started_at,
        )
