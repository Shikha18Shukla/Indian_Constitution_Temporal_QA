"""Build a traceable Stage 2 corpus manifest and unified event-candidate stream.

The provision inventory, candidate histories, source slots, operation leads and
commencement reviews remain distinct evidence classes. Only the separately
validated canonical runtime-version file is eligible for Temporal RAG.
"""

from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
from typing import Any

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "processed/full_corpus"
PHASE8 = DATA / "phase8"
OUTPUT_EVENTS = DATA / "temporal_event_candidates_stage2.jsonl"
OUTPUT_MANIFEST = DATA / "temporal_corpus_stage2.json"

INPUTS = {
    "provision_inventory": DATA / "current_text_provision_inventory.json",
    "candidate_provisions": PHASE8 / "phase6_candidate_reconciliation.jsonl",
    "source_ledger": DATA / "amendment_source_verification_ledger.json",
    "operation_map": DATA / "amendment_operation_source_map.jsonl",
    "section_locators": DATA / "amendment_section_locator_candidates.jsonl",
    "commencement": DATA / "commencement_reconciliation.json",
    "runtime_versions": ROOT / "processed/canonical/article_versions_verified_v2.json",
    "schedule_history_candidates": DATA / "schedule_history_candidates.json",
    "schedule_history_versions": DATA / "schedule_history_versions.json",
    "constitution_pdf": ROOT / "raw/sources/official/constitution/phase8/Constitution_of_India_as_on_2026-05-01_OFFICIAL_BROWSER_DOWNLOAD.pdf",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _event(event_id: str, event_type: str, number: int | None, evidence_status: str,
           source_record: dict[str, Any], evidence_class: str) -> dict[str, Any]:
    return {
        "event_candidate_id": event_id,
        "event_type": event_type,
        "amendment_number": number,
        "evidence_status": evidence_status,
        "legal_operation_status": "unverified",
        "evidence_class": evidence_class,
        "source_record": source_record,
    }


def build_event_rows() -> list[dict[str, Any]]:
    source_ledger = read_json(INPUTS["source_ledger"])
    operation_rows = read_jsonl(INPUTS["operation_map"])
    section_rows = read_jsonl(INPUTS["section_locators"])
    commencement = read_json(INPUTS["commencement"])
    rows: list[dict[str, Any]] = []

    for row in source_ledger["records"]:
        number = int(row["amendment_number"])
        rows.append(_event(
            f"act-source-{number:03d}", "amendment_act_source_slot", number,
            row["source_verification_status"], row,
            "source-file identity and extraction metadata; legal act text remains unverified",
        ))
    for index, row in enumerate(operation_rows, 1):
        number = int(row["amendment_number"])
        rows.append(_event(
            f"operation-candidate-{index:04d}", "amendment_operation_candidate", number,
            row["locator_evidence_status"], row,
            "section/target string co-location is a locator lead, not proof of the operation",
        ))
    for index, row in enumerate(section_rows, 1):
        number = int(row["amendment_number"])
        rows.append(_event(
            f"section-locator-{index:04d}", "amendment_section_locator_candidate", number,
            "unverified_locator_candidate", row,
            "unclassified section locator; no amendment operation inferred",
        ))
    for row in commencement["act_records"]:
        number = int(row["act_number"])
        rows.append(_event(
            f"commencement-review-{number:03d}", "commencement_review", number,
            row["commencement_legal_status"], row,
            "assent, publication, Act clause and appointed date retained as separate fields",
        ))
    for index, row in enumerate(commencement["notification_records"], 1):
        number = row.get("amendment_number")
        rows.append(_event(
            f"gazette-lead-{index:03d}", "gazette_notification_lead",
            int(number) if number is not None else None,
            str(row.get("status", "unresolved")), row,
            "notification locator evidence; scope/date claims only as stated in source record",
        ))
    return rows


def artifact(path: Path, file_format: str, record_count: int | None,
             note: str = "", page_count: int | None = None) -> dict[str, Any]:
    return {
        "path": path.relative_to(ROOT).as_posix(),
        "sha256": sha256(path),
        "file_format": file_format,
        "record_count": record_count,
        "page_count": page_count,
        "verification_note": note,
    }


def build() -> dict[str, Any]:
    inventory = read_json(INPUTS["provision_inventory"])
    runtime = read_json(INPUTS["runtime_versions"])
    if not isinstance(inventory.get("records"), list) or len(inventory["records"]) != 3304:
        raise ValueError("Current-text provision inventory must preserve all 3,304 inventory rows")
    if not isinstance(runtime.get("records"), list) or len(runtime["records"]) != 36:
        raise ValueError("Runtime canonical dataset must contain the expected 36 source records")
    runtime_status = Counter(row.get("verification_status") for row in runtime["records"])
    if runtime_status != Counter({"verified": 29, "partially_verified": 7}):
        raise ValueError(f"Unexpected runtime verification status counts: {dict(runtime_status)}")
    schedule_candidates = read_json(INPUTS["schedule_history_candidates"])
    schedule_rows = schedule_candidates.get("records", [])
    if not isinstance(schedule_rows, list):
        raise ValueError("Schedule-history candidate artifact must contain a records array")
    if any(row.get("verification_status") != "unverified" or row.get("text") is not None
           for row in schedule_rows):
        raise ValueError("Schedule-history candidates must remain unverified and text-free")
    schedule_versions_path = INPUTS["schedule_history_versions"]
    schedule_versions = read_json(schedule_versions_path) if schedule_versions_path.is_file() else None
    schedule_version_rows = schedule_versions.get("records", []) if isinstance(schedule_versions, dict) else []
    if schedule_versions is not None and not isinstance(schedule_version_rows, list):
        raise ValueError("Schedule-history versions artifact must contain a records array")
    candidate_rows = read_jsonl(INPUTS["candidate_provisions"])
    if len(candidate_rows) != 2744 or len({row.get("candidate_record_id") for row in candidate_rows}) != 2744:
        raise ValueError("Candidate reconciliation must preserve 2,744 unique candidate IDs")

    events = build_event_rows()
    counts: dict[str, int] = {}
    for row in events:
        counts[row["event_type"]] = counts.get(row["event_type"], 0) + 1
    expected = {
        "amendment_act_source_slot": 106,
        "amendment_operation_candidate": 160,
        "amendment_section_locator_candidate": 654,
        "commencement_review": 106,
        "gazette_notification_lead": 14,
    }
    if counts != expected:
        raise ValueError(f"Unexpected event candidate inventory: {counts}")
    OUTPUT_EVENTS.write_text(
        "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in events),
        encoding="utf-8",
    )

    pdf_info = INPUTS["constitution_pdf"]
    pdf_page_count = len(PdfReader(str(pdf_info), strict=False).pages)
    manifest = {
        "dataset_id": "indian-constitution-stage2-temporal-corpus-v1",
        "schema_file": "temporal_corpus_stage2.schema.json",
        "interval_convention": "[effective_from, effective_to)",
        "coverage_note": (
            "This is a unified, evidence-traceable corpus package. It references the full 3,304-row current-text inventory, "
            "2,744 preserved provision candidates, and 1,040 amendment/source/commencement event candidates. Those records "
            "remain audit-only and are not temporal retrieval evidence. Runtime temporal versions are loaded from the 36-record "
            "canonical dataset (29 verified, 7 partially verified) and require verified status, a legal interval, and evidence "
            "coverage. Verified versions cover 15 Article identifiers; three Article identifiers also have partially verified "
            "records. Whole and entry-level versions for the First Schedule ([1956-11-01, 1959-10-01)) and Fourth Schedule "
            "([1956-11-01, 1960-04-01)) are loaded from the separate schedule_history_versions artifact; the Second, Third and Fifth to Twelfth Schedules have no verified "
            "versions. The 36-record dataset preserves the frozen 20-record v1 records "
            "unchanged and adds eight Article 334 interval records for [1950-01-26, 2026-05-01]; the 45th, 62nd, 79th, 95th "
            "and 104th Amendment intervals are verified, while the 1949 baseline, Eighth (1960) and Twenty-third (1970) "
            "intervals remain partially verified and are excluded from retrieval. Article 334 operative texts before 2020 are "
            "reconstructed by reversing page-verified phrase substitutions; the 2020 text is verbatim from the consolidated "
            "edition. A separate audit-only Schedule-history candidate artifact preserves the Seventh Amendment First Schedule "
            "lead and later per-entry amendment leads; it carries no text and is not retrievable. No complete amendment "
            "history for all 106 Acts is established. The official consolidated snapshot is bounded to 2026-05-01."
        ),
        "artifacts": {
            "provision_inventory": artifact(
                INPUTS["provision_inventory"], "json", len(inventory["records"]),
                "Current-text extraction/structure candidates only; all remain unverified.",
            ),
            "candidate_provisions": artifact(
                INPUTS["candidate_provisions"], "jsonl", len(candidate_rows),
                "Preserved Phase 8 rows; source/text correspondence does not establish historical validity.",
            ),
            "temporal_events": artifact(
                OUTPUT_EVENTS, "jsonl", len(events),
                "Act slots, operation leads, section locators, commencement reviews and Gazette leads; legal operations remain unverified.",
            ),
            "runtime_versions": artifact(
                INPUTS["runtime_versions"], "json", len(runtime["records"]),
                "Frozen 20-record canonical dataset plus eight bounded Article 334 interval records; verified-only and evidence-coverage gates remain authoritative.",
            ),
            "schedule_history_candidates": artifact(
                INPUTS["schedule_history_candidates"], "json", len(schedule_rows),
                "Audit-only Schedule-history leads; every row is unverified, carries no text, and is not retrievable.",
            ),
            "official_constitution_snapshot": artifact(
                pdf_info, "pdf", None,
                "Legislative Department Constitution edition as on 2026-05-01; not proof of later legal currency.",
                page_count=pdf_page_count,
            ),
        },
        "runtime_eligibility": {
            "verified_status_required": "verified",
            "legal_interval_required": True,
            "evidence_coverage_required": True,
            "audit_candidates_retrievable": False,
        },
        "counts": {
            "inventory_records": len(inventory["records"]),
            "candidate_provision_records": len(candidate_rows),
            "temporal_event_candidate_records": len(events),
            "temporal_event_type_counts": dict(sorted(counts.items())),
            "runtime_version_records": len(runtime["records"]),
            "runtime_verified_records": sum(row.get("verification_status") == "verified" for row in runtime["records"]),
            "runtime_partially_verified_records": sum(row.get("verification_status") == "partially_verified" for row in runtime["records"]),
            "runtime_article_identifiers": len({row["article_number"] for row in runtime["records"]}),
            "runtime_verified_article_identifiers": len({row["article_number"] for row in runtime["records"] if row.get("verification_status") == "verified"}),
            "runtime_partially_verified_article_identifiers": len({row["article_number"] for row in runtime["records"] if row.get("verification_status") == "partially_verified"}),
            "schedule_history_candidate_records": len(schedule_rows),
            "schedule_history_version_records": len(schedule_version_rows),
            "verified_whole_schedule_versions": sum(
                row.get("verification_status") == "verified" and row.get("record_level") == "whole_schedule"
                for row in schedule_version_rows
            ),
            "verified_schedule_entry_versions": sum(
                row.get("verification_status") == "verified" and row.get("record_level") == "entry"
                for row in schedule_version_rows
            ),
            "verified_schedule_versions": sum(
                row.get("verification_status") == "verified" and row.get("record_level") == "whole_schedule"
                for row in schedule_version_rows
            ),
        },
    }
    if schedule_versions is not None:
        manifest["artifacts"]["schedule_history_versions"] = artifact(
            INPUTS["schedule_history_versions"], "json", len(schedule_version_rows),
            "Verified First Schedule whole/entry versions for [1956-11-01, 1959-10-01) only; "
            "verified-only and evidence-coverage gates remain authoritative.",
        )
    OUTPUT_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    result = build()
    print(json.dumps({"dataset_id": result["dataset_id"], "counts": result["counts"]}, ensure_ascii=False, indent=2))
