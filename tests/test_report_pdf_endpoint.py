from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID, uuid4

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.config import Settings
from app.dependencies import get_submission_service
from app.main import app
from app.services.common.submission_service import SubmissionService


class FakeSubmissionRepository:
    def __init__(self, submission: object | None, artifact: object | None) -> None:
        self._submission = submission
        self._artifact = artifact

    async def get(self, submission_id: UUID) -> object | None:
        return self._submission

    async def get_latest_artifact(self, submission_id: UUID, kind: str) -> object | None:
        if kind == "report_pdf":
            return self._artifact
        return None


@pytest.mark.asyncio
async def test_report_pdf_endpoint_streams_cached_pdf(tmp_path: Path) -> None:
    submission_id = uuid4()
    pdf_bytes = b"%PDF-1.4\n%fake pdf payload\n%%EOF\n"
    cached_file = tmp_path / "sample.pdf"
    cached_file.write_bytes(pdf_bytes)

    artifact = SimpleNamespace(
        id=uuid4(),
        submission_id=submission_id,
        kind="report_pdf",
        byte_size=len(pdf_bytes),
        sha256="a" * 64,
        metadata_json={"original_filename": "Bao Cao CMS.pdf"},
    )
    fake_artifact_repo = SimpleNamespace(
        ensure_cached=AsyncMock(return_value=cached_file),
    )
    service = SubmissionService(
        FakeSubmissionRepository(SimpleNamespace(id=submission_id), artifact),  # type: ignore[arg-type]
        fake_artifact_repo,  # type: ignore[arg-type]
        Settings(),
    )

    app.dependency_overrides[get_submission_service] = lambda: service
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            resp = await client.get(f"/api/v1/submissions/{submission_id}/report-pdf")
    finally:
        app.dependency_overrides.clear()

    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("application/pdf")
    assert 'inline; filename="Bao_Cao_CMS.pdf"' in resp.headers["content-disposition"]
    assert resp.content == pdf_bytes
    fake_artifact_repo.ensure_cached.assert_awaited_once()


@pytest.mark.asyncio
async def test_report_pdf_endpoint_returns_404_when_missing() -> None:
    submission_id = uuid4()
    service = SubmissionService(
        FakeSubmissionRepository(SimpleNamespace(id=submission_id), None),  # type: ignore[arg-type]
        None,
        Settings(),
    )

    app.dependency_overrides[get_submission_service] = lambda: service
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            resp = await client.get(f"/api/v1/submissions/{submission_id}/report-pdf")
    finally:
        app.dependency_overrides.clear()

    assert resp.status_code == 404
    assert resp.json()["code"] == "artifact_not_found"
