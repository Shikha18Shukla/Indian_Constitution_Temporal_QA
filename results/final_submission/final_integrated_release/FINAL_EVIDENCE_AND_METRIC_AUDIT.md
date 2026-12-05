# Final Evidence and Metric Audit

**Release:** final_integrated_release
**Date:** 2026-12-05
**Scope:** Every metric reported in the final research paper, traced to its authoritative source record.

## 1. Authority and method

The final paper's numbers come from the per-question records of the held-out evaluation (`results/evaluation/held_out_final_evaluation/scored_results.json`), the Stage 3 diagnostic (`error_analysis.json`) and the Stage 4 failure investigation. Aggregate reports were used only after their values were re-counted from the per-question records. No number was copied from a candidate list without verification.

Three benchmark populations are kept separate:

| Population | Questions | Role | Not to be used as |
|---|---|---|---|
| Q033-Q042 | Q033, Q034, Q035, Q036, Q037, Q038, Q039, Q040, Q041, Q042 (10) | Primary held-out comparison (A/B/C) | Not merged with D or E |
| D01-D24 | D01-D24 (24) | Stage 1 development | Not a final benchmark |
| E01-E24 | E01-E24 (24; 21 answerable, 3 expected-abstain) | Stage 3 diagnostic; five configurations | Not the primary comparison |

There is no 58-question benchmark. The three sets are never combined.

## 2. Authoritative source inventory

| Metric / artifact | Authoritative file | Field | Level |
|---|---|---|---|
| Table I values (A/B/C) | `results/evaluation/held_out_final_evaluation/scored_results.json` | `table1` | Per-question aggregate with question-ID lists |
| Table II error rows | same | `error_rows`; `per_question` | Per (question, system) |
| Answer text and citation verdicts | same | `per_question[Q].systems[A/B/C]` | Per question |
| Raw runs | `system_a_runs.jsonl`, `system_b_runs.jsonl`, `system_c_runs.jsonl` | JSONL fields | Per run |
| E01-E24 error records | `results/evaluation/temporal_rag_stage3_final_2026-12-05/error_analysis.json` | `errors` (35 entries) | Per (question, config, category) |
| E01-E24 per-question status | `results/evaluation/temporal_rag_stage4_failure_investigation_2026-12-05/question_level_audit.json` | `questions` | Per question |
| Root causes | `.../root_cause_summary.json` | `root_causes`, `confirmed_causes` | System level |
| Scorer audit (diagnostic) | `.../scorer_independent_audit.json` | key findings | Aggregate |
| Corpus scope | `processed/full_corpus/temporal_corpus_stage2.json` `coverage_note`; `results/evaluation/temporal_rag_stage7_research_audit_2026-12-05/REPORT.md` | text | Inventory |
| Fix 1 verification | `fix1_execution_validation.json` (Stage 5) | 8 checks | Code inspection |
| Table II reproduction | `results/final_submission/TABLE_II_REPRO_OUTPUT.json` | computed + validation | Per-question CSV |

## 3. Table I recalculation

The candidate figures supplied for verification were all confirmed, and additional values were added from the same source:

| Metric | Candidate | Verified from source | Question IDs | Status |
|---|---|---|---|---|
| B temporal validity | 3/10 = 30% | 3/10 | Q035, Q038, Q039 | Confirmed |
| C temporal validity | 4/10 = 40% | 4/10 | Q035, Q036, Q037, Q039 | Confirmed |
| B answer correctness | 3/10 = 30% | 3/10 | Q035, Q038, Q039 | Confirmed |
| C answer correctness | 4/10 = 40% | 4/10 | Q035, Q036, Q037, Q039 | Confirmed |
| C citation correctness | 23/23 = 100% | 23/23 (citation-level) | n/a (citation records) | Confirmed |
| B Recall@5 | 7/7 | 7/7 (denominator 7) | Q034, Q037-Q042 | Confirmed; different denominator from C |
| C Recall@5 | 10/10 | 10/10 (denominator 10) | all | Confirmed |
| B unsupported-claim rate | 6/10 = 60% | 6/10 | Q033, Q034, Q035, Q036, Q037, Q040 | Confirmed |
| C unsupported-claim rate | 3/10 = 30% | 3/10 | Q033, Q034, Q040 | Confirmed |
| A temporal validity | not supplied | 2/10 = 20% | Q035, Q039 | Verified addition |
| A answer correctness | not supplied | 2/10 | Q035, Q039 | Verified addition |
| A unsupported-claim rate | not supplied | 7/10 = 70% | Q033, Q034, Q037, Q038, Q040, Q041, Q042 | Verified addition |
| B citation correctness | not supplied | 4/6 = 66.7% | n/a (citation-level; 6 evaluated) | Verified addition |
| A citation / Recall@5 | not supplied | N/A (0/0) | none | Not applicable by design |
| Correct abstention (all) | not supplied | N/A (denominator 0) | none | No held-out question requires abstention |

**Base LLM gaps were not filled by inference.** A's citation and recall cells are N/A because A has no retrieval or citation mechanism, as stated in the held-out limitations, not because results were missing.

## 4. Consistency check: Table II E3 versus Table I temporal validity

E3 is displayed as **answered but temporally invalid**. Its source annotation label is `incorrect_effective_date`, but the held-out classifier assigns it exactly when a question was answered and was not temporally valid (`evaluation/score_held_out_final.py`, classify()). It is an outcome-level classification derived from temporal validity, not an independently verified causal diagnosis of an incorrect commencement date. All 30 pairs were answered, so:

| System | Table I temporal validity | E3 count | Identity |
|---|---:|---:|---|
| A | 2/10 | 8/10 | 8 = 10 - 2 |
| B | 3/10 | 7/10 | 7 = 10 - 3 |
| C | 4/10 | 6/10 | 6 = 10 - 4 |

**Interpretation.** E3 is the complement of temporal validity, not an independent measurement. Its operational meaning is "answered but temporally invalid", which is broader than a literal commencement-date misinterpretation: it includes wrong-version selection and content mismatch. The genuine date-nugget case is E17 in E01-E24 (`effective_date=False`; 0/1 date correctness), reported separately and never conflated with primary E3. The two tables are consistent because they measure the same underlying assessment from opposite directions. Neither is forced to match the other; the identity is a property of the scoring rule and is disclosed in the paper. No numerator, denominator or annotation was changed by the E3 renaming.

## 5. Recall@5 denominator disclosure

- B: 7 questions have a gold chunk in the corpus; 3 (Q033, Q035, Q036) do not. B retrieved at least one gold chunk for 7/7.
- C: 10 questions have a gold chunk; C retrieved at least one for 10/10.
- The percentages (both 100%) are not a fair direct comparison: the denominators and the eligible sets differ. The paper states this explicitly and reports absolute counts alongside.

## 6. Metric formula audit

| Formula | Numerator source | Denominator source | Worked example agrees with Table I/II |
|---|---|---|---|
| Answer accuracy | `answer_correct` per question | 10 answered scorable | C 4/10 = 40% |
| Temporal validity | `temporal_valid` per question | 10 | A 2/10 = 20% |
| Citation correctness | `citations_correct` | `citations_evaluated` | B 4/6; C 23/23 |
| Unsupported-claim rate | `unsupported_claim` | 10 assessed answers | A 7/10 = 70% |
| Recall@5 | gold intersection | questions with gold chunk | B 7/7; C 10/10 |
| Error-category rate | error_rows | applicable denominator (excludes NR/NA) | E4 B 0/7 |
| Unique-question rate | set union of question IDs | 10 assessed | B 8/10 |
| Wilson interval | x, n | n | C 4/10 -> [0.168, 0.687] |

NR, N/A and unscorable observations are excluded from denominators and disclosed; none is converted to zero.

## 7. Claim classification

| Classification | Claims |
|---|---|
| Measured result | Table I/II values; E01-E24 per-config counts; 35 error records; 12 unique questions |
| Code-verified result | Fix 1 enforcement (8/8 checks); 0/3 to 3/3 correct abstention on E22-E24 |
| Diagnostic observation | CA/CB/CC causes; Q040-Q042 temporal-design limitation; gold circularity |
| Corpus inventory | 274 extracted article records; 2,744 provision candidates; 1,040 event candidates; 506 article identifiers; 12 schedules |
| Verified legal-source fact | Official consolidated edition bounded to the 1 May 2026 snapshot; First Amendment substituted Article 174; 86th Amendment inserted 21A and substituted 45 |
| Limitation | Not Constitution-wide; small n; not blinded; one model; no human legal review |
| Future work | Query decomposition; commencement-aware re-ranking; end-to-end Fix 1 execution; larger sampled benchmark |

## 8. Scientific-integrity gate

| Check | Status |
|---|---|
| No invented experimental results | PASS - every value traced |
| No mixed benchmark populations | PASS - Q/D/E separated |
| No inconsistent question counts | PASS - 10 / 24 / 24 with roles stated |
| No missing metric denominators | PASS - all reported values carry denominators; N/A and NR explicit |
| No unsupported significance claims | PASS - no significance test; overlapping intervals noted |
| No false Constitution-wide coverage claim | PASS - scope statement repeated |
| No unsupported legal effective-date claims | PASS - E17 date evidence; E3 outcome-level identity disclosed |
| Citation correctness vs adequacy not confused | PASS - Table I citation correctness (4/6; 23/23) vs Table II E6 adequacy (7 = 2 + 5) |
| Zero vs NR not confused | PASS - NR used for E4/B (3 questions), E01-E24 unadjudicated categories |
| No claim Fix 1 passed independent end-to-end validation | PASS - code-verified only |
| No claim original DOCX/PDF contain latest results | PASS - superseded versions noted |
| All values trace to source records | PASS |
| Manuscript claims agree with evidence map | PASS |
| Final MD, DOCX, PDF synchronized | PASS - verified by `verify_release_sync.py` |

## 9. Unresolved issues

- The held-out annotation labels are subjective scorer judgments; re-counting confirms arithmetic but cannot independently confirm each label. No independent legal adjudication exists.
- Three gold versions are absent from B's corpus, so E4/B and Recall@5/B are not assessable for those questions.
- Fix 1 has no independent end-to-end execution.
- Three reference entries await author confirmation (see `FINAL_REFERENCES_AUDIT.md`).
