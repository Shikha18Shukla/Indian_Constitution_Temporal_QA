# DeepEval evaluation plan — System C Article 174 pilot

## Objective and scope

This is an additional evaluation layer over the **existing System C Temporal RAG pipeline**. It does not introduce a fourth experimental system, change retrieval/generation behavior, or replace the project's legal-source checks. The bounded data set is the eleven verified and answerable Article 174 development questions Q021–Q031. They cover the verified original/replacement versions and the 18 June 1951 transition. These questions are development data already used to test the system, so DeepEval results are diagnostic/re-analysis, not an independent held-out result.

Q032 is intentionally outside judge metrics and frozen as a separate abstention-control snapshot (`deepeval_abstention_controls.json`, SHA-256 `7c05ae7d4810ae480df674a4f5f3868cd0b4023e2684f02c243b7aea4cea85a7`). Its deterministic expected outcome is C abstention on 2026-05-02 because the replacement record cutoff is inclusive through 2026-05-01. The live harness runs this control through the same System C pipeline separately from the 11 answer-scored questions, and records whether selected versions, retrieved chunks/IDs, or a generation prompt were present.

## Existing pipeline interface

- CLI entry: `python -m systems.system_c ask ...`.
- Reused callable: `systems.system_c.run_experiment(question_id, question, reference_date, settings, api_key, corpus, embedder, ..., output_path=...)`.
- The function gates versions in `TemporalCorpus.select_with_exclusions` before constructing `TemporalArticleIndex`, then selects version-specific chunks, builds the existing `build_temporal_prompt`, generates through shared Gemini settings, and returns/logs a record.
- Its result exposes raw answer, retrieved chunk text and IDs, score/rank fields, Article/provision, source metadata, version ID, interval, evidence cutoff, verification status, selected/excluded candidates, temporal resolution, abstention reason, prompt, timings, model/settings, and errors.
- The harness calls the same function and redirects its native JSONL record to a new DeepEval run folder. It does not append to `results/system_c/runs.jsonl` or write into the application/API history.

## Frozen question data and ground truth

`deepeval_dataset.json` is a deterministic immutable snapshot made from:

- benchmark `benchmark/questions.json`, SHA-256 `da991b43f616bbe9c48c56f7335ea09c5773d9a60e0fd02e362331202865ee1a`;
- canonical `processed/canonical/article_versions_pilot.json`, SHA-256 `c15a559cd91bd364a7408983ff86f3fbbfa75ba72d151828fedd7497df596611`.

It contains Q021–Q031 with their unchanged question, reference date, expected answer, verified key facts, verified gold excerpts/source references, expected version ID and the corresponding canonical record. The manifest records hashes and excluded control Q032. No wording or gold content has been generated or edited for this snapshot. Q001–Q020 are omitted because most lack verified historical version ground truth in the temporal corpus. Q033–Q042 are omitted because they are prospective but already used for a live held-out evaluation and cannot be presented as fresh DeepEval test data.

Ground truth is source-backed for the bounded Article 174 timeline, but this is not a legal expert's general assessment of constitutional interpretation. It also represents one Article and one transition only.

## Metrics and thresholds (frozen before any judge evaluation)

Each applicable DeepEval metric has a 0.70 threshold. A metric passes at score >= 0.70; higher is better. This predeclared threshold follows the current DeepEval documentation's examples and is a screening threshold, not a legal-validity standard.

| Metric | Dimension | LLM judged? | Per-item requirements / limits |
|---|---|---:|---|
| Contextual Precision | Are useful passages ranked ahead of irrelevant ones? | Yes | Question, expected answer and actual ordered context. |
| Contextual Recall | Does retrieved context cover the answer evidence? | Yes | Question, expected answer and actual ordered context. |
| Contextual Relevancy | Is the retrieved context relevant to the question? | Yes | Question and actual context; not a substitute for gold-passage recall. |
| Answer Relevancy | Does the answer address the question? | Yes | Question and actual answer. |
| Faithfulness | Are answer claims aligned with the retrieved passages? | Yes | Actual answer/context; `penalize_ambiguous_claims=True` to avoid treating unsupported ambiguous claims as faithful by default. Still not legal-source verification. |
| Correctness (G-Eval) | Does the answer match expected legal facts without material omission/version/date error? | Yes | Question, actual answer and expected answer. Judge screening only; manual legal review remains authoritative. |
| Citation Support (G-Eval) | Do the passages cited in the answer actually support the associated legal claims? | Yes | Evaluated only on passage text resolved from actual answer citation IDs, including recorded source/version locators. Missing or unresolved answer citations fail deterministic citation integrity and make this judge metric not applicable. |

Conventional precision@k/recall@k are **not currently computed**: the verified benchmark's temporal Article gold evidence IDs are mostly source references/excerpts, while the actual Temporal Index creates `temporal-*` chunk IDs. Static-index chunk IDs cannot be compared as if they were temporal-index gold IDs. Do not call DeepEval contextual scores conventional precision/recall.

Deterministic temporal checks are scored separately: expected verified version selected; half-open legal interval contains the reference date; evidence coverage includes the date; verification status is `verified`; and every retrieved chunk belongs to the expected version. All must pass for the temporal check to pass. Legal/source claims remain subject to manual evidence review.

For each item, the overall status is pass only if every applicable DeepEval metric meets threshold and deterministic temporal checks pass. A metric error or non-answer is incomplete/fail as specified in the machine config; incomplete questions remain in the fixed 11-question denominator and are not passes. Every question and every metric receives an explicit status; failures are not dropped.

## Judge configuration and API implications

- DeepEval provider: Gemini Developer API using `deepeval.models.GeminiModel`.
- Judge defaults to the shared `GEMINI_MODEL_NAME` / project model (`gemini-3.5-flash-lite`) and can be overridden with `--judge-model` or `DEEPEVAL_GEMINI_MODEL_NAME`.
- The harness passes the existing `GEMINI_API_KEY` directly to the DeepEval model constructor; it does not require printing the key, modifying `.env`, setting a second credential, or using Confident AI hosting.
- Judge temperature is explicitly 0.0. This is separate from unchanged System C generation settings.
- Python 3.10.9 is already used by this project; current DeepEval documentation describes Python 3.9+ support. DeepEval is not installed in the checked interpreter, and no package was installed for this task. Optional pin: `deepeval==4.3.7` in `requirements-deepeval.txt`; import/runtime compatibility remains unverified until installed.
- Full evaluation entails up to 11 System C generation calls (at most 33 attempts under the existing two-retry cap), a separate deterministic Q032 System C abstention-control call (expected to make zero generation calls), and six baseline LLM-judged metric measurements per answer plus up to one citation-support measurement when the answer contains resolvable citations (66–77 metric measurements). Each DeepEval metric can make a variable number of internal judge requests; judge retry behavior and actual token use depend on the package/provider. Exact request count, token use, and dollar cost therefore cannot be estimated reliably from local artifacts. Google pricing/model availability must be checked immediately before approval/execution.
- No judge call was made. User approval is required before dependency installation and the full external-model run.

## Reproducible commands

Freeze/validate the local dataset without model calls:

```powershell
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m evaluation.deepeval_harness --freeze-dataset
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m evaluation.deepeval_harness
```

After explicit approval, install the optional evaluator dependency and run the fixed 11-question answer set plus its separate Q032 abstention control:

```powershell
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m pip install -r requirements-deepeval.txt
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m evaluation.deepeval_harness --execute-live --confirm-external-api-usage --judge-model gemini-3.5-flash-lite
```

Each execution writes under `results/deepeval/runs/<run-id>/` with a separate System C native JSONL, full per-question metric results, retrieved passages, temporal metadata, reasons, hashes and summary. The existing run logs, benchmarks and index remain read-only.
