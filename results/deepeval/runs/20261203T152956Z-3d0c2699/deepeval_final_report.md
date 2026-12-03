# DeepEval Run Report ? 2026-12-03

**Run ID:** `20261203T152956Z-3d0c2699`  
**System:** System C — Temporal RAG  
**Generation model:** `gemini-3.5-flash-lite`  
**Judge:** Gemini Developer API via DeepEval GeminiModel; `gemini-3.5-flash-lite`; temperature 0.0  
**DeepEval version:** 4.3.7 (verified in the approved interpreter before execution; package version is not embedded in this run JSON)  
**Run window (UTC):** 2026-12-03T15:29:57.971630+00:00 to 2026-12-03T15:42:51.221306+00:00  
**Generation settings:** `{"max_output_tokens": 1024, "max_retries": 2, "request_timeout_seconds": 45, "retry_backoff_seconds": 1.0, "temperature": null}`

## Run outcome

- Substantive questions: 11 (Q021?Q031). Generation succeeded for 10; failed for 1; pipeline abstentions 0.
- Saved aggregate question statuses: 0 pass, 5 fail, 6 incomplete. These aggregate statuses require all applicable configured metrics; they are not human answer-correctness judgments.
- Temporal pipeline outcome: 10/11 end-to-end passes. System C selected the expected Article 174 version and retrieved its version-specific chunk in each question row (11/11); Q031 did not complete generation, so this does not make it a successful end-to-end answer.
- Q032 separate control: True; reference date 2026-05-02, cutoff 2026-05-01, reason `beyond_evidence_coverage`. No version, chunk, or generation prompt/evidence was exposed.
- DeepEval metrics are model-judge measurements, not human-adjudicated ground truth. Missing/error metrics are excluded from scored denominators, not counted as zero or passing.

## Per-question results

| ID | Date | Expected / selected version | Generation | Question status | Retrieved chunks | Citation resolution | ContextualPrecision | ContextualRecall | ContextualRelevancy | AnswerRelevancy | Faithfulness | Correctness | CitationSupport |
|---|---|---|---|---|---:|---|---|---|---|---|---|---|---|
| Q021 | 1951-06-17 | 174_original_1949 / 174_original_1949 | succeeded | incomplete | 1 | all_resolved | ERROR (503 UNAVAILABLE) | 1.00 PASS | 1.00 PASS | ERROR (503 UNAVAILABLE) | ERROR (503 UNAVAILABLE) | 1.00 PASS | ERROR (503 UNAVAILABLE) |
| Q022 | 1951-06-17 | 174_original_1949 / 174_original_1949 | succeeded | incomplete | 1 | all_resolved | ERROR (503 UNAVAILABLE) | ERROR (503 UNAVAILABLE) | ERROR (503 UNAVAILABLE) | ERROR (503 UNAVAILABLE) | 1.00 PASS | 1.00 PASS | 1.00 PASS |
| Q023 | 1951-06-17 | 174_original_1949 / 174_original_1949 | succeeded | fail | 1 | all_resolved | 1.00 PASS | 1.00 PASS | 0.50 FAIL | ERROR (503 UNAVAILABLE) | 0.00 FAIL | ERROR (503 UNAVAILABLE) | 1.00 PASS |
| Q024 | 2026-05-01 | 174_first_amendment_s8 / 174_first_amendment_s8 | succeeded | incomplete | 1 | all_resolved | 1.00 PASS | 1.00 PASS | ERROR (503 UNAVAILABLE) | 1.00 PASS | 1.00 PASS | 1.00 PASS | ERROR (503 UNAVAILABLE) |
| Q025 | 2026-05-01 | 174_first_amendment_s8 / 174_first_amendment_s8 | succeeded | fail | 1 | no_answer_citation | ERROR (503 UNAVAILABLE) | 1.00 PASS | 0.50 FAIL | 1.00 PASS | 1.00 PASS | 1.00 PASS | N/A |
| Q026 | 2026-05-01 | 174_first_amendment_s8 / 174_first_amendment_s8 | succeeded | incomplete | 1 | all_resolved | 1.00 PASS | 1.00 PASS | 1.00 PASS | ERROR (503 UNAVAILABLE) | ERROR (503 UNAVAILABLE) | 1.00 PASS | ERROR (503 UNAVAILABLE) |
| Q027 | 2026-05-01 | 174_first_amendment_s8 / 174_first_amendment_s8 | succeeded | fail | 1 | all_resolved | 0.00 FAIL | 0.00 FAIL | ERROR (503 UNAVAILABLE) | 1.00 PASS | ERROR (503 UNAVAILABLE) | 1.00 PASS | ERROR (429 RESOURCE_EXHAUSTED) |
| Q028 | 2026-05-01 | 174_first_amendment_s8 / 174_first_amendment_s8 | succeeded | fail | 1 | all_resolved | ERROR (429 RESOURCE_EXHAUSTED) | ERROR (429 RESOURCE_EXHAUSTED) | 0.00 FAIL | 1.00 PASS | ERROR (503 UNAVAILABLE) | 1.00 PASS | 1.00 PASS |
| Q029 | 1951-06-17 | 174_original_1949 / 174_original_1949 | succeeded | incomplete | 1 | all_resolved | 1.00 PASS | 1.00 PASS | ERROR (429 RESOURCE_EXHAUSTED) | 1.00 PASS | ERROR (503 UNAVAILABLE) | 1.00 PASS | 1.00 PASS |
| Q030 | 1951-06-18 | 174_first_amendment_s8 / 174_first_amendment_s8 | succeeded | incomplete | 1 | all_resolved | ERROR (503 UNAVAILABLE) | 1.00 PASS | 1.00 PASS | 1.00 PASS | ERROR (429 RESOURCE_EXHAUSTED) | ERROR (429 RESOURCE_EXHAUSTED) | 1.00 PASS |
| Q031 | 2026-05-01 | 174_first_amendment_s8 / 174_first_amendment_s8 | failed | fail | 1 | no_answer_citation | N/A | N/A | N/A | N/A | N/A | N/A | N/A |

## Metric aggregates

| Metric | Scored | Pass | Fail | Mean score | Pass among scored | Errors | N/A |
|---|---:|---:|---:|---:|---:|---:|---:|
| ContextualPrecision | 5/11 | 4 | 1 | 0.8000 | 80.0% | 5 | 1 |
| ContextualRecall | 8/11 | 7 | 1 | 0.8750 | 87.5% | 2 | 1 |
| ContextualRelevancy | 6/11 | 3 | 3 | 0.6667 | 50.0% | 4 | 1 |
| AnswerRelevancy | 6/11 | 6 | 0 | 1.0000 | 100.0% | 4 | 1 |
| Faithfulness | 4/11 | 3 | 1 | 0.7500 | 75.0% | 6 | 1 |
| Correctness | 8/11 | 8 | 0 | 1.0000 | 100.0% | 2 | 1 |
| CitationSupport | 5/11 | 5 | 0 | 1.0000 | 100.0% | 4 | 2 |

Threshold: 0.70 for each configured metric. The pass-rate denominator is only records with a score; it excludes errors and N/A. Across 11?7 = 77 metric slots, 42 were scored, 27 errored, and 8 were N/A.

## Errors and review points

- Q031 generation failed with Gemini `429 RESOURCE_EXHAUSTED` due to the free-tier `generate_content` requests-per-minute quota (limit 15); answer is null and metrics are unavailable. It is preserved as failed and was not retried in this report.
- Across metric evaluation, the recorded aggregate contains 27 metric errors: 21 `503 UNAVAILABLE` high-demand errors and 6 `429 RESOURCE_EXHAUSTED` quota errors. They remain errors, not zero scores.
- Q027 illustrates the difference between plausible/correctness-judged content and evidence support: the answer attributes the substitution to First Amendment Section 8, while the retrieved Article text itself does not establish that operation. Contextual precision and recall scored 0.00; CitationSupport metric returned an error, so no judged citation-support result is available for this row.
- Q023 Faithfulness scored 0.00 and ContextualRelevancy 0.50; Q025 had no answer citation and CitationSupport is N/A; Q028 ContextualRelevancy scored 0.00. These are judge outputs and warrant manual legal review.
- Judge token usage, API cost, and latency were not reliably recorded in the run artefacts; unavailable.

## Actual generated answers

### Q021 ? 1951-06-17

**Question:** What exact operative text did Article 174 contain on 17 June 1951?

**Answer:**

```text
Based on the verified evidence applicable for the reference date of 17 June 1951, the exact operative text of Article 174 was:

"174. (1) The House or Houses of the Legislature of the State shall be summoned to meet twice at least in every year, and six months shall not intervene between their last sitting in one session and the date appointed for their first sitting in the next session. (2) Subject to the provisions of clause (1), the Governor may from time to time— (a) summon the House or either House to meet at such time and place as he thinks fit; (b) prorogue the House or Houses; (c) dissolve the Legislative Assembly." [temporal-b866c870df1726976fa0a678]
```

**Retrieved chunk IDs:** temporal-b866c870df1726976fa0a678  
**Selected versions:** 174_original_1949  
**Citation resolution:** all_resolved  
**Error:** None

### Q022 ? 1951-06-17

**Question:** Under the original Article 174, how often had the State Legislature to meet, and what maximum gap was specified?

**Answer:**

```text
Under the original Article 174, the House or Houses of the Legislature of the State had to be summoned to meet at least twice in every year [temporal-b866c870df1726976fa0a678]. The maximum gap specified was that six months should not intervene between their last sitting in one session and the date appointed for their first sitting in the next session [temporal-b866c870df1726976fa0a678].
```

**Retrieved chunk IDs:** temporal-b866c870df1726976fa0a678  
**Selected versions:** 174_original_1949  
**Citation resolution:** all_resolved  
**Error:** None

### Q023 ? 1951-06-17

**Question:** What powers did clause (2) give the Governor under Article 174 on 17 June 1951?

**Answer:**

```text
Based on the verified temporal evidence for 17 June 1951, clause (2) of Article 174 provided that, subject to the provisions of clause (1), the Governor may from time to time:

(a) summon the House or either House to meet at such time and place as he thinks fit;  
(b) prorogue the House or Houses;  
(c) dissolve the Legislative Assembly.  

[temporal-b866c870df1726976fa0a678]
```

**Retrieved chunk IDs:** temporal-b866c870df1726976fa0a678  
**Selected versions:** 174_original_1949  
**Citation resolution:** all_resolved  
**Error:** None

### Q024 ? 2026-05-01

**Question:** What inter-session interval rule appears in the replacement Article 174 as of 1 May 2026?

**Answer:**

```text
Based on the verified evidence for Article 174 as of 1 May 2026, the inter-session interval rule is that six months shall not intervene between the last sitting of the House in one session and the date appointed for its first sitting in the next session [temporal-52328e6b839e4aae3dd6b302].
```

**Retrieved chunk IDs:** temporal-52328e6b839e4aae3dd6b302  
**Selected versions:** 174_first_amendment_s8  
**Citation resolution:** all_resolved  
**Error:** None

### Q025 ? 2026-05-01

**Question:** Under Article 174 as of 1 May 2026, what may the Governor do under clause (2)?

**Answer:**

```text
Based on the verified evidence applicable as of 1 May 2026, under clause (2) of Article 174, the Governor may from time to time:
(a) prorogue the House or either House;
(b) dissolve the Legislative Assembly.
```

**Retrieved chunk IDs:** temporal-52328e6b839e4aae3dd6b302  
**Selected versions:** 174_first_amendment_s8  
**Citation resolution:** no_answer_citation  
**Error:** None

### Q026 ? 2026-05-01

**Question:** What is the complete operative wording of the substituted Article 174 shown in the official Constitution edition as on 1 May 2026?

**Answer:**

```text
Based on the verified temporal evidence as on 1 May 2026, the complete operative wording of the substituted Article 174 is:

174. Sessions of the State Legislature, prorogation and dissolution.—(1) The Governor shall from time to time summon the House or each House of the Legislature of the State to meet at such time and place as he thinks fit, but six months shall not intervene between its last sitting in one session and the date appointed for its first sitting in the next session. (2) The Governor may from time to time— (a) prorogue the House or either House; (b) dissolve the Legislative Assembly. [temporal-52328e6b839e4aae3dd6b302]
```

**Retrieved chunk IDs:** temporal-52328e6b839e4aae3dd6b302  
**Selected versions:** 174_first_amendment_s8  
**Citation resolution:** all_resolved  
**Error:** None

### Q027 ? 2026-05-01

**Question:** What operation did Section 8 of the Constitution (First Amendment) Act, 1951 perform on Article 174?

**Answer:**

```text
Based on the provided verified temporal evidence, Section 8 of the Constitution (First Amendment) Act, 1951 substituted Article 174 [temporal-52328e6b839e4aae3dd6b302].
```

**Retrieved chunk IDs:** temporal-52328e6b839e4aae3dd6b302  
**Selected versions:** 174_first_amendment_s8  
**Citation resolution:** all_resolved  
**Error:** None

### Q028 ? 2026-05-01

**Question:** From what date did the Section 8 substitution of Article 174 take effect?

**Answer:**

```text
Based on the verified temporal evidence provided, the Section 8 substitution of Article 174 took effect from **18-6-1951** (June 18, 1951) [temporal-52328e6b839e4aae3dd6b302].
```

**Retrieved chunk IDs:** temporal-52328e6b839e4aae3dd6b302  
**Selected versions:** 174_first_amendment_s8  
**Citation resolution:** all_resolved  
**Error:** None

### Q029 ? 1951-06-17

**Question:** Which Article 174 version was in force on 17 June 1951, and what annual-meeting rule did it state?

**Answer:**

```text
Based on the verified temporal evidence for the reference date of 17 June 1951, the version of Article 174 in force was the original 1949 version (`version=174_original_1949`) [temporal-b866c870df1726976fa0a678].

Regarding the annual-meeting rule, it stated that:
* The House or Houses of the Legislature of the State shall be summoned to meet at least twice in every year [temporal-b866c870df1726976fa0a678].
* Six months shall not intervene between their last sitting in one session and the date appointed for their first sitting in the next session [temporal-b866c870df1726976fa0a678].
```

**Retrieved chunk IDs:** temporal-b866c870df1726976fa0a678  
**Selected versions:** 174_original_1949  
**Citation resolution:** all_resolved  
**Error:** None

### Q030 ? 1951-06-18

**Question:** Which wording of Article 174 applied beginning on 18 June 1951?

**Answer:**

```text
Based on the verified temporal evidence for the interval beginning on 1951-06-18, the wording of Article 174 is as follows:

"174. Sessions of the State Legislature, prorogation and dissolution.—(1) The Governor shall from time to time summon the House or each House of the Legislature of the State to meet at such time and place as he thinks fit, but six months shall not intervene between its last sitting in one session and the date appointed for its first sitting in the next session. (2) The Governor may from time to time— (a) prorogue the House or either House; (b) dissolve the Legislative Assembly." [temporal-52328e6b839e4aae3dd6b302]
```

**Retrieved chunk IDs:** temporal-52328e6b839e4aae3dd6b302  
**Selected versions:** 174_first_amendment_s8  
**Citation resolution:** all_resolved  
**Error:** None

### Q031 ? 2026-05-01

**Question:** As of 1 May 2026, which verified Article 174 version and operative rule does the documented record support?

**Answer:**

```text
[No answer: generation failed; see preserved error in deepeval_results.json.]
```

**Retrieved chunk IDs:** temporal-52328e6b839e4aae3dd6b302  
**Selected versions:** 174_first_amendment_s8  
**Citation resolution:** no_answer_citation  
**Error:** Gemini rate limit or quota error: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. \n* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 15, model: gemini-3.5-flash-lite, description: Generate content requests per minute limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.\nPlease retry in 9.466480985s.', 'status': 'RESOURCE_EXHAUSTED', 'details': [{'@type': 'type.googleapis.com/google.rpc.Help', 'links': [{'description': 'Learn more about Gemini API quotas', 'url': 'https://aistudio.google.com/docs/rate-limits'}]}, {'@type': 'type.googleapis.com/google.rpc.QuotaFailure', 'violations': [{'description': 'Generate content requests per minute limit exceeded on Free Tier. See https://aistudio.google.com/docs/rate-limits.', 'quotaMetric': 'generativelanguage.googleapis.com/generate_content_free_tier_requests', 'quotaId': 'GenerateRequestsPerMinutePerProjectPerModel-FreeTier', 'quotaDimensions': {'model': 'gemini-3.5-flash-lite', 'location': 'global'}, 'quotaValue': '15'}]}, {'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': '9s'}]}}

## Frozen-input integrity

| Input | SHA-256 |
|---|---|
| `benchmark/questions.json` | `da991b43f616bbe9c48c56f7335ea09c5773d9a60e0fd02e362331202865ee1a` ? MATCH |
| `processed/canonical/article_versions_pilot.json` | `c15a559cd91bd364a7408983ff86f3fbbfa75ba72d151828fedd7497df596611` ? MATCH |
| `processed/static_rag/index.sqlite3` | `42502e3cc66fa72bd4c288c440098b2a1e617e291a96cf9aad22acd4f2587adb` ? MATCH |
| `results/deepeval/deepeval_dataset.json` | `e915307d73c94977a9054bb86aa02d60417ab8a77545f4571a40928e9dc9e947` ? MATCH |
| `results/deepeval/deepeval_metrics_config.json` | `029041eddf48f9d664049c354be654ff6a8374edb97fbe6161fe0db13d948d28` ? MATCH |
| `results/deepeval/deepeval_abstention_controls.json` | `7c05ae7d4810ae480df674a4f5f3868cd0b4023e2684f02c243b7aea4cea85a7` ? MATCH |

Static index snapshot ID: `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424`.

Raw run artefacts were not altered. This report is a human-readable rendering of the saved run JSON/JSONL; it does not rerun generation or judging.
