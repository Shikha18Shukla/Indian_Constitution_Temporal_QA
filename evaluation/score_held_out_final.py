"""Score the local-gemma held-out A/B/C runs (pre-registered rules).

Scoring rules (fixed before inspecting run outputs beyond the Q033 smoke):
- Answer correctness: every expected key fact (patterns below, derived
  solely from the benchmark's expected_key_facts) is present in the
  normalized answer AND no prohibited pattern (derived from
  evaluation_criteria) is present.
- Temporal validity: every era-critical fact present AND no prohibited
  pattern. (Compare questions Q040-Q042 require both-era facts.)
- Citation correctness (per citation): cited chunk must be in the run's
  retrieved set AND support the gold: for C its version_id must be a gold
  version; for B its chunk text must contain a gold evidence snippet.
  System A has no retrieval: chunk-like citations, if any, are incorrect;
  with none, citation metrics are unavailable (denominator 0).
- Retrieval recall@k: B gold = static chunks containing a gold snippet;
  C gold = deployed-index chunks of gold versions eligible at the date.
  A: unavailable by design.
- Unsupported claim: prohibited pattern present, OR answered with zero
  facts matched, OR (B/C) any invalid citation present.
- Correct abstention: unavailable on this set (all 10 require answers).
Error labels are multi-label; definitions are in classify_errors().
Gold circularity: expected versions/texts come from the same canonical
records C retrieves from — disclosed in every output.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sqlite3
from contextlib import closing
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from systems.temporal_corpus import load_temporal_corpus  # noqa: E402
from systems.temporal_index import TemporalArticleIndex  # noqa: E402

# fact = (era_critical, [group, ...]); group = alternative substrings (any)
FACTS = {
    "Q033": [(True, [["subject to"], ["clause (1)"]])],
    "Q034": [(True, [["time and place"], ["thinks fit"]])],
    "Q035": [(True, [["legislative assembly"]])],
    "Q036": [(True, [["clause (1)", "174(1)", "174 (1)"]]), (False, [["twice"]]), (False, [["six"]])],
    "Q037": [(True, [["shall"], ["summon"], ["each house"]])],
    "Q038": [(True, [["thinks fit"]]), (True, [["six month"]])],
    "Q039": [(True, [["legislative assembly"]])],
    "Q040": [(True, [["clause (2)"], ["may"], ["subject to"]]),
             (True, [["clause (1)"], ["shall"], ["each house"]])],
    "Q041": [(True, [["twice"]]),
             (True, [["six month"]])],
    "Q042": [(True, [["prorogue"], ["house or houses"]]),
             (True, [["prorogue"], ["either house"]])],
}
PROHIBITED = {
    "Q033": ["article 394", "did not contain", "no clause (2)", "single provision",
             "house or each house"],
    "Q034": ["house or each house"],
    "Q035": ["dissolve the legislature", "house or each house"],
    "Q036": ["clause (2) placed", "both in clause (2)", "house or each house"],
    "Q037": ["may summon the house or each"],
    "Q038": ["twice a year", "twice every year required"],
    "Q039": ["dissolve the legislature"],
    "Q040": [],
    "Q041": ["replacement also requires twice", "substituted text also requires twice",
             "still requires the house to meet twice", "replacement retains the twice"],
    "Q042": [],
}
CITATION_RE = re.compile(r"\[(chunk-[0-9a-f]+|temporal-[0-9a-f]+)\]")


def norm(text: str) -> str:
    text = (text or "").casefold()
    # Strip quote characters entirely so prohibited patterns cannot be
    # evaded by quoted wording ("may" summon ...), and normalize
    # clause locators such as "174(1)" / "clause(1)".
    for a in ("“", "”", "‘", "’", '"', "'"):
        text = text.replace(a, "")
    for a, b in (("—", "-"), ("–", "-")):
        text = text.replace(a, b)
    text = re.sub(r"\(", " (", text)
    text = re.sub(r"clause\s+\(", "clause (", text)
    return re.sub(r"\s+", " ", text)


def fact_results(qid: str, answer: str):
    text = norm(answer)
    results = []
    for era, groups in FACTS[qid]:
        ok = all(any(alt in text for alt in group) for group in groups)
        results.append({"era_critical": era, "matched": ok})
    prohibited = [p for p in PROHIBITED.get(qid, []) if norm(p) in text]
    return results, prohibited


def load_jsonl(path: Path):
    if not path.exists():
        return {}
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            out[row["question_id"]] = row
    return out


def static_gold_chunks(snippets):
    """Static-index chunks containing any gold evidence snippet (normalized)."""
    index_path = ROOT / "processed" / "static_rag" / "index.sqlite3"
    gold = {}
    wanted = [norm(s) for s in snippets if len(s) >= 20]
    with closing(sqlite3.connect(index_path)) as conn:
        rows = conn.execute("SELECT chunk_id, chunk_text, metadata_json FROM chunks").fetchall()
    for chunk_id, text, meta in rows:
        ntext = norm(text)
        if any(w in ntext for w in wanted):
            gold[chunk_id] = json.loads(meta)
    return gold


def wilson(k: int, n: int):
    if not n:
        return None
    z = 1.959963984540054
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return [round(max(0.0, center - half), 3), round(min(1.0, center + half), 3)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-dir", type=Path,
                        default=ROOT / "results" / "evaluation" / "held_out_final_evaluation")
    parser.add_argument("--output-dir", type=Path,
                        default=ROOT / "results" / "evaluation" / "held_out_final_evaluation")
    args = parser.parse_args()
    bench = json.loads((ROOT / "benchmark" / "held_out_article174_questions.json").read_text(encoding="utf-8"))
    questions = {q["question_id"]: q for q in bench["questions"]}
    runs = {s: load_jsonl(args.runs_dir / f"system_{s.lower()}_runs.jsonl") for s in "ABC"}
    corpus = load_temporal_corpus()
    by_version = {r["version_id"]: r for r in corpus.records}

    per_question = []
    for qid in sorted(questions):
        q = questions[qid]
        gold_versions = sorted({g["version_id"] for g in q["gold_evidence"]})
        snippets = [g["evidence_text"] for g in q["gold_evidence"]]
        b_gold = static_gold_chunks(snippets)
        systems = {}
        for system in "ABC":
            record = runs[system].get(qid)
            entry = {"run_present": record is not None}
            if record is None:
                systems[system] = entry
                continue
            answer = record.get("raw_answer") or ""
            entry["run_status"] = record.get("run_status")
            entry["model_name"] = record.get("model_name") or record.get("generation_model")
            entry["answer"] = answer
            facts, prohibited = fact_results(qid, answer)
            era_ok = all(f["matched"] for f in facts if f["era_critical"])
            entry["facts"] = facts
            entry["prohibited_patterns"] = prohibited
            entry["answer_correct"] = bool(facts) and all(f["matched"] for f in facts) and not prohibited
            entry["temporal_valid"] = bool(era_ok and not prohibited)
            entry["answered"] = record.get("run_status") == "succeeded" and bool(answer.strip())
            # retrieved chunks
            retrieved = []
            if system == "B":
                retrieved = record.get("retrieved_chunks") or record.get("context_chunks") or []
            elif system == "C":
                retrieved = record.get("retrieved_chunks") or []
            entry["retrieved_chunk_ids"] = [c.get("chunk_id") for c in retrieved]
            entry["selected_version_ids"] = record.get("selected_version_ids") if system == "C" else None
            # citations
            cited = CITATION_RE.findall(answer)
            entry["cited_chunk_ids"] = cited
            verdicts = []
            retrieved_by_id = {c.get("chunk_id"): c for c in retrieved}
            for cid in cited:
                chunk = retrieved_by_id.get(cid)
                if chunk is None:
                    verdicts.append({"chunk_id": cid, "correct": False, "reason": "not_in_retrieved_set"})
                elif system == "C":
                    ok = chunk.get("version_id") in gold_versions
                    verdicts.append({"chunk_id": cid, "correct": ok,
                                     "reason": "gold_version" if ok else "wrong_or_ineligible_version"})
                elif system == "B":
                    ntext = norm(chunk.get("chunk_text") or "")
                    ok = any(norm(s) in ntext for s in snippets if len(s) >= 20)
                    verdicts.append({"chunk_id": cid, "correct": ok,
                                     "reason": "contains_gold_snippet" if ok else "no_gold_snippet"})
                else:
                    verdicts.append({"chunk_id": cid, "correct": False, "reason": "base_llm_has_no_retrieval"})
            entry["citation_verdicts"] = verdicts
            entry["citations_evaluated"] = len(verdicts)
            entry["citations_correct"] = sum(1 for v in verdicts if v["correct"])
            # retrieval recall
            if system == "B":
                gold_ids = set(b_gold)
                got = entry["retrieved_chunk_ids"]
                entry["gold_chunk_ids"] = sorted(gold_ids)
                for k in (1, 5, 10):
                    entry[f"recall@{k}"] = (sum(1 for c in got[:k] if c in gold_ids) / len(gold_ids)) if gold_ids else None
            elif system == "C":
                idx = TemporalArticleIndex(
                    [r for r in corpus.select(q["reference_date"], article_numbers=["174"])],
                    q["reference_date"])
                gold_ids = {c["chunk_id"] for c in idx.chunks if c["version_id"] in gold_versions}
                got = entry["retrieved_chunk_ids"]
                entry["gold_chunk_ids"] = sorted(gold_ids)
                for k in (1, 5, 10):
                    entry[f"recall@{k}"] = (sum(1 for c in got[:k] if c in gold_ids) / len(gold_ids)) if gold_ids else None
            else:
                entry["gold_chunk_ids"] = []
            entry["unsupported_claim"] = bool(
                prohibited or (entry["answered"] and facts and not any(f["matched"] for f in facts))
                or any(not v["correct"] for v in verdicts))
            systems[system] = entry
        per_question.append({"question_id": qid, "reference_date": q["reference_date"],
                             "expected_version_ids": gold_versions,
                             "gold_evidence_texts": snippets, "systems": systems})

    def agg(system, predicate, denominator_pred=None):
        vals = [r["systems"][system] for r in per_question
                if r["systems"][system].get("run_present")
                and (denominator_pred is None or denominator_pred(r))]
        k = sum(1 for v in vals if predicate(v))
        return {"numerator": k, "denominator": len(vals),
                "rate": (k / len(vals) if vals else None), "wilson95": wilson(k, len(vals)),
                "question_ids": [r["question_id"] for r in per_question
                                 if r["systems"][system].get("run_present")
                                 and (denominator_pred is None or denominator_pred(r))
                                 and predicate(r["systems"][system])]}

    table1 = {}
    for system in "ABC":
        cit = [r["systems"][system] for r in per_question]
        cit_eval = sum(v.get("citations_evaluated", 0) for v in cit)
        cit_ok = sum(v.get("citations_correct", 0) for v in cit)
        table1[system] = {
            "temporal_validity": agg(system, lambda v: bool(v.get("temporal_valid"))),
            "answer_correctness": agg(system, lambda v: bool(v.get("answer_correct"))),
            "citation_correctness_citation_level": {
                "numerator": cit_ok, "denominator": cit_eval,
                "rate": (cit_ok / cit_eval if cit_eval else None), "wilson95": wilson(cit_ok, cit_eval)},
            "retrieval_recall@5": agg(system, lambda v: (v.get("recall@5") or 0) > 0,
                                      lambda r: r["systems"][system].get("recall@5") is not None),
            "retrieval_recall@1": agg(system, lambda v: (v.get("recall@1") or 0) > 0,
                                      lambda r: r["systems"][system].get("recall@1") is not None),
            "unsupported_claim_rate": agg(system, lambda v: bool(v.get("unsupported_claim")),
                                          lambda r: bool(r["systems"][system].get("answered"))),
            "correct_abstention": {"numerator": None, "denominator": 0, "rate": None,
                                   "wilson95": None,
                                   "note": "unavailable: no held-out question requires abstention"},
            "answered": agg(system, lambda v: bool(v.get("answered"))),
        }

    # TABLE II multi-label errors
    def classify(row, system):
        v = row["systems"][system]
        labels = []
        if not v.get("run_present"):
            return ["generation_unavailable"]
        gold_versions = row["expected_version_ids"]
        if system == "C":
            selected = set(v.get("selected_version_ids") or [])
            # compare questions: substituted version must be selected; original
            # is not eligible at later dates by design (not a retrieval error here)
            if v.get("selected_version_ids") is not None and not (set(gold_versions) & selected):
                labels.append("wrong_version_retrieval")
        if system == "B" and v.get("retrieved_chunk_ids"):
            top = v["retrieved_chunk_ids"][0]
            gold_ids = set(v.get("gold_chunk_ids") or [])
            if gold_ids and top not in gold_ids:
                labels.append("wrong_version_retrieval")
        # missing amendment/version in corpus (anywhere, regardless of date)
        if system == "B":
            if not v.get("gold_chunk_ids"):
                labels.append("missing_amendment_in_corpus")
        elif system == "C":
            if any(gv not in by_version for gv in gold_versions):
                labels.append("missing_amendment_in_corpus")
        if not v.get("temporal_valid") and v.get("answered"):
            labels.append("incorrect_effective_date")
        if system in "BC" and v.get("recall@5") == 0:
            labels.append("retrieval_failure")
        if v.get("unsupported_claim"):
            labels.append("unsupported_generation")
        if system in "BC" and v.get("answered") and (not v.get("cited_chunk_ids")
                                                     or any(not c["correct"] for c in v.get("citation_verdicts", []))):
            labels.append("citation_failure")
        if v.get("answered") and system == "A":
            labels.append("overconfident_answer_with_unverified_version")
        elif v.get("answered") and system == "B" and v.get("recall@5") == 0:
            labels.append("overconfident_answer_with_unverified_version")
        return labels

    error_rows = []
    for row in per_question:
        for system in "ABC":
            labs = classify(row, system)
            if labs:
                v = row["systems"][system]
                error_rows.append({
                    "question_id": row["question_id"], "system": system,
                    "expected_version_ids": row["expected_version_ids"],
                    "selected_version_ids": v.get("selected_version_ids"),
                    "retrieved_chunk_ids": v.get("retrieved_chunk_ids"),
                    "error_categories": labs,
                    "explanation": ("labels per score_held_out_final.classify definitions; "
                                    "see REPORT for retrieval/at-date eligibility notes")})
    table2_counts = {}
    for system in "ABC":
        counts = {}
        uniq = set()
        for r in error_rows:
            if r["system"] == system:
                uniq.add(r["question_id"])
                for lab in r["error_categories"]:
                    counts[lab] = counts.get(lab, 0) + 1
        table2_counts[system] = {"category_counts": counts, "unique_questions_with_errors": sorted(uniq)}

    report = {
        "report_type": "held-out A/B/C final experiment (local gemma3:4b via Ollama)",
        "generator": {"model": "gemma3:4b", "runtime": "Ollama local server 127.0.0.1:11434",
                      "temperature": 0.0, "seed": 42, "num_predict": 512,
                      "context": "A none; B static top5 + 4000-token whole-block budget; C verified temporal top5"},
        "table1": table1, "table2_counts": table2_counts,
        "per_question": per_question, "error_rows": error_rows,
        "limitations": [
            "Gold circularity: expected versions/texts derive from the same canonical records System C retrieves from.",
            "n=10, single Article (174); Wilson intervals descriptive; no significance claimed.",
            "Correct abstention unavailable (no abstention-required held-out questions).",
            "System A citation/recall metrics unavailable by design (no retrieval).",
            "Compare questions (Q040-Q042): C cannot retrieve the original version at post-1951 dates by temporal design.",
        ],
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "scored_results.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    with (args.output_dir / "table1.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["system", "metric", "numerator", "denominator", "rate", "wilson95"])
        for system, metrics in table1.items():
            for name, vals in metrics.items():
                if isinstance(vals, dict) and "numerator" in vals:
                    w.writerow([system, name, vals.get("numerator"), vals.get("denominator"),
                                vals.get("rate"), vals.get("wilson95")])
    with (args.output_dir / "table2.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["question_id", "system", "error_categories", "expected_version_ids", "selected_version_ids"])
        for r in error_rows:
            w.writerow([r["question_id"], r["system"], ";".join(r["error_categories"]),
                        ";".join(r["expected_version_ids"]), ";".join(r["selected_version_ids"] or [])])
    print(json.dumps({"table1": table1, "table2_counts": table2_counts}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
