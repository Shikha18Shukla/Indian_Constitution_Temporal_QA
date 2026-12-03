# DeepEval integration report

## Status

**Integration implemented and locally tested; no DeepEval judge evaluation has been run.** The optional DeepEval dependency is absent from the configured Python 3.10.9 interpreter and was not installed. No Gemini API calls were made.

## Actual entry point and outputs

The evaluation harness invokes `systems.system_c.run_experiment`, the same callable used by System C's CLI after its CLI loads shared `GenerationSettings`, the canonical corpus, and `FastEmbedEncoder`. The harness pins the dataset source hash, loads that exact `article_versions_pilot.json`, constructs the same CPU embedding encoder, and passes question text/reference date unchanged. System C's function continues to apply verified-only, half-open interval and evidence-coverage filtering before retrieval. Its returned record is the source for actual output, prompt, retrieved passages and metadata.

The harness redirects `run_experiment`'s JSONL output to its own run folder. It stores native pipeline records and a normalized per-question JSON object with actual answer, chunks and IDs, source provenance, selection/exclusion decision, temporal assessment, abstention/error, and each metric's score/pass/reason. It never creates a replacement context or fabricated answer. A failed/abstained pipeline call is retained and receives explicit non-applicable judge metric entries rather than being dropped or scored as a substantive answer.

## Dataset provenance

The immutable snapshot contains 11 verified Article 174 answerable items, Q021–Q031. Their benchmark questions, expected answers, evidence excerpts/source references and expected version IDs are copied unchanged from the verified benchmark and matched against the verified canonical record and date coverage. Q032 is listed as excluded from answer scoring because it has no expected substantive answer, and is frozen separately as `deepeval_abstention_controls.json` (SHA-256 `7c05ae7d4810ae480df674a4f5f3868cd0b4023e2684f02c243b7aea4cea85a7`). An approved live run executes Q032 through System C separately and records the expected `beyond_evidence_coverage` abstention, confirming no selected version, retrieved chunk/ID, or prompt reached generation. Dataset SHA-256: `e915307d73c94977a9054bb86aa02d60417ab8a77545f4571a40928e9dc9e947`. The manifest also fixes source benchmark and canonical hashes.

The test questions were already used in development; this DeepEval layer is not a new held-out benchmark and cannot provide independent confirmation. No expected legal content was synthesized.

## Metrics and interpretation

The config freezes seven 0.70 thresholds: Contextual Precision, Contextual Recall, Contextual Relevancy, Answer Relevancy, Faithfulness (ambiguous claims penalized), G-Eval Correctness, and G-Eval Citation Support. Citation Support receives only passages whose IDs actually occur in the answer and resolve to that run's retrieved evidence. Missing citations are a deterministic failure candidate; unresolvable citations are not mapped or fabricated. Deterministic legal interval/coverage/version/evidence checks are separate and must not be replaced by LLM-judge scores. Per-question records preserve metric score, pass/fail and judge reason. Summary aggregation reports each metric's n, pass/fail/errors, mean and pass rate, plus fixed-dataset question pass/fail/incomplete totals and manual-review IDs.

Conventional precision@k/recall@k is not claimed because gold evidence IDs and Temporal Index chunk IDs are not a common identifier space for this sample. DeepEval contextual metrics are model judgments and do not equal conventional retrieval precision/recall. “Faithfulness” also does not itself establish that an answer is legally true or fully supported by primary sources; reviewers must inspect judgments, actual text, citations and authoritative evidence.

## Judge/API readiness

Current DeepEval documentation supports Gemini models directly and permits an explicit `GeminiModel(model=..., api_key=...)`. The integration passes the project's already configured `GEMINI_API_KEY` without exposing it or altering `.env`. It defaults to the same shared model as System C and uses judge temperature 0.0. Using the same model for generation and judging can create correlated evaluation bias; scores must be presented as a supplementary diagnostic, not independent validation.

The configured Python is 3.10.9. DeepEval was not installed; optional `requirements-deepeval.txt` pins 4.3.7. Local tests validate adapter logic with mock objects and do not validate the external package import or API. Installing the optional dependency and any actual judge/generation requests require approval. Expected size is 11 questions, up to 11 generation requests with existing retries (maximum 33 attempts) and 66–77 judge metric measurements depending on citation presence; DeepEval internal request counts vary. Token use/cost is not reliably knowable before a live run and must not be invented.

## Files added

- `evaluation/__init__.py`
- `evaluation/deepeval_harness.py`
- `tests/test_deepeval_harness.py`
- `requirements-deepeval.txt` (optional, not installed)
- `results/deepeval/deepeval_dataset.json`
- `results/deepeval/deepeval_dataset_manifest.json`
- `results/deepeval/deepeval_abstention_controls.json` and its manifest
- `results/deepeval/deepeval_metrics_config.json`
- `results/deepeval/deepeval_evaluation_plan.md`
- `results/deepeval/deepeval_integration_report.md`

No production code, benchmark input, canonical record, benchmark output, SQLite database/index, or `.env` was changed.

## Local validation

See the final response for exact local test results. All harness tests use local fixtures or read-only benchmark/canonical source files; they do not call Gemini. Dataset/control snapshot freeze and validation made zero API requests. The separate control validator confirms Q032 is exactly 2026-05-02 against the inclusive 2026-05-01 cutoff. The full external evaluation remains unrun and must not be described as passed.

## References checked

- DeepEval's [RAG evaluation guide](https://deepeval.com/guides/guides-rag-evaluation) recommends separating retriever and generator metrics and says reference-based contextual metrics need expected outputs.
- Official [Contextual Precision](https://deepeval.com/docs/metrics-contextual-precision), [Contextual Recall](https://deepeval.com/docs/metrics-contextual-recall), [Contextual Relevancy](https://deepeval.com/docs/metrics-contextual-relevancy), [Faithfulness](https://deepeval.com/docs/metrics-faithfulness), [Answer Relevancy](https://deepeval.com/docs/metrics-answer-relevancy), and [Gemini integration](https://deepeval.com/integrations/models/gemini) documentation were checked for inputs, model configuration and behaviors.
- DeepEval's Gemini integration supports direct provider configuration. The selected explicit model remains configurable rather than relying on a process-wide DeepEval CLI setting.
