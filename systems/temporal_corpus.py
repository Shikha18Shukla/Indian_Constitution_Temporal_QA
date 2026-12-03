"""Load and gate historical Article records for System C.

Only a record explicitly marked ``verified`` may enter temporal answer retrieval.
An Act's assent date is retained as provenance and is never substituted for the
record's effective interval.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET_PATH = ROOT / "processed" / "canonical" / "article_versions_verified.json"
LEGACY_PILOT_DATASET_PATH = ROOT / "processed" / "canonical" / "article_versions_pilot.json"
DEFAULT_SCHEMA_PATH = ROOT / "processed" / "canonical" / "article_versions_dataset.schema.json"
GENERIC_PROVISION_SCHEMA_PATH = ROOT / "processed" / "full_corpus" / "temporal_provision_versions.schema.json"
VERIFIED_STATUS_THRESHOLD = "verified"


def configured_dataset_path(value: str | Path | None = None) -> Path:
    """Resolve an explicitly configured runtime dataset, defaulting to the pilot."""
    configured = value if value is not None else os.getenv("TEMPORAL_DATASET_PATH")
    if configured is None or not str(configured).strip():
        return DEFAULT_DATASET_PATH
    path = Path(configured).expanduser()
    return path if path.is_absolute() else ROOT / path


class TemporalCorpusError(ValueError):
    """Raised when the canonical version dataset fails validation."""


@dataclass(frozen=True)
class TemporalCorpus:
    dataset_id: str
    records: tuple[dict, ...]

    def select(self, reference_date: str, article_numbers: list[str] | None = None,
               provision_ids: list[str] | None = None) -> list[dict]:
        """Select verified records covered by both legal time and evidence time."""
        selected, _ = self.select_with_exclusions(reference_date, article_numbers, provision_ids)
        return selected

    def select_with_exclusions(
        self, reference_date: str, article_numbers: list[str] | None = None,
        provision_ids: list[str] | None = None,
    ) -> tuple[list[dict], list[dict]]:
        """Return eligible records and explicit reasons for every excluded candidate.

        Legal intervals remain half-open. ``verified_through`` is an inclusive
        evidence cutoff; a missing or malformed cutoff fails closed.
        """
        day = _parse_date(reference_date)
        if day is None:
            raise ValueError("reference_date must be a valid YYYY-MM-DD date")
        targets = {value.upper() for value in article_numbers} if article_numbers else None
        provision_targets = _provision_id_scope(provision_ids)
        selected = []
        excluded = []
        for record in self.records:
            if not _record_matches_targets(record, targets, provision_targets):
                continue
            reason = _record_exclusion_reason(record, day)
            if reason is None:
                selected.append(record)
            else:
                excluded.append(_exclusion_record(record, reason))
        return selected, excluded

    def candidates_for(self, article_numbers: list[str] | None = None,
                       provision_ids: list[str] | None = None) -> list[dict]:
        """Return records for audit logging only; callers must not retrieve from these."""
        if not article_numbers and not provision_ids:
            return list(self.records)
        targets = {value.upper() for value in article_numbers} if article_numbers else set()
        provision_targets = _provision_id_scope(provision_ids) or set()
        return [record for record in self.records if _record_matches_targets(record, targets, provision_targets)]


def _record_provision_id(record: dict) -> str:
    value = record.get("provision_id")
    if isinstance(value, str) and value.strip():
        return value
    article = record.get("article_number")
    return f"article:{article}" if isinstance(article, str) and article else ""


def _provision_id_scope(provision_ids: list[str] | None) -> set[str] | None:
    if not provision_ids:
        return None
    scope = set()
    for provision_id in provision_ids:
        scope.add(provision_id)
        parts = provision_id.split("/")
        for end in range(1, len(parts)):
            scope.add("/".join(parts[:end]))
    return scope


def _provision_ids_intersect(record_id: str, targets: set[str] | None) -> bool:
    if targets is None:
        return False
    return any(record_id == target or record_id.startswith(target + "/")
               or target.startswith(record_id + "/") for target in targets)


def _record_matches_targets(record: dict, article_targets: set[str] | None,
                            provision_targets: set[str] | None) -> bool:
    if article_targets is None and provision_targets is None:
        return True
    article = record.get("article_number")
    article_match = isinstance(article, str) and article.upper() in (article_targets or set())
    provision_match = _provision_ids_intersect(_record_provision_id(record), provision_targets)
    return article_match or provision_match


def _parse_date(value: str | None) -> date | None:
    if value is None or not isinstance(value, str):
        return None
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.isoformat() == value else None


def load_temporal_corpus(
    dataset_path: Path = DEFAULT_DATASET_PATH,
    schema_path: Path = DEFAULT_SCHEMA_PATH,
) -> TemporalCorpus:
    """Read the canonical dataset and run its schema and cross-record validator."""
    dataset_path = Path(dataset_path)
    try:
        dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TemporalCorpusError(f"Cannot read temporal dataset {dataset_path}: {exc}") from exc
    if isinstance(dataset, dict) and dataset.get("dataset_id") == "indian-constitution-temporal-provisions-v1":
        errors = _validate_generic_provision_dataset(dataset, GENERIC_PROVISION_SCHEMA_PATH)
    else:
        try:
            from processed.canonical.validate_article_versions import validate_dataset
        except ImportError:
            # Also support invocation with the canonical directory as the import root.
            from validate_article_versions import validate_dataset
        if isinstance(dataset, dict) and dataset.get("dataset_id") == "indian-constitution-full-provision-candidates-v1":
            errors = _validate_full_provision_dataset(dataset, Path(schema_path))
        else:
            errors = validate_dataset(dataset, Path(schema_path))
    if errors:
        preview = "; ".join(errors[:5])
        suffix = f" (and {len(errors) - 5} more)" if len(errors) > 5 else ""
        raise TemporalCorpusError(f"Temporal dataset failed validation: {preview}{suffix}")
    records = tuple(dataset["records"])
    skipped = sum(record["verification_status"] != VERIFIED_STATUS_THRESHOLD for record in records)
    if skipped:
        print(
            f"System C excluded {skipped} non-verified provision version record(s); "
            f"eligibility threshold is {VERIFIED_STATUS_THRESHOLD!r}.",
            file=sys.stderr,
        )
    return TemporalCorpus(dataset["dataset_id"], records)


def _validate_generic_provision_dataset(dataset: dict, schema_path: Path) -> list[str]:
    """Validate a future reviewed provision dataset without Article-only assumptions."""
    try:
        from processed.canonical.validate_article_versions import validate_json_schema
    except ImportError:
        from validate_article_versions import validate_json_schema
    try:
        schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"cannot load generic provision schema: {exc}"]
    errors = validate_json_schema(dataset, schema, Path(schema_path))
    if not isinstance(dataset, dict) or not isinstance(dataset.get("records"), list):
        return errors
    seen_versions = set()
    grouped = {}
    for index, record in enumerate(dataset["records"]):
        if not isinstance(record, dict) or not {"provision_id", "version_id", "effective_from", "effective_to"} <= record.keys():
            continue
        rid = record["version_id"]
        pid = record["provision_id"]
        if rid in seen_versions:
            errors.append(f"{rid}: duplicate version_id")
        seen_versions.add(rid)
        start = _parse_date(record.get("effective_from"))
        end_value = record.get("effective_to")
        end = _parse_date(end_value) if end_value is not None else None
        if end_value is not None and end is None:
            continue
        if start and end and end <= start:
            errors.append(f"{rid}: effective_to must be later than effective_from")
        status = record.get("provision_status")
        operation = record.get("operation_type")
        text = record.get("text")
        if operation in {"inserted", "substituted", "amended", "omitted"}:
            amendment = record.get("source_amendment")
            if not isinstance(amendment, dict):
                errors.append(f"{rid}: amendment operation requires source_amendment")
            if not isinstance(record.get("source_section"), str) or not record["source_section"].strip():
                errors.append(f"{rid}: amendment operation requires source_section")
        if status == "in_force" and (not isinstance(text, str) or not text.strip() or operation in {"not_in_force", "omitted"}):
            errors.append(f"{rid}: in_force requires text and a compatible operation")
        elif status == "not_in_force" and (text is not None or operation != "not_in_force"):
            errors.append(f"{rid}: not_in_force requires null text and matching operation")
        elif status == "omitted" and (text is not None or operation != "omitted"):
            errors.append(f"{rid}: omitted requires null text and matching operation")
        source = record.get("source_reference")
        if isinstance(source, dict):
            _check_generic_boundary(source.get("commencement_evidence"), start, rid, "commencement_evidence", errors)
            if end_value is not None:
                _check_generic_boundary(source.get("end_boundary_evidence"), end, rid, "end_boundary_evidence", errors)
        coverage = record.get("evidence_coverage")
        if record.get("verification_status") == VERIFIED_STATUS_THRESHOLD and not isinstance(coverage, dict):
            errors.append(f"{rid}: verified provision requires evidence_coverage")
        if isinstance(coverage, dict):
            through = _parse_date(coverage.get("verified_through"))
            if through and start and through < start:
                errors.append(f"{rid}: evidence coverage precedes effective_from")
            if through and end and through >= end:
                errors.append(f"{rid}: evidence coverage must be before exclusive effective_to")
            if record.get("verification_status") == VERIFIED_STATUS_THRESHOLD and not coverage.get("source_references"):
                errors.append(f"{rid}: verified provision requires evidence coverage provenance")
        article = record.get("article_number")
        if article and pid != f"article:{article.upper()}":
            errors.append(f"{rid}: article_number does not match provision_id")
        grouped.setdefault(pid, []).append((start, end, rid))
    for pid, rows in grouped.items():
        rows.sort(key=lambda row: row[0] or date.min)
        for previous, current in zip(rows, rows[1:]):
            _, previous_end, previous_id = previous
            current_start, _, current_id = current
            if previous_end is None:
                errors.append(f"{pid}: {previous_id} is open-ended but followed by {current_id}")
            elif current_start and previous_end > current_start:
                errors.append(f"{pid}: overlapping intervals {previous_id} and {current_id}")
            elif current_start and previous_end < current_start:
                errors.append(f"{pid}: gap between {previous_id} and {current_id}")
    return errors


def _check_generic_boundary(evidence: object, expected: date | None, rid: str,
                            label: str, errors: list[str]) -> None:
    if not isinstance(evidence, dict):
        errors.append(f"{rid}: {label} is required")
        return
    if not all(isinstance(evidence.get(key), str) and evidence[key].strip()
               for key in ("source_document", "page_or_locator")):
        errors.append(f"{rid}: {label} requires source_document and page_or_locator")
    actual = _parse_date(evidence.get("effective_date"))
    if actual is None:
        errors.append(f"{rid}: {label}.effective_date must be a valid YYYY-MM-DD date")
    elif expected is not None and actual != expected:
        errors.append(f"{rid}: {label}.effective_date does not match interval boundary")


def _validate_full_provision_dataset(dataset: dict, schema_path: Path) -> list[str]:
    """Validate mixed canonical and inventory records; fail closed on candidates."""
    errors = []
    records = dataset.get("records")
    if not isinstance(records, list):
        return ["records must be an array"]
    canonical_records = [row for row in records if isinstance(row, dict) and "record_type" not in row]
    candidate_records = [row for row in records if isinstance(row, dict) and row.get("record_type") in {
        "current_text_snapshot", "amendment_version_candidate"
    }]
    if len(canonical_records) + len(candidate_records) != len(records):
        errors.append("every record must be a canonical pilot record or a recognized inventory candidate")
    try:
        from processed.canonical.validate_article_versions import validate_dataset
        source_dataset = json.loads((ROOT / "processed" / "canonical" / "article_versions_pilot.json").read_text(encoding="utf-8"))
        errors.extend(validate_dataset({**source_dataset, "records": canonical_records}, schema_path))
        if canonical_records != source_dataset.get("records"):
            errors.append("embedded canonical records differ from the preserved canonical pilot")
    except (ImportError, OSError, json.JSONDecodeError) as exc:
        errors.append(f"cannot validate embedded canonical records: {exc}")
    seen = {row.get("version_id") for row in canonical_records}
    for index, row in enumerate(candidate_records):
        record_id = row.get("version_id", f"candidate index {index}")
        if not isinstance(record_id, str) or not record_id:
            errors.append(f"{record_id}: version_id must be a non-empty string")
        elif record_id in seen:
            errors.append(f"{record_id}: duplicate version_id")
        else:
            seen.add(record_id)
        if row.get("verification_status") != "unverified":
            errors.append(f"{record_id}: generated inventory candidates must remain unverified")
        if row.get("effective_from") is not None or row.get("effective_to") is not None:
            errors.append(f"{record_id}: inventory candidate must not assert legal interval dates")
        if row.get("evidence_coverage") is not None:
            errors.append(f"{record_id}: inventory candidate must not assert evidence coverage")
        if not isinstance(row.get("provision_id"), str) or not row["provision_id"].strip():
            errors.append(f"{record_id}: provision_id is required")
        if row.get("record_type") == "amendment_version_candidate" and row.get("text") is not None:
            errors.append(f"{record_id}: amendment candidate must not contain reconstructed text")
    return errors


def excluded_candidates(
    corpus: TemporalCorpus,
    reference_date: str,
    article_numbers: list[str] | None = None,
    provision_ids: list[str] | None = None,
) -> list[dict]:
    """Describe candidate rejections for run transparency without selecting them."""
    day = _parse_date(reference_date)
    if day is None:
        raise ValueError("reference_date must be a valid YYYY-MM-DD date")
    result = []
    targets = {value.upper() for value in article_numbers} if article_numbers else None
    provision_targets = _provision_id_scope(provision_ids)
    for record in corpus.records:
        if not _record_matches_targets(record, targets, provision_targets):
            continue
        reason = _record_exclusion_reason(record, day)
        if reason is not None:
            result.append(_exclusion_record(record, reason))
    return result


def _record_exclusion_reason(record: dict, day: date) -> str | None:
    if record.get("verification_status") != VERIFIED_STATUS_THRESHOLD:
        return "verification_status_below_threshold"
    start = _parse_date(record.get("effective_from"))
    if start is None:
        return "legal_interval_unknown"
    raw_end = record.get("effective_to")
    end = _parse_date(raw_end) if raw_end is not None else None
    if start is None or (raw_end is not None and end is None) or day < start or (end is not None and day >= end):
        return "legal_interval_mismatch"
    coverage = record.get("evidence_coverage")
    if not isinstance(coverage, dict):
        return "missing_evidence_coverage"
    verified_through = _parse_date(coverage.get("verified_through"))
    if verified_through is None:
        return "missing_evidence_coverage"
    if day > verified_through:
        return "beyond_evidence_coverage"
    return None


def _exclusion_record(record: dict, reason: str) -> dict:
    coverage = record.get("evidence_coverage")
    return {
        "version_id": record.get("version_id"),
        "article_number": record.get("article_number"),
        "verification_status": record.get("verification_status"),
        "effective_from": record.get("effective_from"),
        "effective_to": record.get("effective_to"),
        "evidence_verified_through": coverage.get("verified_through") if isinstance(coverage, dict) else None,
        "exclusion_reason": reason,
    }
