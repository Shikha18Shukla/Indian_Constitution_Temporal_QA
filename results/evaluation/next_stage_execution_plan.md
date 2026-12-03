# Next-stage execution plan: Constitution-wide Temporal RAG

Prepared from the repository state on 2026-12-03. This plan records observed files and dependencies before implementation; it does not promote extraction candidates to verified legal text.

## Current completed work

- A reproducibility inventory exists under `processed/full_corpus/`, including PDF/source hashes, a 2,744-row provision inventory, a 160-row amendment-operation candidate map, a current-text candidate index, and retrieval diagnostics.
- The frozen Static RAG index remains `processed/static_rag/index.sqlite3`; the full-corpus candidate index is separate at `processed/full_corpus/current_text_candidates.sqlite3`.
- The canonical pilot has six records: two verified Article 174 versions and four partially verified Article 21A/45 records. A separate `article_versions_verified.json` currently adds two verified Article 85 records.
- Generic catalogue and multi-provision temporal code/tests have recently been added in the current working tree. Current worktree includes broad user changes; preserve them and do not reset or overwrite them.
- The development and held-out experiment artifacts already exist and are frozen. No benchmark or historical score changes are in scope.
- Deployment manifests and user-facing documentation exist, but no hosted Render or Vercel deployment is evidenced by this repository inspection.

## Remaining work by independent workstream

| Workstream | Remaining work | Depends on | Exclusive output ownership |
|---|---|---|---|
| A. Current-text coverage | Reconcile extracted article/provision boundaries against the consolidated source; investigate unresolved IDs and schedules; quantify indexed, retrieved, and visually checked coverage separately. | Inventory and source-page mapping | `results/evaluation/current_text_coverage_report.md`; any later inventory/index changes require a separate reviewed change |
| B. Amendment/history expansion | Identify next provisions whose original text, each amendment operation, legal effective dates, and bounded evidence coverage can all be established from primary sources; keep gaps explicit. | Primary Act scans, commencement evidence, original/current source locators | `results/evaluation/amendment_coverage_and_expansion_report.md`; canonical dataset remains unchanged until evidence is reviewed |
| C. Temporal engine | Confirm generic provision IDs, interval and coverage gating, multi-transition selection, comparisons, evidence scoping, citation provenance, and safe abstention. Fix only demonstrated defects. | Canonical verified records and stable provision identifiers | `results/evaluation/temporal_engine_improvement_report.md`; code changes isolated to temporal modules and owned tests |
| D. QA | Run tests, targeted boundary tests, API/frontend checks, and verify five additional provisions only if authoritative evidence exists. | Workstreams A–C changes | `results/evaluation/next_stage_test_report.md`; tests owned separately from feature code where feasible |
| E. Application integration | Confirm API and UI display selected provision/version, interval, evidence cutoff, citations and abstention; test loading, error and long-answer states. | Stable API response contract | `results/evaluation/application_integration_report.md`; avoid changing legal/retrieval code |
| F. Documentation | Reconcile current-text extraction coverage vs verified historical coverage, supported query types, method separation, limitations and frozen results. | Reports A–E and final test outcomes | `results/evaluation/next_stage_documentation_report.md` |

## Shared-file conflicts to avoid

- `processed/full_corpus/provision_inventory.jsonl`, `current_text_candidates.sqlite3`, its manifest, and diagnostics are generated shared artifacts. Do not run concurrent writers or change these during independent audits.
- `processed/canonical/article_versions_verified.json` and `article_versions_pilot.json` are legal evidence records; only a single sequential, evidence-reviewed integration may edit them.
- `systems/temporal_corpus.py`, `systems/temporal_index.py`, and `systems/system_c.py` are shared engine files. Assign one implementation owner and apply changes sequentially after the read-only audit.
- `benchmark/`, `results/benchmark_runs/`, evaluation score files, run logs, frozen SQLite index, and existing experiment manifests are immutable for this work.
- Existing Git modifications and untracked files predate this plan. Do not clean, reset, rename, or reformat them wholesale.

## Recommended execution order

1. Capture and verify current hashes/status; do not overwrite the frozen index or experiment outputs.
2. Complete read-only coverage, amendment-source, and temporal-engine audits in separate report files.
3. Fix only reproducible parser/retrieval defects whose correction is supported by inspected source text; build candidate artifacts only under separate paths and compare their hashes/counts before adoption.
4. Select the next Article/provision by primary-source completeness, not by parser convenience. Reconstruct all transitions and interval boundaries before adding a record; leave it unavailable to System C until verified.
5. Add targeted tests for each change and run sequentially: focused tests, canonical validator, full Python suite, then frontend production build.
6. Perform API/UI checks against the local app without live Gemini unless explicitly needed; preserve all existing run histories.
7. Recompute coverage statistics from actual inventory and canonical records, then reconcile documentation and deployment instructions.
8. Produce the constitution-wide completion report with extraction, indexing, historical verification, and evaluation results reported as separate measures.

## Dependencies and current blockers

- The inventory reports 88 of the first 106 Amendment Act PDFs absent locally; four available amendment scans lack searchable text. The original Constitution scan is image-only.
- Most extracted current-text candidates have not been visually reviewed. Extraction or indexing does not make them legally verified.
- Only Articles 174 and 85 currently have verified temporal records; Article 21A and Article 45 remain partially verified.
- No exhaustive amendment-history proof exists for the full Constitution. Legacy operation maps and footnotes are candidate leads, not verified transition evidence.
- A generic temporal engine can support arbitrary provision identifiers technically, but legal answer coverage remains limited to records passing the verified-status and evidence-coverage gates.
- Hosted deployment credentials and provider-side configuration are not present in the repository, so deployment can be documented and statically checked but not claimed as completed.

## Execution status (2026-12-03)

- **A — current-text coverage:** completed as a bounded extraction/retrieval assessment. The standalone-uppercase Schedule parser correction was built into a separate v2 inventory/index; the 100-probe v3 diagnostic reached 91/100 candidate targets. The output remains unverified extraction data, not legal corpus coverage.
- **B — amendment/history expansion:** completed as a source-availability assessment. 18/106 local Act PDFs are available and 160 mappings remain unverified; no additional legal records were created.
- **C — temporal engine:** audited and boundary-tested. Runtime dataset contains four verified versions across Articles 85 and 174; Article 21A/45 partial records remain excluded. Multi-date comparison is available in the CLI but not the API/UI request.
- **D — QA:** completed for available tests/validators. Python 3.10.9 project tests 142/142, separate inventory tests 11/11, current-text diagnostic tests 3/3; benchmark, canonical and v2 inventory validators passed; frontend build passed. Five additional Article texts were not legally verified because candidate extraction is unreviewed.
- **E — application integration:** automated API tests and production bundle passed. Live health/browser interaction was blocked by localhost connection timeout; provider deployment was not attempted.
- **F — documentation:** completed with separate candidate-vs-verified scope, updated v2/v3 diagnostics, test report, integration report, documentation report and final status report.

**Frozen-state check:** Static SQLite SHA-256 remains `42502e3cc66fa72bd4c288c440098b2a1e617e291a96cf9aad22acd4f2587adb`, snapshot remains `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424`, and the original 32-question benchmark hash is `da991b43f616bbe9c48c56f7335ea09c5773d9a60e0fd02e362331202865ee1a`. Existing dirty worktree changes were preserved. `git diff --check` reports one trailing-space line in the pre-existing modified `results/evaluation/final_experiment_manifest.md`; that frozen experiment manifest was left untouched.
