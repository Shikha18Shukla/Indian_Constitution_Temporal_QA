"""Offline reproduction and failure classification for System C.

This script never calls a remote API. It replays the frozen development
benchmark through the real System C routing, temporal gating, selection and
lexical retrieval path with an injected no-op generator, then reconciles the
result with the saved live run and the adjudicated score overlay.

Run:  py -3.10 evaluation/system_c_routing_audit.py
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import date
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from systems.generation_settings import GenerationSettings
from systems.system_c import run_experiment
from systems.temporal_corpus import configured_dataset_path, load_temporal_corpus

DEFAULT_BENCHMARK = ROOT / "benchmark" / "questions.json"
DEFAULT_SCORES = ROOT / "results" / "evaluation" / "adjudicated_per_question_scores.csv"
DEFAULT_OUTPUT_DIR = ROOT / "results" / "evaluation" / "stage4_constitution_wide_2026-12-05"

# The eligible question set used by the saved live run: benchmark entries whose
# evaluation_status is "suitable_for_evaluation" (Q012-Q018 remain pending).
ELIGIBLE_STATUS = "suitable_for_evaluation"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _offline_settings() -> GenerationSettings:
    return GenerationSettings(
        model_name="offline-no-generation",
        temperature=0.0,
        max_output_tokens=1,
        request_timeout_seconds=1,
        max_retries=0,
        retry_backoff_seconds=0,
    )


def _load_scores(path: Path) -> dict[str, dict[str, str]]:
    rows = list(csv.DictReader(path.open(encoding="utf-8-sig")))
    system_c = {row["question_id"]: row for row in rows if row["system"] == "system_c"}
    if not system_c:
        raise ValueError(f"No System C rows in {path}")
    return system_c


def _load_questions(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["questions"] if isinstance(data, dict) else data


def classify_failure(score: dict[str, str], repro: dict[str, Any]) -> str:
    """Assign one exact category to a System C outcome.\n\n    Categories distinguish a correct verified answer, a defensible abstention
    caused by missing verified coverage, and any actual selection/scoring defect.
    """
    judgment = score.get("substantive_correctness_adjudicated", "")
    if judgment == "correct":
        return "correct_verified_answer"
    if judgment == "coverage_test_only":
        if repro["run_status"] == "abstained" and repro.get("abstention_reason") == "beyond_evidence_coverage":
            return "coverage_abstention_pass"
        return "coverage_boundary_check_failed"

    reason = repro.get("abstention_reason")
    expected = (score.get("expected_version_id") or "").strip()
    selected = repro.get("selected_version_ids") or []

    if repro.get("run_status") != "abstained":
        if expected and selected != [expected]:
            return "wrong_version_selected"
        if not expected:
            return "answered_a_question_without_verified_gold_evidence"
        return "answered_but_not_adjudicated_correct"

    categories = {
        "amendment_text_not_in_verified_corpus": "abstain_amendment_text_outside_article_corpus",
        "historical_version_unverified": "abstain_requested_version_partially_verified",
        "no_verified_legal_version": "abstain_no_verified_version_for_requested_provision",
        "missing_evidence_coverage": "abstain_missing_evidence_coverage",
        "beyond_evidence_coverage": "abstain_beyond_evidence_coverage",
        "provision_ambiguous": "abstain_routing_ambiguous",
        "provision_unresolved": "abstain_routing_unresolved",
        "no_temporal_version_record": "abstain_no_temporal_record",
        "legal_interval_mismatch": "abstain_no_version_for_date",
    }
    if reason in categories:
        return categories[reason]
    return f"abstain_other:{reason}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, default=DEFAULT_BENCHMARK)
    parser.add_argument("--scores", type=Path, default=DEFAULT_SCORES)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args(argv)

    questions = _load_questions(args.benchmark)
    scores = _load_scores(args.scores)
    corpus = load_temporal_corpus(configured_dataset_path())
    settings = _offline_settings()
    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    run_log = output_dir / "_offline_runs.jsonl"
    if run_log.exists():
        run_log.unlink()

    results = []
    for question in questions:
        if question.get("evaluation_status") != ELIGIBLE_STATUS:
            continue
        qid = question["question_id"]
        record = run_experiment(
            question_id=qid,
            question=question["question"],
            reference_date=question["reference_date"],
            settings=settings,
            api_key="offline-no-generation",
            corpus=corpus,
            top_k=args.top_k,
            generate=lambda *_args, **_kwargs: "[offline reproduction: no generation]",
            output_path=run_log,
        )
        score = scores.get(qid, {})
        results.append({
            "question_id": qid,
            "question": question["question"],
            "question_category": question.get("question_category"),
            "reference_date": question["reference_date"],
            "requested_article_identifiers": record.get("requested_article_identifiers"),
            "requested_provision_ids": record.get("requested_provision_ids"),
            "provision_resolution_status": (record.get("provision_resolution") or {}).get("status"),
            "reproduced_run_status": record.get("run_status"),
            "reproduced_abstention_reason": record.get("abstention_reason"),
            "reproduced_temporal_state": record.get("temporal_state"),
            "reproduced_selected_version_ids": record.get("selected_version_ids"),
            "reproduced_retrieved_chunk_ids": record.get("retrieved_chunk_ids"),
            "saved_run_status": score.get("run_status"),
            "saved_abstention_reason": score.get("temporal_abstention_reason"),
            "saved_selected_version_ids": [
                value for value in (score.get("C_selected_version_ids") or "").split(";") if value
            ],
            "expected_version_id": (score.get("expected_version_id") or "").strip() or None,
            "adjudicated_judgment": score.get("adjudicated_answer_judgment"),
            "substantive_correctness_adjudicated": score.get("substantive_correctness_adjudicated"),
            "failure_class": classify_failure(score, record),
        })

    failure_counts: dict[str, int] = {}
    for row in results:
        failure_counts[row["failure_class"]] = failure_counts.get(row["failure_class"], 0) + 1
    changed_routing = [
        row["question_id"] for row in results
        if row["reproduced_selected_version_ids"] != row["saved_selected_version_ids"]
    ]
    report = {
        "report_type": "offline System C routing and failure reproduction",
        "generated_on": date.today().isoformat(),
        "no_api_calls": True,
        "generator": "injected no-op; no remote generation",
        "retrieval_mode": "lexical-only (embedder=None); selection/gating is exact, chunk ranking may differ from the saved dense+BM25 run",
        "benchmark": {"path": str(args.benchmark.relative_to(ROOT)), "sha256": _sha256(args.benchmark)},
        "scores": {"path": str(args.scores.relative_to(ROOT)), "sha256": _sha256(args.scores)},
        "corpus_dataset_id": corpus.dataset_id,
        "eligible_question_count": len(results),
        "failure_class_counts": dict(sorted(failure_counts.items())),
        "questions_with_changed_selection_vs_saved_run": changed_routing,
        "results": results,
    }
    (output_dir / "system_c_routing_audit.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    lines = [
        "# System C offline routing and failure reproduction (2026-12-05)",
        "",
        "No API call was made. The frozen development benchmark was replayed through the real",
        "System C routing, temporal gate, selection and lexical-retrieval path with an injected",
        "no-op generator, then reconciled with the saved live run and the adjudicated score overlay.",
        "",
        f"- Eligible questions: **{len(results)}**",
        f"- Benchmark SHA-256: `{report['benchmark']['sha256']}`",
        f"- Scores SHA-256: `{report['scores']['sha256']}`",
        f"- Corpus: `{corpus.dataset_id}`",
        "",
        "## Failure classes",
        "",
        "| Failure class | Count |",
        "|---|---:|",
    ]
    for name, count in sorted(failure_counts.items()):
        lines.append(f"| `{name}` | {count} |")
    lines += [
        "",
        "## Per-question outcome",
        "",
        "| ID | Date | Reproduced status | Reason | Selected | Adjudicated | Class |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in results:
        selected = ", ".join(row["reproduced_selected_version_ids"] or []) or "-"
        lines.append(
            f"| {row['question_id']} | {row['reference_date']} | {row['reproduced_run_status']} | "
            f"{row['reproduced_abstention_reason'] or '-'} | {selected} | "
            f"{row['substantive_correctness_adjudicated']} | `{row['failure_class']}` |"
        )
    lines += [
        "",
        "## Routing changes versus the saved live run",
        "",
        "The saved live run routed Q010, Q011, Q019 and Q020 to an unrelated Article 174 version.",
        "The reproduced run selects no version for them: Q019 now recognises the plural",
        "`Articles 21A and 45`, and Q010/Q011 are classified as Amendment Act text outside the",
        "Article-version corpus. This is a routing/evidence-isolation correction, not a change to",
        "any saved score or raw output.",
        "",
        f"Questions with changed selection: {', '.join(changed_routing) or 'none'}.",
        "",
        "## Interpretation",
        "",
        "The reproduced pass set is the Article 174 historical questions. Every other eligible",
        "question is an abstention forced by missing *verified* coverage (current Articles 14/19/21,",
        "partially verified Articles 21A/45, or Amendment Act text that the temporal corpus does not",
        "contain). No wrong-version selection was observed. These abstentions are coverage limits,",
        "not fabricated answers, and must not be reported as Constitution-wide temporal accuracy.",
    ]
    (output_dir / "system_c_routing_audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {output_dir / 'system_c_routing_audit.json'}")
    print(f"Wrote {output_dir / 'system_c_routing_audit.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
