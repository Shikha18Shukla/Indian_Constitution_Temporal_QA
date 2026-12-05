"""Constitution-wide deployed-path evaluation over verified gold only.

Categories (partitioned, no double counting):
  frozen_article174   - frozen benchmark Q021-Q031 (adjudicated overlay)
  newly_verified_articles - verified-expansion benchmark + manual legal
                            questions in the expansion benchmark (articles)
  verified_schedules  - manual schedule questions in the expansion benchmark
  synthetic_diagnostic - synthetic boundary probes (plumbing only; never
                         reported as legal accuracy)
  unsupported_abstention - expected-abstain questions (inside the expansion
                         benchmark; also counted within their origin group
                         for coverage, and reported here separately)

Deployed metrics use the real System C path pieces: routing
(identify_provision_ids), corpus.select temporal gate, and
TemporalArticleIndex.search with top_k=5. No generation/API calls;
citation correctness is a plumbing check with a fake answer citing the
top retrieved chunk. A/B/C comparison is restricted to the frozen
adjudicated eligible set (saved CSV), never mixed with new questions.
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

from systems.system_c import _citation_diagnostics, identify_article_numbers, identify_provision_ids  # noqa: E402
from systems.temporal_corpus import load_temporal_corpus  # noqa: E402
from systems.temporal_index import TemporalArticleIndex  # noqa: E402

TOP_K = 5


def _dcg(rels, cutoff):
    return sum(r / math.log2(i + 2) for i, r in enumerate(rels[:cutoff]))


def _mean(rows, key):
    vals = [r[key] for r in rows if r.get(key) is not None]
    return sum(vals) / len(vals) if vals else None


def load_categories() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    frozen = json.loads((ROOT / "benchmark" / "questions.json").read_text(encoding="utf-8"))["questions"]
    by_id = {q["question_id"]: q for q in frozen}
    scores = {}
    for row in csv.DictReader((ROOT / "results" / "evaluation" / "adjudicated_per_question_scores.csv").open(encoding="utf-8-sig")):
        if row["system"] == "system_c":
            scores[row["question_id"]] = row
    for i in range(21, 32):
        qid = f"Q{i:03d}"
        q = by_id[qid]
        expected = (scores.get(qid, {}).get("expected_version_id") or "").strip()
        items.append({"question_id": qid, "question": q["question"],
                      "reference_date": q["reference_date"],
                      "expected_version_ids": [expected] if expected else [],
                      "expected_action": "answer", "category": "frozen_article174",
                      "question_type": q.get("question_category")})
    expansion = json.loads((ROOT / "benchmark" / "verified_expansion_questions.json").read_text(encoding="utf-8"))["questions"]
    for q in expansion:
        items.append({"question_id": q["question_id"], "question": q["question"],
                      "reference_date": q["reference_date"],
                      "expected_version_ids": [q["expected_version_id"]] if q.get("expected_version_id") else [],
                      "expected_action": "answer", "category": "newly_verified_articles",
                      "question_type": q.get("question_category")})
    bench = json.loads((ROOT / "benchmark" / "questions_temporal_expansion_v1.json").read_text(encoding="utf-8"))["questions"]
    for q in bench:
        if q["question_origin"] == "synthetic_diagnostic":
            category = "synthetic_diagnostic"
        elif q["question_type"] in {"schedule_entry", "unsupported_schedule_abstention"}:
            category = "verified_schedules"
        else:
            category = "newly_verified_articles"
        items.append({"question_id": q["question_id"], "question": q["question"],
                      "reference_date": q["reference_date"],
                      "expected_version_ids": q["expected_version_ids"],
                      "expected_action": q["expected_action"], "category": category,
                      "question_type": q["question_type"]})
    return items


def evaluate_item(item, corpus, by_version, embedder):
    day = item["reference_date"]
    expected = item["expected_version_ids"]
    articles = identify_article_numbers(item["question"])
    provisions = identify_provision_ids(item["question"])
    selected = corpus.select(day, article_numbers=articles or None,
                              provision_ids=provisions or None)
    selected_ids = [r["version_id"] for r in selected]
    row: dict[str, Any] = {**item, "selected_version_ids": selected_ids,
                           "requested_provision_ids": provisions}
    if item["expected_action"] == "abstain":
        text_selected = [r for r in selected if r.get("provision_status") == "in_force"]
        row["version_selection_correct"] = not text_selected
        row["abstained"] = not text_selected
        row["strict_correct"] = not text_selected
        row["ranking_scorable"] = False
        return row
    selection_correct = all(v in selected_ids for v in expected)
    row["version_selection_correct"] = selection_correct
    text_gold = [by_version[v] for v in expected
                 if by_version.get(v, {}).get("provision_status") == "in_force"]
    if not text_gold:
        # Verified absence/omitted state: selection scorable, ranking not.
        row["abstained"] = True
        row["strict_correct"] = selection_correct
        row["ranking_scorable"] = False
        row["note"] = "gold is a verified absence/omitted state (no operative text)"
        return row
    index = TemporalArticleIndex(selected, day, embedder=embedder)
    evidence = index.search(item["question"], top_k=TOP_K,
                            article_numbers=articles or None,
                            provision_ids=provisions or None)
    gold_chunks = [c["chunk_id"] for c in index.chunks if c["version_id"] in expected]
    gold_provisions = {by_version[v].get("provision_id") or f"article:{by_version[v].get('article_number')}"
                       for v in expected}
    retrieved_ids = [e.metadata["chunk_id"] for e in evidence]
    retrieved_provisions = [e.metadata.get("provision_id") for e in evidence]
    gold_set = set(gold_chunks)
    for k in (1, 5, 10):
        row[f"chunk_recall@{k}"] = (sum(1 for c in retrieved_ids[:k] if c in gold_set) / len(gold_set)) if gold_set else None
        row[f"provision_recall@{k}"] = None  # filled below (deployed evidence is top-K only)
    # Provision recall at deployed top-K (evidence beyond top-K is not deployed).
    row["provision_recall@5"] = (
        sum(1 for p in gold_provisions if p in retrieved_provisions) / len(gold_provisions)
        if gold_provisions else None)
    first = next((i for i, c in enumerate(retrieved_ids, 1) if c in gold_set), None)
    row["mrr@10"] = (1.0 / first) if first and first <= 10 else 0.0
    rels = [1 if c in gold_set else 0 for c in retrieved_ids]
    ideal = _dcg([1] * min(len(gold_set), 5), 5) if gold_set else 0.0
    row["ndcg@5"] = (_dcg(rels, 5) / ideal) if ideal else None
    row["evidence_coverage"] = row.get("chunk_recall@5")
    row["abstained"] = not evidence
    row["strict_correct"] = bool(selection_correct and evidence and first is not None)
    row["ranking_scorable"] = True
    # Citation plumbing: a fake answer citing the top chunk must validate.
    if evidence:
        diag = _citation_diagnostics(f"Answer [{retrieved_ids[0]}].", evidence)
        row["citation_correct"] = diag["citation_validation"] == "valid"
    else:
        row["citation_correct"] = None
    return row


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    scorable = [r for r in rows if r.get("ranking_scorable")]
    answered = [r for r in rows if not r.get("abstained")]
    abstain_gold = [r for r in rows if r.get("expected_action") == "abstain"]
    return {
        "n": len(rows),
        "ranking_scorable_n": len(scorable),
        "chunk_recall@1": _mean(scorable, "chunk_recall@1"),
        "chunk_recall@5": _mean(scorable, "chunk_recall@5"),
        "chunk_recall@10": _mean(scorable, "chunk_recall@10"),
        "provision_recall@5": _mean(scorable, "provision_recall@5"),
        "mrr@10": _mean(scorable, "mrr@10"),
        "ndcg@5": _mean(scorable, "ndcg@5"),
        "evidence_coverage_mean": _mean(scorable, "evidence_coverage"),
        "version_selection_accuracy": (
            sum(1 for r in rows if r.get("version_selection_correct")) / len(rows) if rows else None),
        "citation_correctness": _mean([r for r in rows if r.get("citation_correct") is not None],
                                       "citation_correct"),
        "strict_accuracy": (
            sum(1 for r in rows if r.get("strict_correct")) / len(rows) if rows else None),
        "answered_only_accuracy": (
            sum(1 for r in answered if r.get("strict_correct")) / len(answered) if answered else None),
        "coverage_answered_fraction": (len(answered) / len(rows) if rows else None),
        "correct_abstention": (
            sum(1 for r in abstain_gold if r.get("abstained")) / len(abstain_gold) if abstain_gold else None),
    }


def abc_frozen_table() -> dict[str, Any]:
    path = ROOT / "results" / "evaluation" / "adjudicated_per_question_scores.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8-sig")))
    temporal_ids = {f"Q{i:03d}" for i in range(21, 32)}
    out = {}
    for system in ("system_a", "system_b", "system_c"):
        sub = [r for r in rows if r["system"] == system and r["question_id"] in temporal_ids]
        out[system] = {
            "n": len(sub),
            "temporal_pass": sum(r.get("temporal_validity_primary") == "pass" for r in sub),
            "substantive_correct": sum(r.get("substantive_correctness_adjudicated") == "correct" for r in sub),
        }
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path,
                        default=ROOT / "results" / "evaluation" / "temporal_expansion_2026-12-05")
    parser.add_argument("--no-dense", action="store_true")
    args = parser.parse_args()
    corpus = load_temporal_corpus()
    by_version = {r["version_id"]: r for r in corpus.records}
    embedder = None
    if not args.no_dense:
        try:
            from systems.static_index import FastEmbedEncoder
            embedder = FastEmbedEncoder()
        except Exception as exc:  # pragma: no cover
            print(f"dense unavailable: {exc}", file=sys.stderr)
    items = load_categories()
    rows = [evaluate_item(item, corpus, by_version, embedder) for item in items]
    categories = sorted({r["category"] for r in rows})
    summary = {c: summarize([r for r in rows if r["category"] == c]) for c in categories}
    summary["_overall_excluding_synthetic"] = summarize(
        [r for r in rows if r["category"] != "synthetic_diagnostic"])
    report = {
        "report_type": "constitution-wide deployed-path evaluation (verified gold only)",
        "generated_on": "2026-12-05",
        "no_api_calls": True,
        "dense_available": embedder is not None,
        "top_k": TOP_K,
        "summary_by_category": summary,
        "abc_frozen_adjudicated_only": abc_frozen_table(),
        "rows": rows,
        "limitations": [
            "Synthetic diagnostic questions measure selection plumbing only and are excluded from "
            "the overall legal-gold summary; they do not establish legal benchmark accuracy.",
            "A/B/C comparison uses only the frozen adjudicated eligible set (saved CSV); the new "
            "benchmark is System-C-only because A/B have no temporal version selection to compare.",
            "Citation correctness is a plumbing check (fake answer citing the top chunk), not a "
            "generation-quality measurement; no live generation was run.",
            "Gold relevance is version-level (chunk version_id equals expected version). "
            "Deployed chunk Recall@10 equals Recall@5 by construction because only the top-5 "
            "evidence ever reaches the prompt; ranking-only Recall@10 is reported separately "
            "in temporal_retrieval_ablation.",
            "Results are not comparable to any external paper benchmark with different questions.",
        ],
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "constitution_wide_evaluation.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = ["# Constitution-wide evaluation (deployed path, verified gold)", "",
             f"- Dense (local FastEmbed) available: {embedder is not None}; top-K = {TOP_K}", "",
             "## Summary by category", "",
             "| Category | n | Selection acc | Chunk R@1 | R@5 | R@10 | Prov R@5 | MRR@10 | nDCG@5 | Strict | Answered-only | Coverage | Correct abstention |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for cat in categories + ["_overall_excluding_synthetic"]:
        s = summary[cat]
        def fmt(v):
            return f"{v:.3f}" if isinstance(v, float) else "n/a"
        lines.append(
            f"| {cat} | {s['n']} | {fmt(s['version_selection_accuracy'])} | {fmt(s['chunk_recall@1'])} | "
            f"{fmt(s['chunk_recall@5'])} | {fmt(s['chunk_recall@10'])} | {fmt(s['provision_recall@5'])} | "
            f"{fmt(s['mrr@10'])} | {fmt(s['ndcg@5'])} | {fmt(s['strict_accuracy'])} | "
            f"{fmt(s['answered_only_accuracy'])} | {fmt(s['coverage_answered_fraction'])} | "
            f"{fmt(s['correct_abstention'])} |")
    abc = report["abc_frozen_adjudicated_only"]
    lines += ["", "## A/B/C on the frozen adjudicated Article 174 subset only (same eligible questions)", "",
              "| System | n | Temporal pass | Correct |", "|---|---:|---:|---:|"]
    for system, vals in abc.items():
        lines.append(f"| {system} | {vals['n']} | {vals['temporal_pass']} | {vals['substantive_correct']} |")
    lines += ["", "## Limitations", ""] + [f"- {x}" for x in report["limitations"]] + [""]
    (args.output_dir / "constitution_wide_evaluation.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
