"""Recalculate citation-ID resolution in a saved current-text diagnostic run.

This edits only derived score_diagnostics.jsonl and summary.json. Raw system
JSONL runs and the SQLite indexes are read-only and never rewritten.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from processed.full_corpus.run_current_text_evaluation import CHUNK_CITATION


def _read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def classify_citations(answer: str | None, retrieved_ids: set[str]) -> str:
    identifiers = set(CHUNK_CITATION.findall(answer or ""))
    if not identifiers:
        return "no_chunk_citations"
    return "all_resolve_to_retrieved_chunks" if identifiers <= retrieved_ids else "one_or_more_unresolved"


def reconcile(run_directory: Path) -> dict:
    run_directory = Path(run_directory)
    raw_b = _read_jsonl(run_directory / "system_B.jsonl")
    score_path = run_directory / "score_diagnostics.jsonl"
    scores = _read_jsonl(score_path)
    records = {row["question_id"]: row for row in raw_b}
    for score in scores:
        if score.get("system") != "B":
            continue
        raw = records.get(score.get("question_id"), {})
        retrieved_ids = {item.get("chunk_id") for item in raw.get("retrieved_chunks", []) if item.get("chunk_id")}
        score["citation_resolution_status"] = classify_citations(raw.get("raw_answer"), retrieved_ids)
    score_path.write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in scores),
        encoding="utf-8",
    )
    counts = {
        status: sum(row.get("system") == "B" and row.get("citation_resolution_status") == status for row in scores)
        for status in ("no_chunk_citations", "all_resolve_to_retrieved_chunks", "one_or_more_unresolved")
    }
    summary_path = run_directory / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    summary["citation_resolution_counts_system_b"] = counts
    summary["citation_resolution_rule"] = (
        "Only exact [chunk-<24 hex>] and [fulltext-<24 hex>] IDs are citations; clause/list labels in brackets are ignored. "
        "An ID resolves only when present in that question's retrieved_chunks."
    )
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return counts


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path)
    args = parser.parse_args(argv)
    print(json.dumps(reconcile(args.run_directory), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
