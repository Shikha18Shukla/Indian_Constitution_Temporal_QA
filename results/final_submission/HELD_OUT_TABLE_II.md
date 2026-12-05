# Table II — Error counts by category and system (held-out Q033–Q042, local gemma3:4b)

Multi-label classification: one question can carry several labels; both
category counts and unique-question counts are reported so totals are not
misleading. Correct abstentions are never labelled errors (no held-out
question requires abstention). Machine-readable:
`results/evaluation/held_out_final_evaluation/table2.csv` + `scored_results.json` (`error_rows`).

| Error category | A: Base LLM | B: Static RAG | C: Temporal RAG |
|---|---:|---:|---:|
| 1. Wrong-version retrieval | n/a (no retrieval) | 0 | 0 |
| 2. Missing amendment/version in corpus | n/a (no corpus) | 3 (Q033, Q035, Q036) | 0 |
| 3. Answered but temporally invalid (source label: incorrect effective date) / temporal validity complement | 8 | 7 | 6 |
| 4. Retrieval failure (recall@5 = 0, scorable) | n/a | 0 | 0 |
| 5. Unsupported generation | 7 | 6 | 3 |
| 6. Citation failure | n/a (no citations) | 7 | 0 |
| 7. Overconfident answer with unverified basis | 10 (by design: no evidence state) | 0 | 0 |
| **Unique questions with ≥1 error** | **10/10** | **8/10** | **6/10** |

Per-question labels (A / B / C):
Q033: A{3,5,7} B{2,3,5,6} C{3,5} · Q034: A{3,5,7} B{3,5} C{3,5} ·
Q035: A{7} B{2,5,6} C{—} · Q036: A{3,7} B{2,6} C{—} ·
Q037: A{3,5,7} B{6} C{—} · Q038: A{3,5,7} B{—} C{3} ·
Q039: A{7} B{—} C{—} · Q040: A{3,5,7} B{3,5,6} C{3,5} ·
Q041: A{3,5,7} B{3,6} C{3} · Q042: A{3,5,7} B{3,6} C{3}
(category numbers as in the table rows above).

Reading guide:
- Category 3 is scored when temporal validity fails while answering
  (wrong-era assertion or missing era-critical fact) — it overlaps
  correctness failures by construction and is not additive with them.
- B's category‑2 errors are genuine corpus absences: the static index
  contains no chunk with the pre‑1951 original wording for Q033/Q035/Q036.
- C's remaining errors are generation errors on correctly retrieved,
  correctly cited evidence (e.g. Q033 "Article 394" misattribution;
  Q038 wrong second qualification; Q040–Q042 compare questions whose
  original-version facts are not eligible evidence at post‑1951 dates).
- A's category‑7 count is structural (base LLM always answers without
  verified evidence), reported for completeness, not as a retrieval defect.
