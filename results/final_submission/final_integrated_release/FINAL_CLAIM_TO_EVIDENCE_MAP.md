# Final Claim-to-Evidence Map

**Release:** final_integrated_release (2026-12-06; supersedes final_submission artifacts dated 2026-12-05)
**Purpose:** Every important quantitative and methodological claim in the final paper mapped to its actual source artifact.

## Claim classes

- **M** = Measured result
- **CV** = Code-verified result
- **D** = Diagnostic observation
- **CI** = Corpus inventory
- **LF** = Verified legal-source fact
- **L** = Limitation
- **FW** = Future work

## Map

| # | Claim | Class | Evidence artifact | Location |
|---|---|---|---|---|
| 1 | A/B/C temporal validity = 2/10, 3/10, 4/10 | M | `results/evaluation/held_out_final_evaluation/scored_results.json` | `table1.{A,B,C}.temporal_validity` |
| 2 | A/B/C answer correctness = 2/10, 3/10, 4/10 | M | same | `table1.*.answer_correctness` |
| 3 | B citation correctness 4/6; C 23/23; A N/A | M | same | `table1.*.citation_correctness_citation_level` |
| 4 | B Recall@5 7/7; C 10/10; different denominators | M | same | `table1.*.retrieval_recall@5` |
| 5 | Unsupported-claim rates A 7/10, B 6/10, C 3/10 | M | same | `table1.*.unsupported_claim_rate` |
| 6 | Correct abstention unavailable (denominator 0) | M | same | `table1.*.correct_abstention.note` |
| 7 | All 10 questions per system answered | M | same | `table1.*.answered` |
| 8 | E1-E7 counts and question IDs in Table II | M | `results/final_submission/TABLE_II_ERROR_COUNTS.json`; `TABLE_II_REPRO_OUTPUT.json` | `categories.*` |
| 9 | E6/B = 7 = 2 incorrect + 5 missing | M | `scored_results.json` per-question citation fields; `evaluation/score_held_out_final.py` classify() | `per_question[Q].systems.B.cited_chunk_ids`, `citation_verdicts` |
| 10 | E4/B = 0/7 with 3 NR; C 0/10 | M | `scored_results.json` retrieved vs gold chunk IDs | `per_question[Q].systems.{B,C}.retrieved_chunk_ids/gold_chunk_ids` |
| 11 | Unique error questions A 10, B 8, C 6 | M | `TABLE_II_REPRO_OUTPUT.json` | `computed.*.systems.*.unique_questions_with_any_error` |
| 12 | 6 pairs without error rows are assessed negatives (all quality fields positive) | M | `scored_results.json` | `per_question[Q035/C, Q036/C, Q037/C, Q038/B, Q039/B, Q039/C].systems.*` |
| 13 | E3 = answered and not temporally valid (10 - TV); displayed as "answered but temporally invalid", source label `incorrect_effective_date` | M (method) | `evaluation/score_held_out_final.py` | classify(), line for `incorrect_effective_date` |
| 14 | E01-E24 per-config E17 date-nugget records = 1/24 each (A, B, C-baseline, C-structured, C-full; separate from primary E3); E4 = A 0, B 8, C-baseline 2, C-structured 10, C-full 10 | D | `results/evaluation/temporal_rag_stage3_final_2026-12-05/error_analysis.json` | `errors` (35 entries) |
| 15 | 35 entries = 5 date + 30 retrieval records over 12 unique questions | D | same | `errors` |
| 16 | E17 is the only date-nugget question; date correctness 0/1 | D | `root_cause_summary.json`; `question_level_audit.json` | `denominator_verification`; per-question E17 |
| 17 | Three causes CA, CB, CC kept separate | D | `root_cause_summary.json` | `root_causes`, `confirmed_causes` |
| 18 | Diagnostic scorer: TV 0/21, AC 0/21, Recall@5 8/10, abstention 0/3, citation 0/0 | D | `scorer_independent_audit.json` | key findings / independent_reproduction |
| 19 | Fix 1: 8/8 checks pass; 0/3 to 3/3 correct abstention; end-to-end blocked | CV | Stage 5 `fix1_execution_validation.json`; `experiment_inventory.json` | fix1 checks; stage_5 |
| 20 | Corpus: 274 extracted article records | CI | `processed/full_corpus/unresolved_evidence.json` | `articles_json_records` |
| 21 | Corpus: 36 canonical records (29 verified, 7 partial) | CI | `processed/full_corpus/temporal_corpus_stage2.json` | `coverage_note` |
| 22 | Corpus: 40 Schedule-history records (First and Fourth Schedules only) | CI | `schedule_history_versions` artifact; corpus package coverage note | coverage note |
| 23 | Corpus: 2,744 provision candidates; 1,040 event candidates | CI | `temporal_corpus_stage2.json`; `current_text_provision_inventory.json` | `coverage_note` |
| 24 | Corpus: 88 of 106 Acts without local PDF text (14 with, 4 PDF no text) | CI | Stage 7 `REPORT.md` | section 2.2 |
| 25 | Corpus: 506 article identifiers, 395 numbered slots, 12 schedules; 291 articles without amendment evidence, 215 with any | CI | Stage 7 `REPORT.md`; `constitution_coverage_manifest.json` | section 2.1 |
| 26 | Verified subset is not Constitution-wide | L | same | scope statements |
| 27 | Held-out set prospective but not blinded/independent; gold circularity | L | held-out `scored_results.json` limitations | `limitations` |
| 28 | n = 10, single article; no significance claimed | L | design + Wilson intervals | Table I |
| 29 | Q040-Q042 comparison questions: C cannot retrieve original version post-1951 by design | D/L | held-out limitations | `limitations` |
| 30 | Official consolidated edition bounded to 1 May 2026 snapshot | LF | Constitution of India PDF metadata; corpus package | source notes |
| 31 | First Amendment substituted Article 174; 86th Amendment inserted 21A and substituted 45 | LF | `benchmark.json` question context; `amendment_notes.json` | Article 174 / 45 records |
| 32 | End-to-end Fix 1 execution, larger sampled benchmark, other models | FW | Stage 5/6 status records | pipeline_status |

## Cross-checks

- Every M claim has a numerator, denominator and question-ID list where applicable.
- No M claim depends on aggregate accuracy alone.
- No claim mixes Q033-Q042, D01-D24 and E01-E24.
- NR and N/A are never presented as zero.
- CV claims (Fix 1) are never presented as measured end-to-end results.

## Superseded documents

`results/final_submission/CLAIM_TO_EVIDENCE_MAP.md` and the 2026-12-05 Table II drafts are preserved as historical records. This file supersedes them for the final release.
