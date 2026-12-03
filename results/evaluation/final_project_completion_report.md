# Final Project Completion Report

**Project:** Temporal-Aware, Evidence-Grounded Retrieval for Legal Question Answering

## Completion status

The DeepEval run was audited and a run-specific report was produced from its saved results. The project cannot be declared fully submission-ready: the requested existing manuscript, `Temporal-Aware, Evidence-Grounded Retrieval for Legal Question Answering final.docx`, was not found in the repository or Desktop search, and the existing paper audit also records no manuscript draft. Without that source, its authors, references, academic structure, and formatting cannot be preserved or checked. No replacement paper was fabricated. No revised DOCX or PDF was created.

## DeepEval run

Run `20261203T152956Z-3d0c2699` used DeepEval 4.3.7, generation model and judge `gemini-3.5-flash-lite`. Q021?Q031 were attempted: 10 generations succeeded, Q031 failed with Gemini 429 `RESOURCE_EXHAUSTED` (free-tier request-per-minute quota). Of 77 possible question-metric slots, 42 were scored, 27 returned metric errors (21 503 and 6 429), and 8 were not applicable. These judge scores are secondary automated measurements, not human-adjudicated truth. Q032 was separately and correctly abstained with `beyond_evidence_coverage` for 2026-05-02 after the 2026-05-01 evidence cutoff, with no evidence exposed. The run report includes per-question metric statuses, answers, citation resolution, temporal decisions, errors and hash checks.

## Existing human-adjudicated A/B/C results

The frozen Phase 2 adjudication remains the authority for the three-system comparison; DeepEval was System C only and is not substituted for it.

| Evaluation slice | System A | System B | System C |
|---|---:|---:|---:|
| Development set, n=24 (strict correct) | 16/24 (66.7%) | 14/24 (58.3%) | 11/24 (45.8%) |
| Article 174 Q021?Q031 temporal validity | 7/11 (63.6%) | 5/11 (45.5%) | 11/11 (100%) |
| Article 174 Q021?Q031 substantive correctness | 4/11 (36.4%) | 3/11 (27.3%) | 11/11 (100%) |
| Prospective held-out Q033?Q042 strict correct | 5/10 (50%) | 2/10 (20%) | 6/10 (60%) |

The prospective held-out set was created after System C development and is neither independent nor blinded. The sample covers only Article 174 and one amendment transition. Overall development and held-out comparisons were not statistically significant. These results are limited, descriptive evidence; they do not establish broad superiority or generalisation.

The verified runtime temporal scope is two Article 174 versions: original `[1950-01-26, 1951-06-18)` with evidence through 1951-06-17, and the First Amendment replacement `[1951-06-18, null)` with evidence through 2026-05-01. Article 21A and Article 45 records remain partially verified and are excluded by System C?s verified-only gate. The wider Constitution is not fully historically versioned.

## Integrity and validation

The DeepEval run JSON summary reconciles with its 11 question records and one separate Q032 control. Frozen SHA-256 values matched during this audit for benchmark questions, canonical records, static SQLite index, DeepEval dataset, metrics configuration, and abstention-control file; details are in the run report. Prior failed DeepEval run directories were preserved. No benchmark rerun, Gemini call, dependency change, `.env` change, index rebuild, system change, or Git operation was performed.

Focused validation: `tests.test_deepeval_harness` passed, 15/15 tests, using the configured Python 3.10 interpreter. The tests make no live API calls. The run-specific report was checked against the preserved JSON summary (11 substantive rows plus Q032 control), and the frozen input hashes matched. No DOCX/PDF open or render check was possible because no manuscript source or revised document exists. No reliable DOCX/PDF open/render check was possible because no manuscript source or revised document exists.

## Files created in this task

- `results/deepeval/runs/20261203T152956Z-3d0c2699/deepeval_final_report.md` ? rendered report based on the preserved run records.
- `results/evaluation/final_project_completion_report.md` ? this completion report.

No source experiment, benchmark, canonical data, index, or existing report was modified.

## Remaining essential work

Provide the actual manuscript DOCX (including its current author and reference content) or its correct project path. Then the manuscript can be revised, checked for placeholders and cross-section numerical consistency, rendered page-by-page, and exported to PDF if a reliable converter is available. Until then, manuscript completion and final submission readiness remain blocked.
