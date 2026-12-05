"""Validate the audit-only Schedule-history candidate artifact.

Every row must remain unverified, carry no operative text, and expose at least
one unresolved-evidence item. The artifact can never feed System C, so a
verified Schedule row or a non-null text value is a hard failure.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DATA = ROOT / "processed" / "full_corpus"
ARTIFACT = DATA / "schedule_history_candidates.json"
SCHEMA = DATA / "schedule_history_candidates.schema.json"


def validate() -> list[str]:
    from processed.canonical.validate_article_versions import validate_json_schema

    errors: list[str] = []
    try:
        dataset = json.loads(ARTIFACT.read_text(encoding="utf-8"))
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"cannot read Schedule-history artifact or schema: {exc}"]
    errors.extend(validate_json_schema(dataset, schema, SCHEMA))
    records = dataset.get("records")
    if not isinstance(records, list):
        return errors + ["Schedule-history artifact must contain a records array"]
    seen = set()
    for row in records:
        if not isinstance(row, dict):
            continue
        candidate_id = row.get("candidate_id")
        if candidate_id in seen:
            errors.append(f"{candidate_id}: duplicate candidate_id")
        seen.add(candidate_id)
        if row.get("verification_status") != "unverified":
            errors.append(f"{candidate_id}: Schedule candidate must remain unverified")
        if row.get("text") is not None:
            errors.append(f"{candidate_id}: Schedule candidate must not carry operative text")
        if not row.get("unresolved_evidence"):
            errors.append(f"{candidate_id}: Schedule candidate must preserve unresolved evidence")
        provision_id = row.get("provision_id")
        if not isinstance(provision_id, str) or not provision_id.startswith("schedule:"):
            errors.append(f"{candidate_id}: Schedule candidate provision_id must start with 'schedule:'")
        if row.get("provision_type") != "schedule":
            errors.append(f"{candidate_id}: Schedule candidate provision_type must be 'schedule'")
        if row.get("article_number") is not None:
            errors.append(f"{candidate_id}: Schedule candidate must not assert an Article number")
    return errors


if __name__ == "__main__":
    problems = validate()
    if problems:
        print("Schedule-history candidate validation failed:")
        for problem in problems:
            print(f"- {problem}")
        raise SystemExit(1)
    print("Schedule-history candidate validation OK (candidate artifact carries no verified versions)")
