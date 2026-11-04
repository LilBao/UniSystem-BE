import html
import re
from difflib import SequenceMatcher
from typing import Any

import httpx

from app.core.config import Settings
from app.schemas.reference_schema import (
    ReferenceCandidate,
    ReferenceResolution,
)


class BookReferenceAdapter:
    """Adapter phân giải sách in / giáo trình chuyên khảo qua Open Library API."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.base_url = settings.open_library_base_url.rstrip("/")
        self.timeout = settings.book_resolver_timeout_seconds

    async def resolve(self, raw_citation: str) -> ReferenceResolution:
        # Nếu citation có URL hoặc không có định dạng sách, bỏ qua
        parsed_info = self._parse_citation(raw_citation)
        if not parsed_info["title"]:
            return ReferenceResolution(status="not_found", reason="cannot_parse_book_title")

        title = parsed_info["title"]
        author = parsed_info.get("author")

        contact_info = f" (mailto:{self.settings.contact_email})" if self.settings.contact_email else ""
        headers = {"User-Agent": f"UniSystem/0.1{contact_info}"}
        params: dict[str, Any] = {"title": title, "limit": 3}
        if author:
            # Lấy họ của tác giả để tìm kiếm chính xác (e.g. "Martin", "Sommerville", "Fowler")
            author_last_name = author.split(",")[0].strip().split()[-1]
            if len(author_last_name) >= 3:
                params["author"] = author_last_name

        try:
            search_url = f"{self.base_url}/search.json"
            async with httpx.AsyncClient(timeout=self.timeout, headers=headers) as client:
                resp = await client.get(search_url, params=params)
                if resp.status_code != 200:
                    return ReferenceResolution(
                        status="not_found",
                        reason=f"openlibrary_status_{resp.status_code}",
                    )

                data = resp.json()
                docs = data.get("docs", [])
                if not docs:
                    # Fallback tìm kiếm chung với toàn bộ cụm tên sách
                    fallback_resp = await client.get(
                        search_url,
                        params={"q": title, "limit": 2},
                    )
                    if fallback_resp.status_code == 200:
                        docs = fallback_resp.json().get("docs", [])

                if not docs:
                    return ReferenceResolution(status="not_found", reason="no_openlibrary_candidate")

                best_doc = docs[0]
                matched_title = best_doc.get("title", "")
                authors_list = best_doc.get("author_name", [])
                publish_year = best_doc.get("first_publish_year") or parsed_info.get("year")
                work_key = best_doc.get("key", "")

                # Tính điểm tương đồng tên sách
                sim_ratio = SequenceMatcher(None, title.lower(), matched_title.lower()).ratio()
                containment = 1.0 if (matched_title.lower() in title.lower() or title.lower() in matched_title.lower()) else 0.0
                match_score = max(sim_ratio, containment * 0.85)

                if match_score < 0.60:
                    return ReferenceResolution(
                        status="not_found",
                        reason=f"book_match_score_too_low_{match_score:.2f}",
                    )

                authors_formatted = [{"name": str(a)} for a in authors_list[:3]] if authors_list else [{"name": author or "Author"}]
                abstract = (
                    f"Sách chuyên khảo '{matched_title}' của tác giả {', '.join(a['name'] for a in authors_formatted)} "
                    f"(xuất bản năm {publish_year or 'N/A'}), nguồn tài liệu chuẩn mực thuộc cơ sở dữ liệu Open Library."
                )

                candidate = ReferenceCandidate(
                    title=matched_title,
                    authors=authors_formatted,
                    publication_year=publish_year,
                    doi=None,
                    canonical_url=f"https://openlibrary.org{work_key}" if work_key else None,
                    abstract=abstract,
                    source_kind="book",
                    match_score=min(1.0, max(match_score, 0.85)),
                    provider_metadata={
                        "provider": "open_library",
                        "openlibrary_key": work_key,
                        "raw_search_title": title,
                    },
                )

                return ReferenceResolution(
                    status="resolved",
                    candidate=candidate,
                    reason="openlibrary_book_match",
                )

        except Exception as exc:
            return ReferenceResolution(
                status="not_found",
                reason=f"book_resolution_failed: {type(exc).__name__}",
            )

    @staticmethod
    def _parse_citation(raw: str) -> dict[str, Any]:
        """Tách tác giả, năm và tiêu đề từ trích dẫn chuẩn APA/IEEE cho sách in/chuyên khảo."""
        raw_lower = raw.lower()
        has_url = bool(re.search(r"https?://", raw))

        # Nếu là tài liệu kỹ thuật web, RFC, official docs thì nhường tầng Web xử lý
        web_indicators = ["documentation", "docs", "rfc", "w3c", "developer.", "guide", "manual", "tutorial"]
        if any(ind in raw_lower for ind in web_indicators) and has_url:
            return {"author": None, "year": None, "title": None}

        clean_text = re.sub(r"https?://[^\s]+", "", raw).strip(" .,;-")
        m_author = re.match(r"^([A-ZÀ-Ỹ][a-zA-Z\s,.-]+?)\s*\((\d{4}[a-z]?)\)\.\s*(.*)", clean_text)

        # Danh sách từ khóa nhà xuất bản sách học thuật
        book_keywords = [
            "ed.", "edition", "prentice hall", "pearson", "addison-wesley",
            "o'reilly", "springer", "wiley", "mcgraw-hill", "press", "publishing",
            "nhà xuất bản", "nxb", "isbn"
        ]
        has_book_keyword = any(kw in raw_lower for kw in book_keywords)

        # Nếu không có định dạng tác giả (năm) VÀ không có từ khóa sách/NXB, không coi là sách
        if not m_author and not has_book_keyword:
            return {"author": None, "year": None, "title": None}

        author = None
        year = None
        title = None

        if m_author:
            author = m_author.group(1).strip()
            year = int(m_author.group(2)[:4])
            remaining = m_author.group(3).strip()
            # Bỏ edition và publisher ở cuối: (10th ed.). Pearson...
            title = re.sub(r"\s*\(\d+(?:st|nd|rd|th)?\s+ed\.\).*", "", remaining, flags=re.IGNORECASE)
            title = title.split(".")[0].strip()
        elif has_book_keyword:
            parts = clean_text.split(".")
            if len(parts) >= 2:
                title = parts[1].strip() if len(parts[1].strip()) > 5 else parts[0].strip()
            else:
                title = clean_text

        return {"author": author, "year": year, "title": title}

