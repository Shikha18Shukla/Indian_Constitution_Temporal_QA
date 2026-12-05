"""Offline retrieval evaluation over the frozen Static RAG index.

Compares pure dense, BM25-style lexical, and Reciprocal Rank Fusion (RRF)
rankings, plus the deployed article-priority RRF ordering. Relevance labels are
the frozen benchmark's verified gold chunk IDs. No remote API is used.

Run:  py -3.10 evaluation/offline_retrieval_evaluation.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import sqlite3
import sys
from typing import Any

# Force local model loading; the BAAI/bge-small-en-v1.5 cache already exists.
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from systems.static_index import FastEmbedEncoder, SQLiteVectorIndex

DEFAULT_BENCHMARK = ROOT / "benchmark" / "questions.json"
DEFAULT_INDEX = ROOT / "processed" / "static_rag" / "index.sqlite3"
DEFAULT_OUTPUT_DIR = ROOT / "results" / "evaluation" / "stage4_constitution_wide_2026-12-05"
RRF_K = SQLiteVectorIndex.RRF_K
LEXICAL_RRF_WEIGHT = SQLiteVectorIndex.LEXICAL_RRF_WEIGHT
CUTOFFS = (1, 5, 10)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_questions(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["questions"] if isinstance(data, dict) else data


def _load_index(path: Path) -> tuple[list[str], list[str], list[dict[str, Any]], np.ndarray, dict[str, str]]:
    with sqlite3.connect(path) as conn:
        metadata = dict(conn.execute("SELECT key, value FROM metadata"))
        rows = conn.execute(
            "SELECT chunk_id, chunk_text, metadata_json, embedding FROM chunks"
        ).fetchall()
    ids = [row[0] for row in rows]
    texts = [row[1] for row in rows]
    metas = [json.loads(row[2]) for row in rows]
    matrix = np.vstack([np.frombuffer(row[3], dtype="<f4") for row in rows]).astype(np.float64)
    return ids, texts, metas, matrix, metadata


def _unit(matrix: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return matrix / norms


def _ranked_indices(scores: np.ndarray, ids: list[str]) -> list[int]:
    return sorted(range(len(scores)), key=lambda i: (-float(scores[i]), ids[i]))


def _dcg(relevances: list[int], cutoff: int) -> float:
    return sum(rel / math.log2(position + 2) for position, rel in enumerate(relevances[:cutoff]))


def _metrics(ranking: list[str], gold: set[str], target_articles: list[str],
             chunk_articles: dict[str, str]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for cutoff in CUTOFFS:
        top = ranking[:cutoff]
        retrieved = sum(1 for cid in top if cid in gold)
        result[f"recall@{cutoff}"] = retrieved / len(gold) if gold else None
        result[f"hit@{cutoff}"] = bool(set(top) & gold)
        result[f"article_recall@{cutoff}"] = (
            sum(1 for article in target_articles
                if any(chunk_articles.get(cid) == article for cid in top)) / len(target_articles)
            if target_articles else None
        )
    first = next((position for position, cid in enumerate(ranking, start=1) if cid in gold), None)
    result["mrr@10"] = (1.0 / first) if first is not None and first <= 10 else 0.0
    result["first_gold_rank"] = first
    relevance = [1 if cid in gold else 0 for cid in ranking]
    ideal = _dcg([1] * min(len(gold), 5), 5)
    result["ndcg@5"] = (_dcg(relevance, 5) / ideal) if ideal else None
    return result


def _mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def _aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    aggregate: dict[str, Any] = {"scorable_questions": len(rows)}
    for key in ("recall@1", "recall@5", "recall@10", "article_recall@1",
                "article_recall@5", "article_recall@10", "mrr@10", "ndcg@5"):
        values = [row[key] for row in rows if row.get(key) is not None]
        aggregate[key] = _mean(values)
    for key in ("hit@1", "hit@5", "hit@10"):
        values = [1.0 if row[key] else 0.0 for row in rows]
        aggregate[key] = _mean(values)
    return aggregate


def collect_rankings(question: str, ids: list[str], metas: list[dict[str, Any]],
                      matrix: np.ndarray, encoder: FastEmbedEncoder) -> dict[str, list[str]]:
    query = np.asarray(encoder.embed_query(question), dtype=np.float64)
    query = query / (np.linalg.norm(query) or 1.0)
    dense_scores = _unit(matrix) @ query
    dense_order = _ranked_indices(dense_scores, ids)

    lexical_documents = [
        " ".join(filter(None, (
            meta.get("article_number"), meta.get("section_or_heading"), text,
        )))
        for meta, text in zip(metas, [meta.get("chunk_text") or "" for meta in metas])
    ]
    lexical_scores = np.asarray(
        SQLiteVectorIndex._lexical_scores(question, lexical_documents), dtype=np.float64
    )
    lexical_order = sorted(
        (index for index, score in enumerate(lexical_scores) if score > 0),
        key=lambda index: (-lexical_scores[index], ids[index]),
    )

    dense_ranks = {index: rank for rank, index in enumerate(dense_order, start=1)}
    lexical_ranks = {index: rank for rank, index in enumerate(lexical_order, start=1)}
    weighted_rrf = {
        index: 1 / (RRF_K + dense_ranks[index])
        + (LEXICAL_RRF_WEIGHT / (RRF_K + lexical_ranks[index]) if index in lexical_ranks else 0)
        for index in range(len(ids))
    }
    equal_rrf = {
        index: 1 / (RRF_K + dense_ranks[index])
        + (1 / (RRF_K + lexical_ranks[index]) if index in lexical_ranks else 0)
        for index in range(len(ids))
    }
    weighted_order = sorted(range(len(ids)), key=lambda index: (-weighted_rrf[index], ids[index]))
    equal_order = sorted(range(len(ids)), key=lambda index: (-equal_rrf[index], ids[index]))

    requested_articles = SQLiteVectorIndex._explicit_article_numbers(question)
    article_order = {article: position for position, article in enumerate(requested_articles)}
    article_matches = [
        index for index, meta in enumerate(metas)
        if str(meta.get("article_number") or "").upper() in article_order
    ]
    article_matches.sort(key=lambda index: (
        article_order[str(metas[index].get("article_number")).upper()],
        metas[index].get("source_document", ""),
        int(metas[index].get("page_number", 0) or 0),
        SQLiteVectorIndex._source_offset(metas[index].get("source_locator", "")),
        ids[index],
    ))
    matched = set(article_matches)
    deployed_order = article_matches + [index for index in weighted_order if index not in matched]

    return {
        "dense": [ids[index] for index in dense_order],
        "bm25": [ids[index] for index in lexical_order],
        "rrf_weighted": [ids[index] for index in weighted_order],
        "rrf_equal": [ids[index] for index in equal_order],
        "deployed_rrf_article_priority": [ids[index] for index in deployed_order],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, default=DEFAULT_BENCHMARK)
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args(argv)

    questions = _load_questions(args.benchmark)
    ids, texts, metas, matrix, index_metadata = _load_index(args.index)
    texts = [meta.get("chunk_text") or "" for meta in metas]
    index_ids = set(ids)
    chunk_articles = {cid: str(meta.get("article_number") or "").upper() for cid, meta in zip(ids, metas)}
    encoder = FastEmbedEncoder()

    scorable: list[dict[str, Any]] = []
    unscorable: list[dict[str, Any]] = []
    per_question: list[dict[str, Any]] = []
    for question in questions:
        qid = question["question_id"]
        gold = [evidence.get("chunk_id") for evidence in (question.get("gold_evidence") or [])
                if evidence.get("chunk_id")]
        present = [chunk_id for chunk_id in gold if chunk_id in index_ids]
        if not present:
            unscorable.append({
                "question_id": qid,
                "evaluation_status": question.get("evaluation_status"),
                "reason": "no verified gold chunk mapped into the frozen static index",
                "gold_chunk_ids": gold,
            })
            continue
        rankings = collect_rankings(question["question"], ids, metas, matrix, encoder)
        gold_set = set(present)
        target_articles = [str(a).upper() for a in (question.get("target_articles") or [])]
        methods = {
            name: _metrics(ranking, gold_set, target_articles, chunk_articles)
            for name, ranking in rankings.items()
        }
        per_question.append({
            "question_id": qid,
            "question": question["question"],
            "gold_chunk_ids_present": present,
            "target_articles": target_articles,
            "methods": methods,
        })
        scorable.append({"question_id": qid, "methods": methods})

    summary = {}
    for method in ("dense", "bm25", "rrf_weighted", "rrf_equal", "deployed_rrf_article_priority"):
        summary[method] = _aggregate([row["methods"][method] for row in scorable])

    report = {
        "report_type": "offline retrieval evaluation on the frozen development benchmark",
        "generated_on": "2026-12-05",
        "no_api_calls": True,
        "embedding_model": index_metadata.get("embedding_model"),
        "index": {"path": str(args.index.relative_to(ROOT)), "sha256": _sha256(args.index)},
        "benchmark": {"path": str(args.benchmark.relative_to(ROOT)), "sha256": _sha256(args.benchmark)},
        "rrf_settings": {"k": RRF_K, "lexical_weight": LEXICAL_RRF_WEIGHT},
        "scorable_question_count": len(scorable),
        "unscorable_question_count": len(unscorable),
        "unscorable_questions": unscorable,
        "summary": summary,
        "per_question": per_question,
        "limitations": [
            "Only questions whose verified gold chunk IDs exist in the frozen static index are scored.",
            "Gold sets are small and questions are not independently sampled; report descriptive, not inferential, results.",
            "The static index is not the System C temporal corpus; these results do not measure temporal version selection.",
            "Article-priority ranking is the deployed System B ordering; the other four methods are pure scoring comparisons.",
            "No cross-encoder reranker was evaluated because no suitable local reranker is installed and validated.",
        ],
    }
    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "offline_retrieval_evaluation.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    lines = [
        "# Offline retrieval evaluation (2026-12-05)",
        "",
        "No API call was made. Local embeddings (`BAAI/bge-small-en-v1.5`) query the frozen",
        "Static RAG index; relevance labels are the benchmark's verified gold chunk IDs.",
        "",
        f"- Scorable questions: **{len(scorable)}** of {len(questions)}",
        f"- Unscorable questions: **{len(unscorable)}** (no verified gold chunk in the index)",
        f"- Index SHA-256: `{report['index']['sha256']}`",
        f"- Benchmark SHA-256: `{report['benchmark']['sha256']}`",
        "",
        "## Aggregate metrics",
        "",
        "| Method | Recall@1 | Recall@5 | Recall@10 | Hit@5 | Article Recall@5 | MRR@10 | nDCG@5 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    labels = {
        "dense": "Dense cosine",
        "bm25": "BM25 lexical",
        "rrf_weighted": f"RRF (lexical weight {LEXICAL_RRF_WEIGHT})",
        "rrf_equal": "RRF (equal weight)",
        "deployed_rrf_article_priority": "Deployed RRF + Article priority",
    }
    for method, label in labels.items():
        row = summary[method]
        def fmt(key):
            value = row.get(key)
            return f"{value:.3f}" if isinstance(value, float) else "n/a"
        lines.append(
            f"| {label} | {fmt('recall@1')} | {fmt('recall@5')} | {fmt('recall@10')} | "
            f"{fmt('hit@5')} | {fmt('article_recall@5')} | {fmt('mrr@10')} | {fmt('ndcg@5')} |"
        )
    lines += [
        "",
        "## Per-question gold rank",
        "",
        "| ID | Gold chunks | Dense | BM25 | RRF weighted | Deployed |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in per_question:
        method = row["methods"]
        lines.append(
            f"| {row['question_id']} | {len(row['gold_chunk_ids_present'])} | "
            f"{method['dense']['first_gold_rank']} | {method['bm25']['first_gold_rank']} | "
            f"{method['rrf_weighted']['first_gold_rank']} | "
            f"{method['deployed_rrf_article_priority']['first_gold_rank']} |"
        )
    lines += [
        "",
        "## Unscorable questions",
        "",
        "| ID | Reason |",
        "|---|---|",
    ]
    for row in unscorable:
        lines.append(f"| {row['question_id']} | {row['reason']} |")
    lines += [
        "",
        "## Limitations",
        "",
    ]
    lines += [f"- {item}" for item in report["limitations"]]
    (output_dir / "offline_retrieval_evaluation.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print(f"Wrote {output_dir / 'offline_retrieval_evaluation.json'}")
    print(f"Wrote {output_dir / 'offline_retrieval_evaluation.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
