# Minimum remaining experiments for paper completion

This is a prospective plan only. No experiment, benchmark, API call, or data change was performed for this plan.

## What the saved results can already support

The final development run and separate Q033–Q042 prospective run support descriptive paper tables for:

- Development strict correctness on the adjudicated n=24 set (Q032 excluded): A 16/24, B 14/24, C 11/24.
- Primary temporal validity on development Q021–Q031: A 7/11, B 5/11, C 11/11; C selected the expected version 11/11.
- Prospective strict correctness on Q033–Q042: A 5/10, B 2/10, C 6/10; C selected expected versions 10/10, but this set is not independent or blinded.
- Citation resolution and the existing manual citation-support review on the development run.
- Q032 as a separate evidence-coverage abstention control (C abstained at 2026-05-02, one day after the supported-through date).

These results do not support a whole-Constitution claim. No token or cost comparison is possible because usage is not recorded.

## Prioritized minimal work

### 1. Complete paper-level manual adjudication using already saved outputs (no API calls)

Before running anything, freeze a scoring protocol and identify two independent reviewers if available. Reconcile only saved items; do not alter questions, gold answers, or raw output files.

| Item | Exact questions / systems | Denominator | Metrics and required decision |
|---|---|---:|---|
| Verify current development adjudication | Q001–Q031 × A/B/C; Q032 separately | 24 substantive Q/system; Q032 one control Q/system | Confirm answer/key-fact judgments and keep abstentions distinct. Preserve current adjudication as the primary score layer unless a documented reviewer correction is approved in a separate overlay. |
| Citation support for development Article 174 | Q021–Q031 × B/C; A has no citations by design | 11 Q/system | For each claim, record cited evidence, ID resolution, support/partial/unsupported/missing citation; verify the existing B 3/11 and C 9/11 full-support counts. Do not use ID resolution as support. |
| Prospective held-out answer and temporal review | Q033–Q042 × A/B/C | 10 Q/system | Existing answer scoring is available. Add only a separate, blinded reviewer annotation of temporal state, version selection, source support and refusal appropriateness; report selection separate from answer correctness. Do not tune systems on these questions. |
| Unsupported-claim annotation | All substantive answers in the two saved runs | Development n=24/system and held-out n=10/system, with refusals marked separately | Predefine claim segmentation and label each factual legal claim as supported/unsupported/contradicted/not assessable against cited/retrieved or gold primary sources. Rate denominator is claims, not answers. Calculate a rate only after annotation. |
| Retrieval assessment from saved evidence | Development Q021–Q031 × B/C; held-out Q033–Q042 only where native logs preserve top-k | 11 B questions for current manual evidence-at-5 measure; 10 held-out rows only if full top-k confirmed | Reproduce evidence recall using a question-specific gold-source passage set; distinguish complete-evidence recall from any-relevant-passage hit. Mark unavailable where logs do not preserve retrieved text/IDs. |

This work may improve report defensibility, but it does not turn the prospective set into an independent confirmation. The manuscript should report the existing developmental/held-out relationship accurately.

### 2. Only if a confirmatory experiment is required: freeze an independent source-verified test set

Do not run a further “final” A/B/C comparison on Q001–Q042 and label it held out. Those questions have already been used for development, failure analysis, or evaluation. A defensible confirmatory set requires new question IDs, multiple Articles with complete verified timelines, primary-source gold passages, and a prospective freeze before any system output is inspected.

Before execution, pre-register:

1. **Question set and dates:** exact new IDs, wording, reference dates, expected legal version, key facts, primary-source locators, eligibility and any explicit abstention control. Ensure all three systems receive byte-identical question/date inputs.
2. **Systems:** A, B and C only, with unchanged prompts, model (`gemini-3.5-flash-lite`), generation settings, static index snapshot and C verified-only/evidence-coverage rules. Record code revision and prompt/config hashes before calling the API.
3. **Denominators:** strict answer correctness over every eligible item; answered-only correctness over substantive answers; primary temporal validity over date-dependent items; selector accuracy over items with a gold version; citation support over citation-bearing answers and separately over all answers if missing citations count as unsupported; retrieval recall@k over a predeclared gold-passage set; correct abstention over explicitly designated unsupported/cutoff items.
4. **Execution controls:** one bounded live run, no prompt tuning, no automatic indefinite retries, immutable raw JSONL, run manifest, per-system logs, exact model/index/canonical hashes, execution status and elapsed time. Predeclare handling for failures and refusals.
5. **Evaluation:** blinded manual/rule-based scoring with two reviewers or documented adjudication; preserve raw outputs and keep corrections in an overlay. Report counts and uncertainty descriptively; avoid general significance claims with small samples.

No live run should occur until those verified historical versions and primary evidence are ready and the exact question/systems/denominators are approved.

## Run provenance gaps to close for future runs

- Add code commit/tree hash and prompt hash to the run manifest.
- Preserve exact model configuration for each question, including whether temperature was omitted versus set.
- Add answer-level claim annotation fields to the evaluation layer, not system outputs.
- Persist retriever top-k passage IDs/text for the held-out evaluation export (the separate native B log may retain details, but the current score file does not adjudicate them).
- Record usage tokens and API cost only if the provider response reliably supplies them; otherwise leave unavailable.
- Keep run-level abstention, answer-content refusal, failure and pending/skipped as distinct statuses.

## Minimal conclusion

No additional live experiment is necessary to write a carefully qualified pilot paper from the current saved evidence. The minimum necessary work is a paper-focused, independently checked adjudication of citation support, unsupported claims, held-out temporal validity, and retrieval evidence using the saved outputs. A new live benchmark should be reserved for an explicitly independent confirmatory set, not used to retune or re-score the existing study.
