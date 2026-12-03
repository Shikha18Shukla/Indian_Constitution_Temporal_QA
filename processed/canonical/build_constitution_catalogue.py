"""Build a Constitution-wide catalogue from the frozen extraction inventory.

The catalogue is an *evidence map*, not a legal verification record. Every
amendment relationship stays ``unverified_candidate`` unless a separate,
page-level verification pass promotes it. The builder is deterministic and
never rewrites the source inventory, canonical pilot, indexes, or results.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import date
import hashlib
import io
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
PROVISIONS_PATH = ROOT / "processed" / "full_corpus" / "provisions.jsonl"
VERSIONS_PATH = ROOT / "processed" / "full_corpus" / "provision_versions.json"
NOTES_PATH = ROOT / "processed" / "amendment_notes.json"
OPERATIONS_PATH = ROOT / "processed" / "amendment_operations.json"
COVERAGE_PATH = ROOT / "processed" / "full_corpus" / "amendment_source_coverage.json"
METADATA_PATH = ROOT / "processed" / "amendment_metadata.json"
AMENDMENTS_PATH = ROOT / "processed" / "amendments.json"
PILOT_PATH = ROOT / "processed" / "canonical" / "article_versions_pilot.json"
VERIFIED_DATASET_PATH = ROOT / "processed" / "canonical" / "article_versions_verified.json"
DEFAULT_OUTPUT = ROOT / "processed" / "canonical" / "constitution_catalogue.json"

CATALOGUE_ID = "indian-constitution-constitution-wide-catalogue-v1"
INTERVAL_CONVENTION = "[effective_from, effective_to)"

ONES = {
    "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6,
    "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10, "eleventh": 11,
    "twelfth": 12, "thirteenth": 13, "fourteenth": 14, "fifteenth": 15,
    "sixteenth": 16, "seventeenth": 17, "eighteenth": 18, "nineteenth": 19,
}
TENS = {
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60,
    "seventy": 70, "eighty": 80, "ninety": 90,
}
TENS_ORDINAL = {
    "twentieth": 20, "thirtieth": 30, "fortieth": 40, "fiftieth": 50,
    "sixtieth": 60, "seventieth": 70, "eightieth": 80, "ninetieth": 90,
}
UNITS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9,
}


def act_number(name: object) -> int | None:
    """Parse an ordinal Amendment Act number from a legacy note title."""
    if not isinstance(name, str):
        return None
    match = re.search(r"\((.*?)\s+amendment\)", name.lower())
    if not match:
        return None
    total = 0
    for word in match.group(1).replace("-", " ").split():
        if word == "and":
            continue
        if word in UNITS:
            total += UNITS[word]
        elif word == "ten":
            total += 10
        elif word == "hundred":
            total *= 100
        elif word == "hundredth":
            total = 100
        elif word in TENS_ORDINAL:
            total += TENS_ORDINAL[word]
        elif word in ONES:
            total += ONES[word]
        elif word in TENS:
            total += TENS[word]
        else:
            return None
    return total or None


def _read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON in {path} line {line_number}: {exc}") from exc
            if isinstance(row, dict):
                rows.append(row)
    return rows


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _section(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _article_key(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip().upper()
    return text or None


def _surface_form(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _date(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return None
    return parsed.isoformat() if parsed.isoformat() == value else None


def build_catalogue(
    provisions_path: Path = PROVISIONS_PATH,
    versions_path: Path = VERSIONS_PATH,
    notes_path: Path = NOTES_PATH,
    operations_path: Path = OPERATIONS_PATH,
    coverage_path: Path = COVERAGE_PATH,
    metadata_path: Path = METADATA_PATH,
    amendments_path: Path = AMENDMENTS_PATH,
    pilot_path: Path = PILOT_PATH,
    verified_dataset_path: Path = VERIFIED_DATASET_PATH,
) -> dict:
    provisions = _read_jsonl(provisions_path)
    versions = json.loads(versions_path.read_text(encoding="utf-8"))
    notes = json.loads(notes_path.read_text(encoding="utf-8"))
    operations = json.loads(operations_path.read_text(encoding="utf-8"))
    coverage = json.loads(coverage_path.read_text(encoding="utf-8"))
    legacy_metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    legacy_amendments = json.loads(amendments_path.read_text(encoding="utf-8"))
    pilot = json.loads(pilot_path.read_text(encoding="utf-8"))
    verified_dataset = json.loads(verified_dataset_path.read_text(encoding="utf-8"))

    articles = [row for row in provisions if row.get("provision_type") == "article"]
    schedules = [row for row in provisions if row.get("provision_type") == "schedule"]
    type_counts = Counter(row.get("provision_type") for row in provisions)

    article_rows = []
    for row in articles:
        text = row.get("extracted_text")
        text_available = isinstance(text, str) and bool(text.strip())
        article_rows.append({
            "article_number": row.get("article_number"),
            "provision_id": row.get("provision_id"),
            "title": row.get("title_candidate"),
            "text_available": text_available,
            "text_characters": len(text) if text_available else 0,
            "extraction_status": row.get("extraction_status"),
            "source_document": row.get("source_document"),
            "source_locator": row.get("source_locator"),
            "pdf_pages": row.get("pdf_pages") or [],
            "extraction_verification_status": "text_layer_extraction_only",
            "legal_verification_status": "unverified",
            "record_sha256": hashlib.sha256(
                json.dumps(row, sort_keys=True, ensure_ascii=False).encode("utf-8")
            ).hexdigest(),
        })
    article_rows.sort(key=_article_sort_key)

    schedule_rows = []
    for row in schedules:
        text = row.get("extracted_text")
        schedule_rows.append({
            "provision_id": row.get("provision_id"),
            "title": row.get("title_candidate"),
            "text_available": isinstance(text, str) and bool(text.strip()),
            "text_characters": len(text) if isinstance(text, str) else 0,
            "source_document": row.get("source_document"),
            "source_locator": row.get("source_locator"),
            "legal_verification_status": "unverified",
        })

    # Coverage records: 106 Act slots.
    coverage_by_act = {row["amendment_number"]: row for row in coverage["records"]}
    metadata_by_act = {row["amendment_number"]: row for row in legacy_metadata}
    affected_by_act = {row["amendment_number"]: row.get("affected_articles", []) for row in legacy_amendments}

    # Build candidate events from notes and structured operations.
    events: dict[tuple[str, int, str | None], dict] = {}

    def ensure_event(article: str, number: int, section: str | None) -> dict:
        key = (article, number, section)
        if key not in events:
            events[key] = {
                "event_id": "event-" + hashlib.sha256(
                    f"{article}\0{number}\0{section}".encode("utf-8")
                ).hexdigest()[:20],
                "article_number": article,
                "provision_id": f"article:{article}",
                "amendment_number": number,
                "source_section": section,
                "operation_candidate": None,
                "effective_from_candidate": None,
                "effective_date_conflict": False,
                "provenance": [],
                "verification_status": "unverified_candidate",
                "verification_note": (
                    "Candidate relationship extracted from legacy notes/operations; "
                    "not checked against the amending Act page or a commencement notification."
                ),
            }
        return events[key]

    for note in notes:
        number = act_number(note.get("amendment_name"))
        article = _article_key(note.get("article"))
        if number is None or article is None:
            continue
        event = ensure_event(article, number, _section(note.get("section")))
        effective = _date(note.get("effective_date"))
        note_text = note.get("note") if isinstance(note.get("note"), str) else ""
        if effective:
            if event["effective_from_candidate"] is None:
                event["effective_from_candidate"] = effective
            elif event["effective_from_candidate"] != effective:
                event["effective_date_conflict"] = True
        event["provenance"].append({
            "source_type": "consolidated_footnote",
            "source_document": "raw/constitution/Constitution_of_India_2024.pdf",
            "note_excerpt": re.sub(r"\s+", " ", note_text).strip()[:500],
            "effective_date_claimed": effective,
        })

    for operation in operations:
        article = _article_key(operation.get("article"))
        number = operation.get("amendment_number")
        if article is None or not isinstance(number, int):
            continue
        event = ensure_event(article, number, _section(operation.get("section")))
        operation_type = operation.get("operation")
        if isinstance(operation_type, str) and operation_type.strip():
            event["operation_candidate"] = operation_type.strip()
        event["provenance"].append({
            "source_type": "structured_operation",
            "source_document": "processed/amendment_operations.json",
            "operation": operation_type,
            "year": operation.get("year"),
        })

    event_rows = []
    for event in events.values():
        event["provenance_count"] = len(event["provenance"])
        event["has_primary_act_text"] = event["amendment_number"] in {
            1, 24, 25, 42, 44, 52, 61, 73, 74, 86, 91, 93, 104, 106
        }
        event_rows.append(event)
    event_rows.sort(key=lambda row: (row["amendment_number"], _article_sort_key(row), row["source_section"] or ""))

    events_by_article: defaultdict[str, list[dict]] = defaultdict(list)
    for event in event_rows:
        events_by_article[event["article_number"]].append(event)
    for row in article_rows:
        article_events = events_by_article.get(row["article_number"], [])
        row["amendment_event_count"] = len(article_events)
        row["amendment_numbers"] = sorted({event["amendment_number"] for event in article_events})
        row["has_any_amendment_evidence"] = bool(article_events)
        row["historical_versions_verified"] = 0

    # Act-level catalogue.
    events_by_act: defaultdict[int, list[dict]] = defaultdict(list)
    for event in event_rows:
        events_by_act[event["amendment_number"]].append(event)

    amendment_rows = []
    for number in range(1, 107):
        record = coverage_by_act.get(number, {})
        metadata = metadata_by_act.get(number, {})
        availability = record.get("availability_status") or "not_available_locally"
        local_text = availability == "local_pdf_text_layer_available_unreviewed"
        amendment_rows.append({
            "amendment_number": number,
            "title_candidate": (
                metadata.get("title") or record.get("act_title_candidate_from_legacy_metadata")
            ),
            "year_candidate": metadata.get("year") or record.get("year_candidate_from_legacy_metadata"),
            "availability_status": availability,
            "local_pdf": record.get("source_document"),
            "local_text_extractable": local_text,
            "pdf_page_count": record.get("pdf_page_count"),
            "pages_with_extractable_text": record.get("pages_with_extractable_text"),
            "assent_date_candidate": metadata.get("assent_date") or record.get("assent_date_candidate_from_legacy_metadata"),
            "commencement_date_candidate": (
                metadata.get("commencement_date") or record.get("commencement_date_candidate_from_legacy_metadata")
            ),
            "date_and_title_verification_status": "unverified_metadata_candidate",
            "mapping_event_count": len(events_by_act.get(number, [])),
            "mapping_articles": sorted({event["article_number"] for event in events_by_act.get(number, [])},
                                       key=_article_sort_key),
            "affected_articles_legacy_metadata": affected_by_act.get(number, []),
            "legacy_metadata_disagrees_with_events": sorted(
                set(affected_by_act.get(number, [])) - {event["article_number"] for event in events_by_act.get(number, [])},
                key=_article_sort_key,
            ),
        })

    # Historical version summary from the frozen inventory.
    version_records = versions["records"]
    verified = [row for row in version_records if row.get("verification_status") == "verified"]
    partial = [row for row in version_records if row.get("verification_status") == "partially_verified"]
    unverified = [row for row in version_records if row.get("verification_status") == "unverified"]
    pilot_by_status = Counter(row["verification_status"] for row in pilot["records"])

    current_text_gaps = [
        {
            "article_number": row["article_number"],
            "extraction_status": row["extraction_status"],
            "source_locator": row["source_locator"],
        }
        for row in article_rows if not row["text_available"]
    ]

    all_article_ids = {row["article_number"] for row in article_rows}
    mapped_article_ids = {event["article_number"] for event in event_rows}
    local_text_acts = {row["amendment_number"] for row in amendment_rows if row["local_text_extractable"]}
    local_text_articles: defaultdict[str, set[int]] = defaultdict(set)
    for event in event_rows:
        if event["amendment_number"] in local_text_acts:
            local_text_articles[event["article_number"]].add(event["amendment_number"])
    closed_set = sorted(
        (
            article for article, acts in local_text_articles.items()
            if article in all_article_ids and acts
            and acts == {event["amendment_number"] for event in events_by_article.get(article, [])}
        ),
        key=_article_sort_key,
    )
    acts_without_local_or_note = sorted(
        set(range(1, 107)) - local_text_acts - set(events_by_act)
    )

    current_text_available = sum(1 for row in article_rows if row["text_available"])
    counts = {
        "amendment_acts_in_scope": 106,
        "amendment_acts_local_pdf_text": len(local_text_acts),
        "amendment_acts_local_pdf_without_text": sum(
            1 for row in amendment_rows if row["availability_status"] == "local_pdf_without_extractable_text"
        ),
        "amendment_acts_not_available_locally": sum(
            1 for row in amendment_rows if row["availability_status"] == "not_available_locally"
        ),
        "article_identifiers": len(article_rows),
        "article_identifiers_with_text": current_text_available,
        "article_identifiers_without_text": len(current_text_gaps),
        "numbered_article_slots": 395,
        "schedules": len(schedule_rows),
        "provision_records": len(provisions),
        "provision_records_with_text": sum(
            1 for row in provisions
            if isinstance(row.get("extracted_text"), str) and row["extracted_text"].strip()
        ),
        "provision_types": dict(sorted(type_counts.items())),
        "amendment_events": len(event_rows),
        "amendment_events_with_effective_date": sum(
            1 for row in event_rows if row["effective_from_candidate"]
        ),
        "amendment_events_with_date_conflict": sum(
            1 for row in event_rows if row["effective_date_conflict"]
        ),
        "amendment_events_with_primary_act_text": sum(
            1 for row in event_rows if row["has_primary_act_text"]
        ),
        "amendment_events_corroborated": sum(
            1 for row in event_rows
            if len({item["source_type"] for item in row["provenance"]}) > 1
        ),
        "articles_with_any_amendment_evidence": len(mapped_article_ids),
        "articles_without_amendment_evidence": len(all_article_ids - mapped_article_ids),
        "acts_without_local_pdf_or_note_evidence": len(acts_without_local_or_note),
        "closed_set_candidate_articles": len(closed_set),
        "historical_version_records": len(version_records),
        "historical_versions_verified": len(verified),
        "historical_versions_partially_verified": len(partial),
        "historical_versions_unverified": len(unverified),
        "canonical_pilot_records": len(pilot["records"]),
        "canonical_pilot_verified": pilot_by_status.get("verified", 0),
        "canonical_pilot_partially_verified": pilot_by_status.get("partially_verified", 0),
        "verified_dataset_records": len(verified_dataset["records"]),
        "verified_dataset_verified": sum(
            1 for row in verified_dataset["records"] if row.get("verification_status") == "verified"
        ),
        "verified_dataset_partially_verified": sum(
            1 for row in verified_dataset["records"] if row.get("verification_status") == "partially_verified"
        ),
        "verified_dataset_verified_articles": len({
            row.get("article_number") for row in verified_dataset["records"]
            if row.get("verification_status") == "verified"
        }),
    }

    return {
        "catalogue_id": CATALOGUE_ID,
        "generated": "2026-12-03",
        "interval_convention": INTERVAL_CONVENTION,
        "status": "extraction_and_candidate_map_not_legal_verification",
        "coverage_note": (
            "Current text is a text-layer extraction of the official consolidated edition. "
            "Amendment events are candidates from consolidated footnotes and legacy operations. "
            "Only records explicitly marked verified in the canonical verified dataset may be retrieved as law. "
            "That dataset currently contains bounded records for Articles 39A, 43A, 48A, 52, 56, 57, 63, 85, 134A and 174, with four "
            "partially verified Article 21A/45 records retained but excluded. It is not Constitution-wide history coverage. "
            "The records for Articles 39A, 43A, 48A and 134A rely on the official consolidated Article annotations for "
            "effective-date/history support; underlying commencement Gazette facsimiles and explicit assent/publication "
            "provenance were not inspected. Article 51A is excluded because the scanned Act and consolidation differ in "
            "the spelling of clauses (e) and (h). All evidence coverage is bounded to each record's stated cutoff; no later "
            "validity is claimed."
        ),
        "sources": {
            "provisions": {"path": str(PROVISIONS_PATH.relative_to(ROOT)), "sha256": _sha256(PROVISIONS_PATH)},
            "versions": {"path": str(VERSIONS_PATH.relative_to(ROOT)), "sha256": _sha256(VERSIONS_PATH)},
            "notes": {"path": str(NOTES_PATH.relative_to(ROOT)), "sha256": _sha256(NOTES_PATH)},
            "operations": {"path": str(OPERATIONS_PATH.relative_to(ROOT)), "sha256": _sha256(OPERATIONS_PATH)},
            "coverage": {"path": str(COVERAGE_PATH.relative_to(ROOT)), "sha256": _sha256(COVERAGE_PATH)},
            "pilot": {"path": str(PILOT_PATH.relative_to(ROOT)), "sha256": _sha256(PILOT_PATH)},
            "verified_dataset": {
                "path": str(VERIFIED_DATASET_PATH.relative_to(ROOT)),
                "sha256": _sha256(VERIFIED_DATASET_PATH),
            },
        },
        "counts": counts,
        "articles": article_rows,
        "schedules": schedule_rows,
        "amendments": amendment_rows,
        "amendment_events": event_rows,
        "current_text_gaps": current_text_gaps,
        "closed_set_candidate_articles": closed_set,
        "acts_without_local_pdf_or_note_evidence": acts_without_local_or_note,
        "historical_versions": {
            "verified": [
                {
                    "version_id": row.get("version_id"),
                    "article_number": row.get("article_number"),
                    "effective_from": row.get("effective_from"),
                    "effective_to": row.get("effective_to"),
                    "verification_status": row.get("verification_status"),
                }
                for row in verified
            ],
            "partially_verified": [
                {
                    "version_id": row.get("version_id"),
                    "article_number": row.get("article_number"),
                    "effective_from": row.get("effective_from"),
                    "effective_to": row.get("effective_to"),
                    "verification_status": row.get("verification_status"),
                }
                for row in partial
            ],
            "unverified_candidates": len(unverified),
            "verified_dataset": [
                {
                    "version_id": row.get("version_id"),
                    "article_number": row.get("article_number"),
                    "effective_from": row.get("effective_from"),
                    "effective_to": row.get("effective_to"),
                    "verification_status": row.get("verification_status"),
                    "evidence_verified_through": (
                        row.get("evidence_coverage", {}) or {}
                    ).get("verified_through"),
                }
                for row in verified_dataset["records"]
            ],
        },
    }


def _article_sort_key(row: dict | str) -> tuple[int, str]:
    value = str(row.get("article_number") or "") if isinstance(row, dict) else str(row)
    match = re.match(r"^(\d+)(.*)$", value)
    if not match:
        return (9999, value)
    return (int(match.group(1)), match.group(2))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build the Constitution-wide evidence catalogue.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)
    catalogue = build_catalogue()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(catalogue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(catalogue["counts"], ensure_ascii=False, indent=2))
    print(f"Wrote {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
