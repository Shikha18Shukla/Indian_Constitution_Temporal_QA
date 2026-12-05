# Table I — Main comparison on the held-out benchmark (final local-model experiment)

Systems: **A** base LLM (no retrieval), **B** static RAG (frozen index, no date filter),
**C** temporal RAG (verified-only date filter before retrieval).
Generator for all three: **gemma3:4b via local Ollama** (temperature 0, seed 42,
512 output tokens). Questions: held-out Q033–Q042 (n=10), identical wording/dates.
Machine-readable: `results/evaluation/held_out_final_evaluation/table1.csv` +
`scored_results.json`. Raw generations: `system_a/b/c_runs.jsonl` (same directory).

| Metric (denominator) | A: Base LLM | B: Static RAG | C: Temporal RAG |
|---|---:|---:|---:|
| Temporal validity accuracy (n=10) | 2/10 (20.0%) [95% CI 5.7–51.0] | 3/10 (30.0%) [95% CI 10.8–60.3] | 4/10 (40.0%) [95% CI 16.8–68.7] |
| Answer correctness (n=10) | 2/10 (20.0%) | 3/10 (30.0%) | 4/10 (40.0%) |
| Citation correctness (citation-level) | n/a (0/0 — no retrieval/citations by design) | 4/6 (66.7%) | 23/23 (100%) |
| Retrieval recall@5 (any gold chunk) | n/a (no retrieval) | 7/7 scorable (100%); 3 unscorable* | 10/10 (100%) |
| Mean chunk recall@5 (scorable) | n/a | 0.833 (n=7) | 1.000 (n=10) |
| Mean chunk recall@1 (scorable) | n/a | 0.476 (n=7) | 1.000 (n=10) |
| Unsupported-claim rate (answered n=10) | 7/10 (70.0%) | 6/10 (60.0%) | 3/10 (30.0%) |
| Correct abstention | unavailable (0/0) | unavailable (0/0) | unavailable (0/0) |
| Answered (coverage) | 10/10 | 10/10 | 10/10 |

\* B gold chunks are static-index chunks containing a gold evidence snippet.
For Q033/Q035/Q036 no static chunk contains the original-version snippet
(the pre‑1951 text is absent from the static corpus) — counted as
missing‑amendment errors in Table II, excluded from B recall denominators.

Scoring rules (fixed in `evaluation/score_held_out_final.py` before scoring):
correctness/temporal validity require all key‑fact patterns (derived from the
benchmark's `expected_key_facts`) and no prohibited wrong‑era assertion
(derived from `evaluation_criteria`); citations scored per citation against
retrieved chunks + gold version/snippet support; retrieval success is never
counted as answer correctness. Wilson intervals are descriptive (n=10,
single Article) — overlapping intervals, **no significance claimed**.
Correct abstention is unavailable because no held‑out question requires
abstention. Gold circularity: expected versions/texts derive from the same
canonical records System C retrieves from (see REPORT.md).
