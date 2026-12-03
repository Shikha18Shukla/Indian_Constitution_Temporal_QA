# Final result analysis — Temporal-Aware Constitutional QA

## Executive summary

The project implements three paired systems—Base LLM (A), fixed-corpus Static RAG (B), and verified-version Temporal RAG (C)—and demonstrates temporal selection on one provision: Article 174. The saved Article 174 development subset shows higher temporal-validity accuracy for C than A or B (11/11 vs 7/11 and 5/11). This is a narrow development result, not evidence of whole-Constitution performance. The ten-question prospective run is small and not independent or blinded. The overall research conclusion remains **inconclusive for general claims**, with descriptive evidence supportive of C on the studied Article 174 temporal cases.

## Research objective and methods

Research question: for date-dependent questions about selected provisions of the Constitution of India, does version-aware retrieval improve temporal validity and citation correctness relative to a Base LLM and Static RAG?

- **A — Base LLM:** Gemini generation receives the question and date, with no retrieval.
- **B — Static RAG:** retrieves from the frozen, non-temporal corpus/index and generates with Gemini.
- **C — Temporal RAG:** first filters to verified versions whose half-open legal interval contains the reference date and whose evidence coverage includes that date, then retrieves and generates from eligible evidence. Missing supported evidence leads to abstention.

The reference methodology is Cymbler, Guez and Fabre, *Temporal Misgrounding in Legal RAG: A Versioned-Corpus Benchmark for French Tax Law*, arXiv:2608.09393. The Indian project borrows the comparative design concept; it does not reproduce the French corpus or expert-reviewed experiment. [Paper PDF](https://arxiv.org/pdf/2608.09393).

## Data and source coverage

The freeze manifest is `processed/full_corpus/phase0_reproducibility_manifest.json` (187 hashed files). The frozen static index snapshot is `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424`; it has 1,123 chunks and was not rebuilt. The inventory reads the local consolidated Constitution edition dated as of 2026-05-01, the 1949 image scan and available amendment PDFs.

| Inventory measure | Observed count | Interpretation |
|---|---:|---|
| Article identifiers in consolidated Contents | 504 | Distinct candidates, excluding an explanatory note |
| Body Article heading candidates | 493 | Machine-extracted; not legally/structurally confirmed |
| Contents-only / body-only identifiers | 13 / 2 | Contents-only entries have null text; body-only identifiers are 132A and 371B |
| Clause/sub-clause candidates | 1,368 | Heuristic extraction candidates |
| Schedule heading/sequence candidates | 12 | Includes a sequence-gap candidate for the absent Second Schedule heading |
| Schedule entry candidates | 858 | Heuristic extraction candidates |
| Amendment operation candidates | 160 | Across 123 Article identifiers; not verified legal events |
| Numbered Acts 1–106 available/missing | 18 / 88 | Four local Acts (101, 102, 103, 105) lack extractable text layers |
| Candidate version dataset | 2,910 | Six canonical records + 2,744 current-text candidates + 160 amendment candidates |
| Explicit status counts in candidate dataset | 2 verified, 4 partial, 2,904 unverified | Generated candidates are not eligible for System C |

The two verified records are Article 174 only: original wording `[1950-01-26, 1951-06-18)` with evidence through 1951-06-17, and First Amendment Section 8 replacement `[1951-06-18, null)` with evidence through 2026-05-01. The open legal interval is not evidence of validity after the evidence cutoff. Article 21A and Article 45 remain partially verified. The 1949 original Constitution PDF is image-only; no OCR was represented as verified. `articles.json` (274 rows) and `articles_clean.json` (421 rows) overlap on 272 IDs; 263 overlapping texts differ after whitespace normalization, so neither was selected as authoritative.

![Article/provision extraction candidates](charts/provision_verification_inventory.png)

![Candidate version status](charts/version_verification_status.png)

## Experimental setup and scoring

Development benchmark Q001–Q032 has 25 suitable questions and seven pending questions. The successful development execution ID is `20261031T073135193342Z-58165fa8`; its manifest ID is `e6546e0d74b90e3e05a0581954ea0163fcab80033552d23bcec9b16c54ad3f6d`.

Prospective Q033–Q042 execution ID is `20261031T084946583103Z-5efff8b3`; manifest ID is `b87ac71c2a5b1c9190a270aadf61302942ae422dad5acf40bb8a601dea2809cd`. It completed 30 system-question runs (10/system), with zero failures. It is **not independent or blinded**: Article 174 and System C were used during development.

Strict answer correctness requires all expected key facts and no material contradiction; abstentions count as not correct. Answered-only accuracy excludes content-level refusals and is reported separately. Temporal validity is separately adjudicated for Q021–Q031. Citation support is based on resolved source chunks/evidence; a correct version citation alone is not equivalent to a complete correct answer. Wrapper execution time is the recorded latency; API tokens and cost are unavailable.

## Results

### Answer correctness

| Set and metric | A | B | C |
|---|---:|---:|---:|
| Development strict accuracy, frozen pre-adjudication, n=25 | 16/25 (64.0%) | 15/25 (60.0%) | 9/25 (36.0%) |
| Development adjudicated substantive accuracy, n=24 (Q032 excluded) | 16/24 (66.7%) | 14/24 (58.3%) | 11/24 (45.8%) |
| Development answered-only accuracy | 16/24 (66.7%) | 15/18 (83.3%) | 9/11 (81.8%) |
| Prospective Q033–Q042 strict accuracy, n=10 | 5/10 (50.0%) | 2/10 (20.0%) | 6/10 (60.0%) |
| Prospective answered-only accuracy | 5/9 (55.6%) | 2/5 (40.0%) | 6/7 (85.7%) |

Strict answer accuracy is not temporal-validity accuracy. Differences in abstention rates affect answered-only denominators. The n=25 row is the frozen pre-adjudication layer; the n=24 row is the authoritative adjudicated overlay. Q032 is a coverage control and is excluded from n=24.

![Frozen pre-adjudication development strict answer accuracy](charts/answer_accuracy_development.png)

![Development versus prospective accuracy](charts/development_vs_prospective.png)

### Temporal validity and citation support

On the development Article 174 temporal subset Q021–Q031, temporal-validity results were A 7/11 (63.6%), B 5/11 (45.5%), C 11/11 (100%). C's correct-version evidence was established via the citation-ID mapping audit; direct selector telemetry was not persisted for all benchmark records.

Fully supported answer citation results for the same subset were B 3/11 and C 9/11; A has no citations by design. On the full development run, 18 B responses had citations: 14 fully supported, four partially supported, zero unsupported. No common citation metric is applicable to A.

![Article 174 temporal validity](charts/temporal_validity_article174.png)

![Article 174 citation support](charts/citation_support_article174.png)

### Abstentions and error analysis

Development strict scoring includes 10 System C wrapper-level abstentions (nine questions without verified applicable versions and Q032 beyond evidence coverage) plus four completed outputs whose answer text refused. These are distinct. In the prospective run, wrappers completed all 30 runs; scored `content_refusal=True` counts were A 1, B 5 and C 3. Five B answers carry the flag (Q033, Q035, Q036, Q040, Q042); Q041 also says the original text is unavailable but is scored partial, and Q034 is scored `incorrect_wrong_version`. The earlier B 7 figure counted refusal-like language rather than the scored flag. C's refusals Q040–Q042 were evidence-limited because comparison questions required original text not available in the date-eligible replacement-only evidence.

Observed issues include: A's wrong-version or unsupported historical claims; B retrieving consolidated replacement passages when original text was needed and refusing where context was inadequate; and C's inability to make a two-version comparison when its single-date retrieval provides only the eligible version. Correct version choice does not ensure complete generation.

![Abstention counts](charts/abstention_rates.png)

![Prospective response adjudication](charts/heldout_error_categories.png)

See [error analysis](error_analysis.md) and [per-question prospective scores](heldout_per_question_scores.csv).

## Interpretation

The development Article 174 subset is descriptively supportive of version-aware temporal retrieval for temporal validity: C achieved 11/11 compared with 7/11 for A and 5/11 for B. C also had more fully supported citations than B in this subset (9/11 vs 3/11). However, this does not establish a general improvement across constitutional law. The ten prospective cases are small, were added after Article 174 system development, and show mixed answer correctness: C 6/10 strict, versus A 5/10 and B 2/10. C's appropriate abstentions on comparison questions illustrate a design/evidence constraint rather than a wrong-version selection.

Therefore the hypothesis is **inconclusive as a general research claim**, with a narrow supportive signal on the single Article 174 development subset. No causal or statistically generalizable claim is made.

## Limitations and next work

1. Only Article 174 has verified historical versions; C cannot answer most historical Constitution questions and correctly abstains.
2. Machine extraction candidates are not confirmed full constitutional coverage. Amendment operations and current text candidates remain unverified.
3. 88 numbered Amendment Acts are missing locally; four available PDFs lack text layers.
4. The prospective set is not blinded/independent; no qualified external legal adjudication is recorded.
5. Full top-k retrieval evidence and selector telemetry are missing from some raw outputs; recall@k is not computable there.
6. Only one Gemini generation model was compared; token/cost usage is not saved.
7. The study does not establish complete legal histories through today; the 2026-05-01 consolidated snapshot is a bounded source snapshot.

Next priority is to obtain missing primary amendment Acts and commencement evidence, verify provision-level text/intervals with human legal review, and only then add verified records to System C. A later confirmatory set should be authored and reviewed independently after version data is frozen.

## Reproducibility files

- Freeze: `processed/full_corpus/phase0_reproducibility_manifest.json`
- Inventory coverage: `processed/full_corpus/coverage_report.json`
- Full inventory builder/validator: `processed/full_corpus/build_inventory.py`, `processed/full_corpus/validate_inventory.py`
- Evaluation generator and outputs: this directory, including `generate_analysis.py`, `metrics.json`, `comparison.csv`, `experiment_manifest.json`, `heldout_per_question_scores.csv`, `error_analysis.md`, and `charts/`
- Development run: `results/benchmark_runs/e6546e0d74b90e3e05a0581954ea0163fcab80033552d23bcec9b16c54ad3f6d/20261031T073135193342Z-58165fa8/`
- Prospective run: `results/benchmark_runs/held_out_article174/b87ac71c2a5b1c9190a270aadf61302942ae422dad5acf40bb8a601dea2809cd/20261031T084946583103Z-5efff8b3/`
- Methodology comparison: `docs/base_paper_methodology_mapping.md`
- Submission status and human review items: `submission/project_completion_status.md`

## Full-corpus completion update (2026-11-04)

The inventory builder and validator were rerun against the 20 local source PDFs. The results remain 2,744 unverified current-text provision candidates, 506 Article identifier candidates (493 body heading candidates, 13 unresolved Contents-only entries), 1,368 heuristic clause/subclause candidates, 12 Schedule heading candidates, and 858 heuristic Schedule-entry candidates. No whole-Constitution provision has completed structural and legal human review; therefore the number of fully reviewed extracted provisions is **0**. This does not mean no text was extracted: it means none of the broad inventory is promoted as a legally validated provision.

The local source inventory still contains 18 Amendment Act PDFs, of which 14 have a text layer and four do not; 88 numbered Acts from 1–106 remain absent. Three official-domain PDF URL discovery leads (Acts 1, 2 and 106) are recorded in `processed/full_corpus/amendment_source_coverage.json`; they were not downloaded or compared with local files. The local attempt failed at DNS resolution. The official collection page's indexed count of 114 is recorded as a collection-page observation only and does not establish complete coverage of numbered Acts 1–106. No OCR tool or Python OCR package was available, and no OCR was installed or run. See `processed/full_corpus/missing_amendment_sources.json`.

The software checks passed on Python 3.10.9: 119 project tests, 11 full-corpus tests (9 inventory + 2 current-text evaluation), 19 canonical-versioning tests, the 32-question development validator (25 eligible, seven pending), the 10-question prospective Article 174 validator, and the React production build. Python 3.11 currently reports 20 teardown PermissionError errors on temporary SQLite files, with no assertion failures. The frozen Static RAG index remains SHA-256 `42502e3cc66fa72bd4c288c440098b2a1e617e291a96cf9aad22acd4f2587adb` with corpus snapshot `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424`.

The final submitted PowerPoint at `submission/Temporal_RAG_Result_Analysis.pptx` matches its Artifact Tool import/layout validation receipt (SHA-256 `b0b096355d77f8d83255880bf2e41ffc57423b7d85ab8efc7d4636420839a9b7`). The package checks recorded 15 slides, 15 speaker-note parts and five charts with zero structural/layout findings. Microsoft PowerPoint is not installed. LibreOffice Impress 25.8.4.2 successfully converted the submitted deck to a 15-page PDF after using an isolated profile; all pages were rendered and visually reviewed. Artifact Tool also imported and rendered all 15 slides. Native Microsoft PowerPoint opening therefore remains unverified.

