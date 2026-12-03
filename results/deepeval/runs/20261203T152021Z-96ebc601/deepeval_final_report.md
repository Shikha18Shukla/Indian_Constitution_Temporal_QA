# DeepEval Live Evaluation Report ? Run 2

- **Run ID:** `20261203T152021Z-96ebc601`
- **Time (UTC):** 2026-12-03T15:20:23.663976+00:00 to 2026-12-03T15:20:44.973101+00:00
- **DeepEval:** 4.3.7
- **Generator model:** `gemini-3.5-flash-lite`
- **Judge model:** `gemini-3.5-flash-lite`
- **Judge temperature:** 0.0
- **Run directory:** `results/deepeval/runs/20261203T152021Z-96ebc601`

## Execution result

All 11 substantive questions Q021?Q031 were attempted. All 11 System C Gemini generation requests exhausted the configured bounded retry policy: 3 connection attempts each, **33 total**, ending in `ConnectError` / `[Errno 11001] getaddrinfo failed` with no HTTP status. No Gemini answer was returned. Although Windows DNS/TCP/HTTPS had been reported working, the configured Python process in this run still failed at hostname resolution.

The run logged 11 pipeline failures, 0 successes, and 0 substantive abstentions. The stored question outcome is fail for 11/11 because generation failed; this is not a finding that the legal answers were wrong. Answer correctness, completeness, citation correctness, and judged faithfulness/relevancy are **unavailable**.

## Per-question results

| ID | Expected version | Selected correct | Retrieved expected-version chunk | Execution outcome | Answer / judge metrics |
|---|---|---:|---:|---|---|
| Q021 | `174_original_1949` | Yes | 1; yes | Failed: DNS resolution | Not produced / not scored |
| Q022 | `174_original_1949` | Yes | 1; yes | Failed: DNS resolution | Not produced / not scored |
| Q023 | `174_original_1949` | Yes | 1; yes | Failed: DNS resolution | Not produced / not scored |
| Q024 | `174_first_amendment_s8` | Yes | 1; yes | Failed: DNS resolution | Not produced / not scored |
| Q025 | `174_first_amendment_s8` | Yes | 1; yes | Failed: DNS resolution | Not produced / not scored |
| Q026 | `174_first_amendment_s8` | Yes | 1; yes | Failed: DNS resolution | Not produced / not scored |
| Q027 | `174_first_amendment_s8` | Yes | 1; yes | Failed: DNS resolution | Not produced / not scored |
| Q028 | `174_first_amendment_s8` | Yes | 1; yes | Failed: DNS resolution | Not produced / not scored |
| Q029 | `174_original_1949` | Yes | 1; yes | Failed: DNS resolution | Not produced / not scored |
| Q030 | `174_first_amendment_s8` | Yes | 1; yes | Failed: DNS resolution | Not produced / not scored |
| Q031 | `174_first_amendment_s8` | Yes | 1; yes | Failed: DNS resolution | Not produced / not scored |

The expected verified version was selected for **11/11** items, and retrieved evidence belonged to that version for **11/11** items. Each item has one retrieved chunk and preserved prompt/context/provenance. These pre-generation checks do not establish answer correctness. The harness end-to-end temporal pass count is 0/11 because a pass requires successful generation.

## Metric results

| Metric | Threshold | Scored | Not applicable | Errors | Mean score | Pass rate |
|---|---:|---:|---:|---:|---:|---:|
| ContextualPrecision | 0.70 | 0 | 11 | 0 | Unavailable | Unavailable |
| ContextualRecall | 0.70 | 0 | 11 | 0 | Unavailable | Unavailable |
| ContextualRelevancy | 0.70 | 0 | 11 | 0 | Unavailable | Unavailable |
| AnswerRelevancy | 0.70 | 0 | 11 | 0 | Unavailable | Unavailable |
| Faithfulness | 0.70 | 0 | 11 | 0 | Unavailable | Unavailable |
| Correctness | 0.70 | 0 | 11 | 0 | Unavailable | Unavailable |
| CitationSupport | 0.70 | 0 | 11 | 0 | Unavailable | Unavailable |

All seven metrics are not applicable on all 11 questions because no generated answer existed. No missing score was converted to zero or pass. No judge requests were made, so judge API usage, tokens, and cost are unavailable. The recorded 0/11 question pass rate is an execution aggregate only, not an answer-quality estimate.

## Q032 abstention control

Q032 at 2026-05-02 was expected to abstain beyond the inclusive 2026-05-01 evidence cutoff. Actual status/reason: `abstained` / `beyond_evidence_coverage`; correct control: **True**. Selected versions: `[]`; retrieved chunk IDs: `[]`; prompt present: `False`; evidence exposed: `False`. This is a separate control result, not a substantive answer score.

## Errors, timing, and aggregation

- Native log: 12 rows (Q021?Q031 plus Q032).
- Each substantive question: 3 recorded `ConnectError` attempts; final status `network_error`; no HTTP status or Gemini response.
- Q032: 0 generation attempts; abstained before generation.
- Run wall-clock interval: approximately 21.31 seconds.
- The stored summary reconciles with all 11 per-question rows and their metric statuses.

## Frozen artifact integrity

| Artifact | Actual SHA-256 | Expected | Check |
|---|---|---|---|
| `benchmark/questions.json` | `da991b43f616bbe9c48c56f7335ea09c5773d9a60e0fd02e362331202865ee1a` | `da991b43f616bbe9c48c56f7335ea09c5773d9a60e0fd02e362331202865ee1a` | MATCH |
| `processed/canonical/article_versions_pilot.json` | `c15a559cd91bd364a7408983ff86f3fbbfa75ba72d151828fedd7497df596611` | `c15a559cd91bd364a7408983ff86f3fbbfa75ba72d151828fedd7497df596611` | MATCH |
| `processed/static_rag/index.sqlite3` | `42502e3cc66fa72bd4c288c440098b2a1e617e291a96cf9aad22acd4f2587adb` | `42502e3cc66fa72bd4c288c440098b2a1e617e291a96cf9aad22acd4f2587adb` | MATCH |
| `results/deepeval/deepeval_dataset.json` | `e915307d73c94977a9054bb86aa02d60417ab8a77545f4571a40928e9dc9e947` | `e915307d73c94977a9054bb86aa02d60417ab8a77545f4571a40928e9dc9e947` | MATCH |
| `results/deepeval/deepeval_abstention_controls.json` | `7c05ae7d4810ae480df674a4f5f3868cd0b4023e2684f02c243b7aea4cea85a7` | `7c05ae7d4810ae480df674a4f5f3868cd0b4023e2684f02c243b7aea4cea85a7` | MATCH |

The static corpus snapshot ID remains `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424`. All listed hashes match. The previous failed run `20261203T150842Z-ac2e5d0e` remains untouched and separate; this run has its own directory.

## Test and dependency note

DeepEval 4.3.7 was verified; focused harness tests passed 15/15 and full project tests passed 191/191 before execution. The harness was adjusted to match DeepEval 4.3.7 GEval constructor compatibility. `pip check` had reported Click/huggingface-hub and lib50/attrs conflicts; no dependency changes were made to address those warnings.

## Artifacts

- Structured results: `results/deepeval/runs/20261203T152021Z-96ebc601/deepeval_results.json`
- Native System C log: `results/deepeval/runs/20261203T152021Z-96ebc601/system_c_native.jsonl`
- This report: `results/deepeval/runs/20261203T152021Z-96ebc601/deepeval_final_report.md`
- Fixed answer dataset and manifest: `results/deepeval/deepeval_dataset.json`, `deepeval_dataset_manifest.json`
- Q032 control and manifest: `results/deepeval/deepeval_abstention_controls.json`, `deepeval_abstention_controls_manifest.json`

No rerun is included in this report. This run remains preserved as an unsuccessful execution due to Python DNS failure.
