"""Validate the verified Schedule-history dataset (schema + temporal semantics).

Whole-Schedule and entry-level records share the provision-version shape,
but entry records must name the whole Schedule as parent, Schedule records
must not assert an Article number, and intervals grouped by provision_id
must not overlap or leave gaps. Verified records require evidence coverage
ending before any exclusive end boundary.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DATA = ROOT / "processed" / "full_corpus"
ARTIFACT = DATA / "schedule_history_versions.json"
SCHEMA = DATA / "schedule_history_versions.schema.json"


def _parse(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.isoformat() == value else None


def _check_boundary(evidence, expected, rid, label, errors):
    if not isinstance(evidence, dict):
        errors.append(f"{rid}: {label} is required")
        return
    for key in ("source_document", "page_or_locator"):
        if not isinstance(evidence.get(key), str) or not evidence[key].strip():
            errors.append(f"{rid}: {label}.{key} must be non-empty")
    actual = _parse(evidence.get("effective_date"))
    if actual is None:
        errors.append(f"{rid}: {label}.effective_date must be a valid YYYY-MM-DD date")
    elif expected is not None and actual != expected:
        errors.append(f"{rid}: {label}.effective_date does not match interval boundary")


def validate_dataset(dataset) -> list[str]:
    errors: list[str] = []
    try:
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"cannot load Schedule-history versions schema: {exc}"]
    from processed.canonical.validate_article_versions import validate_json_schema

    errors.extend(validate_json_schema(dataset, schema, SCHEMA))
    records = dataset.get("records") if isinstance(dataset, dict) else None
    if not isinstance(records, list):
        return errors + ["Schedule-history versions dataset must contain a records array"]
    seen = set()
    grouped: dict[str, list] = {}
    provision_ids = {row.get("provision_id") for row in records if isinstance(row, dict)}
    for row in records:
        if not isinstance(row, dict):
            continue
        rid = row.get("version_id", "<missing version_id>")
        if rid in seen:
            errors.append(f"{rid}: duplicate version_id")
        seen.add(rid)
        pid = row.get("provision_id", "")
        level = row.get("record_level")
        ptype = row.get("provision_type")
        if level == "whole_schedule":
            if ptype != "schedule":
                errors.append(f"{rid}: whole_schedule record must have provision_type 'schedule'")
            if row.get("parent_provision_id") is not None:
                errors.append(f"{rid}: whole_schedule record must have null parent_provision_id")
            if not (isinstance(pid, str) and pid.startswith("schedule:") and "/" not in pid):
                errors.append(f"{rid}: whole_schedule provision_id must be a bare 'schedule:<name>'")
        elif level == "entry":
            if ptype != "schedule_entry":
                errors.append(f"{rid}: entry record must have provision_type 'schedule_entry'")
            parent = row.get("parent_provision_id")
            if parent not in provision_ids:
                errors.append(f"{rid}: entry parent_provision_id {parent!r} has no whole-Schedule record")
            elif not (isinstance(pid, str) and pid.startswith(parent + "/")):
                errors.append(f"{rid}: entry provision_id must be nested under its parent")
        else:
            errors.append(f"{rid}: unknown record_level {level!r}")
        if row.get("article_number") is not None:
            errors.append(f"{rid}: Schedule record must not assert an Article number")
        start = _parse(row.get("effective_from"))
        end_value = row.get("effective_to")
        end = _parse(end_value) if end_value is not None else None
        if end_value is not None and end is None:
            continue
        if start and end and end <= start:
            errors.append(f"{rid}: effective_to must be later than effective_from")
        status = row.get("provision_status")
        operation = row.get("operation_type")
        text = row.get("text")
        if status == "in_force" and (not isinstance(text, str) or not text.strip()
                                     or operation in {"not_in_force", "omitted"}):
            errors.append(f"{rid}: in_force requires text and a compatible operation")
        elif status == "not_in_force" and (text is not None or operation != "not_in_force"):
            errors.append(f"{rid}: not_in_force requires null text and matching operation")
        elif status == "omitted" and (text is not None or operation != "omitted"):
            errors.append(f"{rid}: omitted requires null text and matching operation")
        source = row.get("source_reference")
        if isinstance(source, dict):
            _check_boundary(source.get("commencement_evidence"), start, rid,
                            "commencement_evidence", errors)
            if end_value is not None:
                _check_boundary(source.get("end_boundary_evidence"), end, rid,
                                "end_boundary_evidence", errors)
        coverage = row.get("evidence_coverage")
        if row.get("verification_status") == "verified" and not isinstance(coverage, dict):
            errors.append(f"{rid}: verified Schedule record requires evidence_coverage")
        if isinstance(coverage, dict):
            through = _parse(coverage.get("verified_through"))
            if through and start and through < start:
                errors.append(f"{rid}: evidence coverage precedes effective_from")
            if through and end and through >= end:
                errors.append(f"{rid}: evidence coverage must be before exclusive effective_to")
            if row.get("verification_status") == "verified" and not coverage.get("source_references"):
                errors.append(f"{rid}: verified Schedule record requires coverage provenance")
        grouped.setdefault(pid, []).append((start, end, rid))
    for pid, rows in grouped.items():
        rows.sort(key=lambda item: item[0] or date.min)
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


def validate() -> list[str]:
    try:
        dataset = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"cannot read Schedule-history versions artifact: {exc}"]
    return validate_dataset(dataset)


if __name__ == "__main__":
    problems = validate()
    if problems:
        print("Schedule-history versions validation failed:")
        for problem in problems:
            print(f"- {problem}")
        raise SystemExit(1)
    dataset = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    whole = sum(r.get("record_level") == "whole_schedule" for r in dataset["records"])
    entries = sum(r.get("record_level") == "entry" for r in dataset["records"])
    print(f"Schedule-history versions validation OK (whole={whole}, entries={entries})")
