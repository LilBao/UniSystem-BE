import re
from typing import Any
from uuid import UUID

from app.models.layer1_model import Claim, DocumentBlock, DocumentSection
from app.models.rubric_model import RubricCriterion
from app.schemas.p1_schema import CriterionEvidenceItem, CriterionEvidencePack

TOC_SECTION_TITLES = frozenset(
    {
        "mục lục",
        "muc luc",
        "table of contents",
        "contents",
        "danh mục hình",
        "danh mục hình ảnh",
        "danh mục hình vẽ",
        "danh mục bảng",
        "danh mục bảng biểu",
        "danh mục từ viết tắt",
        "list of figures",
        "list of tables",
    }
)

STOPWORDS = frozenset(
    {
        "các",
        "những",
        "cho",
        "của",
        "với",
        "trong",
        "được",
        "phần",
        "theo",
        "bằng",
        "hoặc",
        "và",
        "một",
        "như",
        "khi",
        "tại",
        "trên",
        "này",
        "đến",
        "từ",
        "hay",
        "nhưng",
        "còn",
        "nhiều",
        "làm",
        "gồm",
        "qua",
        "về",
        "rất",
        "đã",
        "sẽ",
        "đang",
        "cần",
        "phải",
        "có",
        "là",
        "không",
        "chỉ",
        "cũng",
        "giữa",
        "mọi",
        "mức",
        "độ",
        "tính",
        "cách",
        "việc",
        "rõ",
        "ràng",
        "đầy",
        "đủ",
        "cụ",
        "thể",
        "chi",
        "tiết",
        "thiếu",
        "hợp",
        "lý",
        "tốt",
        "cao",
        "đạt",
        "chưa",
        "sơ",
        "sài",
        "chung",
        "the",
        "and",
        "for",
        "with",
        "that",
        "this",
        "from",
        "score",
        "điểm",
        "tiêu",
        "chí",
        "báo",
        "cáo",
        "sinh",
        "viên",
        "đề",
        "tài",
        "hệ",
        "thống",
        "đánh",
        "giá",
        "trình",
        "bày",
    }
)


SECTION_SYNONYM_GROUPS: tuple[tuple[tuple[str, ...], tuple[str, ...]], ...] = (
    (
        ("trích dẫn", "ieee", "apa", "tài liệu tham khảo", "citation", "minh bạch"),
        (
            "tài liệu tham khảo",
            "references",
            "bibliography",
            "danh mục tài liệu",
            "khai báo sử dụng ai",
            "liêm chính",
        ),
    ),
    (
        ("kiến trúc", "mô hình hệ thống", "phân rã module"),
        ("kiến trúc", "phân tầng", "architecture", "sequence diagram", "sơ đồ tuần tự"),
    ),
    (
        ("kiểm thử", "thực nghiệm", "test case", "baseline"),
        ("kiểm thử", "testing", "test pyramid", "performance", "thực nghiệm"),
    ),
    (
        ("kết luận", "hướng phát triển", "quản lý dự án", "phân công"),
        (
            "kết luận",
            "hướng phát triển",
            "conclusion",
            "future work",
            "quản lý rủi ro",
            "phân công nhiệm vụ",
            "tiến độ dự án",
        ),
    ),
)


class SectionUnderstandingService:
    """Service hiểu cấu trúc văn bản và tổng hợp Evidence Pack chính xác cho từng tiêu chí."""

    def __init__(
        self,
        max_evidence_items: int = 10,
        max_input_chars: int = 6000,
        max_item_chars: int = 800,
    ) -> None:
        self.max_evidence_items = max_evidence_items
        self.max_input_chars = max_input_chars
        self.max_item_chars = max_item_chars

    def build_evidence_packs(
        self,
        criteria: list[RubricCriterion],
        blocks: list[DocumentBlock],
        sections: list[DocumentSection],
        claims: list[Claim],
    ) -> list[CriterionEvidencePack]:
        """Tạo Evidence Pack cho toàn bộ danh sách tiêu chí Rubric."""
        section_map: dict[UUID, DocumentSection] = {s.id: s for s in sections}
        block_map: dict[UUID, DocumentBlock] = {b.id: b for b in blocks}

        packs: list[CriterionEvidencePack] = []
        for criterion in criteria:
            pack = self.build_single_pack(
                criterion,
                blocks,
                section_map,
                claims,
                block_map=block_map,
            )
            packs.append(pack)
        return packs

    def build_single_pack(
        self,
        criterion: RubricCriterion,
        blocks: list[DocumentBlock],
        section_map: dict[UUID, DocumentSection],
        claims: list[Claim],
        *,
        block_map: dict[UUID, DocumentBlock] | None = None,
    ) -> CriterionEvidencePack:
        """Thu thập và xếp hạng evidence liên quan nhất cho một tiêu chí (Section-aware)."""
        # Chỉ trích từ khóa từ title + description để tránh nhiễu từ ngữ mô tả mức điểm trong rules
        query_text = f"{criterion.title} {criterion.description}"
        criterion_keywords = self._extract_keywords(query_text)
        criterion_bigrams = self._extract_bigrams(query_text)
        resolved_block_map = block_map if block_map is not None else {b.id: b for b in blocks}

        # 1. Tính điểm liên quan cấp Section (dựa trên tiêu đề + đường dẫn mục + từ đồng nghĩa)
        query_lower = query_text.lower()
        section_scores: dict[UUID, float] = {}
        for sec_id, sec in section_map.items():
            sec_title_str = sec.title or ""
            path_text = " ".join(sec.section_path or []) or sec_title_str
            if self._is_toc_block("", sec_title_str):
                continue
            section_scores[sec_id] = self._score_section_title(
                criterion_keywords,
                criterion_bigrams,
                sec_title_str,
                path_text,
                query_lower=query_lower,
            )

        scored_blocks: list[tuple[float, CriterionEvidenceItem]] = []
        scored_claims: list[tuple[float, CriterionEvidenceItem]] = []

        # 2. Quét Document Blocks từ Layer 1 (loại bỏ TOC & heading trùng lặp rỗng)
        seen_block_texts: set[str] = set()
        for block in blocks:
            raw_text = (block.text_content or "").strip()
            if len(raw_text) < 18:
                continue

            section = section_map.get(block.section_id) if block.section_id else None
            section_title = section.title if section else None

            if self._is_toc_block(raw_text, section_title):
                continue

            # Bỏ qua block chỉ lặp lại đúng tiêu đề mục ngắn không chứa nội dung thân bài
            if (
                section_title
                and raw_text.lower() == section_title.strip().lower()
                and len(raw_text) < 80
            ):
                continue

            norm_key = f"{block.page_no}:{raw_text[:80].lower()}"
            if norm_key in seen_block_texts:
                continue
            seen_block_texts.add(norm_key)

            sec_boost = section_scores.get(block.section_id, 0.0) if block.section_id else 0.0
            score = self._compute_relevance(
                criterion_keywords,
                criterion_bigrams,
                raw_text,
                section_title,
                block.block_type or "text",
                section_score=sec_boost,
            )

            if score >= 0.14:
                item = CriterionEvidenceItem(
                    block_id=block.id,
                    claim_id=None,
                    text=raw_text,
                    section_title=section_title,
                    page_no=block.page_no,
                    block_type=block.block_type or "text",
                    relevance_score=round(score, 4),
                )
                scored_blocks.append((score, item))

        # 3. Quét Claims từ Layer 1 và gắn ngược page_no + section_title thật từ source_block
        for claim in claims:
            raw_claim = (claim.text_content or "").strip()
            if len(raw_claim) < 12:
                continue

            source_block = (
                resolved_block_map.get(claim.source_block_id) if claim.source_block_id else None
            )
            source_section = (
                section_map.get(source_block.section_id)
                if source_block and source_block.section_id
                else None
            )
            claim_section_title = (
                source_section.title
                if source_section
                else f"Layer 1 Claim ({claim.claim_type})"
            )
            claim_page = source_block.page_no if source_block else None
            sec_boost = (
                section_scores.get(source_block.section_id, 0.0)
                if source_block and source_block.section_id
                else 0.0
            )

            claim_score = self._compute_relevance(
                criterion_keywords,
                criterion_bigrams,
                raw_claim,
                claim_section_title,
                "claim",
                section_score=sec_boost,
            )

            if claim_score >= 0.18:
                item = CriterionEvidenceItem(
                    block_id=claim.source_block_id,
                    claim_id=claim.id,
                    text=f"[Claim: {claim.claim_type}] {raw_claim}",
                    section_title=claim_section_title,
                    page_no=claim_page,
                    block_type="claim",
                    relevance_score=round(claim_score, 4),
                )
                scored_claims.append((claim_score, item))

        # 4. Sắp xếp giảm dần và phân bổ quota (~80% Blocks + ~20% Claims)
        scored_blocks.sort(key=lambda x: x[0], reverse=True)
        scored_claims.sort(key=lambda x: x[0], reverse=True)

        if self.max_evidence_items >= 3 and scored_claims and scored_blocks:
            claim_quota = max(1, round(self.max_evidence_items * 0.2))
            block_quota = self.max_evidence_items - claim_quota

            selected_claims = scored_claims[:claim_quota]
            selected_blocks = scored_blocks[:block_quota]

            remaining_slots = self.max_evidence_items - (
                len(selected_blocks) + len(selected_claims)
            )
            if remaining_slots > 0:
                if len(selected_blocks) < block_quota and len(scored_claims) > len(selected_claims):
                    selected_claims.extend(
                        scored_claims[len(selected_claims) : len(selected_claims) + remaining_slots]
                    )
                elif len(selected_claims) < claim_quota and len(scored_blocks) > len(
                    selected_blocks
                ):
                    selected_blocks.extend(
                        scored_blocks[len(selected_blocks) : len(selected_blocks) + remaining_slots]
                    )

            combined = selected_blocks + selected_claims
            combined.sort(key=lambda x: x[0], reverse=True)
            top_items = [item for _, item in combined[: self.max_evidence_items]]
        else:
            combined = scored_blocks + scored_claims
            combined.sort(key=lambda x: x[0], reverse=True)
            top_items = [item for _, item in combined[: self.max_evidence_items]]

        # Fallback: lấy các block đầu bài nếu không có block nào vượt ngưỡng
        if not top_items and blocks:
            for block in blocks:
                raw_text = (block.text_content or "").strip()
                if len(raw_text) < 18:
                    continue
                section = section_map.get(block.section_id) if block.section_id else None
                section_title = section.title if section else None
                if self._is_toc_block(raw_text, section_title):
                    continue
                top_items.append(
                    CriterionEvidenceItem(
                        block_id=block.id,
                        claim_id=None,
                        text=raw_text,
                        section_title=section_title,
                        page_no=block.page_no,
                        block_type=block.block_type or "text",
                        relevance_score=0.1,
                    )
                )
                if len(top_items) >= min(5, self.max_evidence_items):
                    break

        # 5. Tổng hợp context thành chuỗi hoàn chỉnh, giữ đúng giới hạn max_input_chars
        synthesized_parts: list[str] = []
        bounded_items: list[CriterionEvidenceItem] = []
        remaining_chars = self.max_input_chars

        for item in top_items:
            if remaining_chars <= 0:
                break
            loc = f"Trang {item.page_no}" if item.page_no else "Claim"
            sec_label = f" | Mục: {item.section_title}" if item.section_title else ""
            header = f"--- BẰNG CHỨNG [{item.block_type.upper()}] ({loc}{sec_label}) ---\n"
            if len(header) >= remaining_chars:
                break

            available_for_text = min(remaining_chars - len(header), self.max_item_chars)
            item_text = item.text
            if len(item_text) > available_for_text:
                if available_for_text < 100 and bounded_items:
                    break
                item_text = item_text[:available_for_text].rstrip() + "..."
                item = item.model_copy(update={"text": item_text})

            part = f"{header}{item_text}"
            synthesized_parts.append(part)
            bounded_items.append(item)
            remaining_chars -= len(part) + 2

        synthesized_context = "\n\n".join(synthesized_parts)

        return CriterionEvidencePack(
            criterion_id=criterion.id,
            criterion_code=criterion.code,
            criterion_title=criterion.title,
            criterion_description=criterion.description,
            grading_rules=criterion.grading_rules or {},
            min_score=float(criterion.min_score),
            max_score=float(criterion.max_score),
            weight=float(criterion.weight),
            evidence_items=bounded_items,
            synthesized_context=synthesized_context,
        )

    @staticmethod
    def _is_toc_block(content: str, section_title: str | None) -> bool:
        """Nhận diện khối Mục lục (Table of Contents) để tránh làm nhiễu bằng chứng."""
        if section_title:
            norm_sec = section_title.strip().lower()
            if norm_sec in TOC_SECTION_TITLES or any(
                norm_sec.startswith(toc) for toc in TOC_SECTION_TITLES
            ):
                return True

        dotted_leader_matches = re.findall(r"\.{4,}\s*\d+", content)
        if len(dotted_leader_matches) >= 3:
            return True

        return False

    @staticmethod
    def _score_section_title(
        keywords: set[str],
        bigrams: set[str],
        section_title: str,
        section_path_text: str,
        *,
        query_lower: str = "",
    ) -> float:
        title_lower = section_title.lower()
        path_lower = section_path_text.lower()
        kw_hits_title = sum(1 for kw in keywords if kw in title_lower)
        kw_hits_path = sum(1 for kw in keywords if kw in path_lower)
        bg_hits = sum(1 for bg in bigrams if bg in path_lower)

        synonym_boost = 0.0
        if query_lower:
            for triggers, sec_terms in SECTION_SYNONYM_GROUPS:
                if any(t in query_lower for t in triggers) and any(
                    st in path_lower for st in sec_terms
                ):
                    synonym_boost = max(synonym_boost, 0.38)

        if kw_hits_path == 0 and bg_hits == 0 and synonym_boost == 0.0:
            return 0.0
        # Ưu tiên mạnh mục có cụm từ chuyên môn khớp trực tiếp hoặc đồng nghĩa
        score = min(
            0.50,
            kw_hits_title * 0.14 + kw_hits_path * 0.06 + bg_hits * 0.16 + synonym_boost,
        )
        return score

    def _compute_relevance(
        self,
        keywords: set[str],
        bigrams: set[str],
        content: str,
        section_title: str | None,
        block_type: str,
        *,
        section_score: float = 0.0,
    ) -> float:
        if not keywords:
            return 0.2

        content_lower = content.lower()
        matches = sum(1 for kw in keywords if kw in content_lower)
        bg_matches = sum(1 for bg in bigrams if bg in content_lower)
        overlap_ratio = matches / max(len(keywords), 1)
        bigram_boost = min(0.28, bg_matches * 0.10)

        sec_boost = section_score
        if sec_boost == 0.0 and section_title:
            sec_lower = section_title.lower()
            sec_hits = sum(1 for kw in keywords if kw in sec_lower)
            sec_boost = min(0.35, sec_hits * 0.12)

        # Chỉ thưởng nhẹ cho bảng/hình khi có từ khóa khớp nội dung hoặc tiêu đề mục
        struct_boost = 0.0
        if block_type in ("table", "figure", "equation") and (matches >= 2 or sec_boost >= 0.14):
            struct_boost = 0.04

        # Tránh các đoạn bảng quá dài khớp ngẫu nhiên nhiều từ đơn nhưng sai hẳn section
        if block_type == "table" and sec_boost == 0.0 and bg_matches == 0:
            overlap_ratio *= 0.65

        return min(1.0, overlap_ratio + bigram_boost + sec_boost + struct_boost)

    @staticmethod
    def _extract_keywords(text: str) -> set[str]:
        words = re.findall(r"\b[\w\u00C0-\u1EF9]{3,}\b", text.lower())
        return {w for w in words if w not in STOPWORDS and not w.isdigit()}

    @staticmethod
    def _extract_bigrams(text: str) -> set[str]:
        tokens = re.findall(r"\b[\w\u00C0-\u1EF9]{2,}\b", text.lower())
        bigrams: set[str] = set()
        for idx in range(len(tokens) - 1):
            w1, w2 = tokens[idx], tokens[idx + 1]
            if w1.isdigit() or w2.isdigit():
                continue
            if w1 in STOPWORDS and w2 in STOPWORDS:
                continue
            bigrams.add(f"{w1} {w2}")
        return bigrams

    @staticmethod
    def _format_rules(rules: dict[str, Any] | None) -> str:
        if not rules:
            return ""
        return " ".join(f"{k}: {v}" for k, v in rules.items())
