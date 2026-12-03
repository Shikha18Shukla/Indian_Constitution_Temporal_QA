# Presentation speaker notes

These notes accompany `Temporal_RAG_Result_Analysis.pptx`. Figures are descriptive results from the saved runs; the prospective questions are not blinded or independent, and no full-Constitution temporal experiment was run.

## Slide 1 — Title
Introduce the project and the question: whether date-aware evidence retrieval improves temporal validity and source support for selected Indian constitutional provisions. Set the scope: an Article 174 pilot, not full-Constitution historical coverage.

## Slide 2 — Problem and motivation
Explain that a legally correct provision can still be wrong for a particular date. A current consolidated text alone does not prove what applied historically. The project therefore separates legal validity intervals from the dates through which source evidence is supported.

## Slide 3 — Methodology reference
The reference study is Cymbler, Guez and Fabre, “Temporal Misgrounding in Legal RAG: A Versioned-Corpus Benchmark for French Tax Law,” arXiv:2608.09393. Our project maps its date-indexed retrieval and paired baseline concepts, but does not reproduce its French corpus, expert review, data scale or multi-model experiment. Source: https://arxiv.org/pdf/2608.09393.

## Slide 4 — Three-system design
All systems receive the same question and reference date. A is the Base LLM with no retrieval; B retrieves from the frozen current-text index; C filters to verified legal versions and evidence coverage before retrieval. C abstains when a reliable eligible version is unavailable.

## Slide 5 — Architecture
Walk from question/date to system-specific evidence and answer. Emphasize that temporal filtering occurs before retrieval and generation. The static index remains unchanged and has no temporal version filtering.

## Slide 6 — Corpus inventory
The consolidated source is the 2024 edition marked “As on 1st May, 2026.” Its Contents has 504 distinct Article identifier candidates. The body parser found 493 Article-heading candidates; 13 Contents-only entries have null text and two body-only identifiers need review. The inventory also has 1,368 heuristic clause/sub-clause candidates and 858 heuristic Schedule entries. The 2,910-record version dataset has 2 verified, 4 partially verified and 2,904 unverified records. See `processed/full_corpus/coverage_report.json` and README.

## Slide 7 — Implementation
The local pipeline retains source PDF, page and extracted text; maps amendment-operation candidates; creates unverified candidates without elevating their legal status; and applies verified-only selection in System C. Existing application and three-system implementations are preserved.

## Slide 8 — Evaluation design
The development benchmark has 32 records: 25 eligible and seven pending. The later Article 174 set has ten cases. Metrics must be separated: strict answer correctness, temporal validity, citation support, and abstention. No tokens/cost were recorded; latency is wrapper execution time.

## Slide 9 — Development accuracy
Strict correctness: A 16/25, B 15/25, C 9/25. These are the frozen pre-adjudication scores; the adjudicated n=24 overlay excluding Q032 is A 16/24, B 14/24, C 11/24, and slide 11 reports the adjudicated temporal subset. These counts include abstentions as not correct. Answered-only results differ because of different refusal rates; they should not be treated as directly equivalent without that caveat. The 10 C run-level abstentions and content refusals are separate categories.

## Slide 10 — Prospective Article 174 run
The successful prospective execution is `20261031T084946583103Z-5efff8b3`: ten runs per system, 30 completed, zero failed. Strict answer correctness from conservative manual adjudication: A 5/10, B 2/10, C 6/10. This is a prospective question set, not a blinded independent test.

## Slide 11 — Temporal validity and citations
On the development Article 174 subset Q021–Q031, temporal validity was A 7/11, B 5/11, C 11/11. Citation support in that subset: B 3/11 and C 9/11; A has no citations by design. C’s held-out evidence IDs map to expected versions, but runner JSONL did not preserve independent selector telemetry. Do not conflate selected version with answer correctness.

## Slide 12 — Errors and refusals
Discuss baseline wrong-version and unsupported-extra-claim examples, Static RAG's inability to surface original wording in some questions, and C's Q040–Q042 evidence-limited refusals when comparison required a second version. Appropriate abstention is safe behavior, but it is not a substantive correct answer. The held-out scored content-refusal flags are A 1, B 5, C 3; B Q041 is a partial answer with refusal-like wording, and B Q034 is scored wrong-version.

## Slide 13 — Completion and limitations
There are 2,910 records in the candidate version dataset: two verified Article 174 versions, four partially verified canonical records for Articles 21A/45, and 2,904 unverified current-text/event candidates. This is not whole-Constitution historical coverage. The static index is 1,123 chunks and remains frozen.

## Slide 14 — Next work
Prioritize primary-source acquisition, page-level amendment transcription, commencement evidence, exhaustive history checks, independent legal review and a genuinely independent question set. Expand eligibility only when text, interval and evidence coverage are all supported.

## Slide 15 — Conclusion
The small Article 174 development subset supports the value of temporal version selection for temporal validity, but overall evidence remains inconclusive for broad claims. The next step is legally verified coverage across multiple provisions and independent evaluation, not extrapolation from the pilot.

## Source notes for legal claims
- Original Article 174: original Constitution scan, PDF p. 106, printed p. 89; visually transcribed source note `results/evaluation/article_174_original_text_verification.md`.
- First Amendment replacement: First Amendment Act, Section 8, local PDF p. 4; see `results/evaluation/article_174_timeline_verification.md`.
- Current consolidated Article 174 and transition annotation: official consolidated Constitution snapshot dated 2026-05-01; locators are recorded in the canonical ledger/records. The snapshot is not evidence beyond its as-of date.
- Article 21A commencement evidence: India Code indexed S.O. 427(E) text-view reference, not a locally inspected Gazette page image; Article 21A remains partially verified.

