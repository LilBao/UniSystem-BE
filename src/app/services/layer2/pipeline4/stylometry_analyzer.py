import math
import re
import statistics
from collections import Counter, defaultdict
from dataclasses import dataclass
from uuid import UUID

from app.schemas.p4_schema import (
    AISignalLevel,
    EligibilitySummary,
    SectionStyleProfile,
    SegmentSignalDetail,
    SegmentStylometryMetrics,
)

EXCLUDED_BLOCK_TYPES = {
    "table",
    "figure",
    "image",
    "caption",
    "equation",
    "formula",
    "code",
    "header",
    "footer",
    "page_number",
    "title",
    "section_header",
    "heading",
    "list_item_toc",
}

EXCLUDED_SECTION_PATTERNS = (
    "mục lục",
    "danh mục",
    "tài liệu tham khảo",
    "references",
    "bibliography",
    "table of contents",
    "lời cảm ơn",
    "acknowledg",
    "phụ lục",
    "appendix",
    "bảng phân công",
)

# Formulaic Vietnamese & English discourse markers commonly overrepresented in LLM prose
AI_TEMPLATE_PHRASES: tuple[tuple[str, str], ...] = (
    ("trong bối cảnh chuyển đổi số", "Mở đoạn công thức 'trong bối cảnh chuyển đổi số'"),
    ("trong bối cảnh số hóa", "Mở đoạn công thức 'trong bối cảnh số hóa'"),
    ("trong bối cảnh công nghệ", "Mở đoạn công thức 'trong bối cảnh công nghệ'"),
    ("trong bối cảnh hiện nay", "Mở đoạn công thức 'trong bối cảnh hiện nay'"),
    ("giải pháp toàn diện", "Cụm từ sáo rỗng 'giải pháp toàn diện'"),
    ("tối ưu hóa trải nghiệm", "Cụm từ công thức 'tối ưu hóa trải nghiệm'"),
    ("nâng cao hiệu quả", "Cụm từ chung chung 'nâng cao hiệu quả'"),
    ("đóng vai trò quan trọng", "Cụm từ công thức 'đóng vai trò quan trọng'"),
    ("đóng vai trò then chốt", "Cụm từ công thức 'đóng vai trò then chốt'"),
    ("mở ra tiềm năng", "Cụm từ công thức 'mở ra tiềm năng'"),
    ("tiềm năng ứng dụng rộng rãi", "Cụm từ công thức 'tiềm năng ứng dụng rộng rãi'"),
    ("không chỉ giúp", "Cấu trúc đối xứng 'không chỉ ... mà còn'"),
    ("mà còn góp phần", "Cấu trúc đối xứng 'mà còn góp phần'"),
    ("mà còn mang lại", "Cấu trúc đối xứng 'mà còn mang lại'"),
    ("đáp ứng nhu cầu ngày càng cao", "Cụm từ sáo rỗng 'đáp ứng nhu cầu ngày càng cao'"),
    ("một cách hiệu quả và linh hoạt", "Cụm từ sáo rỗng 'hiệu quả và linh hoạt'"),
    ("tổng kết lại", "Chuyển ý công thức 'tổng kết lại'"),
    ("nhìn chung, hệ thống", "Chuyển ý công thức 'nhìn chung, hệ thống'"),
    ("có thể thấy rằng", "Chuyển ý công thức 'có thể thấy rằng'"),
    ("bên cạnh đó,", "Chuyển ý lặp kiểu AI 'bên cạnh đó,'"),
    ("ngoài ra, hệ thống còn", "Chuyển ý lặp 'ngoài ra, hệ thống còn'"),
    ("hơn thế nữa,", "Chuyển ý công thức 'hơn thế nữa,'"),
    ("từ những phân tích trên", "Kết đoạn công thức 'từ những phân tích trên'"),
    ("comprehensive solution", "Cụm từ AI tiếng Anh 'comprehensive solution'"),
    ("in today's rapidly", "Mở đoạn AI tiếng Anh 'in today's rapidly'"),
    ("plays a pivotal role", "Cụm từ AI tiếng Anh 'plays a pivotal role'"),
    ("plays a crucial role", "Cụm từ AI tiếng Anh 'plays a crucial role'"),
    ("delve into", "Cụm từ AI tiếng Anh 'delve into'"),
    ("seamless user experience", "Cụm từ AI tiếng Anh 'seamless user experience'"),
    ("not only enhances", "Cấu trúc đối xứng 'not only ... but also'"),
    ("in conclusion,", "Kết đoạn công thức 'in conclusion,'"),
    ("furthermore,", "Chuyển ý công thức 'furthermore,'"),
    ("moreover,", "Chuyển ý công thức 'moreover,'"),
)

VIETNAMESE_DIACRITICS_RE = re.compile(
    r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]",
    re.IGNORECASE,
)
HTML_TAG_RE = re.compile(r"<[^>]+>")
WORD_RE = re.compile(r"[0-9A-Za-zÀ-ỹ_]+")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-Ỹ0-9•\-])")

# Concrete CSE technical signals that counterbalance generic fluff
TECHNICAL_SPECIFICITY_PATTERNS = (
    re.compile(r"/api/[a-z0-9_/\-{}]+", re.IGNORECASE),
    re.compile(r"\b[a-z]+(?:[A-Z][a-z0-9]+)+\b"),  # camelCase identifiers
    re.compile(r"\b[A-Z][a-z0-9]+(?:[A-Z][a-z0-9]+)+\b"),  # PascalCase classes
    re.compile(r"\b[a-z][a-z0-9]*_[a-z0-9_]+\b"),  # snake_case fields/functions
    re.compile(r"\b\d+(?:\.\d+)?\s*(?:ms|s|gb|mb|kb|%|req/s|rps|hz|fps)\b", re.IGNORECASE),
    re.compile(r"\b(?:bảng|hình|mục|chương|table|fig\.?|figure)\s*\d+(?:\.\d+)?\b", re.IGNORECASE),
    re.compile(r"\b(?:O\([^)]+\)|HTTP\s*\d{3}|SQL|ACID|JWT|Redis|Docker|REST|gRPC)\b"),
)


@dataclass(frozen=True)
class RawDocumentBlock:
    block_id: UUID
    page_no: int
    reading_order: int
    block_type: str
    text_content: str
    confidence: float | None
    section_title: str | None


@dataclass
class StylometryAnalysisOutput:
    language: str
    domain: str
    threshold_profile: str
    eligibility: EligibilitySummary
    segments: list[SegmentSignalDetail]
    section_profiles: list[SectionStyleProfile]
    aggregate_metrics: dict[str, float]
    document_stylometry_score: float
    level: AISignalLevel
    confidence: float
    uncertainty: float
    warning_reasons: list[str]


def clean_block_text(raw: str) -> str:
    text = HTML_TAG_RE.sub(" ", raw or "")
    text = text.replace("\u00a0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def detect_language(full_text: str) -> str:
    if not full_text:
        return "vi"
    alpha_chars = [ch for ch in full_text if ch.isalpha()]
    if not alpha_chars:
        return "vi"
    vn_chars = len(VIETNAMESE_DIACRITICS_RE.findall(full_text))
    vn_ratio = vn_chars / len(alpha_chars)
    if vn_ratio >= 0.08:
        # Check if substantial English technical prose is mixed in
        ascii_words = re.findall(r"\b[a-zA-Z]{4,}\b", full_text)
        all_words = WORD_RE.findall(full_text)
        en_ratio = len(ascii_words) / max(len(all_words), 1)
        if en_ratio >= 0.35:
            return "mixed_vi_en"
        return "vi"
    return "en"


def score_to_level(score: float) -> AISignalLevel:
    if score >= 0.66:
        return AISignalLevel.HIGH
    if score >= 0.42:
        return AISignalLevel.MODERATE
    return AISignalLevel.LOW


def _split_sentences(text: str) -> list[str]:
    # Protect common abbreviations before splitting
    protected = re.sub(r"\b(TP|ThS|TS|PGS|GS|Mr|Mrs|Dr|Fig|No|Eq)\.\s+", r"\1<DOT> ", text)
    protected = re.sub(r"(\d+)\.(\d+)", r"\1<DOT>\2", protected)
    raw_parts = SENTENCE_SPLIT_RE.split(protected)
    sentences = [
        p.replace("<DOT>", ".").strip() for p in raw_parts if len(WORD_RE.findall(p)) >= 4
    ]
    if not sentences and text.strip():
        return [text.strip()]
    return sentences


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))


class StylometryAnalyzer:
    """Tier 1 Eligibility Filter + Tier 2 Quantitative Stylometry & Style-Shift Analyzer."""

    def __init__(
        self,
        min_words: int = 40,
        min_ocr_confidence: float = 0.50,
    ) -> None:
        self.min_words = min_words
        self.min_ocr_confidence = min_ocr_confidence

    def analyze(self, blocks: list[RawDocumentBlock]) -> StylometryAnalysisOutput:
        exclusion_counts: Counter[str] = Counter()
        valid_prose_blocks: list[tuple[RawDocumentBlock, str, list[str]]] = []

        for blk in blocks:
            btype = (blk.block_type or "").lower().strip()
            if btype in EXCLUDED_BLOCK_TYPES:
                exclusion_counts["non_prose_block"] += 1
                continue

            sec_lower = (blk.section_title or "").lower()
            if any(pat in sec_lower for pat in EXCLUDED_SECTION_PATTERNS):
                exclusion_counts["reference_or_toc"] += 1
                continue

            if blk.confidence is not None and blk.confidence < self.min_ocr_confidence:
                exclusion_counts["low_ocr_confidence"] += 1
                continue

            cleaned = clean_block_text(blk.text_content)
            if not cleaned:
                exclusion_counts["empty_or_short"] += 1
                continue

            # Exclude blocks that look predominantly like source code or raw tables
            syntax_chars = sum(1 for c in cleaned if c in "{}[]();=<>|\\")
            if len(cleaned) > 0 and (syntax_chars / len(cleaned)) > 0.14:
                exclusion_counts["code_or_formula_like"] += 1
                continue

            words = WORD_RE.findall(cleaned)
            # Ignore tiny headings/labels (< 6 words) so they don't pollute prose paragraphs
            if len(words) < 6:
                exclusion_counts["empty_or_short"] += 1
                continue

            valid_prose_blocks.append((blk, cleaned, words))

        # Merge consecutive prose blocks in the same (page_no, section_title) into coherent
        # ~90-160 word analysis segments so OCR-split paragraphs are evaluated properly.
        eligible_raw: list[tuple[RawDocumentBlock, str, list[str]]] = []
        eligible_block_count = 0
        buf_blk: RawDocumentBlock | None = None
        buf_texts: list[str] = []
        buf_words: list[str] = []

        def _flush_buffer() -> None:
            nonlocal buf_blk, buf_texts, buf_words, eligible_block_count
            if buf_blk is not None:
                if len(buf_words) >= self.min_words:
                    eligible_raw.append((buf_blk, " ".join(buf_texts), list(buf_words)))
                    eligible_block_count += len(buf_texts)
                else:
                    exclusion_counts["empty_or_short"] += len(buf_texts)
            buf_blk = None
            buf_texts = []
            buf_words = []

        for blk, cleaned, words in valid_prose_blocks:
            same_group = (
                buf_blk is not None
                and buf_blk.page_no == blk.page_no
                and (buf_blk.section_title or "") == (blk.section_title or "")
            )
            if same_group and (len(buf_words) < 95 or len(words) < self.min_words):
                buf_texts.append(cleaned)
                buf_words.extend(words)
                if len(buf_words) >= 160:
                    _flush_buffer()
            else:
                _flush_buffer()
                buf_blk = blk
                buf_texts = [cleaned]
                buf_words = list(words)
                if len(buf_words) >= 140:
                    _flush_buffer()
        _flush_buffer()

        excluded_block_count = sum(exclusion_counts.values())
        analyzed_words = sum(len(w) for _, _, w in eligible_raw)
        eligibility = EligibilitySummary(
            total_blocks=len(blocks),
            eligible_blocks=eligible_block_count,
            excluded_blocks=excluded_block_count,
            analyzed_segments=len(eligible_raw),
            analyzed_word_count=analyzed_words,
            exclusion_breakdown=dict(exclusion_counts),
        )

        combined_text = " ".join(cleaned for _, cleaned, _ in eligible_raw)
        language = detect_language(combined_text)

        if not eligible_raw:
            return StylometryAnalysisOutput(
                language=language,
                domain="Báo cáo kỹ thuật CSE",
                threshold_profile="cse-vi-en-fpr5-v1",
                eligibility=eligibility,
                segments=[],
                section_profiles=[],
                aggregate_metrics={
                    "uniformity": 0.0,
                    "template_markers": 0.0,
                    "repetition": 0.0,
                    "low_specificity": 0.0,
                    "style_shift": 0.0,
                },
                document_stylometry_score=0.0,
                level=AISignalLevel.LOW,
                confidence=0.35,
                uncertainty=0.65,
                warning_reasons=[
                    "Không đủ đoạn văn xuôi hợp lệ (>= 40 từ) để phân tích văn phong đáng tin cậy."
                ],
            )

        # Pass 1: Extract raw features for every eligible segment
        prelim: list[tuple[RawDocumentBlock, str, SegmentStylometryMetrics]] = []
        for blk, cleaned, words in eligible_raw:
            metrics = self._extract_segment_metrics(cleaned, words)
            prelim.append((blk, cleaned, metrics))

        # Pass 2: Compute Intra-Document Style Shift relative to document's own baseline
        doc_avg_len = statistics.median(m.avg_sentence_length for _, _, m in prelim)
        doc_lex = statistics.median(m.lexical_diversity for _, _, m in prelim)
        doc_tpl = statistics.median(m.template_marker_score for _, _, m in prelim)

        segments: list[SegmentSignalDetail] = []
        for blk, cleaned, m in prelim:
            len_dev = abs(m.avg_sentence_length - doc_avg_len) / max(doc_avg_len, 8.0)
            lex_dev = abs(m.lexical_diversity - doc_lex) / 0.25
            tpl_jump = max(0.0, m.template_marker_score - doc_tpl)
            style_shift = _clamp01(
                0.40 * min(1.0, len_dev) + 0.25 * min(1.0, lex_dev) + 0.55 * tpl_jump
            )
            m.style_shift_score = round(style_shift, 4)

            low_spec = _clamp01(1.0 - m.specificity_score)
            # Weighted calibrated stylometric signal (CSE domain-tuned to suppress false positives)
            raw_seg_score = (
                0.28 * m.uniformity_score
                + 0.30 * m.template_marker_score
                + 0.16 * m.repetition_score
                + 0.14 * low_spec
                + 0.12 * m.style_shift_score
            )
            # Concrete technical grounding penalty-reduction (prevents penalizing dense CSE writing)
            if m.specificity_score >= 0.65:
                raw_seg_score *= 0.78
            elif m.specificity_score >= 0.45:
                raw_seg_score *= 0.90

            seg_score = round(_clamp01(raw_seg_score), 4)
            seg_reasons = self._build_segment_reasons(m)
            excerpt = cleaned[:420] + ("…" if len(cleaned) > 420 else "")

            segments.append(
                SegmentSignalDetail(
                    segment_id=blk.block_id,
                    page_no=blk.page_no,
                    section_title=blk.section_title,
                    text_excerpt=excerpt,
                    word_count=m.word_count,
                    stylometry_score=seg_score,
                    llm_audit_score=None,
                    combined_score=seg_score,
                    level=score_to_level(seg_score),
                    reasons=seg_reasons,
                    metrics=m,
                )
            )

        section_profiles = self._build_section_profiles(segments)
        agg_metrics = self._build_aggregate_metrics(segments)
        doc_score = self._aggregate_document_score(segments)
        level = score_to_level(doc_score)
        confidence, uncertainty = self._calibrate_confidence(
            eligibility=eligibility,
            language=language,
            segments=segments,
            doc_score=doc_score,
        )
        warning_reasons = self._build_document_reasons(
            agg_metrics=agg_metrics,
            segments=segments,
            section_profiles=section_profiles,
            language=language,
        )

        # Sort segments by highest combined_score first for fast instructor triage
        segments.sort(key=lambda s: (-s.combined_score, s.page_no))

        return StylometryAnalysisOutput(
            language=language,
            domain="Báo cáo kỹ thuật CSE",
            threshold_profile="cse-vi-en-fpr5-v1",
            eligibility=eligibility,
            segments=segments,
            section_profiles=section_profiles,
            aggregate_metrics=agg_metrics,
            document_stylometry_score=doc_score,
            level=level,
            confidence=confidence,
            uncertainty=uncertainty,
            warning_reasons=warning_reasons,
        )

    def _extract_segment_metrics(
        self, cleaned: str, words: list[str]
    ) -> SegmentStylometryMetrics:
        word_count = len(words)
        lower_text = cleaned.lower()
        lower_words = [w.lower() for w in words]

        sentences = _split_sentences(cleaned)
        sent_lengths = [len(WORD_RE.findall(s)) for s in sentences]
        sent_count = len(sent_lengths)
        avg_len = sum(sent_lengths) / max(sent_count, 1)

        if sent_count >= 2:
            std_len = statistics.pstdev(sent_lengths)
            cv = std_len / max(avg_len, 1.0)
            # Human prose typically has CV around 0.40 - 0.75; LLM prose clusters around 0.15 - 0.30
            burstiness = _clamp01(cv / 0.65)
            uniformity = _clamp01(1.0 - burstiness)
            # Single long sentence or 2-sentence paragraphs shouldn't trigger high uniformity
            if sent_count < 3:
                uniformity *= 0.65
        else:
            std_len = 0.0
            burstiness = 0.55
            uniformity = 0.30

        # Root Type-Token Ratio (Guiraud's R normalized for segment length)
        unique_words = len(set(lower_words))
        root_ttr = unique_words / max(math.sqrt(word_count), 1.0)
        lexical_diversity = _clamp01((root_ttr - 3.0) / 5.5)

        # 3-gram repetition & repeated sentence starters
        trigrams = [
            (lower_words[i], lower_words[i + 1], lower_words[i + 2])
            for i in range(max(0, word_count - 2))
        ]
        if trigrams:
            tg_counts = Counter(trigrams)
            repeated_tg = sum(c - 1 for c in tg_counts.values() if c > 1)
            tg_rep_ratio = repeated_tg / len(trigrams)
        else:
            tg_rep_ratio = 0.0

        starter_rep = 0.0
        if sent_count >= 3:
            starters = [" ".join(WORD_RE.findall(s.lower())[:2]) for s in sentences]
            st_counts = Counter(st for st in starters if st)
            most_common = st_counts.most_common(1)[0][1] if st_counts else 0
            if most_common >= 2:
                starter_rep = (most_common - 1) / sent_count

        repetition_score = _clamp01(
            0.55 * min(1.0, tg_rep_ratio * 4.5)
            + 0.30 * min(1.0, starter_rep * 2.0)
            + 0.15 * (1.0 - lexical_diversity)
        )

        # AI template discourse markers
        matched_markers: list[str] = []
        marker_hits = 0
        for phrase, label in AI_TEMPLATE_PHRASES:
            count = lower_text.count(phrase)
            if count > 0:
                marker_hits += count
                if label not in matched_markers:
                    matched_markers.append(label)

        # Density per 100 words (2+ hits per 100 words is strongly template-heavy)
        hits_per_100 = (marker_hits / max(word_count, 1)) * 100.0
        template_marker_score = _clamp01(hits_per_100 / 2.6)

        # Concrete CSE technical specificity
        tech_hits = 0
        for pat in TECHNICAL_SPECIFICITY_PATTERNS:
            tech_hits += len(pat.findall(cleaned))
        tech_per_100 = (tech_hits / max(word_count, 1)) * 100.0
        specificity_score = _clamp01(tech_per_100 / 5.0)

        return SegmentStylometryMetrics(
            word_count=word_count,
            sentence_count=sent_count,
            avg_sentence_length=round(avg_len, 2),
            sentence_length_std=round(std_len, 2),
            burstiness_index=round(burstiness, 4),
            uniformity_score=round(uniformity, 4),
            lexical_diversity=round(lexical_diversity, 4),
            repetition_score=round(repetition_score, 4),
            template_marker_score=round(template_marker_score, 4),
            specificity_score=round(specificity_score, 4),
            style_shift_score=0.0,
            matched_markers=matched_markers[:5],
        )

    @staticmethod
    def _build_segment_reasons(m: SegmentStylometryMetrics) -> list[str]:
        reasons: list[str] = []
        if m.template_marker_score >= 0.45 and m.matched_markers:
            reasons.append(f"Xuất hiện mẫu diễn đạt công thức ({m.matched_markers[0]}).")
        if m.uniformity_score >= 0.62 and m.sentence_count >= 3:
            reasons.append(
                f"Độ dài câu đồng đều bất thường (TB {m.avg_sentence_length:.1f} từ, "
                f"độ lệch chuẩn {m.sentence_length_std:.1f})."
            )
        if m.repetition_score >= 0.50:
            reasons.append("Cấu trúc cụm từ hoặc mở đầu câu có độ lặp cao.")
        if m.specificity_score <= 0.20:
            reasons.append(
                "Diễn đạt thiên về khái quát chung, ít chi tiết kỹ thuật/số liệu cụ thể."
            )
        if m.style_shift_score >= 0.55:
            reasons.append("Văn phong lệch đáng kể so với mặt bằng chung của chính báo cáo này.")
        if not reasons:
            reasons.append("Văn phong nằm trong ngưỡng bình thường của báo cáo kỹ thuật.")
        return reasons[:4]

    @staticmethod
    def _build_section_profiles(
        segments: list[SegmentSignalDetail],
    ) -> list[SectionStyleProfile]:
        by_section: dict[str, list[SegmentSignalDetail]] = defaultdict(list)
        for seg in segments:
            sec = (seg.section_title or f"Trang {seg.page_no}").strip()
            by_section[sec].append(seg)

        profiles: list[SectionStyleProfile] = []
        for sec, items in by_section.items():
            mean_score = sum(s.combined_score for s in items) / len(items)
            mean_shift = sum(s.metrics.style_shift_score for s in items) / len(items)
            profiles.append(
                SectionStyleProfile(
                    section_title=sec,
                    page_start=min(s.page_no for s in items),
                    segment_count=len(items),
                    word_count=sum(s.word_count for s in items),
                    mean_signal_score=round(mean_score, 4),
                    level=score_to_level(mean_score),
                    style_shift_from_doc=round(mean_shift, 4),
                )
            )

        profiles.sort(key=lambda p: (p.page_start, p.section_title))
        return profiles

    @staticmethod
    def _build_aggregate_metrics(segments: list[SegmentSignalDetail]) -> dict[str, float]:
        n = max(len(segments), 1)
        return {
            "uniformity": round(sum(s.metrics.uniformity_score for s in segments) / n, 4),
            "template_markers": round(
                sum(s.metrics.template_marker_score for s in segments) / n, 4
            ),
            "repetition": round(sum(s.metrics.repetition_score for s in segments) / n, 4),
            "low_specificity": round(
                sum(1.0 - s.metrics.specificity_score for s in segments) / n, 4
            ),
            "style_shift": round(sum(s.metrics.style_shift_score for s in segments) / n, 4),
        }

    @staticmethod
    def _aggregate_document_score(segments: list[SegmentSignalDetail]) -> float:
        if not segments:
            return 0.0
        scores = sorted((s.combined_score for s in segments), reverse=True)
        top_k = max(1, math.ceil(len(scores) * 0.30))
        top_mean = sum(scores[:top_k]) / top_k
        overall_mean = sum(scores) / len(scores)
        return round(_clamp01(0.55 * top_mean + 0.45 * overall_mean), 4)

    @staticmethod
    def _calibrate_confidence(
        eligibility: EligibilitySummary,
        language: str,
        segments: list[SegmentSignalDetail],
        doc_score: float,
    ) -> tuple[float, float]:
        conf = 0.78
        if eligibility.analyzed_word_count < 300:
            conf -= 0.25
        elif eligibility.analyzed_word_count < 800:
            conf -= 0.12
        segment_count = eligibility.analyzed_segments or len(segments)
        if segment_count < 4:
            conf -= 0.15
        if language == "mixed_vi_en":
            conf -= 0.08
        # Boundary region near moderate threshold has higher natural uncertainty
        if 0.36 <= doc_score <= 0.50 or 0.60 <= doc_score <= 0.72:
            conf -= 0.07
        if segments:
            high_ratio = sum(1 for s in segments if s.level == AISignalLevel.HIGH) / len(segments)
            if high_ratio >= 0.25:
                conf += 0.06

        confidence = round(max(0.35, min(0.92, conf)), 4)
        uncertainty = round(1.0 - confidence, 4)
        return confidence, uncertainty

    @staticmethod
    def _build_document_reasons(
        agg_metrics: dict[str, float],
        segments: list[SegmentSignalDetail],
        section_profiles: list[SectionStyleProfile],
        language: str,
    ) -> list[str]:
        reasons: list[str] = []
        high_segs = [s for s in segments if s.level == AISignalLevel.HIGH]
        mod_segs = [s for s in segments if s.level == AISignalLevel.MODERATE]

        if high_segs:
            pages = sorted({s.page_no for s in high_segs})[:5]
            pages_str = ", ".join(f"Tr.{p}" for p in pages)
            reasons.append(
                f"Có {len(high_segs)} đoạn mang tín hiệu văn phong AI mức cao ({pages_str})."
            )
        if mod_segs:
            reasons.append(
                f"Có {len(mod_segs)} đoạn ở mức trung bình cần đối chiếu ngữ cảnh khi vấn đáp."
            )
        if agg_metrics.get("uniformity", 0.0) >= 0.55:
            reasons.append("Nhịp độ câu văn nhìn chung khá đồng đều (burstiness thấp).")
        if agg_metrics.get("template_markers", 0.0) >= 0.35:
            reasons.append("Xuất hiện nhiều cụm từ chuyển ý và mẫu câu mang tính công thức.")
        if agg_metrics.get("low_specificity", 0.0) >= 0.65:
            reasons.append(
                "Một số đoạn diễn đạt tổng quát, ít dẫn chứng kỹ thuật cụ thể đi kèm."
            )

        shifted_secs = [p for p in section_profiles if p.style_shift_from_doc >= 0.45]
        if shifted_secs:
            top_sec = max(shifted_secs, key=lambda p: p.style_shift_from_doc)
            reasons.append(
                f"Phát hiện độ lệch văn phong đáng chú ý tại mục '{top_sec.section_title}' "
                f"(Tr.{top_sec.page_start})."
            )

        if language == "mixed_vi_en":
            reasons.append(
                "Báo cáo pha trộn tiếng Việt và thuật ngữ tiếng Anh (đã hiệu chỉnh giảm sai dương)."
            )

        if not reasons:
            reasons.append(
                "Văn phong toàn bài tự nhiên, độ biến thiên câu và chi tiết kỹ thuật ổn định."
            )
        return reasons[:6]
