"""Offline temporal-corpus retrieval ablation on existing verified gold.

Gold sources (no new labels invented):
  * frozen benchmark expected_version_id overlay (adjudicated scores CSV),
  * benchmark/verified_expansion_questions.json expected_version_id fields,
  * four First Schedule queries in this script whose gold version is the
    verified schedule_first_7th_s2_1956 record (labelled synthetic_gold).

Two evaluations are reported separately:
  1. Deployed-path version selection: corpus.select() with the provision
     ids System C routing derives from the question. This is the path that
     actually runs (TemporalArticleIndex returns all chunks of a matched
     provision without ranking).
  2. Ranking-only ablation (diagnostic): BM25 / dense / RRF rankings over
     all date-eligible verified text chunks, bypassing the provision
     shortcut. This isolates ranking quality; it is not the deployed path.

No API calls are made. Dense vectors use the locally cached embedding model
when available; otherwise dense/hybrid rows are reported as unavailable.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
from pathlib import Path
import sys
from typing import Any

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from systems.system_c import identify_provision_ids  # noqa: E402
from systems.temporal_corpus import load_temporal_corpus  # noqa: E402
from systems.temporal_index import TemporalArticleIndex  # noqa: E402

SCHEDULE_GOLD = [
    {"question_id": "FS-KE-1957",
     "question": "Which territories comprise Kerala in the First Schedule?",
     "reference_date": "1957-06-01", "expected_version_id": "schedule_first_7th_s2_1956"},
    {"question_id": "FS-BO-1959",
     "question": "Which territories comprise Bombay in the First Schedule?",
     "reference_date": "1959-09-30", "expected_version_id": "schedule_first_7th_s2_1956"},
    {"question_id": "FS-DL-1956",
     "question": "What was the extent of Delhi under the First Schedule?",
     "reference_date": "1956-11-01", "expected_version_id": "schedule_first_7th_s2_1956"},
    {"question_id": "FS-AS-ABSTAIN",
     "question": "What does the First Schedule provide?",
     "reference_date": "1959-10-01", "expected_version_id": None},
]


def load_gold() -> list[dict[str, Any]]:
    gold: list[dict[str, Any]] = []
    scores = ROOT / "results" / "evaluation" / "adjudicated_per_question_scores.csv"
    questions = json.loads((ROOT / "benchmark" / "questions.json").read_text(encoding="utf-8"))["questions"]
    by_id = {q["question_id"]: q for q in questions}
    for row in csv.DictReader(scores.open(encoding="utf-8-sig")):
        if row["system"] != "system_c":
            continue
        q = by_id.get(row["question_id"])
        expected = (row.get("expected_version_id") or "").strip() or None
        if q is None or expected is None:
            continue
        gold.append({"question_id": row["question_id"], "question": q["question"],
                     "reference_date": q["reference_date"], "expected_version_id": expected,
                     "gold_source": "frozen_benchmark_adjudicated_overlay"})
    expansion = json.loads(
        (ROOT / "benchmark" / "verified_expansion_questions.json").read_text(encoding="utf-8"))["questions"]
    for q in expansion:
        if q.get("expected_version_id"):
            gold.append({"question_id": q["question_id"], "question": q["question"],
                         "reference_date": q["reference_date"],
                         "expected_version_id": q["expected_version_id"],
                         "gold_source": "verified_expansion_benchmark"})
    for q in SCHEDULE_GOLD:
        gold.append({**q, "gold_source": "synthetic_from_verified_schedule_record"})
    return gold


def _dcg(rels: list[int], cutoff: int) -> float:
    return sum(r / math.log2(i + 2) for i, r in enumerate(rels[:cutoff]))


def _metrics(ranking: list[str], gold_chunks: list[str]) -> dict[str, Any]:
    gold = set(gold_chunks)
    out: dict[str, Any] = {}
    for k in (1, 5, 10):
        out[f"recall@{k}"] = (sum(1 for c in ranking[:k] if c in gold) / len(gold)) if gold else None
    first = next((i for i, c in enumerate(ranking, 1) if c in gold), None)
    out["mrr@10"] = (1.0 / first) if first and first <= 10 else 0.0
    rels = [1 if c in gold else 0 for c in ranking]
    ideal = _dcg([1] * min(len(gold), 5), 5) if gold else 0.0
    out["ndcg@5"] = (_dcg(rels, 5) / ideal) if ideal else None
    out["first_gold_rank"] = first
    return out


def _mean(rows: list[dict], key: str):
    vals = [r[key] for r in rows if r.get(key) is not None]
    return sum(vals) / len(vals) if vals else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path,
                        default=ROOT / "results" / "evaluation" / "first_schedule_2026-12-05")
    parser.add_argument("--no-dense", action="store_true", help="skip local embedding model")
    args = parser.parse_args()

    corpus = load_temporal_corpus()
    by_version = {r["version_id"]: r for r in corpus.records}
    embedder = None
    if not args.no_dense:
        try:
            from systems.static_index import FastEmbedEncoder
            embedder = FastEmbedEncoder()
        except Exception as exc:  # pragma: no cover - environment dependent
            print(f"dense unavailable: {exc}", file=sys.stderr)
            embedder = None

    gold = load_gold()
    deployed_rows: list[dict[str, Any]] = []
    ranking_rows: list[dict[str, Any]] = []
    unscorable: list[dict[str, Any]] = []

    # Cache one index per (reference_date, chunk_size) with dense vectors.
    index_cache: dict[tuple[str, int], TemporalArticleIndex | None] = {}

    def get_index(day: str, chunk_size: int, with_dense: bool):
        key = (day, chunk_size, with_dense)
        if key not in index_cache:
            eligible = [r for r in corpus.select(day)
                        if r.get("provision_status") == "in_force" and isinstance(r.get("text"), str)]
            try:
                index_cache[key] = TemporalArticleIndex(
                    eligible, day, embedder=embedder if with_dense else None,
                    chunk_size=chunk_size, overlap=200 if chunk_size >= 600 else 50)
            except Exception as exc:
                print(f"index build failed {key}: {exc}", file=sys.stderr)
                index_cache[key] = None
        return index_cache[key]

    for item in gold:
        qid, day = item["question_id"], item["reference_date"]
        expected = item["expected_version_id"]
        provision_ids = identify_provision_ids(item["question"])
        selected = corpus.select(day, provision_ids=provision_ids or None)
        selected_ids = [r["version_id"] for r in selected]
        if expected is None:
            deployed_rows.append({**item, "selected_version_ids": selected_ids,
                                  "version_selection_correct": len(selected) == 0,
                                  "evidence_coverage": 1.0 if not selected else 0.0,
                                  "ranking_scorable": False})
            continue
        record = by_version.get(expected)
        if record is None:
            unscorable.append({**item, "reason": "expected version not in runtime corpus"})
            continue
        selection_correct = expected in selected_ids
        if record.get("provision_status") != "in_force" or not isinstance(record.get("text"), str):
            # Verified absence state: selection is scorable, ranking is not.
            deployed_rows.append({**item, "selected_version_ids": selected_ids,
                                  "version_selection_correct": selection_correct,
                                  "evidence_coverage": None, "ranking_scorable": False,
                                  "note": "gold version has no operative text (verified absence state)"})
            continue
        # Deployed evidence coverage: chunks of the expected version that the
        # provision shortcut would return (all of them when selected).
        coverage = None
        if selection_correct:
            idx = get_index(day, 1800, False)
            gold_chunks = [c["chunk_id"] for c in idx.chunks if c["version_id"] == expected] if idx else []
            coverage = 1.0 if gold_chunks else None
        deployed_rows.append({**item, "selected_version_ids": selected_ids,
                              "version_selection_correct": selection_correct,
                              "evidence_coverage": coverage, "ranking_scorable": True})

        for chunk_size in (1800, 600):
            idx = get_index(day, chunk_size, embedder is not None)
            if idx is None or not idx.chunks:
                continue
            chunk_ids = [c["chunk_id"] for c in idx.chunks]
            gold_chunks = [c["chunk_id"] for c in idx.chunks if c["version_id"] == expected]
            if not gold_chunks:
                continue
            bm25_scores = idx._bm25_scores(item["question"])
            bm25_order = sorted((i for i, s in enumerate(bm25_scores) if s > 0),
                                key=lambda i: (-bm25_scores[i], chunk_ids[i]))
            rankings: dict[str, list[str]] = {
                f"bm25_chunk{chunk_size}": [chunk_ids[i] for i in bm25_order],
            }
            if embedder is not None and idx._vectors is not None:
                qv = idx._unit_vector(embedder.embed_query(item["question"]))
                dense_scores = idx._vectors @ qv
                dense_order = sorted(range(len(chunk_ids)),
                                     key=lambda i: (-float(dense_scores[i]), chunk_ids[i]))
                lex_rank = {idx_: r for r, idx_ in enumerate(bm25_order, 1)}
                dense_rank = {idx_: r for r, idx_ in enumerate(dense_order, 1)}
                for label, lex_weight in (("rrf_deployed_w4", 4.0), ("rrf_equal_w1", 1.0)):
                    fused = {
                        i: 1 / (60 + dense_rank[i]) + (lex_weight / (60 + lex_rank[i]) if i in lex_rank else 0.0)
                        for i in range(len(chunk_ids))
                    }
                    rankings[f"{label}_chunk{chunk_size}"] = [
                        chunk_ids[i] for i in sorted(range(len(chunk_ids)),
                                                     key=lambda i: (-fused[i], chunk_ids[i]))]
                rankings[f"dense_chunk{chunk_size}"] = [chunk_ids[i] for i in dense_order]
            for method, ranking in rankings.items():
                ranking_rows.append({"question_id": qid, "gold_source": item["gold_source"],
                                     "method": method, **_metrics(ranking, gold_chunks)})

    def aggregate(rows):
        methods = sorted({r["method"] for r in rows})
        return {m: {"n": sum(1 for r in rows if r["method"] == m),
                    **{k: _mean([r for r in rows if r["method"] == m], k)
                       for k in ("recall@1", "recall@5", "recall@10", "mrr@10", "ndcg@5")}}
                for m in methods}

    deployed_scorable = [r for r in deployed_rows if r.get("version_selection_correct") is not None]
    summary = {
        "gold_question_count": len(gold),
        "deployed_version_selection_accuracy": (
            sum(1 for r in deployed_scorable if r["version_selection_correct"]) / len(deployed_scorable)
            if deployed_scorable else None),
        "deployed_evidence_coverage_mean": _mean(
            [r for r in deployed_rows if r.get("evidence_coverage") is not None], "evidence_coverage"),
        "ranking_ablation": aggregate(ranking_rows),
        "dense_available": embedder is not None,
        "limitations": [
            "Ranking ablation bypasses the deployed exact-provision priority tier and top-K; deployed "
            "System C (since the 2026-12-05 integration) ranks within the tier with this same "
            "BM25/dense/RRF fusion and applies top-K, so these metrics approximate deployed order "
            "but without the tier boost.",
            "Gold relevance is version-level: a chunk is relevant iff its version_id equals the gold "
            "expected_version_id. Entry-level chunks duplicating whole-Schedule text count as "
            "non-relevant for whole-Schedule gold queries (strict).",
            "First Schedule gold queries are synthetic, derived from the verified record text; they are "
            "reported under their own gold_source and are not an external benchmark.",
            "Verified absence-state gold questions (no operative text) are scored for version selection "
            "only and excluded from ranking metrics.",
        ],
    }
    report = {"report_type": "offline temporal retrieval ablation on verified gold",
              "generated_on": "2026-12-05", "no_api_calls": True,
              "summary": summary, "deployed_rows": deployed_rows,
              "ranking_rows": ranking_rows, "unscorable": unscorable}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "temporal_retrieval_ablation.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = ["# Temporal retrieval ablation (verified gold, offline)", "",
             f"- Gold questions: **{len(gold)}**",
             f"- Deployed version-selection accuracy: **{summary['deployed_version_selection_accuracy']}** "
             f"({sum(1 for r in deployed_scorable if r['version_selection_correct'])}/{len(deployed_scorable)})",
             f"- Deployed evidence coverage (mean, text gold): {summary['deployed_evidence_coverage_mean']}",
             f"- Dense model available locally: {embedder is not None}", "",
             "## Ranking-only ablation (shortcut bypassed)", "",
             "| Method | n | Recall@1 | Recall@5 | Recall@10 | MRR@10 | nDCG@5 |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for method, row in sorted(summary["ranking_ablation"].items()):
        def fmt(v):
            return f"{v:.3f}" if isinstance(v, float) else "n/a"
        lines.append(f"| {method} | {row['n']} | {fmt(row['recall@1'])} | {fmt(row['recall@5'])} | "
                     f"{fmt(row['recall@10'])} | {fmt(row['mrr@10'])} | {fmt(row['ndcg@5'])} |")
    lines += ["", "## Limitations", ""] + [f"- {x}" for x in summary["limitations"]] + [""]
    (args.output_dir / "temporal_retrieval_ablation.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
