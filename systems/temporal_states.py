"""Explicit, non-legal-advice temporal resolution labels for System C runs.

These labels summarize the evidence state at a requested date. They do not
replace the record's half-open legal interval or evidence-coverage cutoff.
Legacy canonical records remain valid; pre-insertion is inferred only from a
verified explicit null-text state adjacent to a verified insertion record.
"""

from __future__ import annotations

from datetime import date
from enum import Enum


class TemporalResolutionState(str, Enum):
    NOT_YET_INSERTED = "not_yet_inserted"
    IN_FORCE_VERIFIED = "in_force_verified"
    OMITTED_OR_REPEALED = "omitted_or_repealed"
    HISTORICAL_TEXT_UNVERIFIED = "historical_text_unverified"
    EVIDENCE_UNAVAILABLE = "evidence_unavailable"
    OUTSIDE_EVIDENCE_COVERAGE = "outside_evidence_coverage"


MESSAGES = {
    TemporalResolutionState.NOT_YET_INSERTED: (
        "A verified pre-insertion state covers this date; the next recorded operation "
        "is insertion, and no provision text was sent to retrieval or generation."
    ),
    TemporalResolutionState.IN_FORCE_VERIFIED: (
        "A verified in-force version within its legal interval and evidence coverage "
        "supplied the retrieved evidence."
    ),
    TemporalResolutionState.OMITTED_OR_REPEALED: (
        "A verified omitted or repealed state covers this date; no provision text was "
        "sent to retrieval or generation."
    ),
    TemporalResolutionState.HISTORICAL_TEXT_UNVERIFIED: (
        "A candidate version covers this date, but its text is not verified and was "
        "excluded from retrieval."
    ),
    TemporalResolutionState.EVIDENCE_UNAVAILABLE: (
        "The available records do not establish a verified, evidence-covered legal "
        "state for this date. This does not establish that the provision did not exist."
    ),
    TemporalResolutionState.OUTSIDE_EVIDENCE_COVERAGE: (
        "A legal interval may cover this date, but the verified evidence cutoff has "
        "passed; the version was excluded from retrieval."
    ),
}


def resolve_temporal_state(
    reference_date: str,
    candidate_records: list[dict],
    eligible_records: list[dict],
    retrieved_evidence: list,
    abstention_reason: str | None,
) -> dict:
    """Return a stable state code, explanation, and record IDs for one date.

    ``candidate_records`` are audit-only records already scoped to the requested
    provision. The function never makes candidates retrievable. ``eligible_records``
    were selected by TemporalCorpus's verified-status, legal-interval, and coverage
    gates.
    """
    day = _parse_date(reference_date)
    if day is None:
        state = TemporalResolutionState.EVIDENCE_UNAVAILABLE
        return _result(state, [], [])

    applicable = [record for record in candidate_records if _covers_legal_date(record, day)]
    partial = [record for record in applicable if record.get("verification_status") != "verified"]
    if partial:
        state = TemporalResolutionState.HISTORICAL_TEXT_UNVERIFIED
        return _result(state, partial, [])

    outside = [
        record for record in candidate_records
        if record.get("verification_status") == "verified"
        and _covers_legal_date(record, day)
        and _has_coverage_cutoff(record)
        and not _covers_evidence_date(record, day)
    ]
    if outside or abstention_reason == "beyond_evidence_coverage":
        state = TemporalResolutionState.OUTSIDE_EVIDENCE_COVERAGE
        return _result(state, outside or candidate_records, [])

    if eligible_records:
        provision_statuses = {record.get("provision_status") for record in eligible_records}
        if provision_statuses == {"omitted"}:
            state = TemporalResolutionState.OMITTED_OR_REPEALED
            return _result(state, eligible_records, [])
        if provision_statuses == {"not_in_force"} and _has_following_insertion(
            eligible_records, candidate_records
        ):
            state = TemporalResolutionState.NOT_YET_INSERTED
            return _result(state, eligible_records, [])
        if retrieved_evidence and provision_statuses == {"in_force"}:
            state = TemporalResolutionState.IN_FORCE_VERIFIED
            return _result(state, eligible_records, retrieved_evidence)

    if abstention_reason == "historical_version_unverified":
        state = TemporalResolutionState.HISTORICAL_TEXT_UNVERIFIED
        return _result(state, applicable or candidate_records, [])
    if abstention_reason in {"missing_evidence_coverage", "evidence_coverage_unavailable"}:
        state = TemporalResolutionState.EVIDENCE_UNAVAILABLE
        return _result(state, candidate_records, [])
    if any(
        record.get("verification_status") == "verified"
        and _covers_legal_date(record, day)
        and not _has_coverage_cutoff(record)
        for record in candidate_records
    ):
        state = TemporalResolutionState.EVIDENCE_UNAVAILABLE
        return _result(state, candidate_records, [])
    if abstention_reason == "provision_omitted":
        state = TemporalResolutionState.OMITTED_OR_REPEALED
        return _result(state, eligible_records, [])
    return _result(TemporalResolutionState.EVIDENCE_UNAVAILABLE, candidate_records, [])


def _result(state: TemporalResolutionState, records: list[dict], evidence: list) -> dict:
    version_ids = sorted({
        row.get("version_id") for row in records if isinstance(row.get("version_id"), str)
    })
    citation_ids = sorted({
        item.metadata.get("chunk_id") for item in evidence
        if isinstance(getattr(item, "metadata", None), dict)
        and isinstance(item.metadata.get("chunk_id"), str)
    })
    return {
        "state": state.value,
        "explanation": MESSAGES[state],
        "version_ids": version_ids,
        "evidence_ids": citation_ids,
    }


def _parse_date(value: object) -> date | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.isoformat() == value else None


def _covers_legal_date(record: dict, day: date) -> bool:
    start = _parse_date(record.get("effective_from"))
    raw_end = record.get("effective_to")
    end = _parse_date(raw_end) if raw_end is not None else None
    return bool(start and (raw_end is None or end) and start <= day and (end is None or day < end))


def _covers_evidence_date(record: dict, day: date) -> bool:
    coverage = record.get("evidence_coverage")
    through = _parse_date(coverage.get("verified_through")) if isinstance(coverage, dict) else None
    return through is not None and day <= through


def _has_coverage_cutoff(record: dict) -> bool:
    coverage = record.get("evidence_coverage")
    return isinstance(coverage, dict) and _parse_date(coverage.get("verified_through")) is not None


def _has_following_insertion(eligible_records: list[dict], all_records: list[dict]) -> bool:
    """Require a matching, adjacent verified insertion before saying not-yet-inserted."""
    for record in eligible_records:
        if record.get("verification_status") != "verified" or record.get("provision_status") != "not_in_force":
            continue
        end = _parse_date(record.get("effective_to"))
        identity = _provision_identity(record)
        if end is None or not identity:
            continue
        for following in all_records:
            if (
                _provision_identity(following) == identity
                and following.get("verification_status") == "verified"
                and following.get("operation_type") == "inserted"
                and _parse_date(following.get("effective_from")) == end
            ):
                return True
    return False


def _provision_identity(record: dict) -> str | None:
    provision_id = record.get("provision_id")
    if isinstance(provision_id, str) and provision_id.strip():
        return provision_id
    article = record.get("article_number")
    return f"article:{article.upper()}" if isinstance(article, str) and article else None
