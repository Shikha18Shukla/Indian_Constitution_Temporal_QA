# DeepEval Live Evaluation Report

- **Run ID:** `20261203T150842Z-ac2e5d0e`
- **Execution window:** 2026-12-03T15:08:44.058081+00:00 to 2026-12-03T15:09:03.580799+00:00 (UTC)
- **DeepEval:** 4.3.7
- **Generator / judge:** `gemini-3.5-flash-lite` / `gemini-3.5-flash-lite`
- **Run directory:** `results/deepeval/runs/20261203T150842Z-ac2e5d0e`

## Outcome

The harness attempted all **11 substantive questions (Q021?Q031)**. System C retrieved eligible evidence for each but Gemini generation failed for every question because the client could not resolve the API host (`[Errno 11001] getaddrinfo failed`). Each question logged three bounded connection attempts, for **33 failed connection attempts total**. There were **0 generated answers**, **0 completed answer evaluations**, and no successful Gemini response. This is an execution failure, not a measured answer-quality result.

The run summary records 0 question passes, 11 failures, and 0 incomplete results. Its 0/11 pass rate is an execution-level aggregation: it must not be presented as answer accuracy. Answer correctness, completeness, citation support, and judge metrics are unavailable because there were no generated answers.

## Per-question outcomes

| Question | Expected version | Selected expected version | Retrieved chunks from expected version | Generation | Metrics |
|---|---|---:|---:|---|---|
| Q021 | `174_original_1949` | Yes | 1 (yes) | Failed: DNS resolution | Not scored |
| Q022 | `174_original_1949` | Yes | 1 (yes) | Failed: DNS resolution | Not scored |
| Q023 | `174_original_1949` | Yes | 1 (yes) | Failed: DNS resolution | Not scored |
| Q024 | `174_first_amendment_s8` | Yes | 1 (yes) | Failed: DNS resolution | Not scored |
| Q025 | `174_first_amendment_s8` | Yes | 1 (yes) | Failed: DNS resolution | Not scored |
| Q026 | `174_first_amendment_s8` | Yes | 1 (yes) | Failed: DNS resolution | Not scored |
| Q027 | `174_first_amendment_s8` | Yes | 1 (yes) | Failed: DNS resolution | Not scored |
| Q028 | `174_first_amendment_s8` | Yes | 1 (yes) | Failed: DNS resolution | Not scored |
| Q029 | `174_original_1949` | Yes | 1 (yes) | Failed: DNS resolution | Not scored |
| Q030 | `174_first_amendment_s8` | Yes | 1 (yes) | Failed: DNS resolution | Not scored |
| Q031 | `174_first_amendment_s8` | Yes | 1 (yes) | Failed: DNS resolution | Not scored |

**Deterministic pre-generation checks:** the expected verified version was selected for **11/11** questions; all retrieved chunk(s) for **11/11** questions belonged to that expected version. This confirms selection and evidence retrieval for this run, not successful end-to-end answers. The harness temporal pass count remains 0/11, because its end-to-end temporal pass requires a successful generated answer.

## Metric results

| Metric | Threshold | Scored | Not applicable | Errors | Mean / pass rate |
|---|---:|---:|---:|---:|---|
| ContextualPrecision | 0.70 | 0 | 11 | 0 | Unavailable; Unavailable |
| ContextualRecall | 0.70 | 0 | 11 | 0 | Unavailable; Unavailable |
| ContextualRelevancy | 0.70 | 0 | 11 | 0 | Unavailable; Unavailable |
| AnswerRelevancy | 0.70 | 0 | 11 | 0 | Unavailable; Unavailable |
| Faithfulness | 0.70 | 0 | 11 | 0 | Unavailable; Unavailable |
| Correctness | 0.70 | 0 | 11 | 0 | Unavailable; Unavailable |
| CitationSupport | 0.70 | 0 | 11 | 0 | Unavailable; Unavailable |

All seven configured metrics are **not applicable for all 11 questions** because pipeline generation failed before a substantive answer existed. No score is imputed as zero or treated as passing. DeepEval judge requests were not issued; therefore no judge API metrics, token usage, or judge cost are available. Context passages and prompts produced before the failed generation are preserved in the run records.

## Q032 abstention control

Q032 (reference date 2026-05-02; evidence cutoff 2026-05-01) expected `beyond_evidence_coverage`; actual status `abstained`, reason `beyond_evidence_coverage`. Correct abstention: **True**. Selected versions: `[]`; retrieved chunk IDs: `[]`; prompt present: `False`; evidence exposed to retrieval/generation: `False`. It was an abstention-control pass, separate from substantive answer scores.

## Errors, artifacts, and integrity

- Native System C log contains **12** rows: 11 question outcomes and one Q032 control outcome.
- Substantive questions: each has three `ConnectError` attempts with no HTTP status; final error is `Gemini network request failed: [Errno 11001] getaddrinfo failed`.
- Retrieval chunks, selected version IDs, half-open interval/evidence coverage metadata, generation prompts, attempt details, and final errors are retained in the native JSONL and structured results JSON. No raw answer was returned for Q021?Q031.
- Stored result summary recomputation matches: **True**.

| Frozen artifact | SHA-256 | Result |
|---|---|---|
| `benchmark/questions.json` | `da991b43f616bbe9c48c56f7335ea09c5773d9a60e0fd02e362331202865ee1a` | MATCH |
| `processed/canonical/article_versions_pilot.json` | `c15a559cd91bd364a7408983ff86f3fbbfa75ba72d151828fedd7497df596611` | MATCH |
| `processed/static_rag/index.sqlite3` | `42502e3cc66fa72bd4c288c440098b2a1e617e291a96cf9aad22acd4f2587adb` | MATCH |
| `results/deepeval/deepeval_dataset.json` | `e915307d73c94977a9054bb86aa02d60417ab8a77545f4571a40928e9dc9e947` | MATCH |
| `results/deepeval/deepeval_abstention_controls.json` | `7c05ae7d4810ae480df674a4f5f3868cd0b4023e2684f02c243b7aea4cea85a7` | MATCH |

The Static RAG corpus snapshot identifier remains `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424`; its SQLite file hash is unchanged. Benchmark/canonical/dataset/control hashes also match. No benchmark, canonical record, index, or historical A/B/C output was edited by this run.

## Dependency and test notes

DeepEval **4.3.7** imported successfully. Focused harness tests passed **15/15**; full project tests passed **191/191** before the live run. To make the harness work with DeepEval 4.3.7, `include_reason` was removed from the two `GEval` constructors because that installed API does not accept it; other configured metrics retain their reason support.

`pip check` reports an unresolved dependency conflict: `huggingface-hub 1.24.0` requires `click>=8.4.2,<9`, while installed Click is 8.3.3. It also reports `lib50 3.1.4` requires `attrs<21`, while attrs is 26.1.0. No packages were changed to address these conflicts. The 191-test suite passed, and this run successfully constructed metrics and retrieved context; however, Gemini DNS failure prevented generation and judge execution.

## Reproducibility

Run command:

```powershell
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m evaluation.deepeval_harness --execute-live --confirm-external-api-usage --judge-model gemini-3.5-flash-lite
```

This run must not be silently rerun or combined with another attempt. Any future execution should receive a new run ID and preserve this run unchanged.

## Output files

- Structured run results: `results/deepeval/runs/20261203T150842Z-ac2e5d0e/deepeval_results.json`
- Native System C records: `results/deepeval/runs/20261203T150842Z-ac2e5d0e/system_c_native.jsonl`
- Run report: `results/deepeval/runs/20261203T150842Z-ac2e5d0e/deepeval_final_report.md`
- Frozen answer dataset: `results/deepeval/deepeval_dataset.json`
- Frozen Q032 control: `results/deepeval/deepeval_abstention_controls.json`
