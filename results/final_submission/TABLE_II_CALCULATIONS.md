# Table II - Worked Calculations

All values are computed from `TABLE_II_QUESTION_LEVEL_ANNOTATIONS.csv` by `scripts/reproduce_table_ii.py`. Formula: `ErrorRate(s,k) = C(s,k) / N(s,k) x 100`, where `N(s,k)` excludes NA and NR.

---

## A. Primary Benchmark: Q033-Q042 (10 questions per system)

### E1 Wrong-version retrieval

- A: C=NA, N=NA. Substitution: not applicable (no retrieval pipeline). Question IDs 1: none; 0: none; NA: Q033-Q042 (10); NR: none.
- B: C=0, N=10. `0/10 x 100 = 0.0%`. 1: none; 0: Q033-Q042 (10); NA: none; NR: none.
- C: C=0, N=10. `0/10 x 100 = 0.0%`. 1: none; 0: Q033-Q042 (10); NA: none; NR: none.
- Evidence: `scored_results.json` error_rows assigns no wrong-version category; selected_version_ids is null for B.

### E2 Missing amendment in corpus

- A: C=0, N=10. `0/10 x 100 = 0.0%`. 1: none; 0: all 10; NA: none; NR: none.
- B: C=3, N=10. `3/10 x 100 = 30.0%`. 1: Q033, Q035, Q036; 0: Q034, Q037, Q038, Q039, Q040, Q041, Q042 (7); NA: none; NR: none.
- C: C=0, N=10. `0/10 x 100 = 0.0%`. 1: none; 0: all 10; NA: none; NR: none.
- Evidence: error_rows missing_amendment_in_corpus (B: Q033, Q035, Q036); gold_chunk_ids empty for the same B pairs.

### E3 Answered but temporally invalid

*Source annotation label: `incorrect_effective_date`. This is an outcome-level classification (answered and not temporally valid), not an independently verified causal diagnosis of an incorrect commencement date.*

- A: C=8, N=10. `8/10 x 100 = 80.0%`. 1: Q033, Q034, Q036, Q037, Q038, Q040, Q041, Q042; 0: Q035, Q039.
- B: C=7, N=10. `7/10 x 100 = 70.0%`. 1: Q033, Q034, Q036, Q037, Q040, Q041, Q042; 0: Q035, Q038, Q039.
- C: C=6, N=10. `6/10 x 100 = 60.0%`. 1: Q033, Q034, Q038, Q040, Q041, Q042; 0: Q035, Q036, Q037, Q039.
- Evidence: error_rows `incorrect_effective_date`; identity with Table I: E3 = 10 - temporal validity (A 8 = 10-2, B 7 = 10-3, C 6 = 10-4).

### E4 Retrieval failure (rebuilt from retrieved x gold chunk IDs)

- A: NA (no retrieval). Retrieval overlap not defined.
- B: C=0, N=7. `0/7 x 100 = 0.0%`. 1: none; 0: Q034, Q037, Q038, Q039, Q040, Q041, Q042 (gold chunk retrieved); NR: Q033, Q035, Q036 (no gold chunk in corpus).
- C: C=0, N=10. `0/10 x 100 = 0.0%`. 1: none; 0: all 10 (gold chunk retrieved in every run).
- Evidence: `retrieved_chunk_ids` vs `gold_chunk_ids` in `scored_results.json` per_question.

### E5 Unsupported generation

- A: C=7, N=10. `7/10 x 100 = 70.0%`. 1: Q033, Q034, Q037, Q038, Q040, Q041, Q042; 0: Q035, Q036, Q039.
- B: C=6, N=10. `6/10 x 100 = 60.0%`. 1: Q033, Q034, Q035, Q036, Q037, Q040; 0: Q038, Q039, Q041, Q042.
- C: C=3, N=10. `3/10 x 100 = 30.0%`. 1: Q033, Q034, Q040; 0: Q035, Q036, Q037, Q038, Q039, Q041, Q042.
- Evidence: error_rows unsupported_generation; per_question unsupported_claim.

### E6 Citation failure

**Operational definition (source: `evaluation/score_held_out_final.py`, classify()):** for systems B and C, `citation_failure = answered AND (no cited_chunk_ids OR any citation verdict incorrect)`. The source records contain no explicit per-question "citation_required" field; the classifier applies the requirement to every answered B/C question. All 10 System B questions were answered, so the applicable denominator is 10.

**System B, per question (source: `scored_results.json`, per_question[Qxxx].systems.B):**

| Question | Answered | Citation produced | Citation required (per classifier) | Verdict | Classification |
|---|---|---|---|---|---|
| Q033 | yes | 1 | yes | 0/1 correct | incorrect citation |
| Q034 | yes | 1 | yes | 1/1 correct | no failure |
| Q035 | yes | 1 | yes | 0/1 correct | incorrect citation |
| Q036 | yes | 0 | yes | none evaluated | missing required citation |
| Q037 | yes | 0 | yes | none evaluated | missing required citation |
| Q038 | yes | 2 | yes | 2/2 correct | no failure |
| Q039 | yes | 1 | yes | 1/1 correct | no failure |
| Q040 | yes | 0 | yes | none evaluated | missing required citation |
| Q041 | yes | 0 | yes | none evaluated | missing required citation |
| Q042 | yes | 0 | yes | none evaluated | missing required citation |

Category separation: incorrect citation = 2 (Q033, Q035); missing required citation = 5 (Q036, Q037, Q040, Q041, Q042); no citation required / not applicable = 0 for B.

**Calculations:**
- Definition D1 (scorer operational, citation adequacy): `C=7, N=10`; `7/10 x 100 = 70.0%`. 1: Q033, Q035, Q036, Q037, Q040, Q041, Q042; 0: Q034, Q038, Q039.
- Definition D2 (strict: produced citation that is incorrect): `C=2, N=10`; `2/10 x 100 = 20.0%`. Restricted to the 5 questions that produced a citation: `2/5 x 100 = 40.0%`.

**Reconciliation of 7/10 with "only Q033 and Q035 produced incorrect citations":** both are true under different definitions. Only 2 of the 7 failures are incorrect citations; the other 5 are answered questions with no citation at all. 7 = 2 + 5, reproduced by the script.

- A: NA. `citations_evaluated = 0` on all 10 runs; no citation mechanism by design (classifier citation rule applies only to B and C).
- C: C=0, N=10. `0/10 x 100 = 0.0%`. All 10 runs produced citations and every verdict was correct.

### E7 Overconfident answer with unverified version

- A: C=10, N=10. `10/10 x 100 = 100.0%`. 1: all 10; 0: none.
- B: C=0, N=10. `0/10 x 100 = 0.0%`. 1: none; 0: all 10.
- C: C=0, N=10. `0/10 x 100 = 0.0%`. 1: none; 0: all 10.
- Evidence: error_rows overconfident_answer_with_unverified_version. Note Q035/A and Q039/A have answer_correct=true yet carry this label; it reflects absence of eligible retrieval support, and must be interpreted with the design-constraint cause CA.

### Unique questions and overlap (set union, not summed counts)

- A: {Q033...Q042} = 10. Overlap: exactly 1 = 2 (Q035, Q039); exactly 2 = 1 (Q036); 3+ = 7.
- B: {Q033, Q034, Q035, Q036, Q037, Q040, Q041, Q042} = 8. Overlap: 1 = 0; 2 = 3 (Q034, Q041, Q042); 3+ = 5.
- C: {Q033, Q034, Q038, Q040, Q041, Q042} = 6. Overlap: 1 = 3 (Q038, Q041, Q042); 2 = 3 (Q033, Q034, Q040); 3+ = 0.

---

## B. Supplementary Benchmark: E01-E24 (24 questions per configuration)

Only E3 and E4 are recorded in `error_analysis.json`; all other categories are NR for every configuration.

### Supplementary E17 date-nugget records (Stage 3 source category `incorrect_effective_date`)

*This is a genuine commencement-date diagnostic for E17, the only date-nugget question. It is distinct from the primary E3 outcome-level classification and is never combined with it.*

- A: `1/24 x 100 = 4.2%` - 1: E17.
- B: `1/24 x 100 = 4.2%` - 1: E17.
- C-baseline: `1/24 x 100 = 4.2%` - 1: E17.
- C-structured: `1/24 x 100 = 4.2%` - 1: E17.
- C-full: `1/24 x 100 = 4.2%` - 1: E17.
- E17 is the only date-nugget question; the other 23 are not date-assessable (not "correct").

### E4 Retrieval failure

- A: `0/24 x 100 = 0.0%`.
- B: `8/24 x 100 = 33.3%` - E03, E04, E07, E09, E10, E13, E20, E21.
- C-baseline: `2/24 x 100 = 8.3%` - E16, E21.
- C-structured: `10/24 x 100 = 41.7%` - E02, E03, E04, E07, E09, E10, E12, E13, E16, E21.
- C-full: `10/24 x 100 = 41.7%` - same 10 questions.

### Unique questions per configuration

- A: 1 (E17). B: 9 (E17 + 8 retrieval failures). C-baseline: 3 (E16, E17, E21). C-structured: 11. C-full: 11.

---

## C. Error-Record Reconciliation (35 entries)

The 35 `error_analysis.json` entries are 35 unique (question, configuration, category) records, not 35 unique questions:

- 5 incorrect_effective_date records = E17 x {A, B, C-baseline, C-structured, C-full}.
- 30 retrieval_failure records = A 0 + B 8 + C-baseline 2 + C-structured 10 + C-full 10.
- Unique questions = 12: E02, E03, E04, E07, E09, E10, E12, E13, E16, E17, E20, E21.
- No duplicate (question, configuration, category) records exist.

The 1/24 per configuration for the E17 date-nugget records is reproducible: E17 appears once in each configuration, over 24 questions.

---

## D. Rounding

Rates are reported to one decimal place; fractions are the primary representation. No rounding changes any numerator or denominator.
