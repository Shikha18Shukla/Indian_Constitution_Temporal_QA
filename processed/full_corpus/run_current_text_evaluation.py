"""Run the frozen current-text diagnostic set through existing systems A/B/C.

Dry-run is the default. Live mode uses Gemini for A/B and for any C request
that passes its existing verified-version and evidence-coverage gate.
"""
from __future__ import annotations

import argparse
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import time
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from systems.generation_settings import GenerationSettings
from systems.static_index import DEFAULT_EMBEDDING_MODEL, FastEmbedEncoder, SQLiteVectorIndex
from systems.system_a import load_dotenv_file
from systems.temporal_corpus import configured_dataset_path, load_temporal_corpus

from systems import system_a, system_b, system_c

DEFAULT_SET = ROOT / "results" / "evaluation" / "full_corpus" / "current_text_evaluation_v1" / "questions.json"
OUTPUT_ROOT = ROOT / "results" / "evaluation" / "full_corpus" / "current_text_runs"
CHUNK_CITATION = re.compile(r"\[((?:chunk|fulltext)-[0-9a-f]{24})\]", re.I)


def _sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _read_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _last_record(path: Path, question_id: str) -> dict | None:
    for row in reversed(_read_jsonl(path)):
        if row.get("question_id") == question_id:
            return row
    return None


def _append(path: Path, row: dict) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def _result_status(system: str, row: dict) -> str:
    status = row.get("run_status")
    if status == "succeeded":
        return "completed"
    if status == "abstained":
        return "abstained"
    return "failed"


def _invoke(system: str, question: dict, settings, api_key, index, corpus, embedder, out_path: Path) -> dict:
    qid, text, date = question["question_id"], question["question"], question["reference_date"]
    if system == "A":
        return system_a.run_experiment(qid, text, date, settings, api_key, output_path=out_path)
    if system == "B":
        return system_b.run_experiment(
            qid, text, date, settings, api_key, index,
            top_k=5, output_path=out_path,
        )
    return system_c.run_experiment(
        qid, text, date, settings, api_key, corpus,
        embedder=embedder, output_path=out_path,
    )


def run(question_set: Path = DEFAULT_SET, output_root: Path = OUTPUT_ROOT, live: bool = False, limit: int | None = None) -> dict:
    data = json.loads(Path(question_set).read_text(encoding="utf-8"))
    questions = data["questions"][:limit] if limit is not None else data["questions"]
    if limit is not None and limit < 1:
        raise ValueError("limit must be >= 1")
    if len({q["question_id"] for q in questions}) != len(questions):
        raise ValueError("Question IDs must be unique")
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-" + uuid4().hex[:8]
    run_dir = Path(output_root) / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    settings = None
    api_key_configured = False
    index_path = ROOT / "processed" / "full_corpus" / "current_text_candidates.sqlite3"
    canonical_path = ROOT / "processed" / "canonical" / "article_versions_pilot.json"
    corpus_path = configured_dataset_path(None)
    output_paths = {system: run_dir / f"system_{system}.jsonl" for system in "ABC"}
    planned = {
        "run_id": run_id,
        "mode": "live" if live else "dry-run",
        "dataset_id": data["dataset_id"],
        "question_set_path": str(Path(question_set).resolve()),
        "question_set_sha256": _sha256(question_set),
        "question_count": len(questions),
        "questions": [{"question_id": q["question_id"], "question": q["question"], "reference_date": q["reference_date"]} for q in questions],
        "systems": list("ABC"),
        "outputs": {system: str(path.resolve()) for system, path in output_paths.items()},
        "generation_model": None,
        "generation_settings": None,
        "current_text_index_path": str(index_path.resolve()),
        "current_text_index_sha256": _sha256(index_path) if index_path.is_file() else None,
        "static_index_snapshot": "current-text candidate index only; frozen index not used or rebuilt",
        "canonical_dataset_path": str(canonical_path.resolve()),
        "canonical_dataset_sha256": _sha256(canonical_path),
        "temporal_dataset_path": str(corpus_path.resolve()),
        "temporal_dataset_sha256": _sha256(corpus_path),
        "answer_correctness": "not adjudicated: current-text passage set is from an unverified extraction layer",
        "api_usage": "SDK token counts are recorded when present; otherwise unavailable",
    }
    manifest_path = run_dir / "run_manifest.json"
    manifest_path.write_text(json.dumps(planned, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not live:
        return {**planned, "run_directory": str(run_dir.resolve()), "summary_path": None}

    load_dotenv_file()
    settings = GenerationSettings.from_environment()
    api_key = os.getenv("GEMINI_API_KEY")
    api_key_configured = bool(api_key and api_key.strip())
    # Read the existing candidate index and cached BGE model; never rebuild either index.
    embedder = FastEmbedEncoder(DEFAULT_EMBEDDING_MODEL)
    index = SQLiteVectorIndex(index_path, embedder)
    corpus = load_temporal_corpus(corpus_path)
    planned.update({
        "generation_model": settings.model_name,
        "generation_settings": {
            "temperature": 0.0 if settings.model_name == "gemini-3.5-flash-lite" else settings.temperature,
            "max_output_tokens": settings.max_output_tokens,
            "request_timeout_seconds": settings.request_timeout_seconds,
            "max_retries": settings.max_retries,
            "retry_backoff_seconds": settings.retry_backoff_seconds,
        },
        "api_key_configured": api_key_configured,
        "started_at_utc": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
    })
    manifest_path.write_text(json.dumps(planned, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    counts = {system: {"completed": 0, "failed": 0, "abstained": 0} for system in "ABC"}
    score_rows = []
    for number, question in enumerate(questions, 1):
        expected_hashes = {item["candidate_text_sha256"] for item in question["expected_evidence"]}
        for system in "ABC":
            print(f"[{number}/{len(questions)}] {question['question_id']} System {system}", flush=True)
            started = time.perf_counter()
            try:
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    row = _invoke(system, question, settings, api_key, index, corpus, embedder, output_paths[system])
            except Exception as exc:
                row = _last_record(output_paths[system], question["question_id"])
                if row is None:
                    row = {
                        "question_id": question["question_id"], "question": question["question"],
                        "reference_date": question["reference_date"], "run_status": "failed",
                        "error_message": f"{type(exc).__name__}: {exc}", "raw_answer": None,
                        "retrieved_chunks": [], "selected_version_ids": [],
                    }
                    _append(output_paths[system], row)
            elapsed = round(time.perf_counter() - started, 6)
            status = _result_status(system, row)
            counts[system][status] += 1
            actual_question_match = row.get("question") == question["question"] and row.get("reference_date") == question["reference_date"]
            retrieved = row.get("retrieved_chunks") or []
            retrieved_hashes = {item.get("candidate_text_sha256") for item in retrieved}
            if system == "B":
                retrieval_status = "all_targets_retrieved" if expected_hashes <= retrieved_hashes else (
                    "some_target_retrieved" if expected_hashes & retrieved_hashes else "target_not_retrieved"
                )
                chunk_ids = {item.get("chunk_id") for item in retrieved}
                answer = row.get("raw_answer") or ""
                citations = CHUNK_CITATION.findall(answer)
                citation_status = (
                    "no_chunk_citations" if not citations else
                    "all_resolve_to_retrieved_chunks" if set(citations) <= chunk_ids else
                    "one_or_more_unresolved"
                )
            else:
                retrieval_status = "not_applicable_no_retrieval" if system == "A" else "retrieval_not_applicable_or_abstained"
                citation_status = "not_scored_for_system"
            if system == "C":
                selected = row.get("selected_version_ids") or []
                expected_c = ["174_first_amendment_s8"] if "article:174" in question["target_provision_ids"] else []
                temporal_status = "expected_version_selected" if expected_c and expected_c == selected else (
                    "expected_verified_version_unavailable" if not expected_c and status == "abstained" else
                    "unexpected_selection_or_status"
                )
            else:
                temporal_status = "not_applicable_system_has_no_temporal_selection"
            score_rows.append({
                "question_id": question["question_id"], "source_probe_id": question["source_probe_id"],
                "system": system, "status": status, "question_date_identical_to_set": actual_question_match,
                "answer_correctness": "not_adjudicated_source_text_unverified",
                "answer_correctness_reason": "Extracted passage may contain parser, text-layer, or legal-status errors; no independent authoritative/manual adjudication was performed.",
                "retrieval_status": retrieval_status, "citation_resolution_status": citation_status,
                "temporal_status": temporal_status,
                "selected_version_ids": row.get("selected_version_ids") or [],
                "abstention_reason": row.get("abstention_reason") or row.get("error_message") if status == "abstained" else None,
                "elapsed_seconds": elapsed,
                "api_attempt_count": row.get("attempt_count"),
                "api_usage": row.get("usage_metadata") or row.get("token_usage"),
            })

    score_path = run_dir / "score_diagnostics.jsonl"
    score_path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in score_rows), encoding="utf-8")
    summary = {
        **planned,
        "finished_at_utc": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "per_system_counts": counts,
        "answer_correctness_counts": {"adjudicated": 0, "not_adjudicated": len(score_rows)},
        "system_b_retrieval": {
            "all_targets_retrieved": sum(row["system"] == "B" and row["retrieval_status"] == "all_targets_retrieved" for row in score_rows),
            "some_target_retrieved": sum(row["system"] == "B" and row["retrieval_status"] == "some_target_retrieved" for row in score_rows),
            "target_not_retrieved": sum(row["system"] == "B" and row["retrieval_status"] == "target_not_retrieved" for row in score_rows),
        },
        "citation_resolution_counts_system_b": {
            value: sum(row["system"] == "B" and row["citation_resolution_status"] == value for row in score_rows)
            for value in ("no_chunk_citations", "all_resolve_to_retrieved_chunks", "one_or_more_unresolved")
        },
        "system_c_temporal_status_counts": {
            value: sum(row["system"] == "C" and row["temporal_status"] == value for row in score_rows)
            for value in ("expected_version_selected", "expected_verified_version_unavailable", "unexpected_selection_or_status")
        },
        "score_diagnostics_path": str(score_path.resolve()),
        "run_directory": str(run_dir.resolve()),
    }
    summary_path = run_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest_path.write_text(json.dumps({**planned, "finished_at_utc": summary["finished_at_utc"], "summary_path": str(summary_path.resolve())}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return summary


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", dest="live", action="store_false", help="Write a plan only (default)")
    mode.add_argument("--live", dest="live", action="store_true", help="Make actual API calls where the system generation gate permits")
    parser.set_defaults(live=False)
    parser.add_argument("--questions", type=Path, default=DEFAULT_SET)
    parser.add_argument("--output-root", type=Path, default=OUTPUT_ROOT)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args(argv)
    print(json.dumps(run(args.questions, args.output_root, args.live, args.limit), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
