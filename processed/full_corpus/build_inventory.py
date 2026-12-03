"""Build a page-preserving, extraction-only Constitution inventory.

This tool does not modify legacy data, mark legal text verified, or construct
historical versions. Its clause boundaries are machine candidates requiring
review; the raw page text is also retained verbatim as returned by PyMuPDF.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "processed" / "full_corpus"
CURRENT_PDF = ROOT / "raw" / "constitution" / "Constitution_of_India_2024.pdf"
ORIGINAL_PDF = ROOT / "raw" / "sources" / "Constitution_of_India_English_1949.pdf"
AMENDMENTS_DIR = ROOT / "raw" / "amendments"
VERIFIED_DATASET = ROOT / "processed" / "canonical" / "article_versions_verified.json"
OFFICIAL_AMENDMENT_CATALOG = "https://www.legislative.gov.in/documents"
OFFICIAL_AMENDMENT_PDF_URLS_DISCOVERED = {
    # URLs surfaced by the Government of India's Legislative Department search
    # index. They are discovery leads only until the downloaded file is compared.
    1: "https://www.legislative.gov.in/static/uploads/2025/07/f3789482ad0dfee795e54fb88c0401e6.pdf",
    2: "https://www.legislative.gov.in/static/uploads/2025/07/38ef0247f825a631d62ae585a9bf529c.pdf",
    106: "https://www.legislative.gov.in/static/uploads/2025/07/677f65dda7c606ba1d13b8430af70555.pdf",
}
OFFICIAL_CATALOG_DISCOVERY = {
    "url": OFFICIAL_AMENDMENT_CATALOG,
    "title_as_indexed": "The Constitution (Amendment) Acts",
    "displayed_item_count_as_indexed": 114,
    "displayed_publication_date_as_indexed": "2025-04-26",
    "observed_on": "2026-11-04",
    "discovery_basis": "Official Legislative Department page surfaced in official-domain search results; page itself did not expose readable lines to this tool.",
    "scope_limit": "The displayed collection count is not a demonstrated one-to-one inventory of Constitution Amendment Acts 1–106 and does not establish that all numbered Acts or commencement notifications are available.",
}


# Heading boundaries are extraction heuristics. Article IDs are allowed up to
# three suffix letters because current text includes identifiers such as 239AB.
ARTICLE_HEADING = re.compile(
    r"(?m)^[ \t]*(?:\d+\[)?(?P<number>\d{1,3}[A-Z]{0,3})\.\s+"
    r"(?P<title>[\s\S]{1,260}?)(?:—|–)"
)
SCHEDULE_NAMES = (
    "FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH", "SEVENTH",
    "EIGHTH", "NINTH", "TENTH", "ELEVENTH", "TWELFTH",
)
# Actual Schedule titles in the consolidated edition are standalone uppercase
# headings. Case-insensitive matching incorrectly promoted body references such
# as "Seventh Schedule;" inside the Sixth Schedule into a new document section.
SCHEDULE_HEADING = re.compile(
    r"(?m)^[ \t]*(?:\d+\[)?(?P<ordinal>" + "|".join(SCHEDULE_NAMES) + r")\s+SCHEDULE\]?\s*$"
)
APPENDIX_HEADING = re.compile(r"(?im)^[ \t]*(?:APPENDIX(?:\s+[IVXLCM0-9]+)?|APPENDICES)\b")
FOOTNOTE_TITLE = re.compile(
    r"(?i)^(?:subs\.|ins\.|omitted\b|added\b|the words\b|certain words\b|the word\b|"
    r"cl\.|cls\.|see\b|clause\b|paragraph\b|the bracket\b|the figure\b|the entry\b|"
    r"proviso\b|explanation\b|entry\b)"
)
CLAUSE_MARKER = re.compile(r"(?m)^[ \t]*(?:\d+\[)?\((?P<label>\d+|[a-z]|[ivxlcdm]+)\)")
SCHEDULE_ENTRY = re.compile(r"(?m)^[ \t]*(?:\d+\[)?(?P<label>\d{1,3}[A-Z]?|[IVXLCM]{1,8})\.[ \t]+")
ARTICLE_START = re.compile(r"(?m)^[ \t]*(?:\d+\[)?(?P<number>\d{1,3}[A-Z]{0,3})\.\s+")


class ArticleHeading:
    def __init__(self, number: str, title: str, start: int, end: int):
        self._number, self._title, self._start, self._end = number, title, start, end

    def group(self, name: str) -> str:
        return self._number if name == "number" else self._title

    def start(self) -> int:
        return self._start

    def end(self) -> int:
        return self._end


class InferredScheduleHeading:
    """Boundary placeholder for an ordinal missing from the PDF text layer."""
    inferred = True

    def __init__(self, ordinal: str, offset: int):
        self.ordinal, self.offset = ordinal, offset

    def group(self, name: str) -> str:
        return self.ordinal

    def start(self) -> int:
        return self.offset


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def _pdf_text_pages(path: Path) -> tuple[list[str | None], dict]:
    try:
        import pymupdf
    except ImportError as exc:
        raise RuntimeError("PyMuPDF is required; install the already-declared project dependency before running this inventory.") from exc
    doc = pymupdf.open(path)
    try:
        pages = []
        text_count = 0
        char_count = 0
        for page in doc:
            raw = page.get_text("text")
            if raw.strip():
                text_count += 1
                char_count += len(raw)
                pages.append(raw)
            else:
                pages.append(None)
        metadata = doc.metadata or {}
        return pages, {
            "page_count": len(doc),
            "pages_with_extractable_text": text_count,
            "pages_without_extractable_text": len(doc) - text_count,
            "extracted_character_count": char_count,
            "pdf_metadata_title": metadata.get("title") or None,
        }
    finally:
        doc.close()


def _page_records(relative: str, digest: str, pages: list[str | None], kind: str) -> list[dict]:
    return [{
        "record_type": "source_page",
        "source_document": relative,
        "source_sha256": digest,
        "source_type": kind,
        "page_number": i,
        "page_number_basis": "1-based PDF page",
        "extracted_text": text,
        "extraction_status": "text_extracted" if text is not None else "no_extractable_text_layer",
        "legal_verification_status": "unverified",
    } for i, text in enumerate(pages, start=1)]


def _joined_pages(pages: list[str | None]) -> tuple[str, list[tuple[int, int, int]]]:
    pieces: list[str] = []
    spans: list[tuple[int, int, int]] = []
    cursor = 0
    for page_number, raw in enumerate(pages, start=1):
        text = raw or ""
        start = cursor
        pieces.append(text)
        cursor += len(text)
        spans.append((start, cursor, page_number))
        pieces.append("\n\f\n")
        cursor += 3
    return "".join(pieces), spans


def _pages_for_span(start: int, end: int, page_spans: list[tuple[int, int, int]]) -> list[int]:
    return [page for pstart, pend, page in page_spans if (start < pend and end > pstart) or (start == end == pstart)]


def _pages_for_text_span(start: int, end: int, page_spans: list[tuple[int, int, int]],
                         text: str, text_offset: int = 0) -> list[int]:
    """Return only pages contributing non-whitespace characters to a span."""
    pages = []
    for page_start, page_end, page_number in page_spans:
        left, right = max(start, page_start), min(end, page_end)
        if left >= right:
            continue
        local_left, local_right = left - text_offset, right - text_offset
        if text[local_left:local_right].strip():
            pages.append(page_number)
    return pages


def _contents_heading_excerpt(page_text: str | None, article_number: str) -> str | None:
    """Return a short Contents-listing excerpt without treating it as operative text."""
    if not page_text:
        return None
    marker = re.search(r"(?<![A-Za-z0-9])" + re.escape(article_number) + r"\s*\.", page_text)
    if not marker:
        return None
    # This is explicitly a locator excerpt. The complete page-level extracted
    # text remains available in provision_inventory.jsonl as source evidence.
    return " ".join(page_text[marker.start():marker.start() + 220].split())


def _add_toc_only_article_placeholders(
    provisions: list[dict], pages: list[str | None], source: str, digest: str,
) -> tuple[list[dict], dict]:
    body_ids = {row.get("article_number") for row in provisions if row.get("provision_type") == "article"}
    def normalize(value: str) -> str:
        return value.replace("-", "").upper()

    toc_items = []
    marker_pattern = re.compile(r"(?<![A-Za-z0-9])(?P<number>\d{1,3}[A-Z]{0,3}(?:-[A-Z])?)\.\s*")
    for page_number in range(4, min(30, len(pages)) + 1):
        page_text = pages[page_number - 1] or ""
        for block in page_text.split("\f"):
            markers = list(marker_pattern.finditer(block))
            for index, marker in enumerate(markers):
                end = markers[index + 1].start() if index + 1 < len(markers) else len(block)
                excerpt = " ".join(block[marker.start():end].split())
                # This is the Contents note explaining an historical
                # renumbering, not an entry for a separate Article 232.
                if re.match(r"\d+\.\s*Articles\s+230\b", excerpt, re.I):
                    continue
                toc_items.append({
                    "article_number_as_printed": marker.group("number"),
                    "normalized_identifier": normalize(marker.group("number")),
                    "pdf_page": page_number,
                    "contents_excerpt": excerpt[:260],
                })
    # PyMuPDF's page text is block ordered. The list is de-duplicated by the
    # printed identifier, keeping the first Contents locator.
    toc_by_normalized = {}
    for item in toc_items:
        toc_by_normalized.setdefault(item["normalized_identifier"], item)
    body_by_normalized = {normalize(value): value for value in body_ids if isinstance(value, str)}
    toc_only = [item for key, item in toc_by_normalized.items() if key not in body_by_normalized]
    placeholders = []
    for item in toc_only:
        printed_identifier = item["article_number_as_printed"]
        article_number = printed_identifier.upper()
        page_number = item["pdf_page"]
        page_text = pages[page_number - 1] if page_number <= len(pages) else None
        placeholders.append({
            "record_type": "provision",
            "provision_type": "article",
            "provision_id": f"article:{article_number}",
            "parent_provision_id": None,
            "article_number": article_number,
            "title_candidate": None,
            "source_document": source,
            "source_sha256": digest,
            "pdf_pages": [page_number],
            "source_locator": f"Contents listing, PDF p. {page_number} (1-based)",
            "source_contents_identifier": printed_identifier,
            "contents_heading_excerpt": item["contents_excerpt"] or _contents_heading_excerpt(page_text, printed_identifier),
            "extracted_text": None,
            "extraction_status": "contents_listed_body_text_unresolved",
            "legal_verification_status": "unverified",
            "verification_note": "The identifier appears in the consolidated edition's Contents, but the Article body text was not resolved by the body parser. No operative text or historical status is asserted.",
        })
    return provisions + placeholders, {
        "contents_identifier_candidates": len(toc_by_normalized),
        "contents_candidate_entries_before_deduplication": len(toc_items),
        "toc_only_article_placeholders_added": len(placeholders),
        "toc_only_article_identifiers": sorted(row["article_number"] for row in placeholders),
        "body_only_article_identifiers": sorted(value for key, value in body_by_normalized.items() if key not in toc_by_normalized),
    }


def _build_amendment_source_coverage(source_rows: list[dict]) -> dict:
    metadata_path = ROOT / "processed" / "amendment_metadata.json"
    metadata = {int(row["amendment_number"]): row for row in json.loads(metadata_path.read_text(encoding="utf-8"))}
    local_by_number = {
        row["amendment_number_from_filename"]: row
        for row in source_rows
        if row.get("document_type") == "amendment_act" and row.get("amendment_number_from_filename") is not None
    }
    acts = []
    for number in range(1, 107):
        source = local_by_number.get(number)
        meta = metadata.get(number, {})
        if source is None:
            availability = "not_available_locally"
        elif source.get("pages_with_extractable_text", 0) == 0:
            availability = "local_pdf_without_extractable_text"
        else:
            availability = "local_pdf_text_layer_available_unreviewed"
        acts.append({
            "amendment_number": number,
            "availability_status": availability,
            "source_document": source.get("source_document") if source else None,
            "document_title_from_pdf_metadata": source.get("document_title") if source else None,
            "size_bytes": source.get("size_bytes") if source else None,
            "sha256": source.get("sha256") if source else None,
            "pdf_page_count": source.get("pdf_page_count") if source else None,
            "pages_with_extractable_text": source.get("pages_with_extractable_text") if source else None,
            "act_title_candidate_from_legacy_metadata": meta.get("title"),
            "year_candidate_from_legacy_metadata": meta.get("year"),
            "assent_date_candidate_from_legacy_metadata": meta.get("assent_date"),
            "commencement_date_candidate_from_legacy_metadata": meta.get("commencement_date"),
            "commencement_type_candidate_from_legacy_metadata": meta.get("commencement_type"),
            "legacy_metadata_source": "processed/amendment_metadata.json",
            "date_and_title_verification_status": "unverified_metadata_candidate",
            "official_act_url": OFFICIAL_AMENDMENT_PDF_URLS_DISCOVERED.get(number),
            "official_act_url_status": (
                "discovered_from_official_domain_search_not_downloaded_or_compared"
                if number in OFFICIAL_AMENDMENT_PDF_URLS_DISCOVERED else "not_individually_discovered"
            ),
            "official_catalog_discovery_reference": OFFICIAL_AMENDMENT_CATALOG,
            "primary_source_review_status": "not_individually_inspected_by_full_corpus_inventory",
            "required_next_evidence": (
                "Obtain and inspect the official Act document; record assent/publication/commencement sources separately, operative section/page locators, and any commencement notification."
                if source is None else
                "Inspect the local Act against an authoritative government copy; verify title, operative sections, page locators, dates, and any commencement notification."
            ),
        })
    counts = Counter(row["availability_status"] for row in acts)
    payload = {
        "register_version": "1.1",
        "scope": "Numbered Constitution Amendment Acts 1–106. Local file presence and legacy metadata are discovery facts only; no Act text, date, operation, or commencement is legally verified by this register.",
        "official_catalog_discovery_reference": OFFICIAL_AMENDMENT_CATALOG,
        "official_catalog_discovery": OFFICIAL_CATALOG_DISCOVERY,
        "local_acquisition_attempt": {
            "result": "blocked_before_download",
            "observed_error": "No such host is known (DNS resolution failure for the official source host).",
            "downloaded_documents_this_run": 0,
            "note": "Search-index discovery is recorded separately; no local PDF page, hash, text, or visual inspection is claimed for URLs discovered in this run.",
        },
        "count_by_availability_status": dict(counts),
        "records": acts,
    }
    _write_json(OUT / "amendment_source_coverage.json", payload)
    missing = [row for row in acts if row["availability_status"] == "not_available_locally"]
    _write_json(OUT / "missing_amendment_sources.json", {
        "report_version": "1.0",
        "scope": "Numbered Constitution Amendment Acts 1–106 absent from the local repository at generation time.",
        "generated_on": "2026-11-04",
        "official_catalog_reference": OFFICIAL_AMENDMENT_CATALOG,
        "official_catalog_discovery": OFFICIAL_CATALOG_DISCOVERY,
        "local_acquisition_result": payload["local_acquisition_attempt"],
        "missing_count": len(missing),
        "missing_acts": [
            {
                "amendment_number": row["amendment_number"],
                "title_candidate": row["act_title_candidate_from_legacy_metadata"],
                "year_candidate": row["year_candidate_from_legacy_metadata"],
                "official_act_url": row["official_act_url"],
                "official_act_url_status": row["official_act_url_status"],
                "local_status": row["availability_status"],
                "legal_metadata_status": row["date_and_title_verification_status"],
                "required_sources": ["official complete Amendment Act PDF", "official commencement notification if commencement is delegated"],
            } for row in missing
        ],
        "ocr_availability": {
            "tesseract_executable": False,
            "python_ocr_packages_available": False,
            "ocr_performed": False,
            "blocked_pages": 355,
            "note": "No OCR dependencies were installed. Image-only source pages remain represented but untranscribed.",
        },
        "decision_rule": "A discovered URL is not an obtained source. No record is upgraded based on a search result or legacy parser metadata.",
    })
    return payload


def _build_human_review_queue(provision_rows: list[dict], operation_rows: list[dict],
                              source_register: dict, canonical_records: list[dict]) -> dict:
    tasks = []
    for record in canonical_records:
        if record.get("verification_status") != "verified":
            tasks.append({
                "task_type": "resolve_existing_canonical_evidence_gap",
                "record_id": record.get("version_id"),
                "provision_id": f"article:{record.get('article_number')}",
                "verification_status": record.get("verification_status"),
                "required_action": "Review the record's explicit evidence gaps; do not upgrade status without primary evidence.",
            })
    for row in provision_rows:
        tasks.append({
            "task_type": "review_current_text_inventory_candidate",
            "record_id": row.get("provision_id"),
            "provision_id": row.get("provision_id"),
            "extraction_status": row.get("extraction_status"),
            "source_document": row.get("source_document"),
            "source_locator": row.get("source_locator"),
            "required_action": "Verify the source-page structure and text against the official page image; only then consider a reviewed current-text record. This is not historical verification.",
        })
    for row in operation_rows:
        tasks.append({
            "task_type": "verify_amendment_operation_candidate",
            "record_id": f"amendment-{row.get('amendment_number')}-section-{row.get('section')}-{row.get('target_provision_id')}",
            "provision_id": row.get("target_provision_id"),
            "amendment_number": row.get("amendment_number"),
            "section_candidate": row.get("section"),
            "verification_status": "unverified",
            "required_action": "Inspect the primary Act and commencement evidence; verify target provision, operation, exact text, source locator, and legal effective date.",
        })
    for act in source_register["records"]:
        if act["availability_status"] == "not_available_locally":
            tasks.append({
                "task_type": "obtain_primary_amendment_source",
                "record_id": f"amendment-act-{act['amendment_number']:03d}",
                "amendment_number": act["amendment_number"],
                "required_action": "Obtain the official Act and relevant commencement evidence, then record source URL, file hash, section/page locators, and distinct legal dates.",
            })
    payload = {
        "queue_version": "1.0",
        "status": "open; every item requires human/source review",
        "legal_status_effect": "This queue does not modify any verification status and none of these tasks make an item System C eligible.",
        "task_count": len(tasks),
        "tasks_by_type": dict(Counter(task["task_type"] for task in tasks)),
        "tasks": tasks,
    }
    _write_json(OUT / "human_review_queue.json", payload)
    return payload


def _article_matches(text: str) -> list[re.Match]:
    starts = list(ARTICLE_START.finditer(text))
    matches: list[ArticleHeading] = []
    for index, start_match in enumerate(starts):
        number = start_match.group("number").upper()
        next_start = starts[index + 1].start() if index + 1 < len(starts) else len(text)
        title_limit = min(next_start, start_match.end() + 300)
        dash = re.search(r"—|–", text[start_match.end():title_limit])
        if dash is None:
            continue
        title_end = start_match.end() + dash.start()
        title = " ".join(text[start_match.end():title_end].split())
        # A superscripted footnote can look like an Article heading. Retain
        # clearly recognizable candidate headings and omit obvious note labels.
        if int(re.match(r"\d+", number).group()) > 395:
            continue
        if FOOTNOTE_TITLE.match(title):
            continue
        if not title.endswith((".", "]")):
            continue
        # A line-start numbered footnote between this candidate and the dash
        # indicates the regex crossed into a later annotation.
        title_span = text[start_match.end():title_end]
        if re.search(r"(?m)^\s*\d+\.\s+(?:Subs\.|Ins\.|Omitted|Added|The words|The word)", title_span):
            continue
        matches.append(ArticleHeading(number, title, start_match.start(), title_end + 1))
    return matches


def _normalized_title(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", value.casefold())


def _heading_score(candidate: ArticleHeading, reference_title: str) -> float:
    # Legacy title fields often include text after a corrupted dash. Use only
    # their heading-like prefix to choose among source-PDF locators; never use
    # their text as the inventory's operative wording.
    reference_title = re.split(r"[\ufffd—–]", reference_title, maxsplit=1)[0]
    ref = _normalized_title(reference_title)
    cand = _normalized_title(candidate.group("title"))
    if not ref or not cand:
        return 0.0
    common = 0
    for left, right in zip(ref, cand):
        if left != right:
            break
        common += 1
    prefix_score = common / max(1, min(len(ref), len(cand)))
    return max(prefix_score, SequenceMatcher(None, ref, cand).ratio())


def _marker_level(label: str) -> int:
    if label.isdigit():
        return 1
    if len(label) == 1 and label.isalpha():
        return 2
    return 3


def _nested_marker_records(parent_id: str, parent_type: str, text: str, base_offset: int,
                           source: str, digest: str, page_spans: list[tuple[int, int, int]],
                           marker_pattern: re.Pattern, type_names: tuple[str, ...]) -> list[dict]:
    matches = list(marker_pattern.finditer(text))
    rows = []
    stack: list[tuple[int, str]] = []
    for i, match in enumerate(matches):
        label = match.group("label")
        level = _marker_level(label)
        while stack and stack[-1][0] >= level:
            stack.pop()
        parent = stack[-1][1] if stack else parent_id
        identifier = f"{parent}/({label})"
        end = len(text)
        for next_match in matches[i + 1:]:
            if _marker_level(next_match.group("label")) <= level:
                end = next_match.start()
                break
        if end <= match.start():
            continue
        absolute_start = base_offset + match.start()
        absolute_end = base_offset + end
        level_idx = min(level - 1, len(type_names) - 1)
        text_pages = _pages_for_text_span(absolute_start, absolute_end, page_spans, text, base_offset)
        rows.append({
            "record_type": "provision",
            "provision_type": type_names[level_idx],
            "provision_id": identifier,
            "parent_provision_id": parent,
            "article_number": parent_id.removeprefix("article:") if parent_type == "article" else None,
            "schedule_id": parent_id if parent_type == "schedule" else None,
            "clause_label": f"({label})",
            "source_document": source,
            "source_sha256": digest,
            "pdf_pages": text_pages,
            "source_locator": "; ".join(f"PDF p. {n}" for n in text_pages),
            "extracted_text": text[match.start():end],
            "extraction_status": "heuristic_line_boundary_candidate",
            "legal_verification_status": "unverified",
            "verification_note": "Marker nesting and boundary are machine candidates; parent and page text are retained for review.",
        })
        stack.append((level, identifier))
    return rows


def extract_current_provisions(pages: list[str | None], source: str, digest: str) -> tuple[list[dict], dict]:
    text, page_spans = _joined_pages(pages)
    # The current consolidated edition's operative Article body is PDF pages
    # 32-283. All other pages remain represented by source_page records, and
    # Schedules are extracted separately over the full document below.
    body_start = next((a for a, b, p in page_spans if p == 33), 0)
    body_end = next((b for a, b, p in page_spans if p == 284), len(text))
    body = text[body_start:body_end]
    body_spans = [(max(a, body_start), min(b, body_end), p) for a, b, p in page_spans if b > body_start and a < body_end]
    raw_article_matches = _article_matches(body)
    grouped_matches: dict[str, list[ArticleHeading]] = defaultdict(list)
    for candidate in raw_article_matches:
        grouped_matches[candidate.group("number").upper()].append(candidate)
    try:
        legacy_rows = json.loads((ROOT / "processed" / "articles_clean.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        legacy_rows = []
    legacy_titles = {str(row.get("article_number")): str(row.get("title") or "") for row in legacy_rows}
    article_matches = []
    candidate_alternates: dict[str, list[dict]] = {}
    heading_scores: dict[str, float | None] = {}
    for number, candidates in grouped_matches.items():
        reference = legacy_titles.get(number, "")
        scored = [(_heading_score(candidate, reference), candidate) for candidate in candidates]
        scored.sort(key=lambda pair: (-pair[0], pair[1].start()))
        best_score, selected = scored[0]
        article_matches.append(selected)
        candidate_alternates[number] = [
            {"page_start": _pages_for_span(body_start + candidate.start(), body_start + candidate.end(), page_spans),
             "title_candidate": candidate.group("title"), "title_match_score": round(score, 4)}
            for score, candidate in scored
        ]
        heading_scores[number] = round(best_score, 4) if reference else None
    article_matches.sort(key=lambda match: match.start())
    rows: list[dict] = []
    clause_rows: list[dict] = []
    for idx, match in enumerate(article_matches):
        local_start = match.start()
        local_end = article_matches[idx + 1].start() if idx + 1 < len(article_matches) else len(body)
        raw = body[local_start:local_end]
        abs_start, abs_end = body_start + local_start, body_start + local_end
        number = match.group("number").upper()
        pages_hit = _pages_for_text_span(abs_start, abs_end, page_spans, body, body_start)
        provision_id = f"article:{number}"
        row = {
            "record_type": "provision",
            "provision_type": "article",
            "provision_id": provision_id,
            "parent_provision_id": None,
            "article_number": number,
            "title_candidate": " ".join(match.group("title").split()),
            "source_document": source,
            "source_sha256": digest,
            "pdf_pages": pages_hit,
            "source_locator": "; ".join(f"PDF p. {n}" for n in pages_hit),
            "extracted_text": raw,
            "extraction_status": (
                "article_heading_candidate_needs_review"
                if len(candidate_alternates.get(number, [])) > 1 or heading_scores.get(number) is None or heading_scores.get(number, 1) < 0.65
                else "article_heading_candidate_title_matched_to_legacy_locator"
            ),
            "alternate_heading_candidates": candidate_alternates.get(number, []),
            "legacy_title_match_score_for_locator_only": heading_scores.get(number),
            "legal_verification_status": "unverified",
            "verification_note": "Exact PDF text-layer extraction; not visually reviewed and not a historical version assertion.",
        }
        rows.append(row)
        # Clause parser is intentionally labeled heuristic and is not used as
        # evidence or fed to Temporal RAG without review.
        clause_rows.extend(_nested_marker_records(
            provision_id, "article", raw, abs_start, source, digest, page_spans,
            CLAUSE_MARKER, ("clause", "subclause", "sub_subclause"),
        ))

    schedule_matches = []
    seen_schedules: set[str] = set()
    for candidate in SCHEDULE_HEADING.finditer(text):
        ordinal = candidate.group("ordinal").upper()
        if ordinal in seen_schedules:
            continue
        if not any(page >= 284 for page in _pages_for_span(candidate.start(), candidate.end(), page_spans)):
            continue
        schedule_matches.append(candidate)
        seen_schedules.add(ordinal)
    if "SECOND" not in seen_schedules and "FIRST" in seen_schedules and "THIRD" in seen_schedules:
        # The extracted text layer has no SECOND SCHEDULE title. Page 294 begins
        # with the Second Schedule's Article locator and Part A; add a clearly
        # marked structural candidate so its text is retained without claiming
        # the heading was extracted or visually verified.
        page_294_start = next((a for a, _, page in page_spans if page == 294), None)
        third_start = next((m.start() for m in schedule_matches if m.group("ordinal").upper() == "THIRD"), None)
        if page_294_start is not None and third_start is not None and page_294_start < third_start:
            schedule_matches.append(InferredScheduleHeading("SECOND", page_294_start))
            schedule_matches.sort(key=lambda m: m.start())
    appendix_start = next((m.start() for m in APPENDIX_HEADING.finditer(text)
                           if any(s.start() < m.start() for s in schedule_matches)), len(text))
    schedules = []
    schedule_children = []
    for idx, match in enumerate(schedule_matches):
        start = match.start()
        end = schedule_matches[idx + 1].start() if idx + 1 < len(schedule_matches) else appendix_start
        raw = text[start:end]
        ordinal = match.group("ordinal").upper()
        schedule_id = f"schedule:{ordinal.lower()}"
        hit_pages = _pages_for_text_span(start, end, page_spans, text)
        inferred_heading = bool(getattr(match, "inferred", False))
        schedules.append({
            "record_type": "provision",
            "provision_type": "schedule",
            "provision_id": schedule_id,
            "parent_provision_id": None,
            "schedule_id": schedule_id,
            "article_number": None,
            "title_candidate": f"{ordinal.title()} Schedule",
            "source_document": source,
            "source_sha256": digest,
            "pdf_pages": hit_pages,
            "source_locator": "; ".join(f"PDF p. {n}" for n in hit_pages),
            "extracted_text": raw,
            "extraction_status": "schedule_sequence_gap_candidate" if inferred_heading else "schedule_heading_regex_candidate",
            "legal_verification_status": "unverified",
            "verification_note": ("The heading is absent from extracted text; identifier was placed at the page 294 sequence gap before the extracted Third Schedule heading. Visual/source review is required." if inferred_heading else "Schedule text is exact PDF text-layer output; internal table/paragraph structure needs review."),
        })
        schedule_children.extend(_nested_marker_records(
            schedule_id, "schedule", raw, start, source, digest, page_spans,
            SCHEDULE_ENTRY, ("schedule_entry", "schedule_subentry", "schedule_sub_subentry"),
        ))
    all_rows = rows + clause_rows + schedules + schedule_children
    stats = {
        "article_heading_candidates": len(rows),
        "distinct_article_identifiers": len({r["article_number"] for r in rows}),
        "duplicate_article_identifiers": sorted(n for n, c in Counter(r["article_number"] for r in rows).items() if c > 1),
        "heuristic_clause_records": len(clause_rows),
        "schedule_heading_candidates": len(schedules),
        "heuristic_schedule_entry_records": len(schedule_children),
        "unmatched_or_unparsed_body_text_present": bool(body.strip()) and not bool(article_matches),
    }
    return all_rows, stats


def _legacy_reconciliation() -> dict:
    old_path = ROOT / "processed" / "articles.json"
    clean_path = ROOT / "processed" / "articles_clean.json"
    old = json.loads(old_path.read_text(encoding="utf-8"))
    clean = json.loads(clean_path.read_text(encoding="utf-8"))
    old_by = {str(row.get("article_number")): row for row in old}
    clean_by = {str(row.get("article_number")): row for row in clean}
    only_old = sorted(set(old_by) - set(clean_by))
    only_clean = sorted(set(clean_by) - set(old_by))
    overlap = set(old_by) & set(clean_by)
    equal_text = []
    different_text = []
    for key in sorted(overlap):
        a = " ".join(str(old_by[key].get("text", "")).split())
        b = " ".join(str(clean_by[key].get("text", "")).split())
        (equal_text if a == b else different_text).append(key)
    return {
        "articles_json_records": len(old),
        "articles_json_distinct_ids": len(old_by),
        "articles_clean_json_records": len(clean),
        "articles_clean_json_distinct_ids": len(clean_by),
        "overlapping_identifiers": len(overlap),
        "only_in_articles_json": only_old,
        "only_in_articles_clean_json": only_clean,
        "text_equal_after_whitespace_collapse": len(equal_text),
        "text_differs_after_whitespace_collapse": len(different_text),
        "different_text_identifiers": different_text,
        "decision": "Neither legacy extraction is promoted as authoritative. The new inventory is extracted directly from the consolidated PDF with page locators; clean data is used only to report the discrepancy.",
    }


def _amendment_operation_rows(article_ids: set[str], sources: list[dict]) -> tuple[list[dict], dict]:
    ops_path = ROOT / "processed" / "amendment_operations.json"
    metadata_path = ROOT / "processed" / "amendment_metadata.json"
    versions_path = ROOT / "processed" / "article_versions.json"
    operations = json.loads(ops_path.read_text(encoding="utf-8"))
    metadata = {int(x["amendment_number"]): x for x in json.loads(metadata_path.read_text(encoding="utf-8"))}
    old_versions = json.loads(versions_path.read_text(encoding="utf-8"))
    source_by_name = {Path(x["source_document"]).name: x for x in sources}
    rows = []
    for op in operations:
        amendment_number = int(op["amendment_number"])
        meta = metadata.get(amendment_number, {})
        source_name = str(meta.get("source_file") or f"{amendment_number:03d}_Amendment_{op.get('year')}.pdf")
        source_relative = f"raw/amendments/{source_name}"
        target = str(op.get("article"))
        rows.append({
            "record_type": "amendment_operation_candidate",
            "amendment_number": amendment_number,
            "amendment_year": op.get("year"),
            "section": op.get("section"),
            "target_provision_id": f"article:{target}",
            "target_article_number": target,
            "operation_label": op.get("operation"),
            "source_document": source_relative if source_name in source_by_name else None,
            "source_document_sha256": source_by_name.get(source_name, {}).get("sha256"),
            "source_pdf_page": None,
            "source_section_locator": None,
            "mapping_status": "legacy_operation_candidate_unverified",
            "mapping_basis": "processed/amendment_operations.json; the operation table has no source-page locator or verbatim operative text",
            "target_identifier_present_in_current_text_inventory": target in article_ids,
            "assent_date_metadata": meta.get("assent_date"),
            "commencement_date_metadata_unverified": meta.get("commencement_date"),
            "commencement_type_metadata": meta.get("commencement_type"),
            "text_or_effective_date_inferred": False,
            "legal_verification_status": "unverified",
        })
    unknown_dates = sum(not x.get("effective_from") for x in old_versions)
    metadata_null_commencement = [int(k) for k, v in metadata.items() if not v.get("commencement_date")]
    amendment_numbers = sorted({int(x["amendment_number"]) for x in operations})
    local_numbers = {
        int(x.get("amendment_number_from_filename"))
        for x in sources
        if x.get("amendment_number_from_filename") is not None
    }
    missing_numbers = sorted(set(range(1, 107)) - local_numbers)
    stats = {
        "operation_candidate_records": len(rows),
        "distinct_target_article_identifiers": len({r["target_article_number"] for r in rows}),
        "operation_targets_found_in_current_text_inventory": sum(r["target_identifier_present_in_current_text_inventory"] for r in rows),
        "operation_target_rows_without_current_text_match": sum(not r["target_identifier_present_in_current_text_inventory"] for r in rows),
        "selected_amendment_numbers_with_operations": amendment_numbers,
        "metadata_records_with_null_commencement_date": metadata_null_commencement,
        "legacy_article_version_rows_without_effective_from": unknown_dates,
        "numbered_act_files_missing_from_local_repository_1_to_106": missing_numbers,
        "numbered_act_files_missing_count_1_to_106": len(missing_numbers),
        "all_operation_mappings_are_unverified_candidates": True,
    }
    return rows, stats


def _build_expanded_outputs(inventory_rows: list[dict], operation_rows: list[dict],
                            source_rows: list[dict], legacy: dict) -> dict:
    """Export generic provision snapshots and explicitly unverified events."""
    provision_rows = [row for row in inventory_rows if row.get("record_type") == "provision"]
    _write_jsonl(OUT / "provisions.jsonl", provision_rows)
    _write_jsonl(OUT / "amendment_events.jsonl", operation_rows)

    version_rows = []
    for provision in provision_rows:
        version_rows.append({
            "record_type": "current_text_snapshot",
            "version_id": "snapshot-" + hashlib.sha256(
                "\0".join([
                    provision["provision_id"], provision["source_sha256"],
                    ",".join(str(page) for page in provision.get("pdf_pages", [])),
                    str(provision.get("extracted_text") or ""), "2026-05-01",
                ]).encode("utf-8")
            ).hexdigest()[:20],
            "provision_id": provision["provision_id"],
            "provision_type": provision["provision_type"],
            "article_number": provision.get("article_number"),
            "parent_provision_id": provision.get("parent_provision_id"),
            "text": provision.get("extracted_text"),
            "effective_from": None,
            "effective_to": None,
            "snapshot_as_of": "2026-05-01",
            "source_amendment": None,
            "source_section": None,
            "source_reference": {
                "source_document": provision.get("source_document"),
                "source_sha256": provision.get("source_sha256"),
                "pdf_pages": provision.get("pdf_pages", []),
                "page_or_locator": provision.get("source_locator"),
            },
            "operation_type": "current_snapshot",
            "verification_status": "unverified",
            "provision_status": "snapshot_text",
            "evidence_coverage": None,
            "verification_notes": "Current snapshot extraction only. snapshot_as_of is the edition date, not an effective_from date or proof of continuous legal validity.",
        })
    event_versions = []
    for ordinal, row in enumerate(operation_rows):
        event_versions.append({
            "record_type": "amendment_version_candidate",
            "version_id": "candidate-" + hashlib.sha256(
                f"{ordinal}\0{row['amendment_number']}\0{row['section']}\0{row['target_provision_id']}\0{row['operation_label']}".encode("utf-8")
            ).hexdigest()[:20],
            "provision_id": row["target_provision_id"],
            "article_number": row["target_article_number"],
            "text": None,
            "effective_from": None,
            "effective_to": None,
            "snapshot_as_of": None,
            "amendment_number": row["amendment_number"],
            "source_amendment": row.get("source_document"),
            "source_section": row.get("section"),
            "source_reference": {
                "source_document": row.get("source_document"),
                "source_sha256": row.get("source_document_sha256"),
                "page_or_locator": row.get("source_pdf_page"),
            },
            "operation_type": row.get("operation_label"),
            "assent_date_metadata_unverified": row.get("assent_date_metadata"),
            "commencement_date_metadata_unverified": row.get("commencement_date_metadata_unverified"),
            "verification_status": "unverified",
            "provision_status": "unknown",
            "evidence_coverage": None,
            "verification_notes": "Operation metadata candidate only; no operative wording or effective interval is asserted.",
        })
    canonical = json.loads((ROOT / "processed/canonical/article_versions_pilot.json").read_text(encoding="utf-8"))
    dataset = {
        "dataset_id": "indian-constitution-full-provision-candidates-v1",
        "dataset_status": "engineering inventory; embedded canonical pilot records retain their existing legal status",
        "current_snapshot_as_of": "2026-05-01",
        "current_snapshot_source": "raw/constitution/Constitution_of_India_2024.pdf",
        "records": canonical["records"] + version_rows + event_versions,
        "record_counts": {
            "existing_canonical_records_copied_without_changes": len(canonical["records"]),
            "current_text_snapshot_candidates": len(version_rows),
            "amendment_version_candidates": len(event_versions),
            "total_records": len(canonical["records"]) + len(version_rows) + len(event_versions),
        },
        "canonical_pilot_source": "processed/canonical/article_versions_pilot.json",
        "legal_status_note": "Current snapshots and amendment candidates are unverified. Null effective dates mean unknown; snapshot_as_of is not a legal effective date. Existing canonical records are copied as-is.",
    }
    _write_json(OUT / "provision_versions.json", dataset)

    source_register = _build_amendment_source_coverage(source_rows)
    review_queue = _build_human_review_queue(
        provision_rows, operation_rows, source_register, canonical["records"],
    )

    amendment_stats = _amendment_operation_rows(
        {r.get("article_number") for r in provision_rows if r.get("provision_type") == "article"}, source_rows
    )[1]
    missing_documents = amendment_stats["numbered_act_files_missing_from_local_repository_1_to_106"]
    textless = [row["source_document"] for row in source_rows
                if row["document_type"] == "amendment_act" and row["pages_with_extractable_text"] == 0]
    unresolved = {
        "report_version": "1.0",
        "scope": "Full Constitution inventory evidence gaps; no new legal claims are verified by this report.",
        "current_snapshot_as_of": "2026-05-01",
        "missing_numbered_amendment_acts_1_to_106": missing_documents,
        "missing_numbered_amendment_act_count": len(missing_documents),
        "available_amendment_acts_without_extractable_text": textless,
        "operation_candidates_without_source_page_locator": [
            {"amendment_number": row["amendment_number"], "section": row["section"], "provision_id": row["target_provision_id"]}
            for row in operation_rows if row.get("source_pdf_page") is None
        ],
        "operation_candidates_without_effective_date_metadata": [
            {"amendment_number": row["amendment_number"], "section": row["section"], "provision_id": row["target_provision_id"]}
            for row in operation_rows if not row.get("commencement_date_metadata_unverified")
        ],
        "legacy_article_dataset_disagreement": {
            "articles_json_records": legacy["articles_json_records"],
            "articles_clean_json_records": legacy["articles_clean_json_records"],
            "overlap": legacy["overlapping_identifiers"],
            "different_overlapping_texts_after_whitespace_collapse": legacy["text_differs_after_whitespace_collapse"],
            "equal_overlapping_texts_after_whitespace_collapse": legacy["text_equal_after_whitespace_collapse"],
        },
        "unresolved_claims": [
            "Article heading candidates are not a validated count of legal Articles.",
            "Clause, subclause, and Schedule-entry boundaries are heuristic and need source-page review.",
            "The Second Schedule heading is absent from the current PDF text layer and is represented by a sequence-gap candidate.",
            "The original 1949 Constitution scan has no text layer; OCR and visual review remain outstanding beyond previously reviewed Article 174 evidence.",
            "Four amendment PDFs have no searchable text layer; OCR confidence and human review are unavailable.",
            "Missing numbered Acts and incomplete page/date evidence prevent exhaustive amendment histories.",
            "The 2026 consolidated snapshot proves an edition text snapshot on 2026-05-01 only; it does not establish uninterrupted validity before that date or after it.",
            "Generated current-text and amendment candidates are ineligible for System C. The separate verified dataset contains bounded Article 85 and Article 174 records; no broader historical coverage is established.",
        ],
    }
    _write_json(OUT / "unresolved_evidence.json", unresolved)
    return {
        "provisions": len(provision_rows),
        "current_text_snapshot_candidates": len(version_rows),
        "amendment_events": len(operation_rows),
        "amendment_version_candidates": len(event_versions),
        "version_dataset_records": len(dataset["records"]),
        "unresolved_missing_acts": len(missing_documents),
        "amendment_source_coverage_records": len(source_register["records"]),
        "human_review_tasks": review_queue["task_count"],
    }


def build_inventory() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    all_pages: list[dict] = []
    source_rows: list[dict] = []
    current_pages: list[str | None] | None = None
    current_relative = "raw/constitution/Constitution_of_India_2024.pdf"
    other_primary_pdfs = sorted(
        path for path in (ROOT / "raw" / "sources").glob("*.pdf")
        if path.resolve() != ORIGINAL_PDF.resolve()
    )
    source_paths = [CURRENT_PDF, ORIGINAL_PDF, *other_primary_pdfs, *sorted(AMENDMENTS_DIR.glob("*.pdf"))]
    for path in source_paths:
        relative = path.resolve().relative_to(ROOT.resolve()).as_posix()
        pages, page_stats = _pdf_text_pages(path)
        digest = _sha256(path)
        kind = ("consolidated_constitution" if path == CURRENT_PDF else
                "original_constitution_scan" if path == ORIGINAL_PDF else
                "amendment_act" if path.parent == AMENDMENTS_DIR else "other_primary_source_pdf")
        num_match = re.match(r"(\d+)_Amendment_(\d{4})", path.stem)
        source_row = {
            "source_document": relative,
            "document_type": kind,
            "document_title": page_stats.pop("pdf_metadata_title") or path.stem,
            "size_bytes": path.stat().st_size,
            "sha256": digest,
            "pdf_page_count": page_stats["page_count"],
            "pages_with_extractable_text": page_stats["pages_with_extractable_text"],
            "pages_without_extractable_text": page_stats["pages_without_extractable_text"],
            "extracted_character_count": page_stats["extracted_character_count"],
            "amendment_number_from_filename": int(num_match.group(1)) if num_match else None,
            "amendment_year_from_filename": int(num_match.group(2)) if num_match else None,
            "ocr_performed_by_this_inventory": False,
            "legal_verification_status": "unverified_document_inventory",
        }
        source_rows.append(source_row)
        all_pages.extend(_page_records(relative, digest, pages, kind))
        if path == CURRENT_PDF:
            current_pages = pages
    if current_pages is None:
        raise FileNotFoundError(CURRENT_PDF)
    current_digest = next(row["sha256"] for row in source_rows if row["source_document"] == current_relative)
    provisions, extraction_stats = extract_current_provisions(current_pages, current_relative, current_digest)
    body_article_ids = {row["article_number"] for row in provisions if row.get("provision_type") == "article"}
    provisions, toc_stats = _add_toc_only_article_placeholders(
        provisions, current_pages, current_relative, current_digest,
    )
    extraction_stats["body_article_heading_candidates"] = extraction_stats["article_heading_candidates"]
    extraction_stats["body_distinct_article_identifiers"] = len(body_article_ids)
    extraction_stats["contents_identifier_candidates"] = toc_stats["contents_identifier_candidates"]
    extraction_stats["contents_only_unresolved_placeholders"] = toc_stats["toc_only_article_placeholders_added"]
    extraction_stats["contents_only_unresolved_identifiers"] = toc_stats["toc_only_article_identifiers"]
    extraction_stats["body_only_identifiers_not_listed_in_contents"] = toc_stats["body_only_article_identifiers"]
    extraction_stats["distinct_article_identifiers"] = len(body_article_ids) + toc_stats["toc_only_article_placeholders_added"]
    extraction_stats["article_identifier_union_count"] = extraction_stats["distinct_article_identifiers"]
    inventory_rows = all_pages + provisions
    inventory_rows.sort(key=lambda row: (
        row.get("source_document", ""),
        row.get("pdf_pages", [row.get("page_number", 0)])[0] if row.get("pdf_pages") else row.get("page_number", 0),
        row.get("record_type", ""), row.get("provision_id", ""),
    ))
    article_ids = {r["article_number"] for r in provisions if r.get("provision_type") == "article"}
    operation_rows, operation_stats = _amendment_operation_rows(article_ids, source_rows)
    legacy = _legacy_reconciliation()
    canonical = json.loads((ROOT / "processed/canonical/article_versions_pilot.json").read_text(encoding="utf-8"))
    canonical_statuses = Counter(x.get("verification_status", "missing_status") for x in canonical["records"])
    verified_dataset = json.loads(VERIFIED_DATASET.read_text(encoding="utf-8"))
    verified_dataset_statuses = Counter(x.get("verification_status", "missing_status") for x in verified_dataset["records"])
    runtime_eligible = [x for x in verified_dataset["records"] if x.get("verification_status") == "verified"]
    candidate_versions = json.loads((ROOT / "processed/article_versions.json").read_text(encoding="utf-8"))
    candidate_statuses = Counter(x.get("verification_status", "no_status_field") for x in candidate_versions)
    source_stats = {
        "documents": len(source_rows),
        "pdf_pages": sum(x["pdf_page_count"] for x in source_rows),
        "pages_with_extractable_text": sum(x["pages_with_extractable_text"] for x in source_rows),
        "pages_without_extractable_text": sum(x["pages_without_extractable_text"] for x in source_rows),
        "amendment_act_pdfs": sum(x["document_type"] == "amendment_act" for x in source_rows),
    }
    expanded_stats = _build_expanded_outputs(inventory_rows, operation_rows, source_rows, legacy)
    source_register = json.loads((OUT / "amendment_source_coverage.json").read_text(encoding="utf-8"))
    review_queue = json.loads((OUT / "human_review_queue.json").read_text(encoding="utf-8"))
    version_records = json.loads((OUT / "provision_versions.json").read_text(encoding="utf-8"))["records"]
    body_only_rows = [row for row in provisions if row.get("provision_type") == "article"
                      and row.get("article_number") in toc_stats["body_only_article_identifiers"]]
    toc_only_rows = [row for row in provisions if row.get("extraction_status") == "contents_listed_body_text_unresolved"]
    toc_reconciliation = {
        "reconciliation_version": "1.0",
        "source_document": current_relative,
        "source_sha256": current_digest,
        "contents_pdf_pages": [4, 30],
        "body_article_heading_candidates": len(body_article_ids),
        "contents_article_identifier_candidates": toc_stats["contents_identifier_candidates"],
        "body_identifiers_also_listed_in_contents": len(body_article_ids) - len(body_only_rows),
        "contents_only_unresolved_count": len(toc_only_rows),
        "body_only_count": len(body_only_rows),
        "identifier_union_count": len(body_article_ids) + len(toc_only_rows),
        "contents_only_unresolved": [
            {"article_number": row["article_number"], "source_contents_identifier": row.get("source_contents_identifier"),
             "pdf_page": row["pdf_pages"][0], "source_locator": row["source_locator"],
             "contents_heading_excerpt": row.get("contents_heading_excerpt"),
             "body_text_status": "not_resolved_by_current_body_parser"}
            for row in toc_only_rows
        ],
        "body_only_not_listed_in_contents": [
            {"article_number": row["article_number"], "pdf_pages": row["pdf_pages"],
             "source_locator": row["source_locator"], "extraction_status": row["extraction_status"],
             "verification_note": row["verification_note"]}
            for row in body_only_rows
        ],
        "contents_explanatory_annotation_excluded": "The Contents text includes an explanatory note beginning '232. Articles 230, 231 and 232 substituted by articles 230 and 231'; it is not counted as a distinct Article heading.",
        "status": "automated_identifier_comparison_complete_manual_body_and_page_review_pending",
        "limitation": "Contents entries establish only that the identifier is listed in this edition. Null-text placeholders make no claim about operative wording, current legal status, or historical validity. Article identifiers printed with hyphens are normalized only for set comparison; their printed form is preserved in source_contents_identifier.",
    }
    _write_json(OUT / "article_toc_reconciliation.json", toc_reconciliation)
    report = {
        "report_version": "1.0",
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "inventory_scope": "All local raw PDFs under raw/constitution, raw/sources, and raw/amendments; current-provision extraction from the consolidated Constitution PDF; legacy operation/version metadata mapped without verification.",
        "source_document_inventory": "source_document_inventory.json",
        "provision_page_inventory": "provision_inventory.jsonl",
        "amendment_operation_map": "amendment_operation_map.jsonl",
        "provisions_export": "provisions.jsonl",
        "amendment_events_export": "amendment_events.jsonl",
        "provision_versions_export": "provision_versions.json",
        "unresolved_evidence_export": "unresolved_evidence.json",
        "article_toc_reconciliation": "article_toc_reconciliation.json",
        "amendment_source_coverage": "amendment_source_coverage.json",
        "human_review_queue": "human_review_queue.json",
        "expanded_dataset_counts": expanded_stats,
        "legacy_reconciliation": "legacy_article_dataset_reconciliation.json",
        "current_text_extraction": {
            **source_stats,
            **extraction_stats,
            "page_text_records": len(all_pages),
            "provision_records_total": len(provisions),
            "distinct_article_identifiers": len(article_ids),
            "schedules_in_current_consolidated_text": extraction_stats["schedule_heading_candidates"],
            "contents_article_identifier_candidates": extraction_stats["contents_identifier_candidates"],
            "contents_only_unresolved_placeholders": extraction_stats["contents_only_unresolved_placeholders"],
            "body_only_article_identifiers_not_listed_in_contents": extraction_stats["body_only_identifiers_not_listed_in_contents"],
            "article_identifier_union_count": extraction_stats["article_identifier_union_count"],
            "current_text_record_legal_status": "unverified extraction; not historical verification",
            "coverage_boundary_note": "Page-level source text is recorded for all local PDF pages. Article headings are parsed from consolidated PDF pages 32–283; Schedule headings are parsed across the full consolidated PDF. Structural boundaries and text-layer fidelity still require review.",
        },
        "legacy_dataset_reconciliation": {
            "articles_json_records": legacy["articles_json_records"],
            "articles_clean_json_records": legacy["articles_clean_json_records"],
            "overlap": legacy["overlapping_identifiers"],
            "only_in_articles_json": len(legacy["only_in_articles_json"]),
            "only_in_articles_clean_json": len(legacy["only_in_articles_clean_json"]),
            "overlapping_text_equal_after_whitespace_collapse": legacy["text_equal_after_whitespace_collapse"],
            "overlapping_text_different_after_whitespace_collapse": legacy["text_differs_after_whitespace_collapse"],
            "resolution": legacy["decision"],
        },
        "amendment_mapping_coverage": operation_stats,
        "amendment_source_coverage": {
            "register": "amendment_source_coverage.json",
            "total_numbered_acts": len(source_register["records"]),
            "availability_counts": source_register["count_by_availability_status"],
            "source_date_status_note": "Legacy metadata dates are copied as unverified candidates and are not legal commencement determinations.",
        },
        "human_review_queue": {
            "file": "human_review_queue.json",
            "task_count": review_queue["task_count"],
            "tasks_by_type": review_queue["tasks_by_type"],
        },
        "historical_version_candidate_coverage": {
            "legacy_candidate_records": len(candidate_versions),
            "distinct_article_identifiers": len({str(x.get("article")) for x in candidate_versions}),
            "records_with_text_field": sum("text" in x for x in candidate_versions),
            "records_without_effective_from": sum(not x.get("effective_from") for x in candidate_versions),
            "records_with_explicit_verification_status": sum("verification_status" in x for x in candidate_versions),
            "verification_status_values": dict(candidate_statuses),
            "interpretation": "Operation-derived metadata candidates only; not legal text versions and not eligible for System C.",
        },
        "canonical_historical_versions": {
            "record_count": len(canonical["records"]),
            "article_identifiers": sorted({x["article_number"] for x in canonical["records"]}),
            "status_counts": dict(canonical_statuses),
            "with_evidence_coverage": sum(bool(x.get("evidence_coverage")) for x in canonical["records"]),
            "verified_article174_versions": sum(x.get("verification_status") == "verified" for x in canonical["records"] if x.get("article_number") == "174"),
            "partially_verified_article21a45_records": sum(x.get("verification_status") == "partially_verified" for x in canonical["records"] if x.get("article_number") in {"21A", "45"}),
            "fully_verified_historical_versions": sum(x.get("verification_status") == "verified" for x in canonical["records"]),
            "partially_verified_historical_versions": sum(x.get("verification_status") == "partially_verified" for x in canonical["records"]),
            "unverified_historical_versions": sum(x.get("verification_status") == "unverified" for x in canonical["records"]),
        },
        "runtime_temporal_dataset": {
            "path": str(VERIFIED_DATASET.relative_to(ROOT)),
            "record_count": len(verified_dataset["records"]),
            "status_counts": dict(verified_dataset_statuses),
            "eligible_verified_version_count": len(runtime_eligible),
            "eligible_article_identifiers": sorted({x["article_number"] for x in runtime_eligible}),
            "evidence_cutoffs": {
                x["version_id"]: (x.get("evidence_coverage") or {}).get("verified_through")
                for x in runtime_eligible
            },
            "interpretation": "Runtime eligibility from the separate verified dataset; not Constitution-wide history coverage.",
        },
        "historical_version_status_counts_all_records": dict(Counter(
            row.get("verification_status", "missing_status") for row in version_records
        )),
        "pilot_export_system_c_eligible_version_count": sum(
            row.get("verification_status") == "verified" for row in version_records
        ),
        "system_c_eligible_version_count": len(runtime_eligible),
        "blockers": [
            "88 numbered Amendment Act PDFs from 1–106 are absent locally; selected operations cannot establish exhaustive amendment histories.",
            "Four local Amendment Act PDFs have no extractable text layer; this inventory does not perform OCR. The 14 text-layer PDFs are not individually verified primary-source copies by this inventory.",
            "The 1949 Constitution scan is image-only; page placeholders are recorded but its legal text was not OCR-extracted here.",
            "Act metadata and parser operations lack consistent section-level primary-source page locators and commencement evidence.",
            "Historical versions for the rest of the Article inventory have not been reconstructed or legally reviewed.",
            "The 2026 consolidated edition's page images and extracted text still require targeted validation before exact-text claims are verified.",
            "Thirteen Article identifiers occur in the consolidated Contents but were not resolved by the body parser; their inventory records intentionally have null operative text.",
            "Two body Article candidates, 132A and 371B, do not appear in the Contents list and require omission/history context review.",
        ],
    }
    _write_json(OUT / "source_document_inventory.json", source_rows)
    _write_jsonl(OUT / "provision_inventory.jsonl", inventory_rows)
    _write_jsonl(OUT / "amendment_operation_map.jsonl", operation_rows)
    _write_json(OUT / "legacy_article_dataset_reconciliation.json", legacy)
    _write_json(OUT / "coverage_report.json", report)
    return report


def main(argv=None) -> int:
    import argparse
    global OUT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir", type=Path, default=OUT,
        help="Output directory under the project root (defaults to processed/full_corpus).",
    )
    args = parser.parse_args(argv)
    output_dir = args.output_dir.resolve()
    if not output_dir.is_relative_to(ROOT):
        parser.error("--output-dir must stay inside the project root")
    # Helper writers share OUT; change it only for this process invocation so
    # a corrected inventory can be generated beside, not over, the frozen v1.
    OUT = output_dir
    report = build_inventory()
    current = report["current_text_extraction"]
    print("Inventory complete (extraction only; no new legal versions verified).")
    print(f"PDFs: {current['documents']}; pages: {current['pdf_pages']}; text pages: {current['pages_with_extractable_text']}")
    print(f"Article candidates: {current['distinct_article_identifiers']}; schedules: {current['schedules_in_current_consolidated_text']}; clause candidates: {current['heuristic_clause_records']}; schedule-entry candidates: {current['heuristic_schedule_entry_records']}")
    print(f"Legacy operation candidates: {report['amendment_mapping_coverage']['operation_candidate_records']} across {report['amendment_mapping_coverage']['distinct_target_article_identifiers']} Article IDs")
    print(f"Wrote outputs beneath {OUT.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
