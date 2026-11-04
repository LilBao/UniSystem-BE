import html
import re
from typing import Any
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

from app.core.config import Settings
from app.schemas.reference_schema import (
    ReferenceCandidate,
    ReferenceResolution,
)

URL_PATTERN = re.compile(r"https?://[^\s,;)\]]+", re.IGNORECASE)


class WebReferenceAdapter:
    """Adapter phân giải tài liệu tham khảo dựa trên liên kết Web URL / Chuẩn kỹ thuật (RFC, W3C, OWASP, Official Docs)."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.timeout = settings.web_resolver_timeout_seconds

    async def resolve(self, raw_citation: str) -> ReferenceResolution:
        url_match = URL_PATTERN.search(raw_citation)
        if not url_match:
            return ReferenceResolution(status="not_found", reason="no_url_found")

        target_url = url_match.group(0).rstrip(".,;)]}")
        parsed_url = urlparse(target_url)
        domain = parsed_url.netloc.lower()

        # Xác định phân loại nguồn
        is_spec = any(kw in domain or kw in target_url.lower() for kw in ("datatracker.ietf.org", "rfc", "w3.org", "iso.org", "owasp.org"))
        source_kind = "paper" if is_spec else "web"

        contact_info = f" (mailto:{self.settings.contact_email})" if self.settings.contact_email else ""
        headers = {
            "User-Agent": f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 UniSystem/0.1{contact_info}",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True, headers=headers) as client:
                resp = await client.get(target_url)
                if resp.status_code >= 400:
                    return ReferenceResolution(
                        status="not_found",
                        reason=f"url_http_error_{resp.status_code}",
                    )

                soup = BeautifulSoup(resp.text[:65536], "html.parser")
                
                # 1. Trích xuất Tiêu đề trang
                title = None
                if soup.title and soup.title.string:
                    title = " ".join(soup.title.string.split())
                if not title:
                    # Fallback lấy phần đầu của citation trước URL
                    before_url = raw_citation.split(target_url)[0].strip(". \t\n-")
                    title = before_url if len(before_url) > 5 else target_url

                # 2. Trích xuất Tóm tắt / Meta Description
                desc_tag = (
                    soup.find("meta", attrs={"name": "description"})
                    or soup.find("meta", attrs={"property": "og:description"})
                    or soup.find("meta", attrs={"name": "twitter:description"})
                )
                abstract = None
                if desc_tag and desc_tag.get("content"):
                    raw_desc = str(desc_tag.get("content")).strip()
                    if len(raw_desc) > 15:
                        abstract = html.unescape(" ".join(raw_desc.split()))

                if not abstract:
                    # Tạo abstract tổng quan từ domain và title nếu trang web không có thẻ meta
                    abstract = f"Tài liệu chính thức '{title}' tại nguồn {domain} phục vụ tham khảo kỹ thuật trong đồ án."

                # 3. Trích xuất tác giả / tổ chức
                author_org = domain
                if "owasp" in domain:
                    author_org = "OWASP Foundation"
                elif "react" in domain:
                    author_org = "Meta / React Core Team"
                elif "spring" in domain:
                    author_org = "VMware / Spring Team"
                elif "redis" in domain:
                    author_org = "Redis Ltd."
                elif "ietf" in domain or "rfc" in target_url:
                    author_org = "Internet Engineering Task Force (IETF)"
                elif "nextjs" in domain:
                    author_org = "Vercel"
                elif "docker" in domain:
                    author_org = "Docker Inc."

                candidate = ReferenceCandidate(
                    title=title,
                    authors=[{"name": author_org}],
                    publication_year=self._extract_year(raw_citation),
                    doi=None,
                    canonical_url=target_url,
                    abstract=abstract,
                    source_kind=source_kind,
                    match_score=0.95,
                    provider_metadata={
                        "provider": "web_url_metadata",
                        "domain": domain,
                        "is_specification": is_spec,
                    },
                )

                return ReferenceResolution(
                    status="resolved",
                    candidate=candidate,
                    reason="web_url_metadata_match",
                )

        except Exception as exc:
            return ReferenceResolution(
                status="not_found",
                reason=f"url_fetch_failed: {type(exc).__name__}",
            )

    @staticmethod
    def _extract_year(text: str) -> int | None:
        m = re.search(r"\b(19\d{2}|20\d{2})\b", text)
        return int(m.group(0)) if m else None

