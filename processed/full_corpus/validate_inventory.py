"""Validate generated Phase 0/1 inventory artifacts without changing them."""
from __future__ import annotations

import hashlib
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "processed" / "full_corpus"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate(data_dir: Path = DATA, phase0_manifest_path: Path | None = None) -> list[str]:
    data_dir = Path(data_dir)
    errors: list[str] = []
    def load_json(name: str):
        try:
            path = Path(phase0_manifest_path) if name == "phase0_reproducibility_manifest.json" and phase0_manifest_path else data_dir / name
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{name}: {exc}")
            return None

    def load_jsonl(name: str):
        try:
            return [json.loads(line) for line in (data_dir / name).read_text(encoding="utf-8").splitlines() if line.strip()]
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{name}: {exc}")
            return []

    manifest = load_json("phase0_reproducibility_manifest.json") or {}
    sources = load_json("source_document_inventory.json") or []
    report = load_json("coverage_report.json") or {}
    reconciliation = load_json("legacy_article_dataset_reconciliation.json") or {}
    provisions = load_jsonl("provision_inventory.jsonl")
    operations = load_jsonl("amendment_operation_map.jsonl")
    exported_provisions = load_jsonl("provisions.jsonl")
    exported_events = load_jsonl("amendment_events.jsonl")
    version_dataset = load_json("provision_versions.json") or {}
    unresolved = load_json("unresolved_evidence.json") or {}
    toc_reconciliation = load_json("article_toc_reconciliation.json") or {}
    amendment_coverage = load_json("amendment_source_coverage.json") or {}
    review_queue = load_json("human_review_queue.json") or {}

    if manifest.get("hash_algorithm") != "SHA-256":
        errors.append("Phase 0 manifest does not specify SHA-256")
    files = manifest.get("files", [])
    if manifest.get("files_hashed") != len(files):
        errors.append("Phase 0 files_hashed count does not match files array")
    canonical = json.dumps(files, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    if hashlib.sha256(canonical).hexdigest() != manifest.get("content_manifest_sha256"):
        errors.append("Phase 0 manifest content hash mismatch")
    frozen_index = manifest.get("frozen_static_index") or {}
    index_path = ROOT / str(frozen_index.get("path", ""))
    if index_path.is_file():
        if _sha256(index_path) != frozen_index.get("file_sha256"):
            errors.append("Frozen static index file hash differs from Phase 0 manifest")
        try:
            import sqlite3
            connection = sqlite3.connect(f"file:{index_path.as_posix()}?mode=ro", uri=True)
            metadata = dict(connection.execute("SELECT key, value FROM metadata"))
            connection.close()
            if metadata.get("corpus_snapshot") != frozen_index.get("corpus_snapshot"):
                errors.append("Frozen static index snapshot ID differs from Phase 0 manifest")
            if metadata.get("embedding_model") != frozen_index.get("embedding_model"):
                errors.append("Frozen static index embedding model differs from Phase 0 manifest")
            if int(metadata.get("chunk_count", "-1")) != frozen_index.get("chunk_count"):
                errors.append("Frozen static index chunk count differs from Phase 0 manifest")
        except (ImportError, OSError, ValueError, Exception) as exc:
            errors.append(f"Cannot verify frozen SQLite index metadata: {exc}")
    else:
        errors.append("Frozen SQLite index is missing")
    if any(Path(item.get("path", "")).name in {".env", ".env.local"} for item in files):
        errors.append("Secret environment file was included in the Phase 0 manifest")

    source_by_path = {item.get("source_document"): item for item in sources}
    for source in sources:
        source_path = ROOT / str(source.get("source_document", ""))
        if not source_path.is_file():
            errors.append(f"Missing source PDF: {source.get('source_document')}")
            continue
        if _sha256(source_path) != source.get("sha256"):
            errors.append(f"Source hash mismatch: {source.get('source_document')}")
        if source.get("legal_verification_status") != "unverified_document_inventory":
            errors.append(f"Source document was given an unexpected legal status: {source.get('source_document')}")

    pages = {}
    for row in provisions:
        if row.get("legal_verification_status") != "unverified":
            errors.append(f"Provision has unexpected legal status: {row.get('provision_id')}")
        source = source_by_path.get(row.get("source_document"))
        if source is None or row.get("source_sha256") != source.get("sha256"):
            errors.append(f"Provision source/hash is not traceable: {row.get('provision_id')}")
        if row.get("record_type") == "source_page":
            page_number = row.get("page_number")
            if not isinstance(page_number, int) or not source or not (1 <= page_number <= source.get("pdf_page_count", 0)):
                errors.append(f"Invalid source-page locator: {row.get('source_document')} p. {page_number}")
            pages[(row.get("source_document"), page_number)] = row
        else:
            page_numbers = row.get("pdf_pages", [])
            if not isinstance(page_numbers, list) or not page_numbers:
                errors.append(f"Provision has no page locator: {row.get('provision_id')}")
            elif source and any(not isinstance(n, int) or n < 1 or n > source.get("pdf_page_count", 0) for n in page_numbers):
                errors.append(f"Provision has an invalid PDF page: {row.get('provision_id')}")

    article_rows = [r for r in provisions if r.get("provision_type") == "article"]
    article_ids = [r.get("article_number") for r in article_rows]
    if len(article_ids) != len(set(article_ids)):
        errors.append("Article identifiers are duplicated in the selected inventory")
    schedule_rows = [r for r in provisions if r.get("provision_type") == "schedule"]
    if len({r.get("schedule_id") for r in schedule_rows}) != len(schedule_rows):
        errors.append("Schedule identifiers are duplicated")
    if any(r.get("extraction_status") != "heuristic_line_boundary_candidate"
           for r in provisions if r.get("provision_type") in {
               "clause", "subclause", "sub_subclause", "schedule_entry", "schedule_subentry", "schedule_sub_subentry"
           }):
        errors.append("A clause/schedule child is missing its heuristic extraction status")
    placeholders = [r for r in article_rows if r.get("extraction_status") == "contents_listed_body_text_unresolved"]
    if any(row.get("extracted_text") is not None or not row.get("source_contents_identifier")
           or not row.get("source_locator") for row in placeholders):
        errors.append("A Contents-only Article placeholder contains text or lacks its exact locator")
    if len(placeholders) != report.get("current_text_extraction", {}).get("contents_only_unresolved_placeholders"):
        errors.append("Contents-only Article placeholder count differs from the coverage report")

    toc_counts = report.get("current_text_extraction", {})
    if toc_reconciliation.get("contents_article_identifier_candidates") != toc_counts.get("contents_article_identifier_candidates"):
        errors.append("Article TOC reconciliation count differs from the coverage report")
    if len(toc_reconciliation.get("contents_only_unresolved", [])) != len(placeholders):
        errors.append("Article TOC reconciliation does not list every unresolved Contents-only identifier")
    if {row.get("article_number") for row in placeholders} != {
        row.get("article_number") for row in toc_reconciliation.get("contents_only_unresolved", [])
    }:
        errors.append("Article TOC reconciliation placeholder identifiers do not match the inventory")

    expected_counts = report.get("current_text_extraction", {})
    if len(sources) != expected_counts.get("documents"):
        errors.append("Source document count does not match coverage report")
    if len(provisions) != expected_counts.get("provision_records_total") + expected_counts.get("pdf_pages", 0):
        errors.append("Provision and page record counts do not reconcile with coverage report")
    if len(operations) != report.get("amendment_mapping_coverage", {}).get("operation_candidate_records"):
        errors.append("Amendment operation row count does not match coverage report")
    if any(row.get("mapping_status") != "legacy_operation_candidate_unverified" or
           row.get("text_or_effective_date_inferred") is not False or
           row.get("legal_verification_status") != "unverified" for row in operations):
        errors.append("An amendment mapping candidate was upgraded or inferred")
    if reconciliation.get("articles_json_records") != 274 or reconciliation.get("articles_clean_json_records") != 421:
        errors.append("Legacy dataset reconciliation counts differ from expected input counts")
    if len(exported_provisions) != expected_counts.get("provision_records_total"):
        errors.append("provisions.jsonl does not match current provision inventory count")
    if len(exported_events) != len(operations):
        errors.append("amendment_events.jsonl does not match operation candidate count")
    source_records = amendment_coverage.get("records", [])
    if [row.get("amendment_number") for row in source_records] != list(range(1, 107)):
        errors.append("Amendment source coverage must contain every numbered Act from 1 through 106")
    for row in source_records:
        if row.get("date_and_title_verification_status") != "unverified_metadata_candidate":
            errors.append("Amendment source coverage overstates title/date verification")
            break
        discovered_url = row.get("official_act_url")
        if discovered_url is not None and (
            not isinstance(discovered_url, str)
            or not discovered_url.startswith("https://www.legislative.gov.in/static/uploads/")
            or row.get("official_act_url_status") != "discovered_from_official_domain_search_not_downloaded_or_compared"
            or row.get("primary_source_review_status") != "not_individually_inspected_by_full_corpus_inventory"
        ):
            errors.append("An official Act URL is not clearly marked as an unreviewed discovery lead")
            break
    for row in source_records:
        local_path = row.get("source_document")
        if local_path:
            source = source_by_path.get(local_path)
            if not source or row.get("sha256") != source.get("sha256"):
                errors.append(f"Amendment source coverage hash is not traceable: {local_path}")
    if review_queue.get("task_count") != len(review_queue.get("tasks", [])):
        errors.append("Human review queue task_count does not match its records")
    if any(task.get("verification_status") not in {None, "unverified", "partially_verified"}
           for task in review_queue.get("tasks", [])):
        errors.append("Human review queue contains an unsupported verification status")
    version_rows = version_dataset.get("records", [])
    version_ids = [row.get("version_id") for row in version_rows]
    if len(version_ids) != len(set(version_ids)):
        errors.append("provision_versions.json contains duplicate version IDs")
    status_counts = {status: sum(row.get("verification_status") == status for row in version_rows)
                     for status in ("verified", "partially_verified", "unverified")}
    if report.get("historical_version_status_counts_all_records") != status_counts:
        errors.append("Historical version status counts do not match provision_versions.json")
    if sum(status_counts.values()) != len(version_rows):
        errors.append("A version record has a missing or unsupported verification status")
    runtime_dataset = report.get("runtime_temporal_dataset") or {}
    expected_runtime_eligible = runtime_dataset.get("eligible_verified_version_count", status_counts["verified"])
    if report.get("system_c_eligible_version_count") != expected_runtime_eligible:
        errors.append("System C eligible version count differs from the recorded runtime verified dataset")
    if "pilot_export_system_c_eligible_version_count" in report and report["pilot_export_system_c_eligible_version_count"] != status_counts["verified"]:
        errors.append("Pilot export eligibility count differs from the copied pilot records")
    canonical_count = version_dataset.get("record_counts", {}).get("existing_canonical_records_copied_without_changes")
    if canonical_count != 6:
        errors.append("Full corpus version export does not preserve all six canonical pilot records")
    canonical_rows = version_rows[:canonical_count] if isinstance(canonical_count, int) else []
    try:
        original_canonical = json.loads((ROOT / "processed/canonical/article_versions_pilot.json").read_text(encoding="utf-8"))["records"]
        if canonical_rows != original_canonical:
            errors.append("Canonical pilot records embedded in full corpus export differ from source records")
    except (OSError, json.JSONDecodeError, KeyError) as exc:
        errors.append(f"Cannot compare canonical records in full corpus export: {exc}")
    for row in version_rows[canonical_count:] if isinstance(canonical_count, int) else []:
        if row.get("verification_status") != "unverified":
            errors.append(f"Generated provision candidate was upgraded: {row.get('version_id')}")
        if row.get("record_type") == "current_text_snapshot":
            if row.get("effective_from") is not None or row.get("effective_to") is not None or row.get("evidence_coverage") is not None:
                errors.append(f"Snapshot candidate asserts legal dates/coverage: {row.get('version_id')}")
            if row.get("snapshot_as_of") != "2026-05-01":
                errors.append(f"Unexpected current snapshot date: {row.get('version_id')}")
        if row.get("record_type") == "amendment_version_candidate":
            if row.get("text") is not None or row.get("effective_from") is not None or row.get("effective_to") is not None:
                errors.append(f"Amendment candidate contains invented text or dates: {row.get('version_id')}")
    if unresolved.get("missing_numbered_amendment_act_count") != 88:
        errors.append("Unresolved evidence report does not account for 88 missing numbered Acts")
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA)
    parser.add_argument("--phase0-manifest", type=Path)
    args = parser.parse_args()
    failures = validate(args.data_dir, args.phase0_manifest)
    if failures:
        print("Inventory validation FAILED")
        for failure in failures:
            print(f"- {failure}")
        raise SystemExit(1)
    print("Inventory validation OK")
