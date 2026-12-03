# Phase 2 — Final Evaluation Report

**Status:** Proposed final evaluation; awaiting approval.  
**Prepared:** 2026-12-03  
**Scope:** Existing saved experiment data only. No raw run JSONL, benchmark question, canonical record, frozen index, score CSV, or metrics file was modified. No Gemini/API call was made. The frozen static index was not rebuilt or changed.

This report separates:

- **Development results** — run `20261031T073135193342Z-58165fa8`, 25 eligible questions (Q001–Q011, Q019–Q032).
- **Prospective held-out results** — run `20261031T084946583103Z-5efff8b3`, 10 questions (Q033–Q042).
- **Historical/preliminary material** — the 13-question pilot run `20261030T173545036179Z-5d548d32` and the unscored 100-question current-text diagnostic `20261104T011003813474Z-c7744ee9`. These are not mixed into the final comparisons.

## 1. Evidence base and authority

| Evidence | Path | Use in this report |
|---|---|---|
| Frozen development scores | `results/evaluation/final_per_question_scores.csv` | Frozen n=25 strict correctness, abstentions, wrapper times |
| Adjudicated development scores | `results/evaluation/adjudicated_per_question_scores.csv` | Authoritative corrected judgments, temporal validity, citation adjudication, retrieval evidence-at-5 |
| Development summary | `results/evaluation/final_summary.json`; `results/evaluation/full_corpus/metrics.json`; `results/evaluation/full_corpus/comparison.csv` | Run counts, citation audit, latency aggregates |
| Held-out scores | `results/evaluation/full_corpus/heldout_per_question_scores.csv` | Held-out strict correctness, content refusals, wrapper times |
| Held-out comparison | `results/evaluation/held_out_full_comparison.json` | Cross-check of answers; no retrieval arrays |
| Benchmark questions | `benchmark/questions.json`; `benchmark/held_out_article174_questions.json` | Gold answers, gold evidence, expected versions, categories |
| Benchmark rules | `benchmark/README.md` | Eligibility, pending items, development/held-out distinction |
| Preliminary pilot | `results/evaluation/per_question_scores.csv`; `results/evaluation/summary.json` | Pilot-only unsupported-claim field; not used for final accuracy |
| Current-text diagnostic | `results/evaluation/full_corpus/current_text_runs/20261104T011003813474Z-c7744ee9/` | Unscored 100-question diagnostic; not used for accuracy |
| Raw run records | `results/benchmark_runs/e6546e0d.../20261031T073135193342Z-58165fa8/`; `results/benchmark_runs/held_out_article174/b87ac71c.../20261031T084946583103Z-5efff8b3/` | Run status, manifest identity, JSONL output; no token/retrieval arrays |

**Scoring layers.** The frozen n=25 layer is the original score CSV. The adjudicated layer changes Q021/C and Q026/C from incorrect to correct, changes Q031/B from correct to incorrect, and labels Q032 `coverage_test_only`. The authoritative aggregate excluding Q032 is n=24. Frozen n=25 values are retained for reproducibility and are reported separately.

## 2. Metric definitions

- **Answer correctness (strict):** required gold facts present, no material contradiction; exact-text questions require faithful operative wording. Abstentions are not correct. Primary adjudicated denominator: 24 substantive questions (Q032 excluded). Frozen denominator: 25.
- **Answered-only accuracy:** substantive answers only; abstentions/content refusals removed from the denominator. This is a coverage-sensitive secondary measure, not the primary accuracy.
- **Temporal validity:** for Q021–Q031, whether the system's answer used the version legally in force at the reference date. Adjudicated pass/fail.
- **Temporal substantive correctness:** whether the answer is substantively correct on Q021–Q031, independent of version selection alone.
- **Citation correctness:** cited chunk IDs resolve to a passage retrieved in the same run.
- **Citation support:** the cited passage supports the claim attached to it (fully, partially, or missing/unsupported).
- **Retrieval Recall@K:** share of questions whose gold evidence chunk appears in B's top-5 retrieved chunks. For C, only version-level retrieval is reconstructable; this is reported as a proxy, not chunk Recall@K.
- **Unsupported-claim rate:** share of answers containing a material claim not supported by the gold/source evidence. Only the preliminary pilot recorded a per-question field; the final runs did not.
- **Correct/expected abstention:** a post-hoc classification of an abstention as consistent with the system's documented evidence coverage (C's verified-version limit; B's fixed-corpus limit). It is not a pre-registered field. Safe refusals that were avoidable are excluded.
- **Response time:** runner `execution_time_seconds`, which includes wrapper/orchestration time, not isolated Gemini latency. C's run-level abstentions skip generation and therefore have near-zero times.
- **API/token usage:** not recorded in any saved run JSONL; reported as NOT RECORDED.

## 3. Task 1 — Metric calculations

### 3.1 Answer correctness

**Development, 25 eligible questions**

| System | Frozen strict n=25 | Adjudicated substantive n=24 (Q032 excluded) | Adjudicated answered-only | 95% CI for adjudicated n=24 |
|---|---:|---:|---:|---:|
| A (Base LLM) | 16/25 = 64.0% | 16/24 = 66.7% | 16/24 = 66.7% | 46.7%–82.0% |
| B (Static RAG) | 15/25 = 60.0% | 14/24 = 58.3% | 14/17 = 82.4% | 38.8%–75.5% |
| C (Temporal RAG) | 9/25 = 36.0% | 11/24 = 45.8% | 11/11 = 100.0% | 27.9%–64.9% |

Question-level development outcomes (adjudicated):

| System | Correct | Incorrect substantive | Ordinary abstentions/refusals | Q032 coverage control |
|---|---|---|---|---|
| A | Q001–Q011, Q019, Q024, Q025, Q027, Q029 (16) | Q020, Q021, Q022, Q023, Q026, Q028, Q030, Q031 (8) | none | Q032 generic non-answer (1) |
| B | Q001–Q009, Q011, Q019, Q024, Q025, Q027 (14) | Q023, Q026, Q031 (3) | Q010, Q020, Q021, Q022, Q028, Q029, Q030 (7) | Q032 current-text answer (1) |
| C | Q021–Q031 (11) | none | Q001–Q009 (9 run-level), Q010, Q011, Q019, Q020 (4 content refusals) = 13 | Q032 expected abstention (1) |

Q032 is the evidence-coverage control, not an ordinary substantive abstention; it is excluded from n=24.

**Prospective held-out, 10 questions**

| System | Strict correct | Accuracy | Answered-only | 95% CI |
|---|---:|---:|---:|---:|
| A | 5/10 | 50.0% | 5/9 = 55.6% | 23.7%–76.3% |
| B | 2/10 | 20.0% | 2/5 = 40.0% | 5.7%–51.0% |
| C | 6/10 | 60.0% | 6/7 = 85.7% | 31.3%–83.2% |

Held-out question-level outcomes:

- **A correct:** Q034, Q035, Q036, Q037, Q039. **Wrong/partial/refusal:** Q033, Q038 (`incorrect_material_extra_claim`), Q040, Q041 (`partial_quote_wording`), Q042 (content refusal).
- **B correct:** Q037, Q039. **Wrong/partial/refusal:** Q033, Q035, Q036, Q040, Q042 (abstentions/refusals), Q034 (`incorrect_wrong_version`), Q038 (partial), Q041 (partial).
- **C correct:** Q033, Q034, Q035, Q036, Q037, Q039. **Partial:** Q038. **Appropriate abstention:** Q040, Q041, Q042.

Source: `results/evaluation/adjudicated_per_question_scores.csv`; `results/evaluation/full_corpus/heldout_per_question_scores.csv`; `results/evaluation/final_summary.json`; `results/evaluation/full_corpus/metrics.json`.

### 3.2 Temporal validity accuracy (Q021–Q031)

| System | Temporal validity | Percent | 95% CI | Pass IDs | Fail IDs |
|---|---:|---:|---:|---|---|
| A | 7/11 | 63.6% | 35.4%–84.8% | Q024, Q025, Q026, Q027, Q029, Q030, Q031 | Q021, Q022, Q023, Q028 |
| B | 5/11 | 45.5% | 21.3%–72.0% | Q024, Q025, Q026, Q027, Q031 | Q021, Q022, Q023, Q028, Q029, Q030 |
| C | 11/11 | 100.0% | 74.1%–100.0% | Q021–Q031 | none |

**Temporal substantive correctness (same 11 questions):**

| System | Substantive correct | Percent | Correct IDs |
|---|---:|---:|---|
| A | 4/11 | 36.4% | Q024, Q025, Q027, Q029 |
| B | 3/11 | 27.3% | Q024, Q025, Q027 |
| C | 11/11 | 100.0% | Q021–Q031 |

B abstained on Q021, Q022, Q028, Q029, Q030; its temporal substantive failures are Q023, Q026, Q031. A passed version selection on Q026, Q030, Q031 but still failed substantive correctness on those items. Source: `results/evaluation/adjudicated_per_question_scores.csv` (`temporal_validity_primary`, `substantive_correctness_adjudicated`).

### 3.3 Citation correctness and support

**Development**

| Metric | A | B | C |
|---|---:|---:|---:|
| Citation-bearing answers | N/A (no retrieval/citations by design) | 18 responses contain citations | 9 of 11 substantive answers contain an answer-level temporal citation |
| Citation IDs resolve to retrieved evidence | N/A | 18/18 = 100.0% | 11/11 retrieved version evidence is the expected version; 9/11 answers cite it (proxy; no separate ID-resolution audit) |
| Fully supported | N/A | 14/18 = 77.8% (95% CI 54.8%–91.0%) | 9/11 = 81.8% (95% CI 52.3%–94.9%) |
| Partially supported | N/A | 4/18 = 22.2% | 0/11 |
| Missing/unsupported | N/A | 0/18 fully unsupported | 2/11 missing answer citation (Q023, Q025) |

B's 18 citation-bearing responses include two refusals that quote passages (Q022, Q028) and exclude two substantive answers with no citation (Q023, Q025). The recorded B partial cases are Q022, Q028, Q031, Q032 (the aggregate includes Q032; excluding Q032 from the n=24 layer leaves 14/17 fully supported, 3 partial, 0 unsupported). Q026 was changed from partial to fully supported during adjudication because the cited content supports the answer and the apparent corruption was an extraction/display artifact.

**Q021–Q031 temporal citation support (B vs C):**

| System | Fully supported | Partial | Missing | Not applicable (abstention) |
|---|---:|---:|---:|---:|
| B | Q024, Q026, Q027 = 3/11 (27.3%); 3/8 among citation-bearing = 37.5% | Q022, Q028, Q031 = 3 | Q023, Q025 = 2 | Q021, Q029, Q030 = 3 |
| C | Q021, Q022, Q024, Q026, Q027, Q028, Q029, Q030, Q031 = 9/11 (81.8%) | 0 | Q023, Q025 = 2 | 0 |

**Held-out:** citation support was not separately adjudicated in `heldout_per_question_scores.csv`; the answers contain citation IDs, but no per-question support field exists. **NOT RECORDED.** The existing development citation audit (`final_live_evaluation.md`) records that all 18 cited B IDs resolve to same-run retrieved chunks, but that is a development-set resolution check, not a held-out support rate.

Source: `results/evaluation/final_summary.json` (`system_b_citation_audit`), `results/evaluation/adjudicated_per_question_scores.csv` (`B_citation_support_adjudicated`, `C_answer_citation_support`), `results/evaluation/final_live_evaluation.md`.

### 3.4 Retrieval Recall@K

**B (Static RAG), development**

| Measure | Result | Questions |
|---|---:|---|
| Chunk-level Recall@5, all questions with a gold chunk ID | 12/14 = 85.7% (95% CI 60.1%–96.0%) | Hits: Q001–Q007, Q019, Q024, Q025, Q026, Q031. Misses: Q020, Q027. |
| Chunk-level Recall@5, non-temporal subset | 8/9 = 88.9% | Miss: Q020. |
| Chunk-level Recall@5, questions with a static Article 174 gold chunk | 4/5 = 80.0% | Miss: Q027 (the footnote chunk was retrieved, but the benchmark gold chunk was not). |
| Evidence-at-5 on Q021–Q031, fully sufficient | 4/11 = 36.4% (95% CI 15.2%–64.6%) | Q024, Q025, Q026, Q027. |
| Evidence-at-5 on Q021–Q031, full or partial | 6/11 = 54.5% (95% CI 28.0%–78.7%) | Adds Q030, Q031. |
| Evidence-at-5 on Q021–Q031, zero | 5/11 = 45.5% | Q021, Q022, Q023, Q028, Q029. |

Important limitation: chunk-level Recall@5 could be computed only for 14 questions with a non-null gold `chunk_id`. It cannot be computed for the original-1949 questions Q021–Q023, Q029 because their gold evidence is a version record, not a static-index chunk. The 12/14 figure therefore measures static-index retrieval, not temporal version retrieval; the evidence-at-5 adjudication is the more relevant temporal measure.

**C (Temporal RAG)**

| Measure | Result | Basis |
|---|---:|---|
| Version-evidence retrieval, development Q021–Q031 | 11/11 = 100.0% | Citation/retrieved temporal chunk matches expected version (original → `temporal-b866c870df1726976fa0a678`; First Amendment → `temporal-52328e6b839e4aae3dd6b302`) |
| Version-evidence retrieval, held-out Q033–Q042 | 10/10 = 100.0% (proxy) | Every C answer cites the temporal chunk matching `expected_version_id` (original → `temporal-b866c870df1726976fa0a678`; First Amendment → `temporal-52328e6b839e4aae3dd6b302`) |
| Chunk-level Recall@K | **NOT RECORDED / not applicable as a static chunk metric** | Gold evidence for historical versions is version-based, not a static chunk ID |

**A (Base LLM):** no retrieval, **not applicable**. **Held-out B:** retrieval arrays were not persisted, so **NOT RECORDED**.

Source: `results/evaluation/adjudicated_per_question_scores.csv` (`B_top5_chunk_ids`, `B_retrieval_evidence_at_5`, `C_selected_version_ids`, `C_retrieved_chunk_ids`); `results/evaluation/full_corpus/heldout_per_question_scores.csv` (`answer`, `expected_version_id`); `benchmark/questions.json` (`gold_evidence[].chunk_id`); `results/evaluation/full_corpus/metrics.json`.

### 3.5 Unsupported-claim rate

The final development and held-out score files do not contain a per-answer unsupported-claim field. The planned metric was not operationally recorded for the final runs, so the honest result is **NOT RECORDED** for the main experiment.

The only recorded per-question unsupported-claim field is in the preliminary 13-question pilot (`results/evaluation/per_question_scores.csv`, run `20261030T173545036179Z-5d548d32`):

| System | Material unsupported/extra claims | Rate | Question IDs |
|---|---:|---:|---|
| A | 2/13 | 15.4% | Q002 (extra clause-(f)/44th-Amendment gloss beyond gold excerpts), Q020 (contradicts quoted Article 21 wording; adds unrelated comparison) |
| B | 0/13 | 0.0% | none |
| C | 0 substantive answers | not measurable | all pilot answers abstained |

Q006's A answer contains an interpretive extension beyond the gold text but was not assessed as false; it is not counted in the 2/13. This pilot is historical/preliminary and is not evidence for the final 25-question or 10-question results. In the held-out set, A Q038 is explicitly labeled `incorrect_material_extra_claim`; B and C have no equivalent field, so this cannot be turned into a three-system rate.

### 3.6 Correct/expected abstention

Definition used here: an abstention is counted as correct/expected when the required version, date, or source is outside the system's documented evidence coverage, and refusing is therefore the safe behavior. Avoidable refusals are reported separately. This is a post-hoc classification from the adjudication notes, not a pre-registered field.

| Set | System | Expected/correct abstentions | Avoidable or not counted | Evidence |
|---|---|---:|---|---|
| Development | A | 0/1 | Q032 (generic System C unavailability response; not a valid legal abstention) | `adjudicated_per_question_scores.csv`; `final_live_evaluation.md` |
| Development | B | 3/7 = 42.9% | Q021, Q022, Q029 justified because the original 1949 text is absent from the static index; Q010, Q020, Q028, Q030 are retrieval misses where relevant text exists in the corpus | `adjudicated_per_question_scores.csv`; `final_summary.json` |
| Development | C | 12/14 = 85.7% | Q001–Q009 (no verified version), Q019/Q020 (Articles 14/21/21A/45 lack verified temporal records), Q032 (beyond evidence cutoff) = 12; Q010 and Q011 not counted (Q011 is explicitly unnecessary; Q010 reflects a fallback-evidence miss) | `final_summary.json`; `adjudicated_per_question_scores.csv` |
| Held-out | A | 0/1 | Q042 uncertainty/non-answer; the question is answerable | `heldout_per_question_scores.csv` |
| Held-out | B | 5/5 = 100.0% safe/justified | Q033, Q035, Q036, Q040, Q042; the static corpus lacks the original 1949 text, so these are coverage-justified. None contains a wrong substantive answer. | `heldout_per_question_scores.csv`; `metrics.json` |
| Held-out | C | 3/3 = 100.0% | Q040, Q041, Q042; two-version comparison is outside C's single-date retrieval design | `heldout_per_question_scores.csv` |

Raw abstention counts: development A 1, B 7, C 14 (10 run-level + 4 content); held-out A 1, B 5, C 3 (all content; no run-level abstentions). Run-level abstention and content refusal are not the same category.

### 3.7 Response time

All values are wrapper `execution_time_seconds`; they include orchestration and are not isolated model latency. C's development mean is pulled down by 10 near-zero run-level abstentions.

| Set / subset | A | B | C |
|---|---:|---:|---:|
| Development, all 25: mean / median seconds | 5.75 / 4.50 | 6.81 / 6.85 | 3.30 / 4.99 |
| Development, answered only: mean / median (n) | 5.73 / 4.49 (24) | 6.87 / 6.81 (18) | 5.29 / 5.33 (11) |
| Held-out, all 10: mean / median seconds | 4.80 / 4.55 | 6.18 / 6.26 | 5.37 / 5.05 |

Source: `results/evaluation/final_per_question_scores.csv`; `results/evaluation/full_corpus/heldout_per_question_scores.csv`; `results/evaluation/final_summary.json`; `results/evaluation/full_corpus/metrics.json`.

### 3.8 API/token usage

**NOT RECORDED.** The raw JSONL records contain no prompt-token, completion-token, total-token, request-count, or cost fields. `final_summary.json` explicitly states: "Token and cost usage not recorded in raw run records; unavailable." No estimate should be substituted.

## 4. Task 2 — Statistical analysis

All tests are exploratory, unadjusted for multiplicity, and use the adjudicated question-level outcomes. Paired tests use the same questions for each system.

### 4.1 95% confidence intervals

Wilson score intervals for the key proportions:

| Proportion | Estimate | 95% CI |
|---|---:|---:|
| Development adjudicated accuracy, n=24: A | 16/24 = 66.7% | 46.7%–82.0% |
| Development adjudicated accuracy, n=24: B | 14/24 = 58.3% | 38.8%–75.5% |
| Development adjudicated accuracy, n=24: C | 11/24 = 45.8% | 27.9%–64.9% |
| Temporal substantive Q021–Q031: A | 4/11 = 36.4% | 15.2%–64.6% |
| Temporal substantive Q021–Q031: B | 3/11 = 27.3% | 9.7%–56.6% |
| Temporal substantive Q021–Q031: C | 11/11 = 100.0% | 74.1%–100.0% |
| Temporal validity Q021–Q031: A | 7/11 = 63.6% | 35.4%–84.8% |
| Temporal validity Q021–Q031: B | 5/11 = 45.5% | 21.3%–72.0% |
| Temporal validity Q021–Q031: C | 11/11 = 100.0% | 74.1%–100.0% |
| Held-out strict: A | 5/10 = 50.0% | 23.7%–76.3% |
| Held-out strict: B | 2/10 = 20.0% | 5.7%–51.0% |
| Held-out strict: C | 6/10 = 60.0% | 31.3%–83.2% |
| B fully supported citations, n=18 | 14/18 = 77.8% | 54.8%–91.0% |
| C fully supported citations, Q021–Q031 | 9/11 = 81.8% | 52.3%–94.9% |
| B chunk Recall@5, 14 gold-ID questions | 12/14 = 85.7% | 60.1%–96.0% |

The intervals are wide. For n=11, even a 11/11 result has a lower bound of 74.1%; for n=10, 6/10 spans 31.3%–83.2%. The data do not support precise effect-size claims.

### 4.2 Paired binary comparisons

Test: **exact McNemar test** (two-sided binomial test on discordant pairs; `b` = first system correct / second incorrect, `c` = first incorrect / second correct).

| Comparison | Set | b | c | Exact p |
|---|---|---:|---:|---:|
| A vs C, substantive correctness | Development n=24 | 12 | 7 | 0.3593 |
| B vs C, substantive correctness | Development n=24 | 11 | 8 | 0.6476 |
| A vs B, substantive correctness | Development n=24 | 2 | 0 | 0.5000 |
| A vs C, temporal substantive | Development Q021–Q031 | 0 | 7 | **0.0156** |
| B vs C, temporal substantive | Development Q021–Q031 | 0 | 8 | **0.0078** |
| A vs B, temporal substantive | Development Q021–Q031 | 1 | 0 | 1.0000 |
| A vs C, temporal validity | Development Q021–Q031 | 0 | 4 | 0.1250 |
| B vs C, temporal validity | Development Q021–Q031 | 0 | 6 | **0.0313** |
| A vs B, temporal validity | Development Q021–Q031 | 2 | 0 | 0.5000 |
| A vs C, strict correctness | Held-out n=10 | 0 | 1 | 1.0000 |
| B vs C, strict correctness | Held-out n=10 | 0 | 4 | 0.1250 |
| A vs B, strict correctness | Held-out n=10 | 3 | 0 | 0.2500 |

Interpretation:

- The only unadjusted p-values below 0.05 are the temporal-substantive C vs A and C vs B comparisons, and the temporal-validity C vs B comparison.
- The overall n=24 and held-out comparisons are not statistically significant.
- The temporal-validity C vs A comparison is not significant at 0.05 (p=0.125), despite C's 11/11 vs A's 7/11, because the discordant count is only four.
- These p-values are fragile under multiplicity correction. If a Bonferroni threshold is applied across the three system pairs within a family (α=0.0167), the two temporal-substantive results remain below threshold, but the temporal-validity C vs B result does not. If the two temporal families are corrected together (α=0.0083), only C vs B temporal-substantive remains below threshold and C vs A temporal-substantive is marginal.
- No claim of general superiority should be based on these tests.

### 4.3 Latency comparisons

Test: **Wilcoxon signed-rank test**, paired by question. Wrapper time only.

| Comparison | Set | n pairs | W | p |
|---|---|---:|---:|---:|
| A vs C, all questions | Development | 25 | 85.0 | 0.0367 |
| B vs C, all questions | Development | 25 | 0.0 | <0.0001 |
| A vs B, all questions | Development | 25 | 33.0 | 0.0002 |
| A vs C, answered only | Development | 11 | 19.0 | 0.2402 |
| B vs C, answered only | Development | 6 | 0.0 | 0.0313 |
| A vs B, answered only | Development | 17 | 1.0 | 0.00003 |
| A vs C | Held-out | 10 | 5.0 | 0.0195 |
| B vs C | Held-out | 10 | 6.0 | 0.0273 |
| A vs B | Held-out | 10 | 0.0 | 0.0020 |

These differences are confounded: C's development all-question advantage is largely caused by its 10 near-zero run-level abstentions, not by faster generation. On answered-only development questions, A vs C is not significant (p=0.240) and the B vs C comparison has only six pairs. Held-out C has no run-level abstentions; its three refusals are completed responses with ordinary latency, so the held-out latency comparison is cleaner, but still measures wrapper/orchestration time.

### 4.4 Statistical limitations

- Small samples: n=11 temporal, n=24 overall, n=10 held-out.
- Single Article (174) and a single legal transition (1951-06-18) dominate the temporal results.
- Manual scoring without blinding or a second independent annotator; no inter-rater reliability estimate.
- The held-out set was authored after Article 174 development, so it is prospective in time but not fully independent.
- Multiple comparisons were not pre-registered; p-values are exploratory.
- Paired tests treat question-level correctness as exchangeable, but questions differ in difficulty and structure.
- No paired confidence interval for the difference is reported; individual Wilson intervals overlap substantially.

## 5. Task 3 — Benchmark quality

### 5.1 Composition

Development benchmark (`benchmark/questions.json`): 32 questions, 25 `suitable_for_evaluation`, 7 `pending_source_verification`. Categories: 11 direct-article lookup, 8 historical-version, 5 effective-date, 4 amendment-related, 2 constitutional-interpretation, 2 multi-article.

Of the 25 eligible development questions:

- 11 are the Article 174 temporal subset Q021–Q031.
- 13 are current-text, amendment, or date questions (Q001–Q011, Q019–Q020).
- 1 is the Q032 evidence-coverage control, not a substantive legal-answer item.

Held-out set (`benchmark/held_out_article174_questions.json`): 10 questions, all verified and eligible; 7 single-version items (Q033–Q039) and 3 two-version comparison items (Q040–Q042).

### 5.2 Ambiguities, scoring inconsistencies, and unscorable cases

1. **Q032 is not a substantive item.** It tests whether C abstains beyond the 2026-05-01 evidence cutoff. Including it in a substantive accuracy denominator misrepresents temporal answer quality. It is correctly excluded from n=24.
2. **Frozen vs adjudicated scores differ.** Q021/C and Q026/C were originally marked incorrect because of a U+FFFD display artifact; raw answers contain U+2014 and were corrected to correct. Q031/B was originally marked correct but was corrected to incorrect because the answer gives the rule but never identifies the required verified version ID. Any paper must state which layer it uses; mixing them produces contradictory totals.
3. **Q031 is strict by design.** B's answer is substantively close but omits the version ID, and the question explicitly asks for the version. The strict failure is defensible, but it illustrates that small rubric choices can move the aggregate.
4. **Q040–Q042 are structurally unfair to C.** They require comparing the original and substituted versions, while C retrieves only the version eligible on the reference date. C's three refusals are labeled appropriate, but strict accuracy counts them as incorrect. Q042 is additionally labeled `current_snapshot` even though it asks about both versions; that metadata should be corrected in a future benchmark version.
5. **Q038 and Q041 are completeness-sensitive.** Both B and C are partial on Q038; A and B are partial on Q041. These are not ambiguous questions, but they demand exact multi-part wording and produce partial credit rather than correct/incorrect.
6. **Q012–Q018 are unscorable pending items.** They have no gold answers or gold evidence and are skipped by the runner. They must not be counted as failures.
7. **Q010 and Q011 are outside C's verified-version design.** C refuses them; Q011's refusal is explicitly called unnecessary because the question asks for a printed Act date, not a historical Article version. This contributes to C's high abstention count without testing temporal retrieval.
8. **C's audit metadata contains a minor anomaly.** For Q010, Q011, Q019, and Q020, `C_selected_version_ids` records `174_first_amendment_s8` even though the answers refuse and the questions do not concern Article 174. These rows should be treated as fallback/refusal metadata, not as evidence that C selected Article 174 for those questions. They do not affect the Q021–Q031 temporal counts.
9. **Held-out refusal coding was corrected.** B has five scored content refusals (Q033, Q035, Q036, Q040, Q042), not seven; Q041 is partial with refusal-like wording, and Q034 is a wrong-version answer. The earlier "7" counted refusal-like language rather than the scored flag.
10. **Retrieval telemetry is incomplete.** B's top-5 lists exist for development but not for held-out; C's selector telemetry was not persisted. Recall@K and version selection are therefore partly citation-based proxies.

### 5.3 Does the benchmark support the research question?

**Yes, narrowly.** It supports a within-Article-174 test of whether verified-version filtering improves version selection and substantive answer correctness at the 1951-06-18 transition, plus a small prospective check on ten Article 174 items.

**No, broadly.** It does not support claims about the full Constitution, general legal QA, or temporal RAG across many Articles, because:

- only Article 174 has verified historical versions;
- 7 development questions remain pending;
- 13 of 25 eligible development questions are not Article 174 temporal items;
- the temporal subset is 11 questions from one transition;
- three held-out items require a two-version capability C does not have;
- token usage and full retrieval arrays were not recorded.

### 5.4 Development vs held-out

Development results include current-text and amendment questions outside C's verified coverage; they therefore measure a mixture of general answer quality and temporal coverage. Held-out results are all Article 174 but include three structurally out-of-scope comparison items. The two sets must not be pooled. The held-out set is prospective in execution order but not an independent blinded external test, because Article 174 versions and boundary behavior were developed before the questions were authored.

## 6. Task 4 — Final results table

The paper-ready table is in `results/evaluation/phase2_proposed_final_results_table.md`. Compact summary:

| Metric | A (Base LLM) | B (Static RAG) | C (Temporal RAG) |
|---|---:|---:|---:|
| Development strict, frozen n=25 | 16/25 = 64.0% | 15/25 = 60.0% | 9/25 = 36.0% |
| Development adjudicated substantive, n=24 | 16/24 = 66.7% | 14/24 = 58.3% | 11/24 = 45.8% |
| Development adjudicated answered-only | 16/24 = 66.7% | 14/17 = 82.4% | 11/11 = 100.0% |
| Article 174 temporal validity, Q021–Q031 | 7/11 = 63.6% | 5/11 = 45.5% | 11/11 = 100.0% |
| Article 174 temporal substantive, Q021–Q031 | 4/11 = 36.4% | 3/11 = 27.3% | 11/11 = 100.0% |
| Held-out strict, n=10 | 5/10 = 50.0% | 2/10 = 20.0% | 6/10 = 60.0% |
| Held-out answered-only | 5/9 = 55.6% | 2/5 = 40.0% | 6/7 = 85.7% |
| Citation fully supported, development | N/A | 14/18 = 77.8% | 9/11 = 81.8% (temporal) |
| Chunk Recall@5, development | N/A | 12/14 = 85.7% | NOT RECORDED (version-level 11/11) |
| Unsupported-claim rate | NOT RECORDED (pilot 2/13) | NOT RECORDED (pilot 0/13) | NOT RECORDED |
| Correct/expected abstention, development | 0/1 | 3/7 | 12/14 |
| Correct/expected abstention, held-out | 0/1 | 5/5 | 3/3 |
| Wrapper time, development mean/median | 5.75 / 4.50 s | 6.81 / 6.85 s | 3.30 / 4.99 s |
| Wrapper time, held-out mean/median | 4.80 / 4.55 s | 6.18 / 6.26 s | 5.37 / 5.05 s |
| API/token usage | NOT RECORDED | NOT RECORDED | NOT RECORDED |

## 7. Task 5 — Final research interpretation

### 7.1 What Temporal RAG demonstrably improves

On the development Article 174 subset Q021–Q031, C:

- selected the expected version in 11/11 cases, versus A 7/11 and B 5/11;
- produced substantively correct answers in 11/11 cases, versus A 4/11 and B 3/11;
- produced fully supported citations in 9/11 cases, versus B 3/11 (3/8 among B's citation-bearing answers);
- correctly abstained on Q032 beyond the evidence cutoff, while B answered with current text despite the reference date exceeding the documented coverage.

The temporal-substantive differences are statistically significant in unadjusted exact McNemar tests (C vs A p=0.0156; C vs B p=0.0078). The version-selection difference is significant for C vs B (p=0.0313) but not C vs A (p=0.125).

### 7.2 Where it does not improve

- **Overall development accuracy:** C 11/24 (45.8%) is lower than A 16/24 (66.7%) and B 14/24 (58.3%); the paired differences are not significant (p=0.359 and p=0.648).
- **Held-out strict accuracy:** C 6/10 (60.0%) is descriptively higher than A 5/10 (50.0%) and B 2/10 (20.0%), but the paired differences are not significant (A vs C p=1.000; B vs C p=0.125).
- **Coverage:** C refuses 13/24 substantive development questions and 3/10 held-out questions. Strict accuracy counts those refusals as not correct.
- **Two-version comparison:** C cannot answer Q040–Q042, which require both the original and substituted versions; its three appropriate abstentions are scored incorrect under strict accuracy.
- **Latency:** C is not reliably faster on answered questions. Its all-question mean is lower only because abstentions skip generation; on answered-only development pairs, A vs C is not significant (p=0.240). Held-out C is slower than A (p=0.0195) and faster than B (p=0.0273), but these are wrapper times, not model latency.

### 7.3 Why it underperforms on some measurements

1. **Verified coverage is narrow.** Only Article 174 has two verified historical records. C must abstain for Articles 14, 19, 21, 21A, and 45, and for the 86th Amendment Act items, because those lack verified temporal versions in its evidence set. This is mostly a coverage limitation, but two of the refusals (Q010, Q011) were avoidable: Q010 is a fallback-evidence miss and Q011 asks for a printed Act date, not a historical Article version. Neither is a wrong-version error.
2. **The benchmark is mostly non-temporal.** 13 of 25 eligible development questions are current-text, amendment, or date items. C's abstentions on them depress its whole-set strict score while testing little about temporal retrieval.
3. **Strict accuracy penalizes safe abstention.** C's abstentions are not substantive correct answers by the rubric, even when they are the correct behavior under its coverage constraint.
4. **Single-date retrieval cannot compare two versions.** Q040–Q042 require evidence from two versions at once. C retrieves only the version eligible on the reference date, so its refusals are structurally predictable.
5. **B's static corpus lacks the original 1949 text.** B's low temporal score is partly a corpus limitation: it cannot retrieve the original Article 174 wording, so it often abstains or gives replacement text. Its citations resolve, but they support the wrong version for the question.
6. **Scoring corrections matter.** The frozen C score (9/25) understates its adjudicated substantive result (11/24) because of the Q021/Q026 display-artifact errors. Conversely, B's frozen 15/25 includes Q031, which the adjudication found substantively incomplete. The paper must not mix layers.

### 7.4 What conclusions are scientifically justified

Justified, with explicit scope:

- Within this benchmark's Article 174 temporal subset, verified-version filtering is associated with better version selection and substantive answer correctness than the base LLM or static RAG. The unadjusted paired tests support this on Q021–Q031.
- C's citation support on that subset is descriptively higher than B's, and C's Q032 coverage abstention is the expected behavior.
- C's abstention policy is safe under its coverage constraint: it does not invent answers when verified evidence is absent.
- The result is a feasibility/pilot finding about one Article and one transition, not a general claim about constitutional temporal QA.

Not justified:

- That Temporal RAG is more accurate overall on the 25-question development set or the 10-question held-out set.
- That the temporal advantage generalizes to other Articles, other amendments, or the full Constitution.
- That the held-out set is an independent confirmatory test.
- That the latency differences establish a performance advantage.
- That any result establishes legal validity or replaces source verification.
- That the differences are robust to multiple-comparison correction or larger samples.

### 7.5 Limitations that must be disclosed

- n=11 temporal, n=24 overall, n=10 held-out; single Article and single transition.
- Manual scoring, no blinding, no inter-annotator reliability.
- Held-out questions authored after Article 174 development; prospective but not independent.
- C's selector telemetry and B's held-out retrieval arrays were not persisted; version selection and Recall@K are partly proxies.
- No token, request, or cost data.
- Wrapper time is not model latency.
- Seven development questions are pending and unscorable.
- Q032 is a coverage control, not a substantive item.
- Q040–Q042 require a two-version capability outside C's design.
- Frozen and adjudicated scoring layers differ; the paper must declare the layer.
- Multiple exploratory tests; p-values and CIs are fragile.
- The static index and corpus are frozen; only Article 174 historical coverage is verified.

## 8. Task 6 — Deliverables and approval

Created:

- `results/evaluation/phase2_final_evaluation_report.md` (this report)
- `results/evaluation/phase2_proposed_final_results_table.md` (paper-ready table)

Not modified:

- raw run JSONL, benchmark question files, canonical records, frozen static index, score CSVs, `metrics.json`, existing research conclusion, or paper.
- No API call, no index rebuild, no staging/commit/push.

**Awaiting approval before any paper/conclusion edit or any new experiment.**
