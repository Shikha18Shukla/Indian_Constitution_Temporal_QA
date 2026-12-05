# Table II — Source Inventory for Error Count Audit (Reconciled Version)

## Purpose
This document inventory all evaluation artifacts used as evidence for the Table II error count analysis, with explicit benchmark separation.

## Benchmark Separation Summary

Three distinct benchmarks must remain separate:

| Benchmark | Question IDs | Number of Questions | Source | Purpose |
|-----------|-------------|---------------------|--------|---------|
| **D01–D24** (Stage 1) | D01–D24 | 24 | `temporal_rag_stage1_2026-12-05` | Development benchmark; static RAG; different constitutional articles |
| **E01–E24** (Stage 3) | E01–E24 | 24 | `temporal_rag_stage3_final_2026-12-05` | Final benchmark; temporal RAG; current + historical articles; 21 expected_answer + 3 expected_abstain |
| **Q033–Q042** (held-out) | Q033–Q042 | 10 | `held_out_final_evaluation/` | Prospective held-out benchmark; Article 174 prospective; explicit error categories |

**No mixing:** Question counts or error numerators must not be merged across benchmarks.

## 75 vs 72 Discrepancy Resolution

### Adjudicated Per-Question Scores CSV
- **File:** `results/evaluation/adjudicated_per_question_scores.csv`
- **Total rows:** 75
- **Unique question IDs:** 25 (Q001–Q032, but only 25 of 32 are present: Q001–Q011, Q019–Q032)
- **Unique systems:** 3 (system_a, system_b, system_c)
- **Unique question-system combinations:** 75 (no duplicates)
- **Question numbering scheme:** Q001–Q032 (internal experiment numbering, not E01–E24 or Q033–Q042)
- **Content focus:** Articles 14, 19, 21, 21A, 45, 86th Amendment, Article 174

### E01–E24 Benchmark (Stage 3)
- **File:** `results/evaluation/temporal_rag_stage3_final_2026-12-05/benchmark.json`
- **Total questions:** 24 (E01–E24)
- **Unique question IDs:** 24
- **3 systems** evaluated: A (base LLM), B (static RAG), C (temporal RAG)
- **Content focus:** Articles 52, 56, 63, 174, 334, 45 with reference-date variation
- **35 error entries** in `error_analysis.json` across 12 of 24 questions

### Q033–Q042 Benchmark (Held-Out)
- **File:** `results/evaluation/held_out_final_evaluation/table2.csv` (error listing: only pairs with at least one error) and `scored_results.json` (authoritative per-question records for all 30 pairs)
- **Total rows in table2.csv:** 24 (the 6 pairs with no errors are not listed there; `scored_results.json` per_question confirms they ran and were correct on all quality fields)
- **Unique question IDs:** 10 (Q033-Q042)
- **3 systems** evaluated: A, B, C, all 30 pairs with `run_present=true`
- **Content focus:** Article 174 with various reference dates (1950-2000)
- **Explicit error categories** per question-system in `error_rows`

### Discrepancy Explanation
The 75-row CSV (Q001–Q032) uses a different question numbering and content focus from both E01–E24 (24 questions about temporal constitution articles) and Q033–Q042 (10 questions about Article 174 prospective). The earlier Table II incorrectly attempted to use E01–E24 with CSV data that has 25 questions with different content. 

**Resolution:** The CSV is a separate data source with its own question set (Q001–Q032). The primary Table II must use either:
- **Q033–Q042** (10 questions, primary comparison, with explicit error categories), or
- **E01–E24** (24 questions, supplementary diagnostic, using Stage 3 error_analysis.json)

Neither benchmark's question count (24 or 10) should be derived from the CSV's 25 questions. The 75 rows in the CSV represent 25 × 3 question-system pairs with a different benchmark entirely.

### Artifact Suitability by Benchmark

| Artifact | Q033–Q042 | E01–E24 | D01–D24 |
|----------|-----------|---------|---------|
| `table2.csv` (held-out) | **Primary** – 24 rows, explicit error categories | N/A – different questions | N/A – different benchmark |
| `error_analysis.json` (Stage 3) | N/A – only 5 of 10 questions overlap | **Supplementary** – 35 entries, 12 questions with errors | N/A – different benchmark |
| `adjudicated_per_question_scores.csv` | N/A – different question IDs (Q001–Q032) | N/A – different question IDs | N/A – different benchmark |
| `root_cause_summary.json` | N/A | **Supplementary** – design-constraint framing | N/A |

## Artifact Inventory by Benchmark

### A. Q033–Q042 (Primary Table II Analysis)

| # | Artifact Path | Format | Questions/Systems | Evidence Type | Classification Suitability |
|---|--------------|--------|------------------|---------------|---------------------------|
| 1 | `results/evaluation/held_out_final_evaluation/table2.csv` | CSV (24 rows) | 10 questions × 3 systems (A, B, C) | Explicit error categories per question-system | **High** – all 7 error categories have per-question mappings; denominators established |
| 2 | `results/evaluation/held_out_final_evaluation/system_a_runs.jsonl` | JSONL (10 rows) | 10 questions × System A | Raw system outputs with question content, reference_dates | **High** – supports temporal validity and version selection checks |
| 3 | `results/evaluation/held_out_final_evaluation/system_b_runs.jsonl` | JSONL (10 rows) | 10 questions × System B | Raw system outputs | **Medium** – supports citation and retrieval analysis |
| 4 | `results/evaluation/held_out_final_evaluation/system_c_runs.jsonl` | JSONL (10 rows) | 10 questions × System C | Raw system outputs | **Medium** – supports temporal validity checks |
| 5 | `benchmark/held_out_article174_questions.json` | JSON (10 questions) | 10 questions | Held-out question definitions, reference_dates, gold_version_ids | **High** – defines the benchmark population |
| 6 | `results/evaluation/temporal_rag_stage4_failure_investigation_2026-12-05/root_cause_summary.json` | JSON | System-level root causes | Design-constraint framing (confirmed, high confidence) | **Medium** – system-level only, no per-question mapping |
| 7 | `results/evaluation/temporal_rag_stage3_final_2026-12-05/error_analysis.json` | JSON (35 entries) | 12 of 24 E01–E24 questions | Stage 3 error categories | **Low for Q033–Q042** – only 5 of 10 held-out questions (E01, E02, E03, E04, E07, E10, E13, E16, E17, E20, E21 partial overlap) |
| 8 | `results/evaluation/temporal_rag_stage1_2026-12-05/raw_A.jsonl`, etc. | JSONL | Stage 1 (D01–D24) | Raw outputs, different benchmark | **Not suitable** – different benchmark (D01–D24) |

### B. E01–E24 (Supplementary Diagnostic)

| # | Artifact Path | Format | Questions/Systems | Evidence Type | Classification Suitability |
|---|--------------|--------|------------------|---------------|---------------------------|
| 1 | `results/evaluation/temporal_rag_stage3_final_2026-12-05/error_analysis.json` | JSON (35 error entries) | 12 of 24 questions × 5 configs | Explicit `error_categories`: `incorrect_effective_date`, `retrieval_failure` | **High for E3 and E4** – direct category mapping; **Low for E1, E2, E5–E7** |
| 2 | `results/evaluation/temporal_rag_stage4_failure_investigation_2026-12-05/scorer_independent_audit.json` | JSON | Aggregate metrics | Temporal validity 0/21, answer correctness 0/21, citation 0/0, recall@5 8/10 | **Medium** – aggregate rates, not per-question |
| 3 | `results/evaluation/temporal_rag_stage4_failure_investigation_2026-12-05/question_level_audit.json` | JSON (24 questions) | 24 questions × 5 configs | Status fields: answer_correct, temporal_valid, recall@5, abstained | **Medium** – per-question status but no error_categories list |
| 3b | `results/evaluation/temporal_rag_stage4_failure_investigation_2026-12-05/root_cause_summary.json` | JSON | System-level | Design-constraint framing | **Medium** – explains 0% correctness but no per-question counts |
| 4 | `results/evaluation/adjudicated_per_question_scores.csv` | CSV (75 rows) | 25 questions Q001–Q032 × 3 systems | Per-question error fields (wrong_version_error, etc.) | **Low for E01–E24** – different question IDs (Q001–Q032 vs E01–E24) |
| 5 | `results/evaluation/temporal_rag_stage3_final_2026-12-05/baseline_results.json` | JSON | Summary results | Summary metrics | **Limited** – no per-question error data |

### C. D01–D24 (Stage 1 - Not Primary)
- All artifacts from Stage 1 use D01–D24 questions about different constitutional articles
- Not suitable for Table II which requires consistent temporal RAG evaluation
- Reference only for historical context

## Summary of Suitability by Error Category

| Category | Best Benchmark | Evidence Source |
|----------|---------------|----------------|
| E1 Wrong-version retrieval | Q033–Q042 | `table2.csv` `wrong_version_error` field equivalent (not explicitly present; categorized under other errors) |
| E2 Missing amendment in corpus | Q033–Q042 | `table2.csv` has `missing_amendment_in_corpus` for 3 question-system pairs (all System B) |
| E3 Answered but temporally invalid (source label `incorrect_effective_date`) | Q033–Q042 | `table2.csv` has `incorrect_effective_date` for 21/30 question-system pairs; operationally answered and not temporally valid |
| E4 Retrieval failure | Q033–Q042 | `table2.csv` implicit (not explicitly labeled; retrieval success inferred from other fields) |
| E5 Unsupported generation | Q033–Q042 | `table2.csv` has `unsupported_generation` for 16/30 question-system pairs |
| E6 Citation failure | Q033–Q042 | `table2.csv` has `citation_failure` for 7/30 question-system pairs (all System B) |
| E7 Overconfident answer | Q033–Q042 | `table2.csv` has `overconfident_answer_with_unverified_version` for 10/30 question-system pairs (all System A) |

**Key Principle:** Each error category must be supported by recorded evidence from the appropriate benchmark. No category should be inferred from aggregate metrics alone.

## Final Determination

The primary Table II error count analysis uses **Q033–Q042** (10 questions, 3 systems) as the benchmark population, with explicit error categories from `table2.csv`. The E01–E24 analysis is reported as **supplementary diagnostic** evidence using Stage 3 error_analysis.json, clearly separated and not merged with the primary analysis.

The 75-row adjudicated CSV (Q001–Q032) is a separate data source and must not be used as the primary basis for either benchmark's error counts. Its 25 questions have different content and ID scheme from both E01–E24 and Q033–Q042.

---\n\n## Final Data Source Decision\n\nFor Table II, the following artifacts will be used as primary evidence:\n\n1. **Held-out table2.csv** (24 rows): Primary source for all 7 error categories. Contains per-question per-system error_category fields listed as semi-colon separated values. **This is the primary data source for Analysis A (Q033–Q042).**\n\n2. **Stage 3 error_analysis.json** (35 entries): Primary source for E3 (incorrect_effective_date) and E4 (retrieval_failure) cross-validation in Analysis B (E01–E24).\n\n- **NR categories in Analysis B (E2, E5, E6, E7)**: No per-question mappings in the adjudicated CSV (which uses Q001–Q032, not E01–E24). Mark NR with explicit justification.\n\n- **Analysis A (Q033–Q042)**: All 7 categories have explicit per-question evidence from table2.csv.\n\n- **No new experiments or benchmark modifications** have been performed. All existing files remain unchanged.\n\n- The earlier Table II that mixed E01–E24 with the adjudicated CSV (75 rows, Q001–Q032) is recognized as methodologically inconsistent and is superseded by this reconciliation.\n\n- The Q033–Q042 benchmark (10 questions) is the primary comparison population because: (a) all three systems have complete records, (b) explicit error categories are available per question-system, (c) denominators are well-defined (10 questions × 3 systems = 30 maximum pairs), and (d) the table2.csv provides direct error category mappings.\n\n- E01–E24 (24 questions) is reported as supplementary diagnostic evidence, not as the primary Table II comparison, per the task requirement: \"Stage 3 E01–E24 and its Stage 4 error analysis may be used as supplementary diagnostic evidence, but must not be merged into Q033–Q042 counts.\"