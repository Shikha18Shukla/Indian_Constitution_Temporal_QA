"""Fail-closed composition of explicitly supplied Article amendment operations.

This is an engineering utility, not a legal amendment parser. It applies only
operations whose source text, exact target text, effective date, and locator
are supplied and validated by the caller. It does not infer legal facts.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any


SUPPORTED_OPERATIONS = frozenset({
    "insert_article",
    "delete_article",
    "replace_article",
    "insert_clause",
    "replace_clause",
    "omit_clause",
    "modify_subclause",
    "modify_proviso",
    "modify_explanation",
})
TEXT_PATCH_OPERATIONS = frozenset({
    "replace_clause", "omit_clause", "modify_subclause",
    "modify_proviso", "modify_explanation",
})


class CompositionError(ValueError):
    """Raised when an operation is ambiguous, unsupported, or unprovenanced."""


def _iso_date(value: Any, field: str) -> date:
    if not isinstance(value, str):
        raise CompositionError(f"{field} must be an ISO YYYY-MM-DD string")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise CompositionError(f"{field} must be a valid ISO YYYY-MM-DD date") from exc
    if parsed.isoformat() != value:
        raise CompositionError(f"{field} must use canonical YYYY-MM-DD format")
    return parsed


def _validate_source(operation: dict) -> dict:
    source = operation.get("source_reference")
    if not isinstance(source, dict):
        raise CompositionError("operation requires source_reference provenance")
    for key in ("source_document", "page_or_locator", "claim"):
        if not isinstance(source.get(key), str) or not source[key].strip():
            raise CompositionError(f"source_reference.{key} is required")
    return {key: source[key] for key in ("source_document", "page_or_locator", "claim")}


@dataclass(frozen=True)
class AppliedOperation:
    operation_id: str
    operation_type: str
    effective_from: str
    target_unit: str
    source_reference: dict


@dataclass(frozen=True)
class CompositionResult:
    text: str | None
    state: str
    as_of: str
    applied_operations: tuple[AppliedOperation, ...]
    provenance_by_operation: tuple[dict, ...]
    consolidated_text_match: bool | None = None


def _replace_unique(text: str, expected: str, replacement: str, operation_id: str) -> str:
    if not isinstance(expected, str) or not expected:
        raise CompositionError(f"{operation_id}: match_text must be non-empty")
    count = text.count(expected)
    if count != 1:
        raise CompositionError(
            f"{operation_id}: exact target must occur once; found {count} occurrences"
        )
    return text.replace(expected, replacement, 1)


def _apply(text: str | None, operation: dict, operation_type: str, operation_id: str) -> str | None:
    if operation_type == "insert_article":
        if text is not None:
            raise CompositionError(f"{operation_id}: insert_article requires absent base text")
        result = operation.get("replacement_text")
        if not isinstance(result, str) or not result.strip():
            raise CompositionError(f"{operation_id}: insert_article requires complete replacement_text")
        return result

    if operation_type == "delete_article":
        if not isinstance(text, str) or not text.strip():
            raise CompositionError(f"{operation_id}: delete_article requires current Article text")
        if operation.get("match_text") != text:
            raise CompositionError(f"{operation_id}: delete_article match_text must equal the whole current text")
        return None

    if operation_type == "replace_article":
        if not isinstance(text, str) or not text.strip():
            raise CompositionError(f"{operation_id}: replace_article requires current Article text")
        if operation.get("match_text") != text:
            raise CompositionError(f"{operation_id}: replace_article match_text must equal the whole current text")
        replacement = operation.get("replacement_text")
        if not isinstance(replacement, str) or not replacement.strip():
            raise CompositionError(f"{operation_id}: replace_article requires complete replacement_text")
        return replacement

    if not isinstance(text, str) or not text:
        raise CompositionError(f"{operation_id}: clause-level operation requires current Article text")

    if operation_type == "insert_clause":
        anchor = operation.get("anchor_text")
        addition = operation.get("insert_text")
        position = operation.get("position")
        if not isinstance(anchor, str) or not anchor or not isinstance(addition, str) or not addition:
            raise CompositionError(f"{operation_id}: insert_clause requires exact anchor_text and insert_text")
        if position not in {"before", "after"}:
            raise CompositionError(f"{operation_id}: insert_clause position must be 'before' or 'after'")
        replacement = f"{addition}{anchor}" if position == "before" else f"{anchor}{addition}"
        return _replace_unique(text, anchor, replacement, operation_id)

    if operation_type in TEXT_PATCH_OPERATIONS:
        replacement = "" if operation_type == "omit_clause" else operation.get("replacement_text")
        if not isinstance(replacement, str):
            raise CompositionError(f"{operation_id}: {operation_type} requires replacement_text")
        return _replace_unique(text, operation.get("match_text"), replacement, operation_id)

    raise CompositionError(f"{operation_id}: unsupported operation type {operation_type!r}")


def compose_provision(
    *,
    provision_id: str,
    base_text: str | None,
    base_effective_from: str,
    operations: list[dict],
    as_of: str,
    base_verification_status: str = "unverified",
    official_consolidated_text: str | None = None,
) -> CompositionResult:
    """Compose a provision snapshot at ``as_of`` from verified explicit ops.

    Operations are sorted by effective date then `sequence`; tied/missing
    sequence values at the same date are rejected. Every operation must carry
    source provenance and an exact text precondition. Text comparison with an
    optional official consolidated snapshot is byte-for-byte after no
    normalization; a mismatch raises instead of being silently repaired.
    """
    if not isinstance(provision_id, str) or not provision_id.strip():
        raise CompositionError("provision_id is required")
    if base_verification_status != "verified":
        raise CompositionError("base version must be verified before composition")
    start_day = _iso_date(base_effective_from, "base_effective_from")
    as_of_day = _iso_date(as_of, "as_of")
    if as_of_day < start_day:
        return CompositionResult(None, "before_base_effective_from", as_of, (), ())
    if base_text is not None and (not isinstance(base_text, str) or not base_text.strip()):
        raise CompositionError("base_text must be non-empty text or None")
    if not isinstance(operations, list):
        raise CompositionError("operations must be a list")

    prepared: list[tuple[date, int, str, dict, dict]] = []
    seen_ids = set()
    same_day_sequences = set()
    for item in operations:
        if not isinstance(item, dict):
            raise CompositionError("each operation must be an object")
        op_id = item.get("operation_id")
        if not isinstance(op_id, str) or not op_id.strip() or op_id in seen_ids:
            raise CompositionError("operation_id must be non-empty and unique")
        seen_ids.add(op_id)
        op_type = item.get("operation_type")
        if op_type not in SUPPORTED_OPERATIONS:
            raise CompositionError(f"{op_id}: unsupported operation type {op_type!r}")
        if item.get("verification_status") != "verified":
            raise CompositionError(f"{op_id}: amendment operation is not verified")
        if item.get("provision_id") != provision_id:
            raise CompositionError(f"{op_id}: operation provision_id does not match requested provision")
        if not isinstance(item.get("target_unit"), str) or not item["target_unit"].strip():
            raise CompositionError(f"{op_id}: target_unit is required")
        day = _iso_date(item.get("effective_from"), f"{op_id}.effective_from")
        if day < start_day:
            raise CompositionError(f"{op_id}: operation predates base_effective_from")
        sequence = item.get("sequence", 0)
        if not isinstance(sequence, int) or isinstance(sequence, bool) or sequence < 0:
            raise CompositionError(f"{op_id}: sequence must be a non-negative integer")
        day_seq = (day, sequence)
        if day_seq in same_day_sequences:
            raise CompositionError(f"{op_id}: ambiguous same-day sequence {sequence}")
        same_day_sequences.add(day_seq)
        source = _validate_source(item)
        prepared.append((day, sequence, op_id, item, source))

    prepared.sort(key=lambda row: (row[0], row[1], row[2]))
    current = base_text
    applied: list[AppliedOperation] = []
    provenance: list[dict] = []
    for day, _sequence, op_id, operation, source in prepared:
        if day > as_of_day:
            break
        current = _apply(current, operation, operation["operation_type"], op_id)
        applied.append(AppliedOperation(
            operation_id=op_id,
            operation_type=operation["operation_type"],
            effective_from=day.isoformat(),
            target_unit=operation["target_unit"],
            source_reference=source,
        ))
        provenance.append({
            "operation_id": op_id,
            "target_unit": operation["target_unit"],
            "source_reference": source,
        })

    state = "omitted_or_repealed" if current is None else "composed_text"
    match = None
    if official_consolidated_text is not None:
        if current is None:
            raise CompositionError("cannot compare an omitted provision to consolidated text")
        if not isinstance(official_consolidated_text, str) or not official_consolidated_text:
            raise CompositionError("official_consolidated_text must be non-empty text")
        match = current == official_consolidated_text
        if not match:
            raise CompositionError("composed text does not exactly match official consolidated text")

    return CompositionResult(
        text=current,
        state=state,
        as_of=as_of,
        applied_operations=tuple(applied),
        provenance_by_operation=tuple(provenance),
        consolidated_text_match=match,
    )
