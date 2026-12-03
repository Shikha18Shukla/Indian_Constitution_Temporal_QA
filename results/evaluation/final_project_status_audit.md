# Final Project Status Audit

**Project:** Temporal-Aware Evidence-Grounded Retrieval for Legal Question Answering: An Indian Constitution Law Study Comparing a Base LLM, Static RAG, and Temporal RAG

**Repository:** `C:\Users\shikh\Desktop\Indian_Constitution_Temporal_QA`

**Audit date:** 2026-12-02

**Repository state audited:** `HEAD` = `014ccd9` (`Complete temporal legal RAG implementation and evaluation`) plus the current uncommitted working tree. The working tree is not clean; see Section 6.7.

**Audit type:** independent, read-only project status audit. No migration, index rebuild, Gemini call, benchmark rerun, or result-file edit was performed. The only project file created by this audit is this report. Temporary analysis scripts live outside the repository at `C:\Users\shikh\AppData\Local\Temp\opencode\audit_api`.

**Overall completion (auditor estimate):** **66.0%** weighted. Engineering workstreams are about **86.0%** complete; research/evidence workstreams are about **46.0%** complete. The calculation and its assumptions are in Section 8.1.

> **Bottom line:** this is a real, working three-system research prototype with a correctly implemented temporal eligibility gate for one Article, two valid saved runs, reproducible retrieval artefacts, a functioning API/UI, and a useful audit trail. It is **not** a confirmatory study and is **not yet submission-clean**: the headline scores are pre-adjudication, the adjudicated scores are not propagated, the held-out set is not independent, only two historical versions are legally verified, several documents contradict each other, and the repository contains a large untracked temporary tree plus a JWT-like token file.

---

## 1. Scope, method, and constraints

### 1.1 What was inspected

- Top-level repository layout, Git status, Git log, ignored/untracked files, and commit contents.
- `README.md`, `docs/base_paper_methodology_mapping.md`, `benchmark/README.md`, `systems/README.md`, `processed/canonical/README.md`, `processed/full_corpus/README.md`, `DEPLOYMENT.md`, `webapp/README.md`, `docs/images/README.md`, and the `submission/` documents.
- Actual source: `systems/system_a.py`, `systems/system_b.py`, `systems/system_c.py`, `systems/static_corpus.py`, `systems/static_index.py`, `systems/temporal_corpus.py`, `systems/temporal_index.py`, `systems/generation_settings.py`, `benchmark/run_benchmark.py`, `webapp/app.py`, and the React/TypeScript frontend.
- Datasets and evidence: `benchmark/questions.json`, `benchmark/held_out_article174_questions.json`, `processed/canonical/article_versions_pilot.json`, `processed/canonical/source_verification_ledger.json`, `processed/full_corpus/provision_versions.json`, `processed/full_corpus/coverage_report.json`, `processed/full_corpus/phase0_reproducibility_manifest.json`, and the frozen SQLite index metadata.
- Experiment outputs: `results/evaluation/final_summary.json`, `final_per_question_scores.csv`, `adjudicated_per_question_scores.csv`, `article174_temporal_comparison.md`, `scoring_methodology_note.md`, `updated_research_conclusion.md`, `citation_provenance_audit.md`, `results/evaluation/full_corpus/metrics.json`, `heldout_per_question_scores.csv`, `comparison.csv`, `final_result_report.md`, `error_analysis.md`, and the raw run directories.
- Submission artefacts: `submission/project_completion_status.md`, `final_submission_checklist.md`, `presentation_speaker_notes.md`, and the 15-slide `Temporal_RAG_Result_Analysis.pptx` package structure/text.

### 1.2 What was run

Read-only or isolated checks:

```powershell
python benchmark/validate_benchmark.py
python benchmark/validate_benchmark.py benchmark/held_out_article174_questions.json
python processed/canonical/validate_article_versions.py processed/canonical/article_versions_pilot.json
python -m unittest discover -s tests -v
python -m unittest discover -s processed/canonical -p 'test_*.py'
python -m unittest discover -s processed/full_corpus -p 'test_*.py'
npx tsc -p tsconfig.app.json --noEmit
npx vite build --outDir C:\Users\shikh\AppData\Local\Temp\opencode\audit_frontend_dist --emptyOutDir
```

The frontend build was directed outside the repository so that `frontend/dist/` was not modified. A local FastAPI `TestClient` was used for `GET /api/health` and `GET /api/history?limit=1`; no `POST /api/compare` was made because that would call Gemini. No project database was opened read-write, no frozen index was rebuilt, and no run JSONL was edited. The unit tests create only temporary SQLite databases outside the project's persisted data paths.

### 1.3 Constraints and meaning of "verified"

- "Verified" in this report means "supported by the repository's own source ledger and validators", not "independently approved by a qualified constitutional-law reviewer." No such external review exists in the repository.
- The base paper's local PDF was not found. Its abstract, venue, and headline numbers were verified from arXiv. The repository's `docs/base_paper_methodology_mapping.md` supplies section-level claims that cannot be independently rechecked from a local PDF copy.
- No OCR was available, so image-only pages and the 1949 Constitution scan could not be text-verified by this audit beyond the repository's recorded visual inspection.
- Where a number is computed by this audit from a per-question CSV, it is labelled **audit-computed**. It is arithmetic from recorded judgments, not a new experiment.

---

## 2. Executive findings

1. **The implementation is real.** Systems A, B, and C exist and are wired into a shared benchmark runner, FastAPI backend, and React UI. The final development run completed 65 calls with 10 System C run-level abstentions and zero failures; the final held-out run completed 30 calls with zero failures and zero wrapper abstentions.
2. **The temporal gate is correctly implemented for the one Article that has data.** Article 174 has two verified versions with half-open intervals and inclusive evidence coverage. Q032 confirms abstention on `2026-05-02` with `beyond_evidence_coverage`. The 34 System C unit tests cover interval boundaries, coverage, partial verification, ambiguous routing, and no-fallback behaviour.
3. **The legal evidence base is extremely narrow.** Six canonical records exist: two verified Article 174 records and four partially verified Article 21A/45 records. The full-corpus candidate dataset has 2,910 records, of which 2,904 are unverified; zero of the 2,744 current-text candidates has completed full legal review. Eighty-eight of the 106 numbered Amendment Acts are absent locally.
4. **There is no single authoritative score table.** The frozen headline uses pre-adjudication scores: A 16/25, B 15/25, C 9/25. The adjudicated overlay changes Q021/Q026 for C and Q031 for B; excluding Q032 gives A 16/24, B 14/24, C 11/24. The README, PPT, submission documents, and scoring note do not consistently use the same layer.
5. **The held-out set is prospective but not independent.** Q033-Q042 were authored after Article 174 and System C had been developed and boundary-tested. The project says this explicitly in several places, but some summaries still describe the run as if it were a confirmatory test.
6. **Citation traceability is better than citation support.** All 18 citation-bearing development B answers resolve to retrieved chunks, but only 14 are fully supported and four are partial. On Q021-Q031, B is 3/11 fully supported and C is 9/11; C omits visible answer citations on Q023 and Q025. Held-out C IDs map to the expected date-eligible version 10/10, but that is a citation-to-record mapping, not selector telemetry or a complete-support measure.
7. **Key measurements are missing.** Retrieval recall@k is not computable from the held-out export; direct selector telemetry was not persisted; tokens/cost are not recorded; isolated Gemini latency is not recorded; no inter-annotator agreement or external legal review exists. The 95% CIs and paired tests can be computed descriptively but are too weak for the paper-level claims the base paper makes.
8. **Software quality is decent but environment-sensitive.** On Python 3.10.9, the project suite is 119/119 passing, canonical is 19/19, and full-corpus is 11/11. On Python 3.11, the same project suite produces 20 teardown `PermissionError: [WinError 32]` errors on temporary `index.sqlite3` files, with no assertion failures. The frontend TypeScript and production build passes.
9. **Documentation is extensive but stale in important places.** `final_experiment_manifest.md` still says "No live run has been performed" and "83 tests"; the citation audit says 95/95 tests; README/submission say 102 tests; the current suite is 119. The B held-out refusal count is 5 in the metric CSV but 7 in two prose reports. `article_174_timeline_verification.md` says the records are not ready to mark verified, while the ledger and canonical dataset mark them verified.
10. **The repository is not submission-hygienic.** `tmp/` contains 4,369 files and about 490 MiB, including browser profiles and QA screenshots, and is untracked/not ignored. `tmp_token.txt` is a 382-byte UTF-16 JWT-like token, untracked and not ignored. `webapp/app.py` and `tests/test_web_api.py` are modified relative to `HEAD`, so the audited behaviour is not exactly the committed behaviour.

---

## 3. Base-paper audit

### 3.1 Citation and external verification

| Field | Value |
|---|---|
| Title | *Temporal Misgrounding in Legal RAG: A Versioned-Corpus Benchmark for French Tax Law* |
| Authors | Rose Cymbler, Daniel Guez, Laurent Fabre |
| Identifier | arXiv:2608.09393 [cs.CL] |
| DOI | `10.48550/arXiv.2608.09393` |
| Submitted | 10 August 2026 |
| Venue | Accepted at the ICML 2026 Workshop on AI for Law (AI4Law), Seoul |
| Length | 13 pages, 1 figure, 4 tables |
| Local copy | **No local PDF found** matching the paper title, authors, arXiv ID, or FiscalQA. The repository contains only the mapping document. |

The arXiv abstract was verified directly at `https://arxiv.org/abs/2608.09393` on 2026-12-02. The repository's `docs/base_paper_methodology_mapping.md` states that the 13-page arXiv PDF was inspected and maps paper sections to this project. That mapping is useful but is a secondary summary; this audit could not re-open the PDF locally.

### 3.2 Paper objective and design

The paper identifies **temporal misgrounding**: retrieving and citing the currently in-force version of a legal article when an earlier or future version is the legally applicable one. It argues that legal QA is a **temporally indexed retrieval problem**, not a static-corpus problem.

| Paper element | Reported design |
|---|---|
| Corpus | FiscalQA Pro: 32,436 article-versions of the French tax code, 93 years (1938-2031) |
| Benchmark | 209 scored, expert-reviewed questions across 33 CGI articles; 221 released, 12 flagged out of answerable scope |
| Conditions | Parametric-only baseline; RAG over a static current-version corpus; end-to-end retriever over a multi-version index; oracle-article ablation |
| Scoring | Deterministic atomic "nugget" scoring (regex and numeric-with-tolerance), never LLM-as-judge |
| Models | Eleven models: five frontier closed-API systems plus Gemini 2.5 Pro as a substitute entry, and five open-weight models |
| Inference | Article-clustered inference |
| Additional release | Version-aware jurisprudence dataset with 69,208 citation links |
| Headline results | Parametric 3.0% mean strict; static RAG 2.7%; static RAG retrieves the date-applicable version 0% of the time; end-to-end versioned retriever 98.3%; oracle-article 99.1% |

The paper's key decomposition is important: the oracle-article ablation locates the residual error in **first-stage article recall**, not version selection. This project does not measure that decomposition.

### 3.3 What is paper-inspired vs. this project's own work

| Aspect | Paper | This project | Classification |
|---|---|---|---|
| Core framing | Legal QA as date-indexed retrieval; temporal misgrounding | Same conceptual framing, applied to the Indian Constitution | **Inspired, not reproduced** |
| Three conditions | Parametric, static current-version RAG, versioned retriever | A = Base LLM; B = fixed Constitution-and-amendment index; C = verified-version temporal RAG | **Inspired; independently implemented** |
| Version corpus | 32,436 French tax article-versions | Two verified Article 174 versions plus four partial Article 21A/45 records | **Own, much smaller** |
| Benchmark | 209 expert-reviewed questions, 33 articles | 32 development questions (25 eligible) + 10 prospective Article 174 questions | **Own, much smaller** |
| Scoring | Deterministic atomic nuggets; expert review; clustered inference | Manual/rule-assisted key-fact judgments; one adjudicator; no clustering | **Own, weaker** |
| Models | Eleven models | One model family (`gemini-3.5-flash-lite`) | **Own, narrower** |
| Retrieval evaluation | Recall@5, version provenance, oracle-article ablation | Citation-ID mapping and manual retrieval checks; no recall@k, no oracle ablation | **Partial** |
| Application | Not the paper's focus | FastAPI + React demonstration UI, citation expansion, history, JSON export | **Own engineering contribution** |
| French corpus / 69,208 citation links | Paper artefacts | Not applicable to an Indian Constitution study | **Not applicable** |

The project is therefore a **methodological reference study**, not a reproduction. The README says this, and the mapping document says it. The audit agrees with that characterization. The risk is that the headline numbers (C 11/11 temporal validity, 100%) can be read as if they were comparable to the paper's 98.3% end-to-end result; they are not.

### 3.4 Validity impact of the differences

- **Scale:** 32,436 versions and 33 articles versus two versions and one Article. The paper can estimate article-level variance; this project cannot. A 100% result on 11 questions about one transition is a deterministic-looking gate test, not a population estimate.
- **Task difficulty:** the paper's questions are expert-reviewed and drawn across a large tax code. This project's Article 174 questions were authored around the two known versions and the known boundary. That makes the temporal subset easier and non-independent.
- **Condition B:** the paper's static baseline is a current-version corpus. This project's B indexes the 2024 consolidated Constitution **plus selected amendment PDFs**, including the First Amendment Act. B is therefore a fixed mixed corpus, not a pure current-only baseline. It can retrieve some historical amendment text, which weakens the clean analogy to the paper's static condition.
- **Condition C:** the paper retrieves over a multi-version index and measures first-stage recall separately. This project filters to the single date-eligible version **before** retrieval. It therefore cannot compare both versions for a comparison question (Q040-Q042), and it does not measure first-stage recall over a versioned index.
- **Scoring:** deterministic nuggets with expert review versus manual key-fact judgments by the project author. The latter is transparent but susceptible to adjudication drift, and no inter-annotator agreement is reported.
- **Inference:** article-clustered inference versus one model, one Article, and no clustering. The paper's confidence intervals and significance tests are not transferable.

The correct conclusion is the one the best project documents already state: **descriptive, narrow, directionally supportive evidence on Article 174; not a general or confirmatory result.**

---

## 4. Implementation audit

### 4.1 Shared generation configuration

All systems use the same generation settings by default:

- Model: `gemini-3.5-flash-lite`
- Configured temperature: `0.0`; for Gemini 3.x the SDK request omits the sampling-temperature field, so 0.0 is a configured default, not necessarily a sent parameter.
- Maximum output: 1,024 tokens
- Per-attempt timeout: 45 seconds
- Maximum retries: 2, with backoff (base 1 second) for transient 503/504/network errors
- SDK-level retries disabled

This is implemented in `systems/generation_settings.py` and used by A/B/C. It is a genuine paired-condition design: identical question text and reference date reach each system. It is **not** a multi-model experiment.

### 4.2 System A — Base LLM

- Implementation: `systems/system_a.py`.
- Receives only the question and reference date; builds a neutral Indian constitutional-law prompt; sends no corpus, retrieval result, web search, or project evidence.
- Logs prompt, raw answer, status, timestamps, retry count, and settings to JSONL.
- Has no citation metric by design.
- Development run: 25/25 completed, one answer-content refusal (Q032). Held-out: 10/10 completed, one content refusal (Q042).
- It can produce correct answers from parametric knowledge; it cannot prove which version was in force. That is the intended baseline.

### 4.3 System B — Static RAG

- Implementation: `systems/system_b.py`, `systems/static_corpus.py`, `systems/static_index.py`.
- Frozen SQLite index: `processed/static_rag/index.sqlite3`, SHA-256 `42502e3cc66fa72bd4c288c440098b2a1e617e291a96cf9aad22acd4f2587adb`, snapshot `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424`, 1,123 chunks.
- Extraction/chunking: page-aware PyMuPDF text extraction with 1-based page locators; the Constitution cover/preface/contents pages (PDF pages 1-31) are excluded; character-based chunks of 1,800 with 200-character overlap, Article headings detected where possible; image-only pages are skipped because OCR is not performed.
- Embedding model: `BAAI/bge-small-en-v1.5`, 384 dimensions, exact cosine similarity.
- Hybrid retrieval: dense ranking fused with a dependency-free BM25-style lexical ranking using weighted Reciprocal Rank Fusion (`RRF_K=60`, lexical weight 4); top-k 5 by default; Article-aware priority; complete matched Article passages may exceed general top-k.
- Context budget: approximately 4,000 tokens; whole blocks are included or omitted, not cut mid-clause.
- Date handling: the date is included in the generation prompt but **never used as a retrieval filter**. The retrieval function has no date argument in the ordinary path.
- Corpus scope: 2024 consolidated Constitution plus selected local amendment PDFs. This is a **fixed mixed corpus**, not a pure current-version-only baseline. The README describes it as a Constitution-and-amendment index, which is accurate.
- Citations: `chunk-...` IDs, resolved by the API against that run's returned evidence.
- No OCR is performed on image-only amendment pages.

The frozen index is genuine and consistent with the docs. A separate zero-byte `processed/static_rag/static_index.sqlite3` is tracked; `phase0_reproducibility_manifest.json` records it as found but not the configured index. It is harmless but confusing and should be removed or documented more visibly.

### 4.4 System C — Temporal RAG

- Implementation: `systems/system_c.py`, `systems/temporal_corpus.py`, `systems/temporal_index.py`.
- Dataset: `processed/canonical/article_versions_pilot.json`, SHA-256 `c15a559cd91bd364a7408983ff86f3fbbfa75ba72d151828fedd7497df596611`, six records.
- Eligibility: record must be exactly `verified`; reference date must be inside `[effective_from, effective_to)`; reference date must be `<= evidence_coverage.verified_through` (inclusive). Anything else is excluded before retrieval/generation.
- No fallback to current text. If no eligible version exists, C records a run-level abstention and does not call the generator.
- Temporal index: built in memory from eligible versions only; same embedding model and dense/lexical retrieval as B; `temporal-...` IDs derive from version ID, text offsets, and passage text.
- Provision routing: explicit Article, clause/subclause, or Schedule IDs where possible; ambiguous or absent natural-language matches cause abstention rather than searching all verified records.
- Generic schema: `processed/full_corpus/temporal_provision_versions.schema.json` and a loader path support non-Article provisions, but **no non-Article-174 history has been reconstructed or made eligible**.
- Canonical data in force for C:
  - `174_original_1949`: `[1950-01-26, 1951-06-18)`, evidence through `1951-06-17`, `verified`.
  - `174_first_amendment_s8`: `[1951-06-18, null)`, evidence through `2026-05-01`, `verified`.
  - Four Article 21A/45 records: `partially_verified`, no evidence coverage, excluded.
- Q032: on `2026-05-02`, C abstains with `beyond_evidence_coverage`; this is the expected control, not a substantive legal answer.
- Limitation demonstrated by Q040-Q042: C retrieves only the single version eligible on the reference date. It cannot retrieve both the replacement and the original comparator for a cross-version comparison.

The temporal gate is the strongest part of the implementation. Its correctness is supported by both unit tests and the Q032 control. Its **scope** is the problem: it has only one Article and one transition to operate on.

### 4.5 API and frontend

- Backend: `webapp/app.py`, FastAPI. Endpoints:
  - `GET /api/health` — local prerequisite status; no Gemini call, no model download.
  - `POST /api/compare` — runs only selected systems, returns actual outputs, citations, evidence, statuses, timings, errors, and C temporal metadata; appends to local history.
  - `GET /api/history?limit=1..100` — newest saved comparisons.
- Citation resolution: both `chunk-...` and `temporal-...` IDs are resolved only against evidence actually returned for that run. Unresolved IDs remain unresolved; missing metadata is displayed as unavailable rather than invented.
- Frontend: React 18 + TypeScript + Vite + Tailwind; compare form, system selection, reference date, side-by-side results, citation expansion, temporal metadata, history, JSON export. It does not assign correctness scores.
- Test evidence: `tests/test_web_api.py` has 14 tests, including citation-resolution, no-fabrication, temporal metadata, abstention preservation, CORS, and route registration. All pass under Python 3.10.
- Live local health check by this audit: HTTP 200, `status: ok`, `all_systems_available: true`, A/B/C available, `gemini_api_key_configured: true`, embedding model cached, static index available with 1,123 chunks and the correct snapshot. `GET /api/history?limit=1` returned 200 with count 1.
- No live `POST /api/compare` was made during this audit, because that would call Gemini. The saved UI screenshot and history record show that a comparison was run previously.

Frontend build:

- `npx tsc -p tsconfig.app.json --noEmit` passed.
- `npx vite build --outDir C:\Users\shikh\AppData\Local\Temp\opencode\audit_frontend_dist --emptyOutDir` passed, 1,579 modules transformed.
- `frontend/dist/index.html` exists locally but `frontend/dist/` is ignored by Git.
- `docs/images/README.md` explicitly says no genuine screenshots are included. Local QA screenshots exist in `tmp/` (1440x1100 desktop, 390x844 mobile), but they are not checked in. The settled desktop screenshot shows a connected backend, all systems available, and one history item; the earlier screenshot shows "Connecting". The settled screenshot also shows the candidate-index warning, while the current `/api/health` reports `legal_status_note: null` for the frozen index, so the screenshot's exact configuration is not reproducible from current defaults. It is not a substitute for a fresh, checked-in result screenshot.

### 4.6 Dataset and legal verification

| Item | Count / status | Source |
|---|---|---|
| Canonical records | 6 total: 2 `verified`, 4 `partially_verified` | `processed/canonical/article_versions_pilot.json` |
| Verified Article 174 versions | 2 | same |
| Article 21A/45 records | 4 partial, no evidence coverage, excluded by C | same |
| Full-corpus candidate records | 2,910 total: 2 verified, 4 partial, 2,904 unverified | `processed/full_corpus/provision_versions.json` |
| Current-text candidates | 2,744, including 13 null-text Contents placeholders | `processed/full_corpus/provision_versions.json` |
| Amendment-event candidates | 160, unverified | same |
| Legally validated full-corpus provisions | 0 of 2,744 | `submission/project_completion_status.md`; inventory |
| Article identifier candidates | 506 (493 body headings + 13 Contents-only) | `processed/full_corpus/coverage_report.json` |
| Clause/subclause candidates | 1,368 heuristic | same |
| Schedule heading candidates | 12 | same |
| Schedule-entry candidates | 858 heuristic | same |
| Numbered Amendment Acts local | 18 of 106 (14 with text layer, 4 without) | `coverage_report.json` |
| Numbered Amendment Acts missing | 88 of 106 | `missing_amendment_sources.json` |
| Consolidated PDF pages without extractable text | 355 | `submission/project_completion_status.md` |
| OCR available | No | repository reports no OCR executable/package |

Article 174 verification is bounded but has provenance gaps:

- Original text: 1949 Constitution, PDF p. 106 / printed p. 89; Article 394 supports the `1950-01-26` start. The 1949 PDF is image-only and is **not committed** (`.gitignore` excludes `/raw/sources/Constitution_of_India_English_1949.pdf`; 213 MB locally).
- First Amendment substitution: Section 8, PDF p. 4; the official consolidated footnote says w.e.f. `1951-06-18`. The Gazette facsimile and an explicit primary assent record were not inspected. The ledger preserves those as provenance limitations.
- Current text: 2024 consolidated edition cover says as of `2026-05-01`, PDF p. 111; no later Article 174 amendment annotation. The edition is a snapshot, not proof of continuous validity after that date.
- **Documentation contradiction:** `results/evaluation/article_174_timeline_verification.md` line 77 says Article 174 is "**not ready to mark canonical records verified** under the project's strict standard" until remaining provenance and completeness issues are resolved. `processed/canonical/source_verification_ledger.json` `article174_timeline_review.canonical_readiness` says both records "meet the project's Article-specific text, interval, and bounded evidence-coverage requirements and are verified only through their stated cutoffs." The canonical dataset follows the ledger. The project must reconcile the two statements explicitly; a reviewer will find the contradiction.

### 4.7 Benchmark creation

- Development set: `benchmark/questions.json`, Q001-Q032. 32 total, 25 `suitable_for_evaluation`, 7 pending. Categories: direct Article lookup 11, text-constrained interpretation 2, amendment-related 4, historical-version 8 (4 suitable, 4 pending), effective-date 5 (2 suitable, 3 pending), multi-Article 2.
- Pending Q012-Q018: Q012-Q014 need Gazette date/commencement evidence; Q015-Q018 need historical Article 21A/45 evidence. They are correctly excluded from scores.
- Q021-Q032: Article 174 extension, benchmark version `indian-constitution-temporal-qa-article174-v2`. Q021-Q023 original text; Q024-Q026 current text; Q027-Q028 Section 8 operation/effective date; Q029-Q031 boundary/version; Q032 coverage abstention. Q032 has no substantive gold answer.
- Held-out set: `benchmark/held_out_article174_questions.json`, Q033-Q042, 10 questions, all suitable. Four target `174_original_1949`; six target `174_first_amendment_s8`.
- Validators:
  - Development: `OK: 32 questions; 25 suitable; 7 pending`.
  - Held-out: `OK: 10 questions; 10 suitable`.
- Gold answers are manually authored with source locators and key facts. There is no external legal reviewer sign-off, no inter-annotator agreement, and no blinded authoring. Q033-Q042 were authored **after** Article 174 and System C were implemented and boundary-tested; the project correctly calls them "prospective, not independent or blinded" in the benchmark README, but some summaries still imply confirmation.
- Q032 is a control, not a substantive item. The pre-adjudication strict score counts it as not correct for all systems; the adjudicated layer labels it `coverage_test_only`. This denominator choice materially changes the full-development C score.

### 4.8 Experiment execution

| Run | Execution ID | Questions | Result | Evidence |
|---|---|---|---|---|
| Development live | `20261031T073135193342Z-58165fa8` | 25 eligible x 3 systems; 7 pending skipped | 65 completed, 10 C run-level abstentions, 0 failures, 21 skipped system rows | `results/benchmark_runs/e654.../20261031T073135193342Z-58165fa8/` |
| Held-out live (successful) | `20261031T084946583103Z-5efff8b3` | 10 x 3 | 30 completed, 0 failures, 0 run-level abstentions, 0 skips | `results/benchmark_runs/held_out_article174/b87.../20261031T084946583103Z-5efff8b3/` |
| Held-out live (failed) | `20261031T083022845114Z-a2028157` | 10 x 3 | All 30 failed on DNS/network; **not** a result | raw run; `results/evaluation/held_out_article174_comparison.csv` is derived from this failed run |
| Current-text diagnostic | `20261104T011003813474Z-c7744ee9` | 100 x 3 | A 69 completed/31 failed; B 69/31; C 0 completed/100 abstained; no answer correctness adjudicated | `results/evaluation/full_corpus/current_text_runs/20261104T011003813474Z-c7744ee9/` |

The two main runs used the same benchmark wording and reference dates across A/B/C. The final runs are valid executions, not mocks. The failed held-out run must not be cited as evidence; its derived comparison CSV is a trap for reviewers.

---

## 5. Results audit

### 5.1 There are three scoring layers, and they disagree

This is the single most important reporting problem in the project.

| Layer | What it is | Development result | Where it lives | Status |
|---|---|---|---|---|
| 1. Frozen original | Pre-adjudication `strict_correct` on 25 eligible questions, including Q032 as incorrect | A 16/25 (64.0%); B 15/25 (60.0%); C 9/25 (36.0%) | `results/evaluation/final_summary.json`, `final_per_question_scores.csv` | Used by README, PPT, submission, and `final_result_report.md` |
| 2. Proposed corrections | Mid-audit proposal to correct Q021/Q026 text scoring; not applied to frozen files | B 16/25; C 11/25 (proposal only) | `results/evaluation/scoring_methodology_note.md` | **Not applied**; superseded by the adjudicated CSV |
| 3. Final adjudicated overlay | Question-level re-adjudication of Q021-Q031 and separate Q032 control | A 16/24 (66.7%); B 14/24 (58.3%); C 11/24 (45.8%) | `results/evaluation/adjudicated_per_question_scores.csv` | Authoritative per-question judgments, but **not propagated** to headline tables |

The adjudicated CSV retains the original `strict_correct` column. Reading that column gives the pre-adjudication answer. The adjudicated fields are `adjudicated_answer_judgment`, `substantive_correctness_adjudicated`, and `temporal_validity_primary`. Q032 is labelled `coverage_test_only` for all three systems and is excluded from the n=24 substantive aggregate.

Changes made by the adjudication:

| Question / system | Original | Adjudicated | Reason |
|---|---|---|---|
| Q021 / C | incorrect | correct | Raw answer contains the complete gold original Article 174 text verbatim, including the em dash; the earlier U+FFFD explanation was false. |
| Q026 / C | incorrect | correct | Words and legal punctuation match; only presentation whitespace after an em dash differs. |
| Q031 / B | correct | incorrect | The question asks which verified version and rule; the answer gives the rule but no version identification. |
| Q032 / A, B, C | ordinary score | `coverage_test_only` | The item is an evidence-coverage gate test, not a substantive legal-answer item. |
| Q026 / B citation | partial | fully supported content | The cited consolidated Article and Section 8 passages support the underlying legal text, but B's quoted answer retains square-bracket extraction delimiters and remains substantively incorrect. |
| Q031 / B citation | resolved supported | partial | The citation supports the six-month rule but not the requested version identification. |

Net effect:

- C gains two substantive corrections (Q021, Q026).
- B loses one substantive correction (Q031).
- Q032 is removed from the substantive denominator.
- B's citation support composition changes (Q026 partial to full, Q031 full to partial), but the subset count remains 3/11 and the full-development count remains 14/18.

**Consequence:** a reader cannot compare the README headline table (25-item original) with the Article 174 temporal table (11-item adjudicated) as if they came from one scoring pass. Both can be reported, but they must be labelled as different layers with different denominators. At present, the PPT uses the 25-item original scores while the temporal slide uses the adjudicated subset, without explaining the change.

### 5.2 Development benchmark Q001-Q032

Run: `20261031T073135193342Z-58165fa8`, manifest `e6546e0d74b90e3e05a0581954ea0163fcab80033552d23bcec9b16c54ad3f6d`.

| Metric | A | B | C | Source |
|---|---:|---:|---:|---|
| Eligible questions | 25 | 25 | 25 | `final_summary.json` |
| Strict correct, original | 16 | 15 | 9 | `final_summary.json` |
| Strict accuracy, original | 16/25 = 64.0% | 15/25 = 60.0% | 9/25 = 36.0% | same |
| Incorrect substantive | 8 | 3 | 2 | same |
| Answer-content abstentions | 1 | 7 | 14 | same |
| Answered-only correct | 16 | 15 | 9 | same |
| Answered-only denominator | 24 | 18 | 11 | same |
| Answered-only accuracy | 16/24 = 66.7% | 15/18 = 83.3% | 9/11 = 81.8% | same |
| Adjudicated substantive correct, n=24 (Q032 excluded) | 16/24 = 66.7% | 14/24 = 58.3% | 11/24 = 45.8% | `adjudicated_per_question_scores.csv`; audit-computed |
| Run-level abstentions | 0 | 0 | 10 (Q001-Q009, Q032) | `final_summary.json` |
| Wrapper failures | 0 | 0 | 0 | raw JSONL |

Abstention composition:

- C: 14 answer-content abstentions = 10 run-level pre-generation abstentions (`no_verified_legal_version` for Q001-Q009 and `beyond_evidence_coverage` for Q032) + four completed answers that refused in text (Q010, Q011, Q019, Q020).
- B: 7 answer-content abstentions (Q010, Q020, Q021, Q022, Q028, Q029, Q030).
- A: 1 answer-content refusal (Q032).

This means C's 36.0% full-development strict score is largely a **coverage-scope** result: C abstains on Articles it has no verified temporal record for. It is not evidence that C reasons worse than A/B on those Articles. The fair temporal comparison is Q021-Q031 (next section), and even that is one Article.

Development B citation audit:

| Metric | Count | Percentage | Source |
|---|---:|---:|---|
| Citation-bearing answers | 18/25 | 72.0% | `final_summary.json` |
| Citation IDs resolved to same-run retrieved chunks | 18/18 | 100.0% | same |
| Fully supported | 14/18 | 77.8% | same |
| Partially supported | 4/18 | 22.2% | same; Q022, Q026, Q028, Q032 |
| Wholly unsupported | 0/18 | 0.0% | same |

The Q026 partial-support judgment is reclassified in the adjudicated overlay as fully supported legal content with bracket noise; Q031 moves the other way. The net 14/18 is stable, but the composition is not. The README currently reports the original composition and flags Q026 for re-adjudication, which is honest but stale.

### 5.3 Article 174 adjudicated subset Q021-Q031

This is the project's primary temporal evidence. It is a development subset, not held out.

| Metric | A | B | C | Source |
|---|---:|---:|---:|---|
| Temporal validity, pass/11 | 7/11 = 63.6% | 5/11 = 45.5% | 11/11 = 100.0% | `metrics.json`, `adjudicated_per_question_scores.csv` |
| Strict substantive correctness, correct/11 | 4/11 = 36.4% | 3/11 = 27.3% | 11/11 = 100.0% | `article174_temporal_comparison.md`; audit-computed |
| Answer-content abstentions | 0/11 | 5/11 | 0/11 | `article174_temporal_comparison.md` |
| Correct internal version selection | N/A | N/A | 11/11 = 100.0% | `final_summary.json`; citation-audit based |
| Fully supported answer citations | N/A | 3/11 = 27.3% | 9/11 = 81.8% | `article174_temporal_comparison.md` |
| Missing answer citations | N/A | 2/11 (Q023, Q025) | 2/11 (Q023, Q025) | adjudicated CSV |

The distinction between the first two rows is critical:

- **Temporal validity** asks whether the answer uses the legal state applicable on the reference date without a wrong-version application or false effective date. A can pass this while giving an incomplete or textually wrong answer. B can pass while omitting the requested version.
- **Substantive correctness** additionally requires the requested facts, completeness, and exact wording. On this stricter measure, A is 4/11 and B is 3/11, not 7/11 and 5/11. The `metrics.json` field named `article174_development_temporal_subset.correct` contains 7/5/11 but does not name the metric; it is the temporal-validity count, not substantive correctness.

Why A can be temporally valid but substantively wrong: Q026 and Q030 use the right period but say "Houses" instead of "House"; Q031 is right on the rule but incomplete on version. Why B can be temporally valid but substantively wrong: Q026 passes the period but misquotes with extraction brackets; Q031 passes the rule but does not identify the version. Why C is 11/11 on both: for these 11 known Article 174 items, the selector chose the expected version and the generated answer matched the gold after whitespace normalization.

Retrieval proxies (not standard recall@k):

- B complete required evidence at 5: 4/11 (36.4%), Q024-Q027.
- B Article 174 operative-text recall at 5: 5/9 (55.6%) across Q021-Q026 and Q029-Q031; the 1949 original text is absent for Q021-Q023 and Q029.
- C expected-version chunk retrieval: 11/11 (100%).
- These are manual evidence-requirement checks. Several gold evidence entries have no static chunk ID, so this is **not** benchmark-native recall@5.

### 5.4 Prospective held-out Q033-Q042

Run: `20261031T084946583103Z-5efff8b3`, manifest `b87ac71c2a5b1c9190a270aadf61302942ae422dad5acf40bb8a601dea2809cd`. Ten questions, 30 completed outputs, zero failures, zero wrapper abstentions.

| Metric | A | B | C | Source |
|---|---:|---:|---:|---|
| Eligible | 10 | 10 | 10 | `metrics.json` |
| Strict correct | 5/10 = 50.0% | 2/10 = 20.0% | 6/10 = 60.0% | same; `heldout_per_question_scores.csv` |
| Answered-only correct | 5/9 = 55.6% | 2/5 = 40.0% | 6/7 = 85.7% | same |
| Content refusals (metric/CSV) | 1 | 5 | 3 | `metrics.json`, `heldout_per_question_scores.csv` |
| Content refusals (prose) | 1 | **7** | 3 | `final_result_report.md` line 77, `error_analysis.md` line 11 |
| Run-level abstentions | 0 | 0 | 0 | `metrics.json` |
| Wrapper failures | 0 | 0 | 0 | same |
| Temporal validity separately scored | **NOT RECORDED** | **NOT RECORDED** | **NOT RECORDED** | no held-out temporal-validity field |
| Direct selector telemetry | N/A | N/A | **NOT RECORDED** | runner JSONL omits `selected_version_ids` |
| Retrieval recall@k | **NOT COMPUTABLE** | **NOT COMPUTABLE** | **NOT COMPUTABLE** | no full top-k arrays / gold chunk sets |
| C citation-to-expected-version mapping | N/A | N/A | 10/10 = 100.0% | `updated_research_conclusion.md`; citation proxy |
| Citation support, all answers | N/A | **NOT RECORDED** | **NOT RECORDED** | not in held-out scoring CSV |

Held-out judgments:

- A: Q033 incorrect; Q034-Q037 correct; Q038 incorrect material extra claim; Q039 correct; Q040 incorrect; Q041 partial quote wording; Q042 incorrect content refusal.
- B: Q033 abstention; Q034 incorrect wrong version; Q035-Q036 abstention; Q037 correct; Q038 partial; Q039 correct; Q040 abstention; Q041 partial; Q042 abstention.
- C: Q033-Q037 correct; Q038 partial; Q039 correct; Q040-Q042 appropriate evidence-limited abstentions.

C's citation IDs map to:

- `174_original_1949` for Q033-Q036.
- `174_first_amendment_s8` for Q037-Q042.

This 10/10 mapping is a **citation-to-canonical-record mapping**, not direct selector telemetry. It supports the claim that C's visible evidence came from the right date-eligible version. It does **not** prove that C's internal selector logged the expected version, and it does **not** turn the three comparison refusals into correct answers.

Q040-Q042 expose a real design limitation: the questions ask for a comparison between the original and replacement texts, but C retrieves only the version eligible on the single reference date. On Q040-Q042 the reference date is in the replacement period, so only replacement evidence is retrieved; C correctly says the original comparator is unavailable. This is an appropriate refusal under the current design, but it is not a completed comparison answer.

**Refusal-count inconsistency:** the metric CSV and `full_corpus/comparison.csv` say B had 5 content refusals. `final_result_report.md` and `error_analysis.md` say B had 7. Manual inspection finds five `content_refusal=True` rows plus Q041, whose answer explicitly says the original text is unavailable but whose flag is `False`; that is six refusal-like answers, not seven. The 7 figure is not reproducible from the scored data and must be corrected.

### 5.5 Other datasets and runs

**Current-text 100-question diagnostic.** `results/evaluation/full_corpus/current_text_runs/20261104T011003813474Z-c7744ee9` is a live diagnostic over 100 extraction-derived current-text questions, not the Article 174 benchmark.

| Metric | A | B | C | Source |
|---|---:|---:|---:|---|
| Questions | 100 | 100 | 100 | `summary.json` |
| Completed | 69/100 = 69.0% | 69/100 = 69.0% | 0/100 = 0.0% | same |
| Failed | 31/100 = 31.0% | 31/100 = 31.0% | 0/100 = 0.0% | same |
| Abstained | 0 | 0 | 100/100 = 100.0% | same |
| Answer correctness adjudicated | 0/300 | 0/300 | 0/300 | `answer_correctness_counts` |
| B all targets retrieved | 90/100 = 90.0% |  |  | `system_b_retrieval` |
| B target not retrieved | 10/100 = 10.0% |  |  | same |
| B citations all resolve | 52/100 = 52.0% |  |  | `citation_resolution_counts_system_b` |
| B no chunk citations | 46/100 = 46.0% |  |  | same |
| B one or more unresolved | 2/100 = 2.0% |  |  | same |

The A/B failures are 429 `RESOURCE_EXHAUSTED` quota errors (30 for A, 31 for B), plus one empty A response. C abstains on all 100 because no verified non-Article-174 version exists. This run is **not** a valid full-corpus experiment and must not be reported as one. The repository's `metrics.json` correctly says `full_corpus_evaluation.new_questions_executed = 0`; the diagnostic exists but was not scored.

**Full-corpus candidate inventory.** 2,910 records: 2,744 current-text candidates, 160 amendment-event candidates, and 6 canonical records. Status totals: 2 verified, 4 partially verified, 2,904 unverified. Zero of the 2,744 current-text candidates has completed full structural and legal human review. This is an inventory, not a benchmark or a verified corpus.

**Failed held-out comparison CSV.** `results/evaluation/held_out_article174_comparison.csv` contains 10 rows from the failed DNS run `20261031T083022845114Z-a2028157`. Every system status is `failed`, every answer is empty, and every measurement is `not measurable` or `not assessable`. It is not a result file. It should be removed from the submission package or clearly renamed `FAILED_RUN_...` so a reviewer cannot mistake it for the successful held-out comparison.

### 5.6 Metric register with numerators, denominators, and sources

| Metric | System | Numerator | Denominator | Percentage | Source | Status |
|---|---:|---:|---:|---:|---|---|
| Development strict, original | A | 16 | 25 | 64.0% | `final_summary.json` | Recorded |
| Development strict, original | B | 15 | 25 | 60.0% | same | Recorded |
| Development strict, original | C | 9 | 25 | 36.0% | same | Recorded |
| Development answered-only | A | 16 | 24 | 66.7% | same | Recorded |
| Development answered-only | B | 15 | 18 | 83.3% | same | Recorded |
| Development answered-only | C | 9 | 11 | 81.8% | same | Recorded |
| Development answer-content abstentions | A | 1 | 25 | 4.0% | same | Recorded |
| Development answer-content abstentions | B | 7 | 25 | 28.0% | same | Recorded |
| Development answer-content abstentions | C | 14 | 25 | 56.0% | same | Recorded |
| Development run-level abstentions | C | 10 | 25 | 40.0% | same | Recorded |
| Development strict, adjudicated n=24 | A | 16 | 24 | 66.7% | adjudicated CSV; audit-computed | **Not propagated** |
| Development strict, adjudicated n=24 | B | 14 | 24 | 58.3% | same | **Not propagated** |
| Development strict, adjudicated n=24 | C | 11 | 24 | 45.8% | same | **Not propagated** |
| B citation IDs resolve | B | 18 | 18 | 100.0% | `final_summary.json` | Recorded |
| B fully supported citations | B | 14 | 18 | 77.8% | same | Recorded |
| B partial citations | B | 4 | 18 | 22.2% | same | Recorded |
| B unsupported citations | B | 0 | 18 | 0.0% | same | Recorded |
| Q021-Q031 temporal validity | A | 7 | 11 | 63.6% | `metrics.json`; adjudicated CSV | Recorded |
| Q021-Q031 temporal validity | B | 5 | 11 | 45.5% | same | Recorded |
| Q021-Q031 temporal validity | C | 11 | 11 | 100.0% | same | Recorded |
| Q021-Q031 substantive correctness | A | 4 | 11 | 36.4% | `article174_temporal_comparison.md` | Recorded |
| Q021-Q031 substantive correctness | B | 3 | 11 | 27.3% | same | Recorded |
| Q021-Q031 substantive correctness | C | 11 | 11 | 100.0% | same | Recorded |
| Q021-Q031 C expected version selection | C | 11 | 11 | 100.0% | `final_summary.json` | Citation-audit proxy |
| Q021-Q031 B fully supported citations | B | 3 | 11 | 27.3% | `article174_temporal_comparison.md` | Recorded |
| Q021-Q031 C fully supported citations | C | 9 | 11 | 81.8% | same | Recorded |
| Held-out strict | A | 5 | 10 | 50.0% | `metrics.json` | Recorded |
| Held-out strict | B | 2 | 10 | 20.0% | same | Recorded |
| Held-out strict | C | 6 | 10 | 60.0% | same | Recorded |
| Held-out answered-only | A | 5 | 9 | 55.6% | same | Recorded |
| Held-out answered-only | B | 2 | 5 | 40.0% | same | Recorded |
| Held-out answered-only | C | 6 | 7 | 85.7% | same | Recorded |
| Held-out content refusals | A | 1 | 10 | 10.0% | same / CSV | Recorded |
| Held-out content refusals | B | 5 | 10 | 50.0% | same / CSV | Recorded; prose says 7 |
| Held-out content refusals | C | 3 | 10 | 30.0% | same / CSV | Recorded |
| Held-out C citation-to-version mapping | C | 10 | 10 | 100.0% | `updated_research_conclusion.md` | Citation proxy, not telemetry |
| Held-out citation support | A/B/C | - | - | - | - | **NOT RECORDED** |
| Held-out temporal validity | A/B/C | - | - | - | - | **NOT RECORDED** |
| Recall@k, development/held-out | A/B/C | - | - | - | - | **NOT COMPUTABLE** |
| Direct selector accuracy, held-out | C | - | - | - | - | **NOT RECORDED** |
| API tokens / cost | A/B/C | - | - | - | - | **NOT RECORDED** |
| Isolated model latency | A/B/C | - | - | - | - | **NOT RECORDED** |
| Full-corpus answer correctness | A/B/C | 0 | 300 | 0.0% | diagnostic summary | **NOT ADJUDICATED** |

Latency, for completeness: development wrapper means are A 5.75 s, B 6.81 s, C 3.30 s; medians A 4.50 s, B 6.85 s, C 4.99 s. Held-out means are A 4.80 s, B 6.18 s, C 5.37 s. C's development mean is depressed by pre-generation abstentions. These are runner wall-clock times, not isolated Gemini latency.

### 5.7 Are 95% confidence intervals legitimate?

**Mathematically yes; inferentially no, not for the paper-level claim.**

The per-question binary outcomes are available for development and held-out, so Wilson binomial intervals can be computed for the observed sample. They are **audit-computed descriptive intervals**, not project-reported metrics. They assume independent questions, which is false: questions are clustered by Article/topic and were authored as a convenience set.

| Set / metric | A | B | C |
|---|---:|---:|---:|
| Development original strict, n=25 | 64.0% [44.5, 79.8] | 60.0% [40.7, 76.6] | 36.0% [20.2, 55.5] |
| Development adjudicated strict, n=24 | 66.7% [46.7, 82.0] | 58.3% [38.8, 75.5] | 45.8% [27.9, 64.9] |
| Q021-Q031 temporal validity, n=11 | 63.6% [35.4, 84.8] | 45.5% [21.3, 72.0] | 100.0% [74.1, 100.0] |
| Q021-Q031 substantive correctness, n=11 | 36.4% [15.2, 64.6] | 27.3% [9.7, 56.6] | 100.0% [74.1, 100.0] |
| Held-out strict, n=10 | 50.0% [23.7, 76.3] | 20.0% [5.7, 51.0] | 60.0% [31.3, 83.2] |
| Q021-Q031 B fully supported citations, n=11 | - | 27.3% [9.7, 56.6] | - |
| Q021-Q031 C fully supported citations, n=11 | - | - | 81.8% [52.3, 94.9] |

The C 11/11 result is a good illustration: the Wilson interval is approximately **74.1% to 100%**, not "100% with no uncertainty." With one Article and a known transition, the upper bound is an artefact of the tiny sample.

### 5.8 Are paired statistical tests legitimate?

**Exact McNemar tests are computable, but only as exploratory descriptions.** They are not legitimate confirmatory tests for this design because:

- The pairs are questions, but questions are not independent; they cluster within one Article (and within a few Articles in the development set).
- The temporal subset has only 11 pairs; the held-out set has 10.
- The analysis was not pre-registered, and many comparisons are possible.
- Only one model was used; the paper's model-family and article-clustered inference cannot be replicated.
- No cluster identifiers are recorded in the scoring CSV, so article-clustered standard errors are not estimable.

Exact two-sided McNemar results (audit-computed; `b` = first system correct/second wrong, `c` = first wrong/second correct):

| Set / metric | Comparison | b | c | Exact p |
|---|---|---:|---:|---:|
| Development adjudicated n=24 | A vs B | 2 | 0 | 0.500 |
| Development adjudicated n=24 | A vs C | 12 | 7 | 0.359 |
| Development adjudicated n=24 | B vs C | 11 | 8 | 0.648 |
| Q021-Q031 temporal validity | A vs B | 2 | 0 | 0.500 |
| Q021-Q031 temporal validity | A vs C | 0 | 4 | 0.125 |
| Q021-Q031 temporal validity | B vs C | 0 | 6 | 0.031 |
| Q021-Q031 substantive correctness | A vs B | 1 | 0 | 1.000 |
| Q021-Q031 substantive correctness | A vs C | 0 | 7 | 0.0156 |
| Q021-Q031 substantive correctness | B vs C | 0 | 8 | 0.0078 |
| Held-out strict n=10 | A vs B | 3 | 0 | 0.250 |
| Held-out strict n=10 | A vs C | 0 | 1 | 1.000 |
| Held-out strict n=10 | B vs C | 0 | 4 | 0.125 |

The smallest p-values are the temporal-subset C comparisons (0.0156 and 0.0078). With 12 exploratory comparisons, a Bonferroni correction would require p < 0.0042; none survives. More importantly, the pairs are not independent and the subset is one Article. The correct reporting is: "descriptive direction is consistent with C; no statistically defensible general claim."

Do **not** report these p-values as proof of superiority. If the project wants a statistics appendix, report them as exploratory with the independence and multiplicity caveats, and do not attach asterisks.

---

## 6. Quality audit

### 6.1 Backend tests

| Command / environment | Result | Notes |
|---|---|---|
| `C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe -m unittest discover -s tests` | **119 tests, OK** in 13.6 s | Project suite; no failures |
| Same suite under Python 3.11 | 119 tests, **20 errors**, no assertion failures | All 20 are teardown `PermissionError: [WinError 32]` deleting temporary `index.sqlite3`; SQLite handles are not closed before Windows temp cleanup |
| `processed/canonical` suite | **19 tests, OK** | Canonical-versioning tests |
| `processed/full_corpus` suite | **11 tests, OK** | 9 inventory tests + 2 current-text evaluation tests |
| Benchmark validator, development | OK: 32 questions; 25 suitable; 7 pending | No network |
| Benchmark validator, held-out | OK: 10 questions; 10 suitable | No network |
| Canonical validator | OK: 6 records | No network |

The Python 3.11 teardown errors are a real portability/resource issue, not a test-logic failure. A reviewer running the default `python` on Windows may see 20 errors. The README says Python 3.10+, so this should be fixed or explicitly documented. Closing SQLite connections with context managers or ensuring teardown releases them before `TemporaryDirectory` cleanup would likely resolve it.

### 6.2 Frontend build

- TypeScript check passed: `npx tsc -p tsconfig.app.json --noEmit`.
- Production build passed: `npx vite build --outDir <temp> --emptyOutDir`, 1,579 modules.
- No ESLint/lint script is configured in `frontend/package.json`; no automated browser E2E test is checked in.
- `frontend/dist/` is ignored and exists locally, but is not part of the Git submission.
- No genuine screenshots are checked into `docs/images/`; only the capture instructions exist. The local `tmp/` screenshots are untracked and include one disconnected "Connecting" state and one connected setup/history state. They do not show a full comparison result, expanded citation, temporal version panel, or abstention panel, which are the recommended submission captures.

### 6.3 API functionality

- `GET /api/health`: 200; `status: ok`; `all_systems_available: true`; A/B/C all available; API key configured; BGE model cached; static index available with 1,123 chunks and snapshot `6bb6...`.
- `GET /api/history?limit=1`: 200; count 1.
- `POST /api/compare`: covered by 14 API tests with mocked systems; **not live-tested in this audit** because that would call Gemini. The saved run and UI history show it has worked.
- The API explicitly preserves errors and C abstentions rather than substituting answers. Tests cover this.
- Citation IDs are resolved only against evidence actually returned for the run; unresolved IDs stay unresolved. Tests cover non-fabrication and exclusion of ineligible temporal versions.

### 6.4 Citation traceability

| Check | Result | Source |
|---|---|---|
| B citation IDs resolve to same-run chunks | 18/18 = 100.0% | `final_summary.json` |
| B citations fully supported | 14/18 = 77.8% | same |
| B citations partially supported | 4/18 = 22.2% | same |
| B citations wholly unsupported | 0/18 = 0.0% | same |
| Q021-Q031 B fully supported | 3/11 = 27.3% | `article174_temporal_comparison.md` |
| Q021-Q031 C fully supported | 9/11 = 81.8% | same |
| Q021-Q031 C missing answer citations | 2/11 (Q023, Q025) | adjudicated CSV |
| Held-out C expected-version mapping | 10/10 = 100.0% | `updated_research_conclusion.md` |
| Held-out B/C citation support | **NOT RECORDED** | no score column |
| Citation precision/recall as a corpus metric | **NOT RECORDED** | no comprehensive benchmark |

The provenance audit verifies three concrete IDs end-to-end:

- `temporal-b866c870df1726976fa0a678`: original Article 174, 1949 scan p. 106/printed p. 89, interval `[1950-01-26, 1951-06-18)`, coverage through `1951-06-17`.
- `temporal-52328e6b839e4aae3dd6b302`: First Amendment Section 8, PDF p. 4, interval `[1951-06-18, null)`, coverage through `2026-05-01`.
- `chunk-b7bfe1824bde4311da347023`: frozen static index, 2024 consolidated PDF p. 111, no temporal metadata by design.

This is good traceability. The limitation is that **resolution is not support**: a real citation can still fail to support the answer, and a correct-version citation can still be an incomplete comparison. The project says this repeatedly; the audit agrees.

### 6.5 Temporal boundary and abstention tests

`tests/test_system_c.py` has 34 tests. The boundary/abstention set includes:

- `test_selects_a_version_inside_its_effective_interval`
- `test_excludes_version_before_effective_from`
- `test_excludes_version_at_or_after_effective_to`
- `test_null_effective_to_is_open_ended`
- `test_open_legal_interval_is_eligible_through_inclusive_coverage_date_only`
- `test_finite_legal_end_remains_exclusive`
- `test_selects_correct_version_across_an_amendment_boundary`
- `test_real_article_174_records_are_eligible_only_within_verified_coverage`
- `test_assent_date_does_not_extend_the_effective_interval`
- `test_partially_verified_pilot_records_are_never_eligible`
- `test_coverage_does_not_override_partially_verified_status`
- `test_temporal_index_rejects_unverified_or_wrong_date_input`
- `test_temporal_index_rejects_missing_or_exceeded_coverage`
- `test_abstention_reason_distinguishes_temporal_exclusions`
- `test_abstains_without_verified_eligible_version_and_skips_generator`
- `test_in_force_version_with_null_text_abstains_without_current_text_fallback`
- `test_ambiguous_natural_question_abstains_instead_of_using_all_verified_versions`
- `test_unresolved_natural_question_fails_closed_without_selecting_all_records`

All pass. Benchmark tests also cover Q032's explicit abstention and the requirement that a cutoff abstention cannot have a substantive gold answer. This is the strongest test coverage in the project.

What is **not** tested: multi-version comparator retrieval, because the design does not support it. Q040-Q042 expose that gap in the held-out run.

### 6.6 Reproducibility and setup

Strengths:

- Frozen static index hash and snapshot are recorded and match: SHA-256 `42502e3...`, snapshot `6bb6...`, 1,123 chunks.
- Canonical dataset hash `c15a...`, benchmark hashes `da99...` and `b02f...` are recorded in manifests.
- Live run directories contain `manifest.json`, `summary.json`, and per-system JSONL.
- `processed/full_corpus/phase0_reproducibility_manifest.json` hashes 187 files and records a missing `processed/chunks.json` rather than synthesizing it.
- `requirements.txt` exists; `frontend/package-lock.json` exists.
- `DEPLOYMENT.md`, `render.yaml`, and `frontend/vercel.json` provide a coherent local/hosted setup path.

Weaknesses:

- `requirements.txt` uses lower bounds (`>=`) rather than pins; there is no Python lockfile. A future install may resolve different versions.
- No CI workflow exists. The only YAML is `render.yaml`.
- The 1949 Constitution PDF is 213 MB and intentionally ignored; a fresh clone cannot re-verify the original Article 174 page image, only the canonical record and ledger.
- `final_experiment_manifest.md` is stale: it says "No live run has been performed" and "83 tests", while the live run exists and the suite is 119 tests.
- `article_174_timeline_verification.md` and the ledger disagree about whether the records are ready to be marked verified.
- `held_out_article174_comparison.csv` is from the failed run and contains no usable answers.
- `processed/static_rag/static_index.sqlite3` is a zero-byte tracked file; the configured index is `index.sqlite3`.
- The repository has no Dockerfile or one-command reproducibility script; setup is documented but manual.

### 6.7 Git status, uncommitted work, and security hygiene

`HEAD` is `014ccd9`. The working tree has **10 modified tracked files** and **10 untracked top-level entries** (20 status entries, 4,273 untracked files when expanded). One of the untracked entries is this audit report; the other nine predate the audit:

Modified:

- `.env.example`
- `DEPLOYMENT.md`
- `deploy/start_backend.py`
- `render.yaml`
- `results/system_a/runs.jsonl`
- `results/system_b/runs.jsonl`
- `results/system_c/runs.jsonl`
- `systems/README.md`
- `tests/test_web_api.py`
- `webapp/app.py`

Untracked top-level entries:

- `.codex/` (2 files, ~23 KB)
- `banking_ocr_results.txt`
- `extracted_questions.json`
- `p135.txt`
- `po_paid.txt`
- `po_part2.txt`
- `questions_import.json`
- `tmp/` (4,369 files, ~490 MiB, including browser profiles and QA screenshots)
- `tmp_token.txt` (382 bytes, UTF-16, starts with a JWT-style `eyJhbG...` header)
- `results/evaluation/final_project_status_audit.md` (this report)

`tmp/` and `tmp_token.txt` are **not ignored**. `tmp_token.txt` appears to contain credential material. It must not be committed; if it is a live token, it should be revoked/rotated. The ~490 MiB `tmp/` tree should be removed from the submission workspace or added to `.gitignore`; it is not part of the project and would make a repository clone or upload unwieldy.

Because `webapp/app.py` and `tests/test_web_api.py` are modified relative to `HEAD`, the passing tests reflect the working tree, not the committed snapshot. A reviewer who checks out `014ccd9` may see different behaviour. Commit the intended changes or document the exact working-tree state.

### 6.8 Documentation consistency register

| # | Document(s) | Claim | Actual / contradiction | Required action |
|---|---|---|---|---|
| 1 | `results/evaluation/final_experiment_manifest.md` | "No live run has been performed"; "83 tests" | Live development and held-out runs exist; project suite is 119 tests | Mark superseded or rewrite |
| 2 | `README.md` line 338; `submission/final_submission_checklist.md`; `submission/project_completion_status.md` | 102 project tests, 9 full-corpus, 19 canonical | 119 project, 11 full-corpus, 19 canonical on Python 3.10 | Update counts and note Python 3.11 teardown issue |
| 3 | `results/evaluation/citation_provenance_audit.md` | "Full Python test suite: 95/95 passed" | 119/119 on Python 3.10 | Update |
| 4 | `results/evaluation/article_174_timeline_verification.md` | Not ready to mark canonical records verified | Ledger and canonical dataset mark both Article 174 records verified | Reconcile in one dated decision record |
| 5 | `results/evaluation/full_corpus/final_result_report.md`; `error_analysis.md` | B held-out content refusals = 7 | Metric CSV and comparison CSV say 5; manual inspection finds 6 refusal-like | Correct to the scored definition |
| 6 | `results/evaluation/held_out_article174_comparison.csv` | A 10-row comparison file | All rows from the failed DNS run; all answers empty | Remove or rename `FAILED_RUN...` |
| 7 | `README.md` line 535 | Held-out run has no formal accuracy score file | `heldout_per_question_scores.csv` exists with 30 judged rows | Call it an informal/manual adjudication, or update the claim |
| 8 | `README.md`, PPT, submission | Headline development scores 16/25, 15/25, 9/25 | Adjudicated n=24 scores are 16/24, 14/24, 11/24 | Present both layers explicitly or adopt one |
| 9 | `scoring_methodology_note.md` | Proposed B 16/25, C 11/25 | Final adjudication is B 14/24, C 11/24; proposal was not applied | Label as superseded |
| 10 | PPT slide 9 | B 15/25, C 9/25 | Uses pre-adjudication scores while slide 11 uses adjudicated temporal subset | Add a footnote or update slide 9 |
| 11 | `submission/final_submission_checklist.md` | 102/102, 9/9, 19/19 | 119/119, 11/11, 19/19 | Update |
| 12 | `README.md` line 523 | 100-question answer-quality benchmark blocked | A 100-question current-text diagnostic exists but is unscored, with 31 failures per A/B and 100 C abstentions | Clarify "blocked" vs "diagnostic attempted" |

---

## 7. Task 5 — Base paper vs. this implementation

Status vocabulary: **COMPLETE** = paper's methodological element is implemented and measured at this project's stated scope; **PARTIALLY COMPLETE** = implemented or measured in part; **NOT STARTED** = no implementation/measurement; **BLOCKED** = attempted but cannot proceed with current sources/tools; **NOT APPLICABLE** = paper artefact that does not belong to an Indian Constitution study.

| # | Base paper requirement | Paper methodology | Our implementation | Status | Evidence or missing work |
|---|---|---|---|---|---|
| 1 | Treat legal QA as date-indexed retrieval and define temporal misgrounding | Retrieval conditioned on the legally applicable version at the question date; misgrounding defined as using an inapplicable version (§§1, 3) | System C filters canonical versions by reference date on `[effective_from, effective_to)` plus inclusive evidence coverage; report language uses the same framing | **PARTIALLY COMPLETE** | `systems/temporal_index.py`, `systems/system_c.py`; `README.md` lines 7-9; only Article 174 has eligible versions |
| 2 | Preserve article identity across versions with explicit validity intervals | Versioned corpus keyed by article identity; intervals from official consolidation/amendment metadata (§3.1) | Six canonical records with `version_id`, `article_number`, `effective_from`, `effective_to`, `evidence_coverage`, `verification_status` | **PARTIALLY COMPLETE** | `processed/canonical/article_versions_pilot.json`; only 2 of 6 records are verified and eligible; no clause/Schedule timeline |
| 3 | Build a source-provenanced multi-version corpus from authoritative legislative sources | 32,436 versions of the French tax code, 1938-2031, from official sources (§4) | Page-linked extraction inventory from the 2024 consolidated Constitution and 18 local amendment PDFs; 2,910 candidates, 2,904 unverified; 0 of 2,744 current-text candidates legally validated | **PARTIALLY COMPLETE / BLOCKED** | `processed/full_corpus/provision_versions.json`, `coverage_report.json`, `missing_amendment_sources.json`; 88/106 Amendment Acts missing, OCR unavailable, 355 pages without text layer |
| 4 | Use a version layer to filter eligible versions before retrieval | Multi-version index; retrieve over versions then select/condition by date | C filters to the single date-eligible verified version before building an in-memory index; no fallback to current text | **COMPLETE at pilot scope** | `systems/temporal_index.py`, `tests/test_system_c.py` (34 tests); Q032 abstention; limitation: cannot retrieve both sides of a comparison (Q040-Q042) |
| 5 | Compare parametric, static current-version, and versioned conditions | A parametric; B static current-version corpus; C versioned retriever; oracle-article ablation (§6) | A = Base LLM; B = frozen 2024 Constitution + selected amendment PDFs; C = verified-version temporal RAG; no oracle-article ablation | **PARTIALLY COMPLETE** | `systems/system_a.py`, `system_b.py`, `system_c.py`; B is a fixed mixed corpus, not pure current-only; no oracle-article condition; one model only |
| 6 | Build a difficult, frozen, expert-validated benchmark | 209 scored expert-reviewed questions across 33 CGI articles, frozen before retriever development (§5) | 32 development questions (25 eligible) + 10 prospective Article 174 questions; source locators and key facts; no external expert review; Q033-Q042 authored after C development | **PARTIALLY COMPLETE** | `benchmark/questions.json`, `benchmark/held_out_article174_questions.json`; validators pass; no inter-annotator agreement; held-out set not independent/blinded |
| 7 | Score deterministically from atomic required facts | Atomic nugget scoring via regex/numeric tolerance; expert review; no LLM-as-judge (§5.2) | Manual/rule-assisted expected-answer and key-fact judgments recorded per question; multiple scoring layers that disagree | **PARTIALLY COMPLETE** | `final_per_question_scores.csv`, `adjudicated_per_question_scores.csv`; adjudication changes 6 judgments; original scores not propagated; one adjudicator |
| 8 | Measure retrieval recall including recall@5 and version provenance | Recall@5, version-provenance metrics, oracle-article ablation (§§5-7) | Citation-ID mapping and manual evidence-requirement checks; no recall@k, no oracle ablation, no full top-k arrays | **PARTIALLY COMPLETE / NOT COMPUTABLE** | `final_summary.json` citation audit; `article174_temporal_comparison.md`; held-out JSONL omits `selected_version_ids`; no gold chunk sets |
| 9 | Run paired conditions on identical questions/dates and freeze configuration | Same questions/dates across conditions; frozen manifests and run config (§6) | Shared runner passes identical wording/date to A/B/C; run manifests and raw JSONL retained | **COMPLETE** | `benchmark/run_benchmark.py`; execution IDs `20261031T073135193342Z-58165fa8` and `20261031T084946583103Z-5efff8b3`; `manifest.json`/`summary.json` per run |
| 10 | Evaluate multiple models and use article-clustered inference | 11 models (5 closed + Gemini 2.5 Pro substitute + 5 open-weight); article-clustered inference (§6) | One model family (`gemini-3.5-flash-lite`); no clustering; no model-family comparison | **NOT STARTED** | `systems/generation_settings.py`; scoring CSV has no cluster/Article ID field; not feasible without new API budget and design |
| 11 | Report confidence intervals and significance tests | Article-clustered CIs and paired tests across models/conditions | No project-reported CIs or tests; audit-computed Wilson intervals and exact McNemar are descriptive only | **NOT STARTED (project) / exploratory only (audit)** | Section 5.7-5.8; one model, one Article, 10-25 questions, non-independent; no pre-registration |
| 12 | Release version-aware citation/jurisprudence links | 69,208 citation links in a version-aware jurisprudence dataset | Citation provenance audit for three concrete chunk IDs and per-answer citation support | **PARTIALLY COMPLETE** | `results/evaluation/citation_provenance_audit.md`; 18/18 B IDs resolve; no jurisprudence dataset; no comprehensive citation precision/recall |
| 13 | Provide a usable research artefact | Paper release: corpus, benchmark, code | FastAPI backend, React UI, history, citation expansion, JSON export, frozen index | **COMPLETE for demo scope** | `webapp/app.py`, `frontend/src/App.tsx`; health/history verified; production build passes; deployment unverified |
| 14 | French tax corpus and 69,208-link jurisprudence dataset | Paper-specific artefacts | Not part of an Indian Constitution study | **NOT APPLICABLE** | — |

### 7.1 Validity impact of the methodological differences

1. **Scale and clustering.** The paper can estimate article-level variance because it has 33 articles and 209 questions. This project has one Article with a verified transition and 11 temporal development questions plus 10 held-out questions. The C 11/11 temporal-validity result is therefore a gate test on a known boundary, not a population estimate. Any claim that C is "better at temporal reasoning" beyond Article 174 is unsupported.

2. **Baseline construction.** The paper's static baseline is a current-version corpus. This project's B indexes the 2024 consolidated text **plus selected amendment PDFs**, including the First Amendment. B can therefore retrieve some historical amendment text, which makes it a stronger and less clean baseline than the paper's static condition. Conversely, the 1949 original Article 174 is absent from B's corpus, so B fails Q021-Q023/Q029 for coverage reasons rather than only date-blindness. The A/B/C contrast is still meaningful, but it is not the paper's contrast.

3. **Condition C design.** The paper retrieves over a multi-version index and measures first-stage article recall separately. This project filters to the single date-eligible version **before** retrieval. That is a legitimate architectural choice and it makes the temporal gate auditable, but it means C cannot answer comparison questions that require both versions (Q040-Q042) and cannot measure version-selection recall over a candidate set. The 100% "version selection" figure is a citation-mapping proxy for 11 known items, not a retrieval metric.

4. **Benchmark independence.** The paper froze its benchmark before retriever development and had expert review. This project's Q021-Q032 were written around the known Article 174 transition, and Q033-Q042 were written after C existed. The held-out set is prospective in time order but not independent of the system design. This inflates the apparent C advantage relative to a genuinely blind benchmark.

5. **Scoring reliability.** The paper uses deterministic atomic nuggets with expert review. This project uses manual key-fact judgments by the project author, with a documented adjudication pass that changed six judgments. That is transparent, but it has no inter-annotator agreement and no external sign-off, so the scores carry adjudication risk that the paper's design reduces.

6. **Statistical inference.** One model and one Article rule out the paper's model-family comparisons and article-clustered inference. The audit's Wilson intervals and McNemar tests are descriptive only. A reviewer should treat the direction (C > B/A on the temporal subset) as a hypothesis for a larger study, not as a confirmed effect.

7. **Corpus verification.** The paper's corpus is built from official consolidated sources with version metadata. This project's verified base is two Article 174 records with documented provenance gaps (no Gazette facsimile, no explicit assent record, image-only 1949 source). The legal-verification claim is therefore bounded to those two records and to the stated evidence cutoffs.

---

## 8. Task 6 — Completion assessment and roadmap

### 8.1 Overall completion percentage

There is no project-defined completion metric. The figure below is an **auditor rubric** based on the submission's stated scope (an Article 174 temporal pilot plus a current-text inventory, not a full-Constitution reproduction). Weights reflect what a reviewer must see for the stated claims to be credible.

| Workstream | Weight | Completion | Weighted | Basis |
|---|---:|---:|---:|---|
| Research framing, scope, and honest limitations | 5% | 100% | 5.0 | README, reports and PPT correctly bound the claim to Article 174 |
| System A implementation | 5% | 100% | 5.0 | Implemented, tested, live run |
| System B implementation | 10% | 100% | 10.0 | Frozen index, hybrid retrieval, live run, citation audit |
| System C implementation | 20% | 80% | 16.0 | Gate/abstention complete and tested; only one Article; no comparator retrieval; no selector telemetry |
| Corpus and legal verification | 20% | 10% | 2.0 | 2 verified Article 174 records; 0/2,744 current-text provisions validated; 88/106 Acts missing |
| Benchmark design | 10% | 55% | 5.5 | 25 eligible development + 10 held-out; no external review; held-out not independent/blinded |
| Experiment execution | 10% | 80% | 8.0 | Two valid live runs; failed run artefacts and unscored 100-question diagnostic reduce cleanliness |
| Evaluation and reporting | 10% | 70% | 7.0 | Rich reports; three conflicting score layers; prose/CSV refusal conflict; no CIs/tests |
| API, frontend, deployment | 5% | 80% | 4.0 | API/UI/build verified; no hosted-deployment evidence; screenshots not checked in |
| Documentation and reproducibility | 5% | 70% | 3.5 | Strong manifests; stale manifest/test counts; no CI; unpinned deps |
| **Total** | **100%** |  | **66.0%** |  |

Subset view: engineering workstreams (A, B, C, API/frontend, execution) = 43/50 = **86.0%**; research/evidence workstreams (corpus, benchmark, evaluation, framing, docs) = 23/50 = **46.0%**.

Interpretation: the software is largely done; the **evidence base and reporting reconciliation** are the bottleneck. The 66% figure should not be read as "two-thirds of a paper"; it means the prototype is complete enough to demonstrate, but the study is not complete enough to support the paper-level claim.

### 8.2 Completed work

- Three comparable systems with shared generation settings and a shared benchmark runner.
- A working, tested temporal eligibility gate with half-open legal intervals, inclusive evidence coverage, fail-closed routing, and explicit abstention reasons.
- Two verified Article 174 versions with source locators, provenance ledgers, and a Q032 coverage control.
- A frozen static index with recorded SHA-256/snapshot and 1,123 chunks.
- Two valid live evaluation runs (development and held-out) with raw JSONL, manifests, and summaries.
- Per-question score files, an adjudicated overlay, citation audits, error analysis, and a research conclusion.
- FastAPI backend with citation resolution and abstention preservation; React UI with compare, history, citation expansion, and export.
- Passing Python 3.10 tests (119 project, 19 canonical, 11 full-corpus), passing benchmark validators, passing TypeScript and Vite production build.
- A 15-slide submission deck and speaker notes.
- A full-corpus extraction inventory with coverage report, source register, and missing-source list.

### 8.3 Remaining work

**Critical (must fix before submission):**
1. Reconcile the three scoring layers into one authoritative table with explicit denominators; propagate the adjudicated judgments or clearly label the headline as pre-adjudication.
2. Fix the B held-out refusal count (5 CSV vs. 7 prose) and document the Q041 edge case.
3. Replace or rename the failed-run `held_out_article174_comparison.csv`.
4. Rewrite or mark superseded `final_experiment_manifest.md` ("No live run", "83 tests").
5. Update test counts everywhere (119/119, 11/11, 19/19) and note the Python 3.11 teardown issue.
6. Reconcile `article_174_timeline_verification.md` with the ledger's verified decision.
7. Remove `tmp_token.txt` from the workspace or rotate/revoke it; add `tmp/` and the token to `.gitignore`.
8. Commit the working-tree changes to `webapp/app.py`, `tests/test_web_api.py`, and the run JSONL files, or document the exact audited state.

**High priority:**
9. Add citation support and temporal-validity scoring to the held-out set, or explicitly mark them NOT RECORDED in every summary.
10. Persist `selected_version_ids` and top-k evidence arrays in the runner for future runs; document that existing runs lack them.
11. Add checked-in screenshots showing a full comparison, expanded citation, temporal metadata, and an abstention.
12. Add a short statistics appendix with descriptive Wilson intervals and exploratory McNemar results, with the independence/multiplicity caveats.
13. Remove or document the zero-byte `processed/static_rag/static_index.sqlite3`.

**Research expansion (needed for a stronger claim, not for the current pilot):**
14. Verify additional Article histories with primary sources and commencement evidence.
15. Acquire missing Amendment Acts/commencement dates; run OCR where legally appropriate.
16. Build a genuinely independent, blinded benchmark authored by someone other than the system developer.
17. Obtain external constitutional-law review of gold answers and adjudications.
18. Add a second model family and article-clustered analysis before making comparative claims.
19. Implement multi-version comparator retrieval if comparison questions are in scope.

### 8.4 Critical submission issues

| # | Issue | Why it matters | Fix effort |
|---|---|---|---|
| 1 | Three conflicting score layers | A reviewer cannot tell which number is authoritative; temporal and full-development tables mix layers | 0.5 day |
| 2 | B refusal count 5 vs. 7 | Direct factual contradiction between CSV and prose | 1 hour |
| 3 | Failed-run comparison CSV in results tree | Could be mistaken for the held-out result | 15 minutes |
| 4 | Stale manifest and test counts | Undermines reproducibility claims; numbers are visibly wrong | 2 hours |
| 5 | Article 174 verification contradiction | Reviewer cannot tell whether the records are legally verified | 2 hours |
| 6 | Untracked JWT-like token and ~490 MiB `tmp/` | Security/hygiene risk; bloats submission | 30 minutes |
| 7 | Uncommitted API/test changes | Audited behaviour differs from `HEAD` | 1 hour |
| 8 | Held-out not independent/blinded | Limits the strength of the central claim | Cannot be fixed without a new benchmark; must be disclosed |
| 9 | Only two verified versions | Limits corpus claims; blocks full-Constitution evaluation | Weeks-months; out of current scope |
| 10 | No recall@k / selector telemetry | Retrieval claims are proxies | 1-2 days for future runs; not recoverable for existing runs |

### 8.5 Missing experiments and measurements

| Missing item | Status | Can it be recovered? |
|---|---|---|
| Retrieval recall@k (development and held-out) | NOT COMPUTABLE | No; top-k arrays and gold chunk sets were not persisted. Requires new runs and gold evidence IDs. |
| Direct C version-selector telemetry | NOT RECORDED | No for existing runs; citation mapping is a proxy. Add logging in future runs. |
| Held-out temporal-validity scoring | NOT RECORDED | Yes, offline adjudication of saved answers is possible. |
| Held-out citation-support scoring | NOT RECORDED | Yes, offline citation audit of saved answers is possible. |
| Token counts and API cost | NOT RECORDED | No; provider usage was not captured. |
| Isolated Gemini latency | NOT RECORDED | No; only wrapper wall-clock was recorded. |
| Multi-model comparison | NOT STARTED | Requires new API budget and design. |
| Oracle-article ablation | NOT STARTED | Would require a retrieval experiment with gold article IDs. |
| Article-clustered CIs/tests | NOT STARTED | Requires more articles and cluster labels. |
| Inter-annotator agreement / external legal review | NOT STARTED | Requires a second qualified reviewer. |
| Full-corpus 100-question answer-quality benchmark | BLOCKED | Requires verified provisions and gold evidence; the current diagnostic is unscored and had 31 A/B failures plus 100 C abstentions. |

### 8.6 Missing documentation and figures

- A single authoritative results table that labels every layer and denominator.
- A dated decision record reconciling the Article 174 verification status.
- A scoring-layer changelog explaining the adjudication and which documents were updated.
- A statistics appendix (or an explicit statement that no inferential statistics are claimed).
- Checked-in screenshots: full comparison, expanded citation, temporal version panel, abstention panel, history/export.
- A short "what is verified vs. inventoried" diagram or table suitable for the paper.
- A deployment verification record (URL, health response, date) or a statement that only local deployment was tested.
- A current test-count/reproducibility page generated from the actual environment.

### 8.7 Priority order

| Priority | Action | Effort | Dependency |
|---:|---|---|---|
| 1 | Freeze one scoring table; label original vs. adjudicated; update README/PPT/submission | 0.5 day | None |
| 2 | Fix refusal count and Q041 edge case | 1 hour | None |
| 3 | Remove/rename failed-run CSV; reconcile verification contradiction | 2 hours | None |
| 4 | Rewrite stale manifest; update test counts; add Python 3.11 note | 2 hours | None |
| 5 | Security/hygiene: token, `tmp/`, zero-byte DB, `.gitignore`, commit working tree | 0.5 day | None |
| 6 | Add held-out citation/temporal adjudication or mark NOT RECORDED | 1 day | Scoring criteria |
| 7 | Add checked-in screenshots and deployment record | 0.5 day | Running app |
| 8 | Add descriptive statistics appendix with caveats | 0.5 day | Per-question scores |
| 9 | Persist selector top-k telemetry for future runs | 1-2 days | Runner changes |
| 10 | Expand verified corpus and independent benchmark | Weeks-months | Legal sources, reviewer |

### 8.8 Effort estimate to a submission-clean state

- **Reporting/hygiene only (items 1-8):** approximately **3-4 working days**. This makes the existing evidence internally consistent and submission-safe without changing the research claim.
- **Adding held-out citation/temporal adjudication and a statistics appendix:** approximately **1.5-2 additional days**.
- **A stronger research claim (multiple verified Articles, independent benchmark, external review, second model):** approximately **6-12 weeks**, dominated by legal-source acquisition, verification, and reviewer availability. This is a different project scope, not a cleanup task.

### 8.9 Submission checklist

| Check | Status | Evidence |
|---|---|---|
| Research claim bounded to Article 174 pilot | PASS | README lines 7-9; `submission/project_completion_status.md` |
| Limitations disclosed | PASS | README, reports, PPT speaker notes |
| One authoritative score table | **FAIL** | Three layers in Section 5.1 |
| No contradictory refusal counts | **FAIL** | 5 vs. 7 in Section 5.4 |
| No failed-run artefacts presented as results | **FAIL** | `held_out_article174_comparison.csv` |
| Current manifest and test counts | **FAIL** | `final_experiment_manifest.md`; 102/95/83 vs. 119 |
| Verification status internally consistent | **FAIL** | Timeline report vs. ledger |
| Tests pass on documented Python | PASS (3.10) / FAIL (3.11 teardown) | Section 6.1 |
| Frontend build passes | PASS | Section 6.2 |
| API health/history verified | PASS | Section 6.3 |
| Citation traceability documented | PASS | Section 6.4 |
| Temporal boundary/abstention tests | PASS | 34 System C tests; Q032 |
| Reproducibility manifests/hashes | PASS with gaps | Section 6.6 |
| No secrets or oversized temp tree | **FAIL** | `tmp_token.txt`; `tmp/` ~490 MiB |
| Working tree committed | **FAIL** | 10 modified, 10 untracked entries |
| Held-out independence disclosed | PASS | README line 307; benchmark README |
| Held-out citation/temporal scores present or marked missing | **PARTIAL** | Section 5.4; NOT RECORDED labels needed |
| Recall@k / selector telemetry present or marked missing | PASS as disclosure / **FAIL as measurement** | Section 8.5 |
| External legal review | **NOT DONE** | No reviewer sign-off |
| Hosted deployment verified | **NOT DONE** | Only local health check |
| Screenshots checked in | **FAIL** | `docs/images/README.md`; only `tmp/` captures |

---

## 9. Audit conclusion

The project is a **credible, working research prototype** with an unusually honest limitations section and a genuinely well-tested temporal gate. Its central engineering claim — that a verified-version filter with explicit evidence coverage can prevent wrong-version retrieval and abstain beyond evidence — is demonstrated for Article 174 and supported by both unit tests and the Q032 control.

The project is **not yet a submission-clean study**. The main risks are not missing code; they are:

1. **Reporting inconsistency:** three scoring layers, stale test counts, a stale manifest, and a 5-vs-7 refusal contradiction.
2. **Evidence narrowness:** two verified versions, one Article, 0/2,744 current-text provisions legally validated, 88/106 Amendment Acts missing.
3. **Benchmark independence:** the held-out set was authored after the system existed and is not blinded.
4. **Missing measurements:** no recall@k, no selector telemetry, no tokens/cost, no isolated latency, no CIs or tests reported by the project.
5. **Hygiene:** an untracked JWT-like token, a ~490 MiB `tmp/` tree, and uncommitted API/test changes.

On the auditor rubric, overall completion is **66.0%** (engineering ~86.0%, research/evidence ~46.0%). A **3-4 day reporting-and-hygiene pass** would make the current evidence internally consistent and safe to submit as a bounded pilot. A stronger comparative claim would require a substantially larger verified corpus, an independent benchmark, and external legal review.

**No fixes were implemented during this audit.** The repository is unchanged except for this report.

---

*Audit completed 2026-12-02. All percentages computed by this audit are arithmetic from recorded per-question judgments and are labelled audit-computed. No new model calls, index builds, migrations, or benchmark runs were performed.*


