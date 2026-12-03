# Final paper evidence audit

**Scope.** Offline reconciliation of the saved project artifacts for paper preparation. No benchmark or API run was performed. Frozen question sets, raw outputs, scores, canonical records and the Static RAG index were not changed.

## Manuscript availability and experiment layers

No project manuscript draft (`.docx`, `.tex`, or paper draft) was found. The repository has `docs/base_paper_methodology_mapping.md`, which maps a reference methodology; it is not the project paper. The placeholder mapping below follows the section names in the requested paper outline. It cannot identify actual blank tokens or quote manuscript prose.

Do not combine these distinct evidence layers:

| Layer | Run and scope | Execution accounting | Use in paper |
|---|---|---|---|
| Failed initial development attempt | `20261030T171712517974Z-f9e959ff`; 13 eligible questions | A and B failed due to environment/connectivity problems; C abstained; not scored | Infrastructure history only; exclude from performance metrics. |
| Successful exploratory pilot | `20261030T173545036179Z-5d548d32`; 13 eligible | A 13 completed, B 13 completed, C 13 run-level abstentions; 7 pending skipped per system | Historical exploratory report only; do not merge with the final development result. |
| Final development run | `20261031T073135193342Z-58165fa8`; 25 eligible from Q001–Q032, 7 pending | A 25 completed; B 25 completed; C 15 completed + 10 run-level abstentions; zero failures; 7 pending skipped per system. Scored overlay: 75 rows, one per eligible question/system. | Main development evidence, with the adjudicated overlay and Q032 excluded from substantive n=24 metrics. |
| Initial held-out execution attempt | `20261031T083022845114Z-a2028157`; Q033–Q042 | 30 failed; excluded | Transient failed attempt only. |
| Successful prospective held-out run | `20261031T084946583103Z-5efff8b3`; Q033–Q042 | 30 completed (10 per system), zero run failures, wrapper abstentions or skips. Three C answers contain appropriate content refusals. | Separate prospective set; descriptive only, not independent or blinded. |
| Full-corpus saved-run analysis | `results/evaluation/full_corpus/` | Derived from saved runs; no new questions executed and no live calls in its manifest. | Inventory/diagnostic evidence, not a further A/B/C experiment. |

The final development manifest states 32 benchmark records, 25 eligible, pending Q012–Q018, benchmark SHA-256 `da991b43f616bbe9c48c56f7335ea09c5773d9a60e0fd02e362331202865ee1a`, static index snapshot `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424`, and a six-record canonical dataset SHA-256 `c15a559cd91bd364a7408983ff86f3fbbfa75ba72d151828fedd7497df596611`. That frozen temporal dataset contains the two verified Article 174 versions; Article 21A and Article 45 records remain partially verified and excluded. The static index file hash in the final experiment manifest is `42502e3cc66fa72bd4c288c440098b2a1e617e291a96cf9aad22acd4f2587adb`.

Both successful runs used Gemini `gemini-3.5-flash-lite`; temperature was not set (`null`), `max_output_tokens=1024`, request timeout 45 seconds, maximum two retries for transient failures, and 1-second retry backoff. System B used `BAAI/bge-small-en-v1.5`, the frozen 1,123-chunk snapshot above, and top-k 5. System C used verified-only filtering, half-open legal intervals, and evidence-coverage cutoffs. Exact code commit and prompt-version hashes are absent; native logs retain prompt text for most/all successful calls, but the run manifests do not freeze a code revision. This is a reproducibility limitation.

Raw wrapper JSONL counts, summary counts, native per-system logs and score rows were cross-checked. The development score file has exactly 75 rows (25 IDs × 3 systems); each of the three wrapper JSONLs has 32 rows (25 executed plus 7 skipped). The held-out score file has 30 rows and each successful wrapper JSONL has ten. Timestamp-bounded native run logs contain 25 unique question IDs per system in development and ten per system in held-out, including direct System C selector telemetry. No failures were scored as wrong answers.

## Scoring rules and authoritative denominators

The authoritative development score layer is `adjudicated_per_question_scores.csv`, not the frozen pre-adjudication `final_per_question_scores.csv` or its stale summary. Q032 is an evidence-coverage control and excluded from substantive accuracy; this leaves Q001–Q031's eligible subset of 24 questions. Abstentions are incorrect in strict accuracy; answered-only accuracy removes answer-content refusals from its denominator. Correct selection, retrieved evidence, generated-answer correctness, citation-ID resolution, and citation claim support are separate measurements.

| Development measure | A — Base LLM | B — Static RAG | C — Temporal RAG | Denominator / interpretation |
|---|---:|---:|---:|---|
| Strict substantive correctness | 16/24 (66.7%) | 14/24 (58.3%) | 11/24 (45.8%) | Adjudicated Q001–Q031; Q032 excluded. Refusals count not correct. |
| Answered-only correctness | 16/24 (66.7%) | 14/17 (82.4%) | 11/11 (100%) | Substantive answers only; seven B refusals and thirteen C answer-content abstentions excluded. |
| Primary temporal-validity accuracy, Q021–Q031 | 7/11 (63.6%) | 5/11 (45.5%) | 11/11 (100%) | Manual adjudication of the 11 Article 174 date-dependent questions; C selected expected version 11/11. |
| Temporal-subset substantive correctness, Q021–Q031 | 4/11 (36.4%) | 3/11 (27.3%) | 11/11 (100%) | Correct temporal state does not alone establish answer correctness. |
| Fully supported answer citations, Q021–Q031 | Not applicable | 3/11 (27.3%) | 9/11 (81.8%) | A has no retrieval/citation condition; C omitted answer-level citations on Q023 and Q025. |
| System B citation IDs resolving to same-run retrieved passages | Not applicable | 18/18 | Not applicable | Resolution is provenance integrity, not claim-level correctness. |
| System B claim-support audit across citation-bearing answers | Not applicable | 15 fully supported, 3 partial (18 examined) | Not applicable | Existing manual audit after correcting Q026: Q022, Q028, Q032 remain partial; Q026 is content-supported despite extraction brackets. Q032 is a control. This is not a fully standardized independent citation metric. |

Development run-level response accounting differs from score accounting: C has 10 structured/run-level abstentions (Q001–Q009 and Q032), plus four completed outputs with answer-content refusals (Q010, Q011, Q019, Q020). Thus 14 unique C question responses do not contain a substantive answer, while the runner records 10 abstentions and 15 completions; none are API failures. The four content refusals are not coded structured abstentions. For the substantive n=24 subset, C has 11 correct and 13 answer-content abstentions. B has 14 correct, 3 incorrect and 7 content abstentions; A has 16 correct and 8 incorrect. Q032 is reported separately: C correctly abstained `beyond_evidence_coverage` on 2026-05-02, after the 2026-05-01 evidence cutoff; no Article text reached retrieval/generation. A refused; B supplied current wording without evidence for the requested date.

### Prospective held-out results (separate set)

The held-out set Q033–Q042 contains ten Article 174 questions and was written after Article 174/System C development. It is prospective, but not fully independent or blinded.

| Measure | A | B | C | Denominator / interpretation |
|---|---:|---:|---:|---|
| Strict answer correctness | 5/10 (50.0%) | 2/10 (20.0%) | 6/10 (60.0%) | All ten; partial answers and abstentions are not strict-correct. |
| Answered-only correctness | 5/9 (55.6%) | 2/5 (40.0%) | 6/7 (85.7%) | Excludes one A refusal, five B refusals, and three C comparison-question refusals. |
| C selected expected date-eligible version | Not applicable | Not applicable | 10/10 (100%) | Direct native selector telemetry matched to successful run timestamps; not an answer-accuracy metric. |
| Answer-level temporal validity | Not separately scored | Not separately scored | Not separately scored | Do not substitute C's selection accuracy or strict answer correctness for this metric. |
| Citation support / retrieval recall@k | Not applicable | Not adjudicated as a consistent metric | Not adjudicated as a consistent metric | Raw evidence exists in native logs, but no common held-out claim-support/recall adjudication file exists. |

C's three held-out content refusals are Q040–Q042, where the questions require comparing two versions while the date-filtered system supplies only the version eligible at the reference date. They are not runner-level abstentions or failures. C's Q038 is partial. A has a wrong version claim on Q033, an unsupported extra historical claim on Q038 and an incorrect cross-version answer on Q040. B has five content refusals, a wrong-version answer on Q034 and partial responses on Q038/Q041. These are small-sample descriptions, not inferential estimates.

## Placeholder-to-evidence map

| Requested paper item | Supported values / evidence | Exact source and denominator | Further work / limitation |
|---|---|---|---|
| Abstract: sample and comparative outcomes | Development: 25 eligible questions from 32 (7 pending); substantive adjudicated accuracy A 16/24, B 14/24, C 11/24. Q032 is excluded. Prospective: 10 questions, 5/10, 2/10, 6/10 strict. | `results/evaluation/adjudicated_per_question_scores.csv` (75 rows); `results/evaluation/full_corpus/heldout_per_question_scores.csv` (30 rows); manifests and run summaries. | State that held-out is prospective/non-blinded and only Article 174. Do not call either set a full Constitution evaluation. |
| Abstract: citation correctness | Development Q021–Q031: fully supported answer citations B 3/11, C 9/11; B IDs resolve 18/18 in citation-bearing rows; whole-run manual B support after Q026 correction 15 full/3 partial of 18. | `article174_temporal_comparison.md`; `final_failure_analysis.md`; `citation_provenance_audit.md`; adjudicated CSV. | No comparable held-out adjudication; no A citation metric by design. Do not equate resolution with support. |
| Abstract: abstention and leading errors | Development C: ten run-level abstentions plus four completed textual refusals; held-out C: three evidence-scope refusals. Main observed issues include A/B wrong temporal state or incomplete historical evidence and C's inability to answer cross-version comparisons from one date-eligible version. | Raw per-system run JSONLs; adjudicated score CSV; failure analysis; held-out score CSV. | Split structured abstentions, content refusals and API failures. A/B/C had zero failures in successful runs. |
| Section III-C: benchmark size and Articles | Development has 32 items, 25 eligible, seven pending across six target Article IDs (14, 19, 21, 21A, 45, 174). Held-out has ten Article 174 questions. Only Article 174 has verified historical versions in the dataset snapshot used for the final development run. | `benchmark/questions.json`; held-out JSON; final development manifest and canonical hash. | Do not report the later 20-record inventory as the experiment dataset. Clarify “six target Articles” versus “one Article with verified historical timeline.” |
| Table I: temporal validity | A 7/11, B 5/11, C 11/11 on Q021–Q031. C selector 11/11 expected. | `article174_temporal_comparison.md`; `adjudicated_per_question_scores.csv`; timestamp-aligned `results/system_c/runs.jsonl`. | This is the primary metric but only a single-Article development subset; confidence/generalization is limited. |
| Table I: answer correctness | Development adjudicated A 16/24, B 14/24, C 11/24; temporal subset correctness 4/11, 3/11, 11/11. Held-out strict A 5/10, B 2/10, C 6/10. | Adjudicated CSV; held-out score CSV. | Keep development and held-out columns separate. No pooling. |
| Table I: citation correctness | Temporal subset fully supported B 3/11, C 9/11; citation ID resolution B 18/18. | Article 174 comparison and provenance audit. | Broad whole-run citation claim-support metric has historical labels but is not uniformly adjudicated by a formal rubric; mark only the described audit. Held-out support unavailable. |
| Table I: recall@k | System B development manual complete-required-evidence-at-5: 4/11; two additional partial (Q030/Q031); operative Article text 5/9 on the specifically defined Article 174 questions. C expected version evidence retrieved 11/11. | `article174_temporal_comparison.md` per-question review. | These are manual evidence checks, not a general benchmark-native recall@k. Held-out recall@k not adjudicated. |
| Table I: unsupported-claim rate | Not measured with a consistent per-claim annotation denominator. | No structured claim-level annotation file in inspected results. | Requires manual annotation protocol and blinded/reviewer adjudication. Do not compute from “incorrect” count. |
| Table I: correct abstention | Q032 C cutoff control: 1/1 expected; C also abstained for missing verified version on Q001–Q009. Held-out C content abstained on Q040–Q042 for unsupported two-version comparison. | Q032 row in adjudicated CSV and run logs; held-out score notes. | No full abstention-quality metric across all systems/questions has been consistently adjudicated. Do not count abstentions as correct legal answers. |
| Section VI-A: principal comparison | Use development n=24 accuracy plus Q021–Q031 temporal-validity subset; show held-out 10-question results separately. | Exact tables below. | Findings are descriptive; do not assert system superiority generally. |
| Section VI-B: Article 174 qualitative analysis | Exact Article 174 transition: `[1950-01-26, 1951-06-18)` original, evidence through 1951-06-17; replacement `[1951-06-18, null)`, evidence through 2026-05-01. C selected the expected version on all 11 development temporal questions and all ten prospective questions. | Canonical hash in manifest; canonical source evidence and Article 174 comparison. | No validity assertion after evidence cutoff. Q040–Q042 need two versions but C's one-date evidence retrieval does not provide both. |
| Section VI-C / Table II: errors | Development answer judgment counts on n=24: A 8 incorrect; B 3 incorrect + 7 refusals; C 13 refusals and no incorrect substantive answers among 11 substantive responses. Temporal-validity fails: A 4/11, B 6/11 (including no-answer cases), C 0/11. Held-out strict non-correct: A 5/10, B 8/10, C 4/10 (three appropriate refusals + one partial). | Per-question adjudication and comparison files. | “Error category” counts are not mutually exclusive or consistently coded; present as observed examples/counts by status, not a synthetic aggregate rate. |
| Section VII: discussion/limitations | One verified Article timeline, small sample, six target Articles but five are not historically eligible in the frozen temporal dataset; held-out is prospective/non-independent; one live run per set; incomplete claim-support/unsupported-claim measures; no full Constitution temporal coverage. | Manifests, canonical hash, benchmark and audit reports. | State no statistically general claim; no token/cost records; no exact code commit/prompt hash in manifest. |
| Section IX: conclusion | Evidence is **supportive but limited descriptively** for C's temporal validity on Article 174 Q021–Q031; overall/general hypothesis remains **inconclusive**. Held-out C selection was 10/10, answer correctness 6/10, while A/B also answered some correctly. | Article 174 comparison, held-out report/score, research conclusion. | Do not state broad improvement in citation correctness based on the non-independent held-out set. |

## Metrics that must remain unavailable

- **Unsupported-claim rate:** no consistent claim-level labels and denominator.
- **Held-out answer-level temporal-validity accuracy:** not separately adjudicated; C's 10/10 version selection is a different metric.
- **Held-out citation support and retrieval recall@k:** no consistent adjudication table, even though raw evidence logs exist.
- **API token usage and cost:** not recorded.
- **Statistical significance/general population effect:** the Article 174 subset and prospective set are too small and scoped; no confirmatory independent sample.
- **Whole-Constitution historical performance:** not measured; only Article 174 has two verified versions in the frozen experiment dataset.

## Paper-ready source files

- Development run and manifest: `results/benchmark_runs/e6546e0d74b90e3e05a0581954ea0163fcab80033552d23bcec9b16c54ad3f6d/20261031T073135193342Z-58165fa8/`.
- Development benchmark: `benchmark/questions.json`.
- Development score overlay: `results/evaluation/adjudicated_per_question_scores.csv`.
- Frozen original scores and summary (not replaced): `final_per_question_scores.csv`, `final_summary.json`.
- Article 174 detail/adjudication: `article174_temporal_comparison.md`, `final_failure_analysis.md`, `scoring_methodology_note.md`.
- Citation flow/provenance: `citation_provenance_audit.md`.
- Successful prospective run: `results/benchmark_runs/held_out_article174/b87ac71c2a5b1c9190a270aadf61302942ae422dad5acf40bb8a601dea2809cd/20261031T084946583103Z-5efff8b3/`.
- Prospective questions and scores: `benchmark/held_out_article174_questions.json`, `results/evaluation/full_corpus/heldout_per_question_scores.csv`.
- Current synthesis: `updated_research_conclusion.md` and `phase2_final_evaluation_report.md` (check their denominators against this audit before quoting; some narrative sections are stale).
