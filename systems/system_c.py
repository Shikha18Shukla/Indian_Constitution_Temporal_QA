"""System C: verified historical Article selection and evidence-grounded QA."""

from __future__ import annotations

import argparse
from datetime import date
import json
import os
from pathlib import Path
import re
import sys
import time
from typing import Callable
from uuid import uuid4

from systems.generation_settings import GenerationSettings
from systems.current_text_index import DEFAULT_CURRENT_TEXT_INDEX_PATH
from systems.static_index import DEFAULT_EMBEDDING_MODEL, FastEmbedEncoder, SQLiteVectorIndex
from systems.system_a import (
    ApiRequestError,
    MissingApiKeyError,
    RateLimitError,
    _append_jsonl,
    _effective_temperature,
    _log_generation_failure,
    _log_generation_success,
    _utc_timestamp,
    _validate_question,
    classify_api_error,
    generate_with_gemini,
    load_dotenv_file,
)
from systems.temporal_corpus import (
    TemporalCorpus,
    configured_dataset_path,
    load_temporal_corpus,
)
from systems.temporal_index import TemporalArticleIndex
from systems.temporal_states import resolve_temporal_state
from systems.provision_resolver import ProvisionResolver


SYSTEM_NAME = "System C — Temporal RAG"
ROOT = Path(__file__).resolve().parents[1]
RESULTS_PATH = ROOT / "results" / "system_c" / "runs.jsonl"
DEFAULT_TOP_K = 5
ARTICLE_IDENTIFIER = re.compile(
    r"\b(?:articles?|arts?\.?)\s*"
    r"(?P<numbers>\d{1,3}[a-z]{0,3}(?:-[a-z])?"
    r"(?:\s*(?:,|and|&)\s*\d{1,3}[a-z]{0,3}(?:-[a-z])?)*)",
    re.I,
)
ARTICLE_NUMBER = re.compile(r"\d{1,3}[a-z]{0,3}(?:-[a-z])?", re.I)
TRAILING_CLAUSE_PATH = re.compile(
    r"\s*((?:\(\s*(?:\d+|[a-z]|[ivxlcdm]{2,4})\s*\)\s*)+)", re.I,
)
CLAUSE_IDENTIFIER = re.compile(r"\b(?:clause|subclause|paragraph)\s*\(\s*([0-9a-zivxlcdm]+)\s*\)", re.I)
SCHEDULE_IDENTIFIER = re.compile(r"\b(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth)\s+schedule\b", re.I)
# Questions about an Amendment Act's own text (title date, commencement
# mechanism, operation sections) are not Article-version questions. Routing
# them through the heading-only Article resolver produces unrelated evidence.
AMENDMENT_ACT_REFERENCE = re.compile(
    r"\bamendment\b[^.;]{0,40}\bact\b|\bact\b[^.;]{0,40}\bamendment\b", re.I,
)


def references_amendment_act(question: str) -> bool:
    """Return True when the question explicitly refers to an Amendment Act."""
    return bool(AMENDMENT_ACT_REFERENCE.search(question))


def _article_matches(question: str) -> list[tuple[str, int, int]]:
    """Return (identifier, start, end) for each Article in a reference.

    Handles coordinated lists that share one keyword, such as
    ``Articles 14 and 21`` or ``Articles 21A, 45 and 51A``, while preserving
    suffix-aware identity so Article 21 and 21A stay distinct.
    """
    matches = []
    for reference in ARTICLE_IDENTIFIER.finditer(question):
        offset = reference.start("numbers")
        for number in ARTICLE_NUMBER.finditer(reference.group("numbers")):
            matches.append((number.group(0), offset + number.start(), offset + number.end()))
    return matches


def identify_article_numbers(question: str) -> list[str]:
    """Extract explicit Article identifiers, including inserted and hyphenated forms."""
    identifiers = []
    for number, _start, _end in _article_matches(question):
        identifier = number.upper()
        if identifier not in identifiers:
            identifiers.append(identifier)
    return identifiers


def identify_provision_ids(question: str) -> list[str]:
    """Resolve explicit Article/clause or Schedule references to generic IDs.

    Bare Article references retain the historic ``article:<number>`` identity.
    Clause and Schedule labels are selectors only; unknown identifiers fail
    closed because the corpus must contain a verified record for them.
    """
    found = []
    clauses = list(CLAUSE_IDENTIFIER.finditer(question))
    for number, start, end in _article_matches(question):
        provision_id = f"article:{number.upper()}"
        trailing_path = TRAILING_CLAUSE_PATH.match(question, end)
        if trailing_path:
            labels = re.findall(r"\(\s*([0-9a-zivxlcdm]+)\s*\)", trailing_path.group(1), re.I)
            provision_id += "".join(f"/({label.casefold()})" for label in labels)
        else:
            nearby_clause = next((clause for clause in clauses
                if abs(clause.start() - end) < 80 or abs(start - clause.end()) < 80), None)
            if nearby_clause:
                provision_id += f"/({nearby_clause.group(1).casefold()})"
        if provision_id not in found:
            found.append(provision_id)
    for schedule in SCHEDULE_IDENTIFIER.finditer(question):
        provision_id = f"schedule:{schedule.group(1).casefold()}"
        if provision_id not in found:
            found.append(provision_id)
    return found


def _evidence_block(item) -> str:
    metadata = item.metadata
    interval_end = metadata["effective_to"] or "no recorded end date"
    amendment = metadata.get("source_amendment")
    source_reference = metadata["source_reference"]
    boundary_evidence = []
    for evidence_name in ("commencement_evidence", "end_boundary_evidence"):
        boundary = source_reference.get(evidence_name)
        if boundary:
            boundary_evidence.append(
                f"{evidence_name}={boundary['source_document']} at {boundary['page_or_locator']} "
                f"(date={boundary['effective_date']})"
            )
    boundary_note = "; ".join(boundary_evidence)
    provision_label = (
        f"Article {metadata['article_number']}"
        if metadata.get("article_number") else f"Provision {metadata.get('provision_id')}"
    )
    act_note = ""
    if amendment:
        act_note = (
            f"; source Act assent date={amendment.get('act_date')} "
            "(provenance only, not the effective date)"
        )
    return (
        f"[{metadata['chunk_id']}] [Evidence | {provision_label} | "
        f"version={metadata['version_id']} | interval=[{metadata['effective_from']}, {interval_end}) | "
        f"evidence verified through={metadata['evidence_coverage']['verified_through']} inclusive | "
        f"verification={metadata['verification_status']} | source={metadata['source_document']} | "
        f"locator={metadata['source_locator']} | section={metadata.get('source_section')}"
        f" | interval evidence={boundary_note}{act_note}]\n{metadata['chunk_text']}"
    )


def build_temporal_prompt(question: str, reference_date: str, evidence: list) -> str:
    context = "\n\n".join(_evidence_block(item) for item in evidence)
    return (
        "Answer the Indian constitutional law question using only the verified, date-eligible "
        "Article-version evidence below. The reference date determines which version applies. "
        "Do not use current Constitution wording, outside knowledge, web search, or any version "
        "not shown here. Cite each supporting passage with its exact evidence ID in square "
        "brackets. If the evidence does not support an answer, say that the available verified "
        "temporal evidence is insufficient. Act assent dates shown in provenance are not effective dates.\n\n"
        f"Reference date: {reference_date}\nQuestion: {question}\n\n"
        f"Verified temporal evidence:\n{context}"
    )


def build_comparison_prompt(
    question: str, first_date: str, second_date: str,
    first_evidence: list, second_evidence: list,
) -> str:
    """Prompt for an explicit two-date comparison; each side is separately gated."""
    first_context = "\n\n".join(_evidence_block(item) for item in first_evidence)
    second_context = "\n\n".join(_evidence_block(item) for item in second_evidence)
    return (
        "Compare the Indian constitutional position on the two dates using only the verified, "
        "date-eligible evidence below. Each date's evidence was selected independently; do not "
        "use a version from one date to answer the other. State the position on each date, then "
        "the differences and continuities. Cite each supporting passage with its exact evidence "
        "ID in square brackets. If either side lacks sufficient verified evidence, say so for "
        "that date and do not infer the missing text. Act assent dates are provenance, not "
        "effective dates.\n\n"
        f"Question: {question}\n\n"
        f"=== FIRST DATE {first_date} ===\n{first_context}\n\n"
        f"=== SECOND DATE {second_date} ===\n{second_context}"
    )


def build_unverified_current_text_prompt(
    question: str, reference_date: str, hits: list,
) -> str:
    """Prompt for the opt-in fallback: unverified current text, never temporal law."""
    blocks = []
    for hit in hits:
        metadata = hit.metadata
        label = (
            f"Article {metadata['article_number']}"
            if metadata.get("article_number") else f"Provision {metadata.get('provision_id')}"
        )
        blocks.append(
            f"[{metadata['chunk_id']}] [UNVERIFIED CURRENT TEXT | {label} | "
            f"snapshot as of={metadata.get('snapshot_as_of')} | "
            f"source={metadata.get('source_document')} | locator={metadata.get('source_locator')}]\n"
            f"{metadata['chunk_text']}"
        )
    context = "\n\n".join(blocks)
    return (
        "The verified temporal corpus has no eligible version for the requested date. The "
        "passages below are unverified current-text extraction from the consolidated edition. "
        "They may not reflect the law on the requested date and must never be presented as a "
        "verified historical version. Use them only to describe current text, explicitly label "
        "the answer as based on unverified current text, and do not assert that it applied on "
        "the requested date. Cite each passage with its exact evidence ID in square brackets. "
        "If the passages do not support an answer, say so.\n\n"
        f"Requested date: {reference_date}\nQuestion: {question}\n\n"
        f"Unverified current-text evidence:\n{context}"
    )


def _eligible_log_fields(versions: list[dict]) -> tuple[list[str], list[dict], list[dict]]:
    return (
        [record["version_id"] for record in versions],
        [
            {"version_id": row["version_id"], "effective_from": row["effective_from"],
             "effective_to": row["effective_to"],
             "evidence_verified_through": row["evidence_coverage"]["verified_through"]}
            for row in versions
        ],
        [
            {"version_id": row["version_id"], "status": row["verification_status"]}
            for row in versions
        ],
    )


BRACKETED_CITATION = re.compile(r"\[([A-Za-z0-9][A-Za-z0-9_\-]{2,})\]")


def _citation_diagnostics(answer: object, evidence: list) -> dict:
    """Non-blocking citation check: which retrieved chunks the answer cites.

    This records diagnostics only; it never changes abstention or run
    status, so saved-run comparisons remain interpretable.
    """
    retrieved = {item.metadata.get("chunk_id") for item in evidence} - {None}
    if not isinstance(answer, str) or not answer.strip():
        return {"cited_chunk_ids": [], "invalid_citation_ids": [],
                "citation_validation": "generation_missing"}
    cited = set(BRACKETED_CITATION.findall(answer))
    # Plain bracketed prose (e.g. "[1956-11-01, ...]") is not a chunk id;
    # only temporal-/chunk-like ids are treated as citation attempts.
    attempts = {value for value in cited if value.startswith(("temporal-", "chunk-", "fulltext-"))}
    invalid = sorted(attempts - retrieved)
    valid = sorted(attempts & retrieved)
    if invalid:
        status = "invalid_citation_present"
    elif valid:
        status = "valid"
    else:
        status = "missing_citation"
    return {"cited_chunk_ids": valid, "invalid_citation_ids": invalid,
            "citation_validation": status}


def _temporal_abstention_reason(
    excluded: list[dict], reference_date: str | None = None,
) -> str:
    """Classify missing evidence without claiming that an unrecorded provision never existed."""
    if not excluded:
        return "no_temporal_version_record"
    verified = [row for row in excluded if row.get("verification_status") == "verified"]
    if not verified:
        unverified = [row for row in excluded if row.get("verification_status") in {
            "partially_verified", "unverified",
        }]
        if reference_date:
            try:
                day = date.fromisoformat(reference_date)
            except ValueError:
                day = None
            if day is not None and any(
                (start := _safe_date(row.get("effective_from"))) is not None
                and day >= start
                and (row.get("effective_to") is None
                     or ((end := _safe_date(row.get("effective_to"))) is not None and day < end))
                for row in unverified
            ):
                return "historical_version_unverified"
        return "no_verified_legal_version"
    legal_candidates = [row for row in verified if row.get("exclusion_reason") != "legal_interval_mismatch"]
    if not legal_candidates:
        return "legal_interval_mismatch"
    reasons = {row.get("exclusion_reason") for row in legal_candidates}
    if "missing_evidence_coverage" in reasons:
        return "missing_evidence_coverage"
    if "beyond_evidence_coverage" in reasons:
        return "beyond_evidence_coverage"
    return "no_verified_legal_version"


def _safe_date(value: object) -> date | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.isoformat() == value else None


def _temporal_state(reason: str | None, eligible: list[dict], evidence: list) -> str:
    """Expose the kind of evidence state without confusing it with answer correctness."""
    if evidence:
        return "verified_text"
    statuses = {row.get("provision_status") for row in eligible}
    if statuses == {"not_in_force"}:
        return "verified_not_in_force_state"
    if statuses == {"omitted"}:
        return "verified_omitted_state"
    if reason == "historical_version_unverified":
        return "historical_version_unverified"
    if reason in {"missing_evidence_coverage", "beyond_evidence_coverage"}:
        return "evidence_unavailable"
    if reason == "no_temporal_version_record":
        return "no_temporal_version_record"
    if reason == "amendment_text_not_in_verified_corpus":
        return "amendment_text_unavailable"
    if reason == "legal_interval_mismatch":
        return "no_version_for_reference_date"
    if reason:
        return "temporal_evidence_unavailable"
    return "verified_text_unavailable"


def _selected_state_abstention_reason(eligible: list[dict], evidence: list) -> str | None:
    if evidence or not eligible:
        return None
    statuses = {row.get("provision_status") for row in eligible}
    if statuses == {"not_in_force"}:
        return "provision_not_in_force"
    if statuses == {"omitted"}:
        return "provision_omitted"
    if any(
        row.get("provision_status") == "in_force"
        and not (isinstance(row.get("text"), str) and row["text"].strip())
        for row in eligible
    ):
        return "verified_version_has_no_text"
    return "insufficient_verified_evidence"


def _resolve_without_explicit_identifier(question: str) -> dict:
    """Route natural-language queries from headings only, never as answer evidence."""
    try:
        return ProvisionResolver.load().resolve(question)
    except (OSError, ValueError, json.JSONDecodeError):
        return {
            "status": "unresolved", "provision_ids": [], "candidates": [],
            "basis": "heading_only_lexical", "warning": "Provision heading inventory unavailable.",
        }


def run_experiment(
    question_id: str,
    question: str,
    reference_date: str,
    settings: GenerationSettings,
    api_key: str | None,
    corpus: TemporalCorpus,
    embedder=None,
    generate: Callable[[str, GenerationSettings, str], str] = generate_with_gemini,
    output_path: Path = RESULTS_PATH,
    top_k: int = DEFAULT_TOP_K,
    timestamp: str | None = None,
    provision_resolution: dict | None = None,
    comparison_date: str | None = None,
    fallback_index=None,
) -> dict:
    """Run one temporal QA experiment; date/status filtering precedes retrieval.

    ``comparison_date`` adds an independently gated second date. ``fallback_index``
    is opt-in and may only supply explicitly unverified current text when no
    verified version is eligible; it never upgrades that text to law.
    """
    _validate_question(question_id, question, reference_date)
    if comparison_date is not None:
        try:
            parsed_comparison = date.fromisoformat(comparison_date)
        except (TypeError, ValueError) as exc:
            raise ValueError("comparison_date must be a valid YYYY-MM-DD date") from exc
        if parsed_comparison.isoformat() != comparison_date:
            raise ValueError("comparison_date must use YYYY-MM-DD format")
        if comparison_date == reference_date:
            raise ValueError("comparison_date must differ from reference_date")
    requested = identify_article_numbers(question)
    explicit_provisions = identify_provision_ids(question)
    resolution = provision_resolution
    amendment_text_only = (
        not requested and not explicit_provisions and references_amendment_act(question)
    )
    if not requested and not explicit_provisions and resolution is None:
        if amendment_text_only:
            resolution = {
                "status": "amendment_text_unsupported",
                "provision_ids": [],
                "candidates": [],
                "basis": "amendment_act_reference",
                "warning": (
                    "The question asks about Amendment Act text; the verified temporal "
                    "corpus contains Article versions, not Amendment Act text."
                ),
            }
        else:
            resolution = _resolve_without_explicit_identifier(question)
    requested_provisions = explicit_provisions or (
        list(resolution.get("provision_ids", []))
        if resolution and resolution.get("status") == "resolved" else []
    )
    candidate_records = corpus.candidates_for(requested or None, requested_provisions or None)
    resolution_failed = bool(
        not requested and not explicit_provisions and resolution
        and resolution.get("status") in {"ambiguous", "unresolved", "amendment_text_unsupported"}
    )
    run_timestamp = timestamp or _utc_timestamp()
    retrieval_started_at = _utc_timestamp()
    retrieval_started = time.perf_counter()
    if resolution_failed:
        eligible, excluded = [], []
        comparison_eligible, comparison_excluded = [], []
    else:
        eligible, excluded = corpus.select_with_exclusions(
            reference_date, requested or None, requested_provisions or None,
        )
        comparison_eligible, comparison_excluded = (
            corpus.select_with_exclusions(
                comparison_date, requested or None, requested_provisions or None,
            ) if comparison_date else ([], [])
        )
    selected_ids, intervals, statuses = _eligible_log_fields(eligible)
    comparison_ids, comparison_intervals, comparison_statuses = _eligible_log_fields(
        comparison_eligible
    )
    evidence = []
    index = TemporalArticleIndex(eligible, reference_date, embedder=embedder)
    if eligible:
        evidence = index.search(
            question, top_k=top_k, article_numbers=requested or None,
            provision_ids=requested_provisions or None,
        )
    comparison_evidence = []
    if comparison_eligible:
        comparison_index = TemporalArticleIndex(
            comparison_eligible, comparison_date, embedder=embedder,
        )
        comparison_evidence = comparison_index.search(
            question, top_k=top_k, article_numbers=requested or None,
            provision_ids=requested_provisions or None,
        )

    fallback_hits = []
    fallback_used = False
    if (
        not resolution_failed and not evidence and not comparison_date
        and fallback_index is not None
    ):
        try:
            fallback_hits = list(fallback_index.search(question, top_k=top_k))
        except Exception:
            fallback_hits = []
        fallback_used = bool(fallback_hits)
    retrieval_elapsed = round(time.perf_counter() - retrieval_started, 6)
    retrieval_completed_at = _utc_timestamp()

    if resolution_failed:
        if resolution.get("status") == "amendment_text_unsupported":
            reason = "amendment_text_not_in_verified_corpus"
        else:
            reason = "provision_ambiguous" if resolution.get("status") == "ambiguous" else "provision_unresolved"
    elif comparison_date and not eligible:
        reason = _temporal_abstention_reason(excluded, reference_date)
    elif comparison_date and not comparison_eligible:
        reason = "comparison_date_has_no_verified_version"
    elif comparison_date and not evidence:
        reason = _selected_state_abstention_reason(eligible, evidence) or "insufficient_verified_evidence"
    elif comparison_date and not comparison_evidence:
        reason = (
            _selected_state_abstention_reason(comparison_eligible, comparison_evidence)
            or "comparison_date_has_no_verified_evidence"
        )
    elif not eligible and not fallback_used:
        reason = _temporal_abstention_reason(excluded, reference_date)
    elif not eligible and fallback_used:
        reason = None
    elif eligible and not evidence:
        reason = _selected_state_abstention_reason(eligible, evidence)
    elif not evidence:
        reason = "insufficient_verified_evidence"
    else:
        reason = None

    if comparison_date and evidence and comparison_evidence:
        prompt = build_comparison_prompt(
            question, reference_date, comparison_date, evidence, comparison_evidence,
        )
    elif fallback_used and reason is None:
        prompt = build_unverified_current_text_prompt(question, reference_date, fallback_hits)
    elif evidence:
        prompt = build_temporal_prompt(question, reference_date, evidence)
    else:
        prompt = None
    logged_evidence = fallback_hits if fallback_used else evidence
    record = {
        "question_id": question_id,
        "question": question,
        "reference_date": reference_date,
        "system_name": SYSTEM_NAME,
        "dataset_id": corpus.dataset_id,
        "requested_article_identifier": requested[0] if requested else None,
        "requested_article_identifiers": requested,
        "requested_provision_ids": requested_provisions,
        "provision_resolution": resolution,
        "selected_version_ids": selected_ids,
        "effective_intervals": intervals,
        "verification_statuses": statuses,
        "excluded_candidate_versions": excluded,
        "comparison_reference_date": comparison_date,
        "comparison_selected_version_ids": comparison_ids,
        "comparison_effective_intervals": comparison_intervals,
        "comparison_verification_statuses": comparison_statuses,
        "comparison_excluded_candidate_versions": comparison_excluded,
        "retrieval_method": (
            "unverified_current_text_fallback"
            if fallback_used else (
                "temporal filter first, then BM25+dense cosine RRF (K=60, lexical weight 4) "
                "with exact-provision priority tier over verified date-eligible versions; top-K applied"
                if embedder is not None else
                "temporal filter first, then BM25 ranking with exact-provision priority tier "
                "over verified date-eligible versions; top-K applied"
            )
        ),
        "fallback_used": fallback_used,
        "fallback_verification_status": "unverified_current_text" if fallback_used else None,
        "retrieved_chunk_ids": [item.metadata["chunk_id"] for item in logged_evidence],
        "comparison_retrieved_chunk_ids": [
            item.metadata["chunk_id"] for item in comparison_evidence
        ],
        "retrieved_chunks": [
            {**item.metadata, "retrieval_score": item.score,
             "article_match": getattr(item, "article_match", False),
             "dense_score": getattr(item, "dense_score", None),
             "dense_rank": getattr(item, "dense_rank", None),
             "lexical_rank": getattr(item, "lexical_rank", None),
             "hybrid_score": getattr(item, "hybrid_score", None)}
            for item in logged_evidence
        ],
        "source_provenance": [
            {key: item.metadata.get(key) for key in (
                "chunk_id", "version_id", "provision_id", "provision_type", "article_number", "effective_from", "effective_to",
                "verification_status", "evidence_coverage", "source_document", "source_locator", "source_section",
                "source_amendment", "source_reference", "snapshot_as_of",
            )}
            for item in logged_evidence
        ],
        "prompt": prompt,
        "raw_answer": None,
        "model_name": settings.model_name,
        "generation_model": settings.model_name,
        "generation_settings": {
            "temperature": _effective_temperature(settings),
            "max_output_tokens": settings.max_output_tokens,
            "request_timeout_seconds": settings.request_timeout_seconds,
            "max_retries": settings.max_retries,
            "retry_backoff_seconds": settings.retry_backoff_seconds,
        },
        "retrieval_used": bool(evidence or comparison_evidence or fallback_hits),
        "temporal_filtering_used": not fallback_used,
        "web_access_used": False,
        "retrieval_started_at": retrieval_started_at,
        "retrieval_completed_at": retrieval_completed_at,
        "retrieval_elapsed_seconds": retrieval_elapsed,
        "generation_started_at": None,
        "generation_elapsed_seconds": None,
        "abstention_status": reason is not None,
        "abstention_reason": reason,
        "cited_chunk_ids": [],
        "invalid_citation_ids": [],
        "citation_validation": "not_checked",
        "temporal_state": (
            "unverified_current_text_fallback" if fallback_used
            else _temporal_state(reason, eligible, evidence)
        ),
        "comparison_temporal_state": (
            _temporal_state(
                _temporal_abstention_reason(comparison_excluded, comparison_date)
                if not comparison_eligible else (
                    _selected_state_abstention_reason(comparison_eligible, comparison_evidence)
                    if not comparison_evidence else None
                ),
                comparison_eligible,
                comparison_evidence,
            ) if comparison_date else None
        ),
        "attempt_count": 0,
        "final_status": "not_attempted",
        "final_api_status": None,
        "error_details": [],
        "run_timestamp": run_timestamp,
        "run_status": "abstained" if reason else "failed",
        "error_message": None,
    }
    record["temporal_resolution"] = resolve_temporal_state(
        reference_date, candidate_records, eligible, evidence, reason,
    )
    if comparison_date is not None:
        comparison_candidates = corpus.candidates_for(
            requested or None, requested_provisions or None,
        )
        record["comparison_temporal_resolution"] = resolve_temporal_state(
            comparison_date, comparison_candidates, comparison_eligible,
            comparison_evidence, (
                _temporal_abstention_reason(comparison_excluded, comparison_date)
                if not comparison_eligible else (
                    _selected_state_abstention_reason(comparison_eligible, comparison_evidence)
                    if not comparison_evidence else None
                )
            ),
        )

    if reason:
        record["raw_answer"] = (
            "I cannot answer from a verified Article version effective on "
            f"{reference_date}. The available verified temporal evidence is insufficient."
        )
        record["citation_validation"] = "abstention_no_generation"
        record["run_status"] = "abstained"
        _append_jsonl(Path(output_path), record)
        return record

    if not api_key or not api_key.strip():
        failure = MissingApiKeyError("GEMINI_API_KEY is missing or empty")
        failure.attempt_count = 0
        failure.error_details = []
        failure.final_status = "failed"
        failure.final_api_status = "missing_api_key"
        classified = failure
    else:
        classified = None

    if classified is None:
        record["generation_started_at"] = _utc_timestamp()
        generation_started = time.perf_counter()
        try:
            answer = generate(prompt, settings, api_key)
            if not isinstance(answer, str) or not answer.strip():
                raise ApiRequestError("Gemini returned an empty text response")
            record["generation_elapsed_seconds"] = round(time.perf_counter() - generation_started, 6)
            _log_generation_success(record, answer)
            record.update(_citation_diagnostics(answer, logged_evidence))
            record["run_status"] = "succeeded"
        except Exception as exc:
            record["generation_elapsed_seconds"] = round(time.perf_counter() - generation_started, 6)
            classified = exc if isinstance(exc, (MissingApiKeyError, ApiRequestError)) else classify_api_error(exc)
    if classified is not None:
        _log_generation_failure(record, classified)
        record["citation_validation"] = "generation_failed"
        record["error_message"] = str(classified)
        record["run_status"] = "failed"
        record["abstention_status"] = False
    _append_jsonl(Path(output_path), record)
    return record


def _positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be an integer") from exc
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Run verified temporal Article RAG (System C).")
    commands = parser.add_subparsers(dest="command", required=True)
    ask = commands.add_parser("ask", help="Answer using only verified Article versions effective on the reference date")
    ask.add_argument("--question-id", help="Benchmark question ID; generated if omitted")
    ask.add_argument("--question", required=True)
    ask.add_argument("--reference-date", required=True, help="YYYY-MM-DD date used for half-open interval selection")
    ask.add_argument("--comparison-date", default=None, help="Optional second YYYY-MM-DD date for a two-date comparison")
    ask.add_argument("--allow-unverified-fallback", action="store_true",
                     help="When no verified version is eligible, allow labelled unverified current text")
    ask.add_argument("--top-k", type=_positive_int, default=DEFAULT_TOP_K)
    ask.add_argument("--dataset-path", type=Path, default=None)
    ask.add_argument("--embedding-model", default=DEFAULT_EMBEDDING_MODEL)
    args = parser.parse_args(argv)
    try:
        question_id = args.question_id or f"adhoc-{uuid4().hex}"
        _validate_question(question_id, args.question, args.reference_date)
        load_dotenv_file()
        settings = GenerationSettings.from_environment()
        corpus = load_temporal_corpus(configured_dataset_path(args.dataset_path))
        requested = identify_article_numbers(args.question)
        requested_provisions = identify_provision_ids(args.question)
        provision_resolution = None
        if not requested and not requested_provisions:
            if references_amendment_act(args.question):
                provision_resolution = {
                    "status": "amendment_text_unsupported",
                    "provision_ids": [],
                    "candidates": [],
                    "basis": "amendment_act_reference",
                    "warning": (
                        "The question asks about Amendment Act text; the verified temporal "
                        "corpus contains Article versions, not Amendment Act text."
                    ),
                }
            else:
                provision_resolution = _resolve_without_explicit_identifier(args.question)
        if provision_resolution and provision_resolution.get("status") != "resolved":
            date_eligible = []
        else:
            routed_provisions = requested_provisions or (
                list(provision_resolution.get("provision_ids", [])) if provision_resolution else []
            )
            date_eligible = corpus.select(
                args.reference_date, requested or None, routed_provisions or None,
            )
        has_text = any(
            row["provision_status"] == "in_force" and isinstance(row.get("text"), str)
            and row["text"].strip() for row in date_eligible
        )
        if args.comparison_date and provision_resolution and provision_resolution.get("status") != "resolved":
            comparison_eligible = []
        elif args.comparison_date:
            comparison_eligible = corpus.select(
                args.comparison_date, requested or None,
                (requested_provisions or (list(provision_resolution.get("provision_ids", []))
                 if provision_resolution else [])) or None,
            )
            has_text = has_text or any(
                row["provision_status"] == "in_force" and isinstance(row.get("text"), str)
                and row["text"].strip() for row in comparison_eligible
            )
        # Load the same small CPU embedding model as System B only when there is
        # text to retrieve, or when the labelled fallback is explicitly enabled.
        encoder = (
            FastEmbedEncoder(args.embedding_model)
            if has_text or args.allow_unverified_fallback else None
        )
        fallback_index = None
        if args.allow_unverified_fallback:
            fallback_path = Path(DEFAULT_CURRENT_TEXT_INDEX_PATH)
            if not fallback_path.is_file():
                raise ValueError(
                    f"Unverified current-text index not found: {fallback_path}; "
                    "build it with systems/current_text_index.py"
                )
            fallback_index = SQLiteVectorIndex(fallback_path, encoder)
        result = run_experiment(
            question_id=question_id,
            question=args.question,
            reference_date=args.reference_date,
            settings=settings,
            api_key=os.getenv("GEMINI_API_KEY"),
            corpus=corpus,
            embedder=encoder,
            top_k=args.top_k,
            provision_resolution=provision_resolution,
            comparison_date=args.comparison_date,
            fallback_index=fallback_index,
        )
    except (ValueError, MissingApiKeyError, RateLimitError, ApiRequestError, RuntimeError, OSError) as exc:
        print(f"System C error: {exc}", file=sys.stderr)
        return 2
    print(result["raw_answer"])
    print(f"Run status: {result['run_status']}", file=sys.stderr)
    print(f"Saved run: {RESULTS_PATH}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
