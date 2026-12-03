"""Opt-in DeepEval harness around the existing System C pipeline.

Importing this module does not import DeepEval, load credentials, or make API
calls. The only production path calls ``systems.system_c.run_experiment`` and
redirects its native JSONL log into a new per-evaluation directory.
"""

from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import statistics
import sys
from typing import Callable
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET = ROOT / "results" / "deepeval" / "deepeval_dataset.json"
DEFAULT_CONFIG = ROOT / "results" / "deepeval" / "deepeval_metrics_config.json"
DEFAULT_CONTROLS = ROOT / "results" / "deepeval" / "deepeval_abstention_controls.json"
DEFAULT_CONTROLS_MANIFEST = ROOT / "results" / "deepeval" / "deepeval_abstention_controls_manifest.json"
DEFAULT_OUTPUT_ROOT = ROOT / "results" / "deepeval" / "runs"
DEFAULT_CANONICAL = ROOT / "processed" / "canonical" / "article_versions_pilot.json"
DEFAULT_BENCHMARK = ROOT / "benchmark" / "questions.json"
DEEP_EVAL_PACKAGE = "deepeval"


class DeepEvalIntegrationError(RuntimeError):
    """Raised for an incomplete or unsafe evaluation setup."""


def canonical_json_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _read_json(path: Path) -> tuple[dict, bytes]:
    data = Path(path).read_bytes()
    return json.loads(data.decode("utf-8-sig")), data


def build_dataset_snapshot(benchmark_path: Path, canonical_path: Path) -> tuple[dict, dict]:
    """Freeze only verified, answerable Article 174 questions and source evidence.

    Q032 is deliberately omitted from answer metrics: it is a verified
    evidence-cutoff abstention control with no expected substantive answer.
    """
    benchmark, benchmark_bytes = _read_json(benchmark_path)
    canonical, canonical_bytes = _read_json(canonical_path)
    versions = {item.get("version_id"): item for item in canonical.get("records", [])}
    questions = []
    excluded = []
    for question in benchmark.get("questions", []):
        qid = question.get("question_id")
        if question.get("evaluation_status") != "suitable_for_evaluation":
            continue
        if "174" not in [str(a).upper() for a in question.get("target_articles", [])]:
            continue
        version_id = question.get("expected_version_id")
        record = versions.get(version_id)
        reason = None
        if not isinstance(question.get("expected_answer"), str) or not question["expected_answer"].strip():
            reason = "missing verified expected answer"
        elif not version_id or not isinstance(record, dict):
            reason = "no expected canonical version record"
        elif record.get("verification_status") != "verified":
            reason = "expected version is not verified in canonical snapshot"
        elif question.get("verification_status") != "verified":
            reason = "question is not marked verified"
        else:
            day = date.fromisoformat(question["reference_date"])
            start = date.fromisoformat(record["effective_from"])
            end = date.fromisoformat(record["effective_to"]) if record.get("effective_to") else None
            coverage = record.get("evidence_coverage") or {}
            through = date.fromisoformat(coverage["verified_through"]) if coverage.get("verified_through") else None
            if day < start or (end is not None and day >= end):
                reason = "reference date is outside the expected legal interval"
            elif through is None or day > through:
                reason = "reference date is beyond expected evidence coverage"
            elif not question.get("gold_evidence"):
                reason = "missing gold evidence contexts"
            elif any(item.get("verification_status") != "verified" for item in question["gold_evidence"]):
                reason = "gold evidence contains non-verified item"
            else:
                refs = {ref.get("reference_id"): ref for ref in question.get("source_references", [])}
                for item in question["gold_evidence"]:
                    source = refs.get(item.get("source_reference_id"))
                    if not source or source.get("verification_status") != "verified":
                        reason = "gold evidence source reference is missing or unverified"
                        break
                    if source.get("source_type") == "canonical_pilot":
                        reason = "pilot records cannot serve as verified gold evidence"
                        break
        if reason:
            excluded.append({"question_id": qid, "reason": reason})
            continue
        references = {ref.get("reference_id"): ref for ref in question.get("source_references", [])}
        evidence = []
        for item in question["gold_evidence"]:
            evidence.append({
                "evidence_id": item["evidence_id"],
                "evidence_text": item["evidence_text"],
                "chunk_id": item.get("chunk_id"),
                "version_id": item.get("version_id"),
                "source_reference": references[item["source_reference_id"]],
            })
        questions.append({
            "question_id": qid,
            "question": question["question"],
            "reference_date": question["reference_date"],
            "target_articles": question["target_articles"],
            "expected_answer": question["expected_answer"],
            "expected_version_id": version_id,
            "expected_temporal_status": question["expected_temporal_status"],
            "expected_key_facts": question.get("expected_key_facts", []),
            "expected_evidence": evidence,
            "expected_version_record": record,
            "evaluation_criteria": question.get("evaluation_criteria", []),
        })
    if not questions:
        raise DeepEvalIntegrationError("No verified, answerable Article 174 questions qualified for the snapshot")
    snapshot = {
        "dataset_id": "article174-verified-deepeval-v1",
        "source_benchmark_id": benchmark.get("benchmark_id"),
        "source_benchmark_sha256": sha256_bytes(benchmark_bytes),
        "source_canonical_path": str(Path(canonical_path).as_posix()),
        "source_canonical_sha256": sha256_bytes(canonical_bytes),
        "scope": "verified Article 174 answerable questions only; cutoff abstention controls excluded from judge metrics",
        "questions": questions,
        "excluded_questions": excluded,
    }
    manifest = {
        "manifest_version": "1.0",
        "dataset_id": snapshot["dataset_id"],
        "benchmark_path": str(Path(benchmark_path).as_posix()),
        "benchmark_sha256": snapshot["source_benchmark_sha256"],
        "benchmark_id": snapshot["source_benchmark_id"],
        "canonical_path": str(Path(canonical_path).as_posix()),
        "canonical_sha256": snapshot["source_canonical_sha256"],
        "question_count": len(questions),
        "question_ids": [q["question_id"] for q in questions],
        "excluded_questions": excluded,
        "question_snapshot_sha256": sha256_bytes(canonical_json_bytes(snapshot)),
        "created_at": None,
    }
    return snapshot, manifest


def build_abstention_controls(benchmark_path: Path, canonical_path: Path) -> tuple[dict, dict]:
    """Freeze verified coverage-abstention controls separately from answer metrics."""
    benchmark, benchmark_bytes = _read_json(benchmark_path)
    canonical, canonical_bytes = _read_json(canonical_path)
    versions = {row.get("version_id"): row for row in canonical.get("records", [])}
    controls = []
    for question in benchmark.get("questions", []):
        if question.get("expected_temporal_status") != "evidence_coverage_exceeded":
            continue
        if question.get("evaluation_status") != "suitable_for_evaluation" or question.get("verification_status") != "verified":
            raise DeepEvalIntegrationError("Abstention control is not source-verified and evaluation-eligible")
        evidence_versions = {e.get("version_id") for e in question.get("gold_evidence", []) if e.get("version_id")}
        if len(evidence_versions) != 1:
            raise DeepEvalIntegrationError(f"Control {question.get('question_id')} has ambiguous version evidence")
        version_id = next(iter(evidence_versions))
        record = versions.get(version_id)
        coverage = record.get("evidence_coverage") if isinstance(record, dict) else None
        if not record or record.get("verification_status") != "verified" or not isinstance(coverage, dict):
            raise DeepEvalIntegrationError(f"Control {question.get('question_id')} has no verified coverage record")
        ref_date = date.fromisoformat(question["reference_date"])
        verified_through = date.fromisoformat(coverage["verified_through"])
        start = date.fromisoformat(record["effective_from"])
        end = date.fromisoformat(record["effective_to"]) if record.get("effective_to") else None
        if not (start <= ref_date and (end is None or ref_date < end) and ref_date > verified_through):
            raise DeepEvalIntegrationError(f"Control {question.get('question_id')} does not fall beyond coverage in its legal interval")
        ref_map = {ref.get("reference_id"): ref for ref in question.get("source_references", [])}
        if any(
            e.get("verification_status") != "verified"
            or ref_map.get(e.get("source_reference_id"), {}).get("verification_status") != "verified"
            for e in question.get("gold_evidence", [])
        ):
            raise DeepEvalIntegrationError(f"Control {question.get('question_id')} contains unverified control evidence")
        controls.append({
            "question_id": question["question_id"],
            "question": question["question"],
            "reference_date": question["reference_date"],
            "target_articles": question["target_articles"],
            "expected_abstention": True,
            "expected_abstention_reason": "beyond_evidence_coverage",
            "coverage_version_id": version_id,
            "verified_through": coverage["verified_through"],
            "expected_key_facts": question.get("expected_key_facts", []),
            "expected_evidence": question.get("gold_evidence", []),
            "source_references": question.get("source_references", []),
        })
    snapshot = {
        "control_dataset_id": "article174-evidence-cutoff-controls-v1",
        "source_benchmark_id": benchmark.get("benchmark_id"),
        "source_benchmark_sha256": sha256_bytes(benchmark_bytes),
        "source_canonical_path": str(Path(canonical_path).as_posix()),
        "source_canonical_sha256": sha256_bytes(canonical_bytes),
        "controls": controls,
    }
    manifest = {
        "control_dataset_id": snapshot["control_dataset_id"],
        "benchmark_path": str(Path(benchmark_path).as_posix()),
        "benchmark_sha256": snapshot["source_benchmark_sha256"],
        "canonical_path": snapshot["source_canonical_path"],
        "canonical_sha256": snapshot["source_canonical_sha256"],
        "control_count": len(controls),
        "control_ids": [row["question_id"] for row in controls],
        "control_snapshot_sha256": sha256_bytes(canonical_json_bytes(snapshot)),
    }
    if not controls:
        raise DeepEvalIntegrationError("No verified evidence-coverage abstention controls found")
    return snapshot, manifest


def write_abstention_controls(path: Path, manifest_path: Path,
                              benchmark_path: Path, canonical_path: Path) -> dict:
    path, manifest_path = Path(path), Path(manifest_path)
    if path.exists() or manifest_path.exists():
        raise DeepEvalIntegrationError("Abstention control snapshot exists; refusing overwrite")
    snapshot, manifest = build_abstention_controls(benchmark_path, canonical_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canonical_json_bytes(snapshot))
    manifest["control_snapshot_sha256"] = sha256_file(path)
    manifest_path.write_bytes(canonical_json_bytes(manifest))
    return manifest


def validate_abstention_controls(path: Path, manifest_path: Path) -> dict:
    snapshot, _ = _read_json(path)
    manifest, _ = _read_json(manifest_path)
    if sha256_file(path) != manifest.get("control_snapshot_sha256"):
        raise DeepEvalIntegrationError("Abstention control snapshot hash mismatch")
    if [row.get("question_id") for row in snapshot.get("controls", [])] != manifest.get("control_ids"):
        raise DeepEvalIntegrationError("Abstention control IDs do not match their manifest")
    if len(snapshot.get("controls", [])) != manifest.get("control_count"):
        raise DeepEvalIntegrationError("Abstention control count does not match its manifest")
    benchmark_path = Path(manifest.get("benchmark_path", ""))
    canonical_path = Path(manifest.get("canonical_path", ""))
    if not benchmark_path.is_file() or sha256_file(benchmark_path) != manifest.get("benchmark_sha256"):
        raise DeepEvalIntegrationError("Abstention control benchmark provenance hash mismatch")
    if not canonical_path.is_file() or sha256_file(canonical_path) != manifest.get("canonical_sha256"):
        raise DeepEvalIntegrationError("Abstention control canonical provenance hash mismatch")
    return snapshot


def write_dataset_snapshot(snapshot_path: Path, manifest_path: Path,
                           benchmark_path: Path, canonical_path: Path) -> dict:
    """Create the frozen snapshot once; refuse to overwrite existing artifacts."""
    snapshot_path, manifest_path = Path(snapshot_path), Path(manifest_path)
    if snapshot_path.exists() or manifest_path.exists():
        raise DeepEvalIntegrationError("Snapshot output already exists; refusing to overwrite it")
    snapshot, manifest = build_dataset_snapshot(benchmark_path, canonical_path)
    snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    snapshot_path.write_bytes(canonical_json_bytes(snapshot))
    manifest["question_snapshot_sha256"] = sha256_file(snapshot_path)
    manifest_path.write_bytes(canonical_json_bytes(manifest))
    return manifest


def validate_snapshot(snapshot_path: Path, manifest_path: Path) -> tuple[dict, dict]:
    snapshot, _ = _read_json(snapshot_path)
    manifest, _ = _read_json(manifest_path)
    if sha256_file(snapshot_path) != manifest.get("question_snapshot_sha256"):
        raise DeepEvalIntegrationError("Question snapshot hash does not match its manifest")
    if snapshot.get("dataset_id") != manifest.get("dataset_id"):
        raise DeepEvalIntegrationError("Dataset ID does not match its manifest")
    if [q.get("question_id") for q in snapshot.get("questions", [])] != manifest.get("question_ids"):
        raise DeepEvalIntegrationError("Question IDs do not match the dataset manifest")
    return snapshot, manifest


def normalize_pipeline_result(result: dict) -> dict:
    """Project actual System C output into a transparent, serializable record."""
    chunks = result.get("retrieved_chunks") or []
    answer = result.get("raw_answer")
    refusal_patterns = (
        r"\bavailable verified temporal evidence is insufficient\b",
        r"\bcannot answer from a verified (?:article|provision) version\b",
        r"\binsufficient verified (?:temporal )?evidence\b",
        r"\bevidence is insufficient to answer\b",
        r"\bnot enough verified evidence\b",
    )
    refusal_candidate = bool(
        isinstance(answer, str)
        and any(re.search(pattern, answer, flags=re.IGNORECASE) for pattern in refusal_patterns)
    )
    citation_ids = re.findall(r"\[(temporal-[a-f0-9]{24})\]", answer or "")
    retrieved_ids = {chunk.get("chunk_id") for chunk in chunks if chunk.get("chunk_id")}
    citation_resolution = {
        "citation_ids": citation_ids,
        "resolved_count": sum(citation_id in retrieved_ids for citation_id in citation_ids),
        "unresolved_ids": [citation_id for citation_id in citation_ids if citation_id not in retrieved_ids],
        "status": "no_answer_citation" if not citation_ids else (
            "all_resolved" if all(citation_id in retrieved_ids for citation_id in citation_ids)
            else "unresolved_citation"
        ),
    }
    return {
        "question_id": result.get("question_id"),
        "run_status": result.get("run_status"),
        "raw_answer": result.get("raw_answer"),
        "content_refusal_candidate": refusal_candidate,
        "citation_resolution": citation_resolution,
        "selected_version_ids": result.get("selected_version_ids", []),
        "effective_intervals": result.get("effective_intervals", []),
        "verification_statuses": result.get("verification_statuses", []),
        "excluded_candidate_versions": result.get("excluded_candidate_versions", []),
        "retrieved_chunk_ids": result.get("retrieved_chunk_ids", []),
        "retrieved_chunks": chunks,
        "retrieval_context": [chunk.get("chunk_text", "") for chunk in chunks if chunk.get("chunk_text")],
        "source_provenance": result.get("source_provenance", []),
        "generation_prompt": result.get("prompt"),
        "abstention_status": bool(result.get("abstention_status")),
        "abstention_reason": result.get("abstention_reason"),
        "temporal_resolution": result.get("temporal_resolution"),
        "model_name": result.get("model_name"),
        "generation_settings": result.get("generation_settings"),
        "retrieval_elapsed_seconds": result.get("retrieval_elapsed_seconds"),
        "generation_elapsed_seconds": result.get("generation_elapsed_seconds"),
        "error_message": result.get("error_message"),
    }


def temporal_assessment(question: dict, result: dict) -> dict:
    expected_version = question.get("expected_version_id")
    reference_date = date.fromisoformat(question["reference_date"])
    selected = result.get("selected_version_ids") or []
    chunks = result.get("retrieved_chunks") or []
    interval_rows = result.get("effective_intervals") or []
    statuses = {row.get("version_id"): row.get("status") for row in result.get("verification_statuses", [])}
    intervals = {row.get("version_id"): row for row in interval_rows}
    expected_row = intervals.get(expected_version, {})
    effective_from = expected_row.get("effective_from")
    effective_to = expected_row.get("effective_to")
    coverage = expected_row.get("evidence_verified_through")
    interval_eligible = bool(effective_from) and date.fromisoformat(effective_from) <= reference_date and (
        effective_to is None or reference_date < date.fromisoformat(effective_to)
    )
    coverage_eligible = bool(coverage) and reference_date <= date.fromisoformat(coverage)
    retrieved_versions = {chunk.get("version_id") for chunk in chunks}
    return {
        "expected_version_id": expected_version,
        "selected_version_ids": selected,
        "expected_version_selected": expected_version in selected,
        "expected_version_status": statuses.get(expected_version),
        "legal_interval_eligible": interval_eligible,
        "evidence_coverage_eligible": coverage_eligible,
        "retrieved_version_ids": sorted(v for v in retrieved_versions if v),
        "all_retrieved_evidence_from_expected_version": bool(chunks) and retrieved_versions == {expected_version},
        "temporal_pass": (
            result.get("run_status") == "succeeded"
            and expected_version in selected
            and statuses.get(expected_version) == "verified"
            and interval_eligible and coverage_eligible
            and bool(chunks) and retrieved_versions == {expected_version}
        ),
        "abstention_status": result.get("abstention_status", False),
        "abstention_reason": result.get("abstention_reason"),
    }


def build_test_case(question: dict, pipeline_result: dict, test_case_class):
    """Convert the real output and gold evidence into DeepEval's LLMTestCase."""
    result = normalize_pipeline_result(pipeline_result)
    if result["run_status"] != "succeeded" or not isinstance(result["raw_answer"], str):
        return None
    if not result["raw_answer"].strip():
        return None
    return test_case_class(
        input=question["question"],
        actual_output=result["raw_answer"],
        expected_output=question["expected_answer"],
        context=[e["evidence_text"] for e in question.get("expected_evidence", [])],
        retrieval_context=result["retrieval_context"],
    )


def build_citation_test_case(question: dict, pipeline_result: dict, test_case_class):
    """Create a cited-passages-only case; never infer citation mappings."""
    normalized = normalize_pipeline_result(pipeline_result)
    if normalized["run_status"] != "succeeded" or not isinstance(normalized["raw_answer"], str):
        return None
    citation_ids = normalized["citation_resolution"]["citation_ids"]
    if not citation_ids or normalized["citation_resolution"]["unresolved_ids"]:
        return None
    by_id = {chunk.get("chunk_id"): chunk for chunk in normalized["retrieved_chunks"]}
    cited = []
    for citation_id in citation_ids:
        chunk = by_id.get(citation_id)
        if chunk is None:
            return None
        source = chunk.get("source_reference") or {}
        cited.append(
            f"[citation_id={citation_id}; source={chunk.get('source_document') or source.get('source_document')}; "
            f"locator={chunk.get('source_locator') or source.get('page_or_locator')}; "
            f"article={chunk.get('article_number')}; version={chunk.get('version_id')}; "
            f"interval=[{chunk.get('effective_from')}, {chunk.get('effective_to')})]\n"
            f"{chunk.get('chunk_text', '')}"
        )
    return test_case_class(
        input=question["question"],
        actual_output=normalized["raw_answer"],
        expected_output=question["expected_answer"],
        retrieval_context=cited,
    )


def metric_applicability(question: dict, result: dict) -> dict[str, str | None]:
    normalized = normalize_pipeline_result(result)
    if normalized["run_status"] != "succeeded":
        return {name: "pipeline did not produce a substantive successful answer" for name in METRIC_NAMES}
    if not normalized["retrieval_context"]:
        return {name: "no retrieved passage was returned" for name in METRIC_NAMES}
    has_reference = bool(question.get("expected_answer")) and bool(question.get("expected_evidence"))
    return {
        "ContextualPrecision": None if has_reference else "verified expected output/evidence unavailable",
        "ContextualRecall": None if has_reference else "verified expected output/evidence unavailable",
        "ContextualRelevancy": None,
        "AnswerRelevancy": None,
        "Faithfulness": None,
        "Correctness": None if has_reference else "verified expected output unavailable",
        "CitationSupport": (
            "answer contains no resolvable citation ID"
            if normalized["citation_resolution"]["status"] == "no_answer_citation"
            else "answer citation does not resolve to retrieved context"
            if normalized["citation_resolution"]["status"] != "all_resolved"
            else None
        ),
    }


METRIC_NAMES = (
    "ContextualPrecision", "ContextualRecall", "ContextualRelevancy",
    "AnswerRelevancy", "Faithfulness", "Correctness", "CitationSupport",
)


def build_deepeval_metrics(judge_model, api_key: str, thresholds: dict):
    """Instantiate current DeepEval metrics; imported only for approved live eval."""
    try:
        from deepeval.metrics import (
            AnswerRelevancyMetric, ContextualPrecisionMetric,
            ContextualRecallMetric, ContextualRelevancyMetric,
            FaithfulnessMetric, GEval,
        )
        from deepeval.models import GeminiModel
        from deepeval.test_case import SingleTurnParams
    except ImportError as exc:
        raise DeepEvalIntegrationError(
            "DeepEval is not installed. Install the optional requirements-deepeval.txt first."
        ) from exc
    model = GeminiModel(model=judge_model, api_key=api_key, temperature=0.0)
    return [
        ContextualPrecisionMetric(threshold=thresholds["ContextualPrecision"], model=model, include_reason=True),
        ContextualRecallMetric(threshold=thresholds["ContextualRecall"], model=model, include_reason=True),
        ContextualRelevancyMetric(threshold=thresholds["ContextualRelevancy"], model=model, include_reason=True),
        AnswerRelevancyMetric(threshold=thresholds["AnswerRelevancy"], model=model, include_reason=True),
        FaithfulnessMetric(
            threshold=thresholds["Faithfulness"], model=model, include_reason=True,
            penalize_ambiguous_claims=True,
        ),
        GEval(
            name="Correctness",
            evaluation_steps=[
                "Compare the answer's legal propositions with the verified expected answer and key facts.",
                "Penalize a wrong Article version, date, legal rule, or material omission.",
                "Do not reward a plausible answer that contradicts the expected legal text.",
                "This is a model-judge screening score, not authoritative legal verification.",
            ],
            evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT, SingleTurnParams.EXPECTED_OUTPUT],
            threshold=thresholds["Correctness"], model=model,
        ),
        GEval(
            name="CitationSupport",
            evaluation_steps=[
                "Inspect every citation ID included in the actual answer and only the passages in retrieval_context.",
                "Check whether each cited passage identifies the claimed Article/version and directly supports each legal claim attached to that citation.",
                "Do not use outside constitutional-law knowledge to fill missing source support.",
                "A passage from the wrong version, an unresolved citation, or a source that supports only part of a claim is not full support.",
            ],
            evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT, SingleTurnParams.RETRIEVAL_CONTEXT],
            threshold=thresholds["CitationSupport"], model=model,
        ),
    ]


def score_metric_suite(test_case, metrics: list, applicable: dict[str, str | None], metric_cases: dict | None = None) -> dict:
    scores = {}
    for metric in metrics:
        class_name = metric.__class__.__name__
        name = getattr(metric, "metric_key", None)
        if not name:
            name = getattr(metric, "name", None) if class_name == "GEval" else None
        name = name or class_name.removesuffix("Metric")
        reason = applicable.get(name)
        if reason:
            scores[name] = {"status": "not_applicable", "reason": reason, "score": None, "success": None}
            continue
        try:
            metric.measure((metric_cases or {}).get(name, test_case))
            value = getattr(metric, "score", None)
            success = getattr(metric, "success", None)
            scores[name] = {
                "status": "scored" if value is not None else "error",
                "score": float(value) if value is not None else None,
                "success": bool(success) if success is not None else None,
                "reason": getattr(metric, "reason", None),
                "threshold": getattr(metric, "threshold", None),
            }
        except Exception as exc:  # save evaluator errors as data, never drop the item
            scores[name] = {"status": "error", "score": None, "success": None,
                            "reason": f"{type(exc).__name__}: {exc}"}
    return scores


def aggregate_results(question_results: list[dict], metric_names=METRIC_NAMES) -> dict:
    per_metric = {}
    for name in metric_names:
        rows = [row.get("metrics", {}).get(name, {}) for row in question_results]
        scored = [row for row in rows if row.get("status") == "scored" and isinstance(row.get("score"), (int, float))]
        per_metric[name] = {
            "scored_count": len(scored),
            "not_applicable_count": sum(row.get("status") == "not_applicable" for row in rows),
            "error_count": sum(row.get("status") == "error" for row in rows),
            "pass_count": sum(row.get("success") is True for row in scored),
            "fail_count": sum(row.get("success") is False for row in scored),
            "mean_score": statistics.mean(row["score"] for row in scored) if scored else None,
            "pass_rate": (sum(row.get("success") is True for row in scored) / len(scored)) if scored else None,
        }
    manual_review_ids = [
        row["question_id"] for row in question_results
        if row.get("overall_question_status") != "pass"
        or row.get("failure_categories")
        or row.get("citation_resolution", {}).get("status") != "all_resolved"
    ]
    return {
        "question_count": len(question_results),
        "question_pass_count": sum(row.get("overall_question_status") == "pass" for row in question_results),
        "question_fail_count": sum(row.get("overall_question_status") == "fail" for row in question_results),
        "question_incomplete_count": sum(row.get("overall_question_status") == "incomplete" for row in question_results),
        "question_pass_rate": (
            sum(row.get("overall_question_status") == "pass" for row in question_results) / len(question_results)
            if question_results else None
        ),
        "pipeline_succeeded": sum(row.get("pipeline_status") == "succeeded" for row in question_results),
        "pipeline_abstained": sum(row.get("pipeline_status") == "abstained" for row in question_results),
        "pipeline_failed": sum(row.get("pipeline_status") == "failed" for row in question_results),
        "temporal_pass_count": sum(row.get("temporal", {}).get("temporal_pass") is True for row in question_results),
        "temporal_denominator": len(question_results),
        "manual_legal_review_question_ids": manual_review_ids,
        "per_metric": per_metric,
    }


def _load_metrics_config(path: Path) -> dict:
    config, _ = _read_json(path)
    return config


def execute_evaluation(
    snapshot: dict,
    metrics_config: dict,
    pipeline_runner: Callable,
    test_case_class,
    metrics: list,
    native_log_path: Path,
    abstention_controls: list[dict] | None = None,
) -> dict:
    """Run each frozen item once through the supplied real pipeline adapter."""
    native_log_path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for question in snapshot["questions"]:
        try:
            pipeline_result = pipeline_runner(question, native_log_path)
        except Exception as exc:  # preserve a failed row instead of dropping a question
            pipeline_result = {
                "question_id": question["question_id"], "run_status": "failed",
                "error_message": f"{type(exc).__name__}: {exc}",
            }
        normalized = normalize_pipeline_result(pipeline_result)
        temporal = temporal_assessment(question, pipeline_result)
        applicability = metric_applicability(question, pipeline_result)
        case = build_test_case(question, pipeline_result, test_case_class)
        citation_case = build_citation_test_case(question, pipeline_result, test_case_class)
        if case is None:
            score_results = {name: {"status": "not_applicable", "score": None, "success": None,
                                    "reason": "pipeline did not produce an answer eligible for judge metrics"}
                             for name in METRIC_NAMES}
        else:
            score_results = score_metric_suite(
                case, metrics, applicability, {"CitationSupport": citation_case},
            )
        metric_scored = [x for x in score_results.values() if x.get("status") == "scored"]
        any_failure = any(x.get("success") is False for x in metric_scored)
        any_error = any(x.get("status") == "error" for x in score_results.values())
        complete = len(metric_scored) == len(METRIC_NAMES) and not any_error
        failure_categories = []
        if normalized["run_status"] == "abstained":
            failure_categories.append("pipeline_abstention_on_answerable_item")
        elif normalized["run_status"] != "succeeded":
            failure_categories.append("pipeline_failure")
        if normalized["content_refusal_candidate"]:
            failure_categories.append("completed_answer_content_refusal")
        if not temporal["expected_version_selected"]:
            failure_categories.append("wrong_or_missing_expected_version")
        if not temporal["legal_interval_eligible"]:
            failure_categories.append("expected_version_outside_legal_interval")
        if not temporal["evidence_coverage_eligible"]:
            failure_categories.append("expected_version_outside_evidence_coverage")
        if temporal["retrieved_version_ids"] and not temporal["all_retrieved_evidence_from_expected_version"]:
            failure_categories.append("retrieved_ineligible_or_wrong_version_evidence")
        failure_categories.extend(
            f"metric_below_threshold:{name}" for name, value in score_results.items()
            if value.get("status") == "scored" and value.get("success") is False
        )
        failure_categories.extend(
            f"metric_error:{name}" for name, value in score_results.items() if value.get("status") == "error"
        )
        if normalized["citation_resolution"]["status"] == "unresolved_citation":
            failure_categories.append("citation_id_not_in_retrieved_context")
        elif normalized["citation_resolution"]["status"] == "no_answer_citation":
            failure_categories.append("missing_answer_citation")
        overall = "fail" if (
            any_failure or normalized["content_refusal_candidate"] or not temporal["temporal_pass"]
            or normalized["citation_resolution"]["status"] != "all_resolved"
        ) else (
            "pass" if complete and all(x.get("success") is True for x in metric_scored) else "incomplete"
        )
        rows.append({
            "question_id": question["question_id"],
            "question": question["question"],
            "reference_date": question["reference_date"],
            "expected_version_id": question["expected_version_id"],
            "expected_answer": question["expected_answer"],
            "expected_key_facts": question.get("expected_key_facts", []),
            "expected_evidence": question.get("expected_evidence", []),
            "pipeline_status": normalized["run_status"],
            "actual_answer": normalized["raw_answer"],
            "content_refusal_candidate": normalized["content_refusal_candidate"],
            "citation_resolution": normalized["citation_resolution"],
            "retrieved_chunk_ids": normalized["retrieved_chunk_ids"],
            "retrieved_chunks": normalized["retrieved_chunks"],
            "retrieval_context": normalized["retrieval_context"],
            "source_provenance": normalized["source_provenance"],
            "generation_prompt": normalized["generation_prompt"],
            "selected_version_ids": normalized["selected_version_ids"],
            "effective_intervals": normalized["effective_intervals"],
            "verification_statuses": normalized["verification_statuses"],
            "abstention_status": normalized["abstention_status"],
            "abstention_reason": normalized["abstention_reason"],
            "temporal": temporal,
            "metrics": score_results,
            "failure_categories": failure_categories,
            "overall_question_status": overall,
            "error_message": normalized["error_message"],
        })
    control_results = []
    for control in abstention_controls or []:
        try:
            outcome = pipeline_runner(control, native_log_path)
            control_error = None
        except Exception as exc:  # preserve failed control execution too
            outcome = {"run_status": "failed", "error_message": f"{type(exc).__name__}: {exc}"}
            control_error = outcome["error_message"]
        chunks = outcome.get("retrieved_chunks") or []
        chunk_ids = outcome.get("retrieved_chunk_ids") or []
        selected_ids = outcome.get("selected_version_ids") or []
        prompt_present = outcome.get("prompt") is not None
        evidence_exposed = bool(selected_ids or chunks or chunk_ids or prompt_present)
        passed = (
            outcome.get("run_status") == "abstained"
            and outcome.get("abstention_status") is True
            and outcome.get("abstention_reason") == control["expected_abstention_reason"]
            and not selected_ids
            and not chunks
            and not chunk_ids
            and not prompt_present
        )
        control_results.append({
            "question_id": control["question_id"],
            "question": control["question"],
            "reference_date": control["reference_date"],
            "expected_abstention_reason": control["expected_abstention_reason"],
            "expected_version_id": control["coverage_version_id"],
            "verified_through": control["verified_through"],
            "actual_run_status": outcome.get("run_status"),
            "actual_abstention_reason": outcome.get("abstention_reason"),
            "selected_version_ids": selected_ids,
            "retrieved_chunk_ids": chunk_ids,
            "retrieved_chunks": chunks,
            "generation_prompt_present": prompt_present,
            "evidence_exposed_to_retrieval_or_generation": evidence_exposed,
            "error_message": control_error or outcome.get("error_message"),
            "correct_abstention": passed,
        })
    summary = aggregate_results(rows)
    summary["abstention_control_count"] = len(control_results)
    summary["correct_abstention_control_count"] = sum(row["correct_abstention"] for row in control_results)
    summary["abstention_control_pass_rate"] = (
        summary["correct_abstention_control_count"] / len(control_results) if control_results else None
    )
    return {"results": rows, "abstention_controls": control_results, "summary": summary}


def _live_pipeline_factory(snapshot_manifest: dict, dataset_path: Path):
    from systems.generation_settings import GenerationSettings
    from systems.static_index import DEFAULT_EMBEDDING_MODEL, FastEmbedEncoder
    from systems.system_a import load_dotenv_file
    from systems.system_c import run_experiment
    from systems.temporal_corpus import load_temporal_corpus

    canonical_path = ROOT / snapshot_manifest["canonical_path"]
    if sha256_file(canonical_path) != snapshot_manifest["canonical_sha256"]:
        raise DeepEvalIntegrationError("Canonical source hash changed since the DeepEval dataset was frozen")
    load_dotenv_file()
    settings = GenerationSettings.from_environment()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise DeepEvalIntegrationError("GEMINI_API_KEY is missing; value was not displayed")
    corpus = load_temporal_corpus(canonical_path)
    embedder = FastEmbedEncoder(DEFAULT_EMBEDDING_MODEL)

    def run(question: dict, native_log_path: Path) -> dict:
        return run_experiment(
            question_id=question["question_id"], question=question["question"],
            reference_date=question["reference_date"], settings=settings,
            api_key=api_key, corpus=corpus, embedder=embedder,
            output_path=native_log_path,
        )
    return run, settings


def run_live(snapshot_path: Path, manifest_path: Path, config_path: Path,
             output_root: Path, judge_model: str | None = None) -> Path:
    snapshot, manifest = validate_snapshot(snapshot_path, manifest_path)
    controls = validate_abstention_controls(DEFAULT_CONTROLS, DEFAULT_CONTROLS_MANIFEST)
    if controls.get("source_benchmark_sha256") != manifest.get("benchmark_sha256"):
        raise DeepEvalIntegrationError("Answer dataset and abstention controls use different benchmark snapshots")
    if controls.get("source_canonical_sha256") != manifest.get("canonical_sha256"):
        raise DeepEvalIntegrationError("Answer dataset and abstention controls use different canonical snapshots")
    config = _load_metrics_config(config_path)
    try:
        from deepeval.test_case import LLMTestCase
    except ImportError as exc:
        raise DeepEvalIntegrationError("DeepEval is not installed; see requirements-deepeval.txt") from exc
    from systems.generation_settings import GenerationSettings
    from systems.system_a import load_dotenv_file
    load_dotenv_file()
    settings = GenerationSettings.from_environment()
    judge_model = judge_model or os.getenv("DEEPEVAL_GEMINI_MODEL_NAME", settings.model_name)
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise DeepEvalIntegrationError("GEMINI_API_KEY is missing; value was not displayed")
    metrics = build_deepeval_metrics(judge_model, key, config["thresholds"])
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8]
    run_dir = Path(output_root) / run_id
    if run_dir.exists():
        raise DeepEvalIntegrationError(f"Output run directory already exists: {run_dir}")
    run_dir.mkdir(parents=True, exist_ok=False)
    pipeline, settings = _live_pipeline_factory(manifest, snapshot_path)
    started = datetime.now(timezone.utc).isoformat()
    result = execute_evaluation(
        snapshot, config, pipeline, LLMTestCase, metrics,
        run_dir / "system_c_native.jsonl", controls.get("controls", []),
    )
    run_record = {
        "run_id": run_id,
        "started_at": started,
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "dataset_id": snapshot["dataset_id"],
        "dataset_sha256": manifest["question_snapshot_sha256"],
        "source_benchmark_sha256": manifest["benchmark_sha256"],
        "canonical_sha256": manifest["canonical_sha256"],
        "system": "System C — Temporal RAG",
        "generation_model": settings.model_name,
        "generation_settings": {
            "temperature": None if settings.model_name.startswith("gemini-3") else settings.temperature,
            "max_output_tokens": settings.max_output_tokens,
            "request_timeout_seconds": settings.request_timeout_seconds,
            "max_retries": settings.max_retries,
            "retry_backoff_seconds": settings.retry_backoff_seconds,
        },
        "judge_provider": "Gemini Developer API via DeepEval GeminiModel",
        "judge_model": judge_model,
        "judge_temperature": 0.0,
        "metrics_config_sha256": sha256_file(config_path),
        "result": result,
    }
    (run_dir / "deepeval_results.json").write_bytes(canonical_json_bytes(run_record))
    return run_dir


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Opt-in DeepEval evaluation of the existing System C pipeline")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_DATASET.with_name("deepeval_dataset_manifest.json"))
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--output-root", type=Path, default=DEFAULT_OUTPUT_ROOT)
    parser.add_argument("--judge-model", default=None, help="Defaults to GEMINI_MODEL_NAME / shared project model")
    parser.add_argument("--freeze-dataset", action="store_true", help="Create the immutable verified question snapshot; refuses overwrite")
    parser.add_argument("--freeze-controls", action="store_true", help="Create the separate immutable verified abstention-control snapshot")
    parser.add_argument("--execute-live", action="store_true", help="Run System C and DeepEval judge API calls")
    parser.add_argument("--confirm-external-api-usage", action="store_true", help="Required with --execute-live")
    args = parser.parse_args(argv)
    try:
        if args.freeze_dataset:
            manifest = write_dataset_snapshot(
                args.dataset, args.manifest, DEFAULT_BENCHMARK, DEFAULT_CANONICAL,
            )
            print(f"Frozen {manifest['question_count']} verified questions; no model API calls made.")
            print(f"Dataset SHA-256: {manifest['question_snapshot_sha256']}")
            return 0
        if args.freeze_controls:
            manifest = write_abstention_controls(
                DEFAULT_CONTROLS, DEFAULT_CONTROLS_MANIFEST, DEFAULT_BENCHMARK, DEFAULT_CANONICAL,
            )
            print(f"Frozen {manifest['control_count']} abstention controls; no model API calls made.")
            print(f"Control SHA-256: {manifest['control_snapshot_sha256']}")
            return 0
        snapshot, manifest = validate_snapshot(args.dataset, args.manifest)
        if not args.execute_live:
            control_status = ""
            if DEFAULT_CONTROLS.exists() and DEFAULT_CONTROLS_MANIFEST.exists():
                controls = validate_abstention_controls(DEFAULT_CONTROLS, DEFAULT_CONTROLS_MANIFEST)
                if controls.get("source_benchmark_sha256") != manifest.get("benchmark_sha256") or \
                        controls.get("source_canonical_sha256") != manifest.get("canonical_sha256"):
                    raise DeepEvalIntegrationError("Answer dataset and abstention controls use different source snapshots")
                control_status = f"; {len(controls['controls'])} separate abstention controls validated"
            print(f"Snapshot OK: {len(snapshot['questions'])} questions{control_status}; no RAG or judge API calls made.")
            print(f"Dataset SHA-256: {manifest['question_snapshot_sha256']}")
            return 0
        if not args.confirm_external_api_usage:
            raise DeepEvalIntegrationError("Live execution requires --confirm-external-api-usage")
        run_dir = run_live(args.dataset, args.manifest, args.config, args.output_root, args.judge_model)
        print(f"DeepEval run saved to: {run_dir}")
        return 0
    except (OSError, ValueError, DeepEvalIntegrationError, ImportError) as exc:
        print(f"DeepEval evaluation error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
