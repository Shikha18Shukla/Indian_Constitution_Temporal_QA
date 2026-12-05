"""Validate Stage 2 inventory/event references and verified-only runtime boundary."""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "processed/full_corpus"
MANIFEST = DATA / "temporal_corpus_stage2.json"
SCHEMA = DATA / "temporal_corpus_stage2.schema.json"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def validate() -> list[str]:
    from systems.temporal_corpus import _stage2_audit_candidate
    from processed.canonical.validate_article_versions import validate_dataset, validate_json_schema

    errors: list[str] = []
    dataset = json.loads(MANIFEST.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    errors.extend(validate_json_schema(dataset, schema, SCHEMA))
    artifacts = dataset.get("artifacts", {})
    loaded = {}
    for name, artifact in artifacts.items():
        path = (ROOT / artifact.get("path", "")).resolve()
        if not path.is_relative_to(ROOT.resolve()):
            errors.append(f"{name}: artifact path escapes project root")
            continue
        if not path.is_file():
            errors.append(f"{name}: artifact file is missing")
            continue
        if _sha(path) != artifact.get("sha256"):
            errors.append(f"{name}: artifact SHA-256 mismatch")
        fmt = artifact.get("file_format")
        try:
            if fmt == "json":
                value = json.loads(path.read_text(encoding="utf-8"))
                count = len(value.get("records", [])) if isinstance(value, dict) else None
            elif fmt == "jsonl":
                value = _jsonl(path)
                count = len(value)
            elif fmt == "pdf":
                value = None
                count = None
                page_count = len(PdfReader(str(path), strict=False).pages)
                if page_count != artifact.get("page_count"):
                    errors.append("official Constitution snapshot page count does not match manifest")
                if page_count != 402:
                    errors.append("official Constitution snapshot must be 402 pages")
            else:
                errors.append(f"{name}: unsupported artifact format {fmt!r}")
                continue
        except (OSError, json.JSONDecodeError, Exception) as exc:
            errors.append(f"{name}: cannot parse source artifact ({type(exc).__name__}: {exc})")
            continue
        if artifact.get("record_count") is not None and count != artifact["record_count"]:
            errors.append(f"{name}: record count mismatch ({count} != {artifact['record_count']})")
        loaded[name] = value

    inventory = loaded.get("provision_inventory")
    if isinstance(inventory, dict):
        rows = inventory.get("records", [])
        if len(rows) != 3304:
            errors.append("provision inventory must retain 3,304 records")
        if any(row.get("legal_verification_status") != "unverified" for row in rows):
            errors.append("extracted inventory contains a promoted legal verification status")
        counts = inventory.get("counts", {})
        expected_counts = {
            "article_candidate_rows": 506,
            "distinct_article_identifiers": 506,
            "article_rows_with_text": 493,
            "article_contents_only_placeholders": 13,
            "clauses_and_descendants_in_existing_inventory": 1368,
            "schedule_candidates_in_existing_inventory": 870,
            "schedule_heading_candidates": 12,
        }
        for key, expected in expected_counts.items():
            if counts.get(key) != expected:
                errors.append(f"inventory {key} mismatch: {counts.get(key)} != {expected}")
        identity_keys = [row.get("current_text_record_id") for row in rows]
        nonempty_ids = [value for value in identity_keys if value]
        if len(nonempty_ids) != len(set(nonempty_ids)):
            errors.append("current-text inventory row IDs are not unique")

    candidates = loaded.get("candidate_provisions")
    if isinstance(candidates, list):
        ids = [row.get("candidate_record_id") for row in candidates]
        if len(candidates) != 2744 or len(set(ids)) != 2744:
            errors.append("Phase 8 candidate provisions must preserve 2,744 unique row IDs")
        if any(row.get("verification_status", "UNREVIEWED").casefold() == "verified" for row in candidates):
            errors.append("candidate provision rows must remain unverified")
        normalized = [_stage2_audit_candidate(row) for row in candidates]
        if any(row.get("text") is not None or row.get("effective_from") is not None for row in normalized):
            errors.append("runtime audit candidates must not carry legal text or legal dates")

    events = loaded.get("temporal_events")
    if isinstance(events, list):
        event_counts = Counter(row.get("event_type") for row in events)
        expected_events = {
            "amendment_act_source_slot": 106,
            "amendment_operation_candidate": 160,
            "amendment_section_locator_candidate": 654,
            "commencement_review": 106,
            "gazette_notification_lead": 14,
        }
        if event_counts != Counter(expected_events):
            errors.append(f"event candidate type counts mismatch: {dict(event_counts)}")
        act_slots = [row for row in events if row.get("event_type") == "amendment_act_source_slot"]
        numbers = {row.get("amendment_number") for row in act_slots}
        if numbers != set(range(1, 107)):
            errors.append("amendment source slots do not cover Act numbers 1-106 exactly")
        if any(row.get("legal_operation_status") != "unverified" for row in events):
            errors.append("event candidates must not promote an amendment operation to verified")
        if any(not row.get("source_record") for row in events):
            errors.append("event candidate lacks its original source record")

    runtime = loaded.get("runtime_versions")
    if isinstance(runtime, dict):
        errors.extend(validate_dataset(runtime, ROOT / "processed/canonical/article_versions_dataset.schema.json"))
        rows = runtime.get("records", [])
        status_counts = Counter(row.get("verification_status") for row in rows)
        if len(rows) != 36 or status_counts != Counter({"verified": 29, "partially_verified": 7}):
            errors.append(f"runtime version baseline mismatch: {len(rows)} {dict(status_counts)}")
        if len({row.get("article_number") for row in rows}) != 17:
            errors.append("runtime Article identifier count mismatch")
        verified_articles = {row.get("article_number") for row in rows if row.get("verification_status") == "verified"}
        partial_articles = {row.get("article_number") for row in rows if row.get("verification_status") == "partially_verified"}
        if len(verified_articles) != 15 or len(partial_articles) != 3:
            errors.append("verified and partially verified runtime Article counts mismatch")
        if any(row.get("provision_type") not in (None, "article") for row in rows):
            errors.append("current verified runtime dataset unexpectedly contains non-Article records")
        if "334" not in verified_articles:
            errors.append("Article 334 verified interval records are missing from the runtime dataset")

    schedule_candidates = loaded.get("schedule_history_candidates")
    if isinstance(schedule_candidates, dict):
        schedule_rows = schedule_candidates.get("records", [])
        if len(schedule_rows) != 1:
            errors.append("Schedule-history candidate artifact must contain exactly one bounded candidate")
        for row in schedule_rows:
            rid = row.get("candidate_id")
            if row.get("verification_status") != "unverified":
                errors.append(f"{rid}: Schedule candidate must remain unverified")
            if row.get("text") is not None:
                errors.append(f"{rid}: Schedule candidate must not carry operative text")
            if not row.get("unresolved_evidence"):
                errors.append(f"{rid}: Schedule candidate must preserve unresolved evidence")

    schedule_versions = loaded.get("schedule_history_versions")
    if isinstance(schedule_versions, dict):
        from processed.full_corpus.validate_schedule_history_versions import validate_dataset as validate_schedule_versions

        errors.extend(validate_schedule_versions(schedule_versions))
        version_rows = schedule_versions.get("records", [])
        whole = [r for r in version_rows if r.get("record_level") == "whole_schedule"]
        if len(version_rows) != 40 or len(whole) != 2:
            errors.append("Schedule-history versions must contain 2 whole-Schedule and 38 entry records")
        if any(r.get("verification_status") != "verified" for r in version_rows):
            errors.append("every record in the verified Schedule-history artifact must be verified")

    expected_manifest_counts = {
        "inventory_records": 3304,
        "candidate_provision_records": 2744,
        "temporal_event_candidate_records": 1040,
        "runtime_version_records": 36,
        "runtime_verified_records": 29,
        "runtime_partially_verified_records": 7,
        "runtime_article_identifiers": 17,
        "runtime_verified_article_identifiers": 15,
        "runtime_partially_verified_article_identifiers": 3,
        "schedule_history_candidate_records": 1,
        "schedule_history_version_records": 40,
        "verified_whole_schedule_versions": 2,
        "verified_schedule_entry_versions": 38,
        "verified_schedule_versions": 2,
    }
    if dataset.get("counts", {}) != {
        **expected_manifest_counts,
        "temporal_event_type_counts": {
            "amendment_act_source_slot": 106,
            "amendment_operation_candidate": 160,
            "amendment_section_locator_candidate": 654,
            "commencement_review": 106,
            "gazette_notification_lead": 14,
        },
    }:
        errors.append("Stage 2 manifest summary counts do not match the validated artifacts")
    return errors


if __name__ == "__main__":
    problems = validate()
    if problems:
        print("Stage 2 temporal corpus validation failed:")
        for problem in problems:
            print(f"- {problem}")
        raise SystemExit(1)
    print("Stage 2 temporal corpus validation OK")
