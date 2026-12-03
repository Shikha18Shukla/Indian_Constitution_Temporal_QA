"""Create a non-destructive source-occurrence identity layer over inventory_v2.

This does not repair or adjudicate legal text. It preserves all source rows,
adds unique candidate-record IDs, and makes known structural review states
explicit. The v2 inventory and its candidate index are never overwritten.
"""

from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "processed" / "full_corpus" / "inventory_v2" / "provision_inventory.jsonl"
OUT_DIR = ROOT / "processed" / "full_corpus" / "inventory_v3"
OUTPUT = OUT_DIR / "provision_inventory.jsonl"
MANIFEST = OUT_DIR / "candidate_identity_manifest.json"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _page_tuple(row: dict) -> tuple[int, ...]:
    if row.get("record_type") == "source_page":
        page = row.get("page_number")
        return (page,) if isinstance(page, int) else ()
    pages = row.get("pdf_pages")
    return tuple(pages) if isinstance(pages, list) else ()


def build(source: Path = SOURCE, output: Path = OUTPUT, manifest_path: Path = MANIFEST) -> dict:
    raw_lines = [line for line in Path(source).read_text(encoding="utf-8").splitlines() if line.strip()]
    original_rows = [json.loads(line) for line in raw_lines]
    provision_rows = [row for row in original_rows if row.get("record_type") == "provision"]
    id_counts = Counter(str(row.get("provision_id")) for row in provision_rows)
    occurrences: defaultdict[tuple, int] = defaultdict(int)
    output_rows = []
    id_seen = set()
    placeholder_count = 0
    placeholder_omitted_hint_count = 0

    for row in original_rows:
        enriched = dict(row)
        original_canonical = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        enriched["source_row_sha256"] = sha256(original_canonical)
        pages = _page_tuple(row)
        if row.get("record_type") == "provision":
            text = row.get("extracted_text")
            text_hash = sha256((text or "").encode("utf-8"))
            base = (
                row.get("source_document"), row.get("source_sha256"),
                str(row.get("provision_id") or ""), pages, text_hash,
            )
            occurrences[base] += 1
            identity_material = json.dumps(
                [*base[:3], list(pages), text_hash, occurrences[base]],
                ensure_ascii=False, separators=(",", ":"),
            ).encode("utf-8")
            candidate_id = "candidate-row-" + sha256(identity_material)[:24]
            if candidate_id in id_seen:
                raise ValueError(f"candidate_record_id collision: {candidate_id}")
            id_seen.add(candidate_id)
            enriched["candidate_record_id"] = candidate_id
            enriched["candidate_identity_method"] = "source_hash+provision_id+pages+text_hash+identical_occurrence"
            enriched["duplicate_provision_id_candidate"] = id_counts[str(row.get("provision_id"))] > 1
            enriched["duplicate_provision_id_group_size"] = id_counts[str(row.get("provision_id"))]
            enriched["part_assignment_status"] = "not_recorded_pending_source_review"
            enriched["parent_assignment_status"] = (
                "parser_candidate_requires_review" if row.get("parent_provision_id")
                else "unresolved_not_inferred"
            )
            if row.get("provision_type", "").startswith("schedule"):
                enriched["schedule_assignment_status"] = (
                    "sequence_gap_candidate" if row.get("extraction_status") == "schedule_sequence_gap_candidate"
                    else "source_page_candidate_not_fully_reviewed"
                )
            if row.get("extraction_status") == "contents_listed_body_text_unresolved":
                placeholder_count += 1
                excerpt = str(row.get("contents_heading_excerpt") or "")
                omitted_marker = "omitted" in excerpt.casefold()
                enriched["contents_omitted_marker_present"] = omitted_marker
                enriched["contents_status_note"] = (
                    "Contents text contains an omitted marker; this is only a source-text hint, not legal-status verification."
                    if omitted_marker else
                    "No omitted marker recorded in the Contents excerpt; body text and legal status remain unresolved."
                )
                placeholder_omitted_hint_count += int(omitted_marker)
        output_rows.append(enriched)

    if len(output_rows) != len(original_rows):
        raise AssertionError("v3 must preserve every input inventory row")
    if len(id_seen) != len(provision_rows):
        raise AssertionError("each provision row must receive one unique candidate identity")

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="\n") as stream:
        for row in output_rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")

    duplicate_groups = sum(count > 1 for count in id_counts.values())
    duplicate_rows = sum(count - 1 for count in id_counts.values() if count > 1)
    summary = {
        "inventory_version": "inventory_v3_source_occurrence_identity",
        "status": "unverified_extraction_candidates_only",
        "input_path": Path(source).resolve().relative_to(ROOT).as_posix(),
        "input_sha256": sha256(Path(source).read_bytes()),
        "output_path": output.resolve().relative_to(ROOT).as_posix(),
        "output_sha256": sha256(output.read_bytes()),
        "input_row_count": len(original_rows),
        "output_row_count": len(output_rows),
        "provision_candidate_rows": len(provision_rows),
        "unique_candidate_record_ids": len(id_seen),
        "duplicate_provision_id_groups_preserved": duplicate_groups,
        "duplicate_provision_id_extra_rows_preserved": duplicate_rows,
        "contents_only_placeholders_preserved": placeholder_count,
        "contents_only_placeholders_with_printed_omitted_hint": placeholder_omitted_hint_count,
        "schedule_heading_page_ranges": {
            row["schedule_id"]: row.get("pdf_pages")
            for row in output_rows
            if row.get("record_type") == "provision" and row.get("provision_type") == "schedule"
        },
        "source_page_refs_preserved": True,
        "text_preserved_by_source_row_hash": True,
        "deduplication_performed": False,
        "legal_status_promotions": 0,
        "known_unresolved": [
            "The Second Schedule heading is not extractable from the text layer; its sequence-gap candidate is not asserted as a visually printed heading.",
            "No Part assignments are created; current Part hierarchy needs page-checked extraction.",
            "Parent/clause relationships remain parser candidates or unresolved; duplicate identifiers remain separate rows.",
            "Contents-only omitted markers do not prove operative legal status or effective dates.",
            "No clause, proviso, Article or Schedule text has been promoted to legally verified status.",
        ],
    }
    manifest_path = Path(manifest_path)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, indent=2))
