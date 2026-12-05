# Table II - Error Counts by Category and System: Evidence Audit

**Date:** 2026-12-05
**Verdict:** Publication-ready with qualifications (see Section 7).

This audit supersedes earlier Table II drafts that mixed benchmarks. It reports two benchmarks that are never merged:

- **A. Q033-Q042 (primary):** held-out Article 174 comparison, 10 questions x 3 systems = 30 pairs.
- **B. E01-E24 (supplementary):** Stage 3 diagnostic, 24 questions x 5 configurations = 120 question-config pairs.

All counts below trace to `TABLE_II_QUESTION_LEVEL_ANNOTATIONS.csv` (150 rows) and are reproduced by `scripts/reproduce_table_ii.py` (31/31 validation checks PASS).

---

## 1. Primary Q033-Q042 Table

**Sources:** `results/evaluation/held_out_final_evaluation/scored_results.json` (per_question, error_rows, table2_counts, limitations) and `table2.csv`.

The 10 question IDs are Q033-Q042 and all 30 question-system pairs have runs (`run_present=true`). `table2.csv` lists only the 24 pairs that have at least one error; the 6 remaining pairs are discussed in Section 4.

| Category | A: Base LLM | B: Static RAG | C: Temporal RAG |
|---|---|---|---|
| E1 Wrong-version retrieval | NA (no retrieval) | 0/10 | 0/10 |
| E2 Missing amendment in corpus | 0/10 | **3/10** - Q033, Q035, Q036 | 0/10 |
| E3 Answered but temporally invalid | **8/10** - Q033, Q034, Q036, Q037, Q038, Q040, Q041, Q042 | **7/10** - Q033, Q034, Q036, Q037, Q040, Q041, Q042 | **6/10** - Q033, Q034, Q038, Q040, Q041, Q042 |
| E4 Retrieval failure | NA (no retrieval) | 0/7 (3 NR: Q033, Q035, Q036) | 0/10 |
| E5 Unsupported generation | **7/10** - Q033, Q034, Q037, Q038, Q040, Q041, Q042 | **6/10** - Q033, Q034, Q035, Q036, Q037, Q040 | **3/10** - Q033, Q034, Q040 |
| E6 Citation failure | NA (no citation mechanism) | **7/10** - Q033, Q035, Q036, Q037, Q040, Q041, Q042 | 0/10 |
| E7 Overconfident answer, unverified version | **10/10** - all questions | 0/10 | 0/10 |

Unique questions with at least one error: **A = 10, B = 8, C = 6.**

**E3 note.** E3 is displayed as *answered but temporally invalid* (source annotation label `incorrect_effective_date`). It is an outcome-level classification derived from temporal validity (E3 = answered and not temporally valid; A 8 = 10-2, B 7 = 10-3, C 6 = 10-4), not an independently verified causal diagnosis of an incorrect commencement date. The E17 date-nugget finding in the supplementary E01-E24 set remains a separate diagnostic and is not conflated with primary E3.
Overlap (A): 2 questions with 1 category, 1 with 2, 7 with 3+. (B): 0 / 3 / 5. (C): 3 / 3 / 0. Category counts are not summed into a "total errors" figure.

### E4 reconstruction (retrieval failure)

Retrieval failure is rebuilt per question from `retrieved_chunk_ids` intersected with `gold_chunk_ids`, not inferred from accuracy:

- **C:** all 10 runs retrieved the gold chunk (1 retrieved, 1 gold, overlap 1) -> 0/10.
- **B:** 5 chunks retrieved for every question; for the 7 questions with gold chunks (Q034, Q037-Q042) the intersection is non-empty -> 0/7. Q033, Q035, Q036 have no gold chunk in the corpus (the same pairs annotated missing_amendment_in_corpus), so retrieval failure is **NR**, not zero.
- **A:** no retrieval pipeline -> NA.

---

## 2. Citation-Failure Contradiction Resolved

Three sources were compared:

| Source | Benchmark | Citation finding |
|---|---|---|
| `table2.csv` / `scored_results.json` | Q033-Q042 | Explicit per-pair annotations (see below) |
| `scorer_independent_audit.json` | E01-E24 (Stage 3, C-baseline) | citation_correctness 0/0 - "0 citations evaluated out of 0 cited claims" |
| `question_level_audit.json` | E01-E24 | citations_evaluated = 0 for all scorable questions |

**Why the Stage 4 zero denominator does not apply to Q033-Q042:** it is computed on the E01-E24 Stage 3 runs. Q033-Q042 is a different benchmark with its own per-question citation data (`citation_verdicts`, `citations_evaluated`, `citations_correct` in `scored_results.json`). The Stage 4 0/0 finding is therefore used only for the E01-E24 citation row (NR), never as the denominator for Q033-Q042.

**Q033-Q042 citation counts, with evidence:**

- **A:** NA. `citations_evaluated` = 0 on all 10 runs; the held-out limitations state "System A citation/recall metrics unavailable by design (no retrieval)". This is not-applicable, not zero.
- **B:** 7/10 - Q033, Q035, Q036, Q037, Q040, Q041, Q042.
  - Operational definition (`evaluation/score_held_out_final.py` classify()): citation_failure = answered AND (no citation OR any citation verdict incorrect). No explicit per-question citation_required field exists; applied to all answered B/C questions (all 10 B questions answered -> denominator 10).
  - Composition: 2 incorrect citations (Q033: 1 produced, 0 correct; Q035: 1 produced, 0 correct) + 5 missing citations (Q036, Q037, Q040, Q041, Q042: answered but no citation produced; raw answers contain no [chunk-xxxx] markers).
  - Alternative strict definition (incorrect citation only): 2/10, or 2/5 among questions that produced a citation. The 7/10 and "only Q033 and Q035 produced incorrect citations" are both correct under their respective definitions: 7 = 2 + 5.
- **C:** 0/10. All 10 runs produced citations (1 to 5 each) and every evaluated citation was correct; no pair was annotated citation_failure.

No pair is described as both explicitly annotated and NR: A is NA by design, B is explicitly annotated, C is explicitly assessed negative.

---

## 3. C Configuration Separation (E01-E24)

The five Stage 3 configurations are reported separately; they are never aggregated into one "System C" count.

| Configuration | Incorrect effective date (E17 date nugget; distinct from primary E3) | Retrieval failure |
|---|---|---|
| A | 1/24 | 0/24 |
| B | 1/24 | 8/24 - E03, E04, E07, E09, E10, E13, E20, E21 |
| C-baseline | 1/24 | 2/24 - E16, E21 |
| C-structured | 1/24 | 10/24 - E02, E03, E04, E07, E09, E10, E12, E13, E16, E21 |
| C-full | 1/24 | 10/24 - same 10 questions |

**E17 evidence:** E17 ("commencement") is the only question with a date nugget in E01-E24 (`root_cause_summary.json`: effective_date_correctness 0/1; per-question highlight effective_date=False). It carries incorrect_effective_date in every configuration. No other question had an applicable date nugget, so their date handling is **not assessable** - absence of a date nugget is not a correct date answer, and the 1/24 fraction counts E17 once per configuration, not 24 assessable date cases.

---

## 4. The 24/30 Statement and Definitions

`table2.csv` has 24 rows because it is an error listing: only pairs with at least one error appear. The six pairs absent from it are:

| Pair | answer_correct | temporal_valid | unsupported_claim | citations |
|---|---|---|---|---|
| Q035/C | true | true | false | 2/2 correct |
| Q036/C | true | true | false | 1/1 correct |
| Q037/C | true | true | false | 1/1 correct |
| Q038/B | true | true | false | 2/2 correct |
| Q039/B | true | true | false | 1/1 correct |
| Q039/C | true | true | false | 2/2 correct |

They are present in `scored_results.json` per_question with positive quality fields and no assigned category, so they are **assessed negative on all categories**, not merely unannotated. (Calling them "clean" is only justified by these fields, which is why they are listed.)

Definitions used throughout:

- **Assessed positive (1):** the pair's annotation record assigns the error category.
- **Assessed negative (0):** the pair has a run and an annotation record, and the category is not assigned (for E4, retrieval overlap with gold is non-empty).
- **NR (not reliable):** the records cannot determine the category (no gold evidence, no citation evaluated, no per-question adjudication).
- **NA (not applicable):** the category cannot apply to the system (no retrieval pipeline, no citation mechanism).

---

## 5. Stage 3/4 Failure Explanations Kept Separate

`root_cause_summary.json` documents three distinct causes. They are preserved separately and none is presented as the sole explanation of 0% answer correctness:

- **CA - Gold benchmark/nugget design constraint (confirmed, high):** gold nuggets are written against verified in-force version text; the eligibility filter correctly excludes pre-amendment/omitted/not-in-force versions; generated answers do not match nugget patterns.
- **CB - Answer generation failure (confirmed, high):** even where recall@5 = 1.0 (8 questions), the model (gemma3:4b, temp 0) does not reproduce the gold nugget patterns; the retrieved chunks contain the right text.
- **CC - Expected-abstention non-recognition (confirmed, medium):** E22-E24 should have been correct abstentions; the scorer records correct_abstention 0/3 and the generation summary reports them as abstained. This is an abstention-recognition/scoring issue.

Additional suspected causes (D: schedule/historical-date handling; E: citation mapping) remain documented as suspected in the root-cause file. The 0% answer correctness results from the interaction of these causes; it is not described as solely a model-corpus mismatch.

---

## 6. Reproduction and Validation

- `scripts/build_table_ii_annotations.py` regenerates the 150-row annotation CSV from `scored_results.json` and `error_analysis.json` (originals untouched).
- `scripts/reproduce_table_ii.py` reads the saved CSV and computes counts, denominators, rates, NR/NA, positive question IDs, unique error questions (set union) and overlap statistics; it validates 31 expected values and writes `TABLE_II_REPRO_OUTPUT.json`.
- Result: **31/31 checks PASS, 0 FAIL**; no duplicate (benchmark, question, system) keys.

Traceability caveat: arithmetic agreement does not prove a subjective annotation is right. Each positive count in this audit therefore cites the source record (error_rows entry, per_question field, or error_analysis entry) in `TABLE_II_ERROR_COUNTS.json` and in the annotation CSV's `evidence_location` and `justification` columns.

---

## 7. Final Verdict: Publication-ready With Qualifications

**Reasons it is releasable:** every primary count is grounded in per-question evidence; the 6 non-error pairs are confirmed clean by per-question fields; E4 is rebuilt from retrieval overlap rather than accuracy; citation counts are sourced correctly; benchmark and configuration separation is preserved; 31/31 reproduction checks pass.

**Qualifications (remaining NR/NA):**

1. **E4/B NR** for Q033, Q035, Q036 - no gold chunk exists in B's corpus (these are the missing-amendment cases).
2. **E1/A, E4/A, E6/A are NA** - no retrieval or citation mechanism in the base LLM.
3. **E01-E24 supplementary:** E1, E2, E5, E6, E7 are NR in every configuration (no per-question adjudication beyond the two recorded categories).
4. **n = 10** (single article, Q033-Q042); Wilson intervals are descriptive; no significance is claimed. Gold circularity (expected versions derive from the same canonical records C retrieves) is documented in the held-out limitations.
5. **Q040-Q042 comparison questions:** C cannot retrieve the original version at post-1951 dates by temporal design; the scorer labels these incorrect_effective_date rather than wrong-version retrieval.

No annotation was changed to make the table consistent; all values were recomputed from the original records.
