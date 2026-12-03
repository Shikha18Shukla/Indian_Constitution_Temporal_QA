# Temporal RAG Generalisation — Stage Report

**Prepared:** 2026-12-03 (Asia/Kolkata)  
**Purpose:** Extend the existing temporal engine and source-reviewed Article set while retaining verified-only retrieval, half-open validity intervals, bounded evidence coverage, and abstention on unsupported history. This report supersedes earlier 17-record readiness summaries; those files are preserved as historical snapshots.

## Current result

The runtime canonical dataset now contains **20 records**: **16 verified records across ten Articles** and **four partially verified records across Articles 21A and 45**. The original 17 records and their dates, text, intervals, evidence coverage, and statuses were preserved. Three bounded baseline records were added for Articles 56, 57, and 63. Their original scan text was visually compared with the official consolidated edition dated 2026-05-01; each has evidence coverage only through that snapshot. No post-snapshot validity is claimed.

The six represented transition boundaries occur in the histories for Articles 39A, 43A, 48A, 85, 134A, and 174. Articles 52, 56, 57, and 63 have one bounded baseline record each. System C still excludes all four partially verified Article 21A/45 records.

## Temporal existence states

`systems/temporal_states.py` provides six structured diagnostic states: `not_yet_inserted`, `in_force_verified`, `omitted_or_repealed`, `historical_text_unverified`, `evidence_unavailable`, and `outside_evidence_coverage`. System C records the state and explanation, and the API/frontend expose them. A pre-insertion conclusion requires a verified explicit no-text state adjacent to a verified insertion record. Missing timeline data is not treated as proof of non-existence. Null-text not-in-force and omitted states do not send a provision passage to retrieval or generation.

The data model still lacks a persisted `existence_status` field. Therefore the runtime distinguishes a source-supported pre-insertion sequence from missing evidence but cannot generalize legal non-existence from arbitrary `not_in_force` records. Synthetic tests cover omission/repeal labels; no real omitted Article is asserted by this work.

## Partial amendment composition

`systems/amendment_composer.py` is an isolated deterministic prototype for Article-level insertion/deletion/replacement and clause/subclause/proviso/explanation changes. It applies verified, sourced operations by effective date and explicit sequence, requires unique exact anchors, preserves surrounding text, and fails closed on ambiguous or unverified operations. Optional comparison with a consolidated text is byte-exact.

Seven synthetic tests pass. The prototype is **not integrated** with the canonical loader or System C and has not reconstructed any real Article. It does not interpret Amendment Act prose, infer commencement dates, or resolve renumbering and split/merge lineage.

## Historical coverage and source status

New bounded records for Articles 56, 57, and 63 were added after visual checks of original Constitution PDF page 44/printed page 27, page 44/printed page 27, and page 47/printed page 30 respectively; consolidated locators are pages 58, 59, and 60. Article 394 supplies the 1950-01-26 initial boundary. Their evidence cutoffs are 2026-05-01. Existing reviewed histories for 39A, 43A, 48A, and 52 were retained. No Article 243P or Article 51A record was added.

The evidence standard for selected records relies on inspected operative text plus official consolidated Article history annotations or an unannotated consolidated provision for the supported cutoff. The underlying Gazette commencement instrument for the 42nd Amendment insertions and explicit assent/publication provenance were not inspected. This accepted bounded-source convention is a documented provenance limitation and should be reconsidered if the project later requires direct Gazette proof for every delegated commencement. Article 243P remains blocked by the missing visually inspected S.O. 346(E) facsimile and incomplete full history; Article 51A remains blocked by the unresolved `sprit`/`spirit` source discrepancy.

## Current-text inventory

The source-occurrence identity overlay in `processed/full_corpus/inventory_v3/` preserves **3,601 rows**, including all **2,744 provision candidates**, with unique occurrence IDs. It retains **139 duplicate legal-ID groups / 360 additional rows** and all **13 null-text Contents placeholders**. Seven placeholders carry a printed “Omitted” hint in the Contents, but this is not treated as operative legal omission evidence. No rows were deduplicated and no legal-verification status was promoted.

Visual Schedule-page review corrected the v2 assignment ranges for the Sixth, Seventh and Eighth Schedules. Part assignments, parent hierarchy, 13 Contents-only Article bodies, and incomplete Ninth Schedule entry 229 remain unresolved. The v3 inventory is a traceability overlay, not a legally verified provision hierarchy.

The existing separate v2 candidate index has 3,004 chunks and the v3 probe manifest records **91/100** target candidates in top five with provenance present for all 100 queries. Those are extraction-candidate retrieval measurements only. The v3 SQLite build did not complete; `.building` and journal files remain, no valid v3 index is claimed, and the frozen Static RAG index was not touched.

## Retrieval, citation, and interface

System B remains static, uses its existing Article-aware hybrid retrieval, and retains its frozen index. System C applies verification, legal interval, and evidence-coverage checks before creating the temporal index; the index also validates eligibility defensively. The two-date comparison path selects each date independently and abstains if either side lacks eligible evidence.

The API resolves cited chunk IDs only against passages actually supplied to generation. Temporal metadata is preserved, and the frontend displays source/version/cutoff fields when present while labeling unavailable metadata rather than inferring it. These tests establish ID-to-passage provenance, not claim-level legal entailment. The frontend TypeScript and Vite production build passes. No live API calls or benchmark runs were made.

## Validation and frozen artifacts

- Canonical validator: **20/20 records valid**.
- Benchmark validator: **32 questions, 25 eligible, 7 pending**.
- Python project suite: **176/176 passed**.
- Separate full-corpus suite: **19/19 passed**.
- Frontend production build: `tsc -b` and Vite passed; 1,579 modules transformed.
- Frozen SQLite index SHA-256: `42502e3cc66fa72bd4c288c440098b2a1e617e291a96cf9aad22acd4f2587adb` (match).
- Static corpus snapshot ID: `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424` (unchanged).
- Development benchmark SHA-256: `da991b43f616bbe9c48c56f7335ea09c5773d9a60e0fd02e362331202865ee1a` (match).
- Prospective held-out benchmark SHA-256: `b02f76053afb96ec56477c3097e683eac0b4c3af7ad2de97bb3fdca6cdcfd7a9` (match).
- Preserved pilot SHA-256: `c15a559cd91bd364a7408983ff86f3fbbfa75ba72d151828fedd7497df596611` (match).

No Gemini calls, benchmark runs, static-index rebuilds, `.env` changes, production database changes, commits, or pushes were made.

## Remaining limits

This is selective bounded coverage, not full-Constitution temporal support. Most of the 2,744 current-text provision candidates have not been legally verified. The separate v3 candidate index is incomplete. Article 243P and 51A remain blocked. Partial amendment composition is not in System C. Claim-level citation correctness, cross-Part retrieval, exhaustive source-by-source amendment history, and browser-based live interaction were not established by this run.

## Files created or changed for this stage

**Temporal engine and API/UI:** `systems/temporal_states.py`, `systems/system_c.py`, `webapp/app.py`, `frontend/src/types.ts`, `frontend/src/App.tsx`, `tests/test_temporal_states.py`, `tests/test_web_api.py`.

**Composition prototype:** `systems/amendment_composer.py`, `tests/test_amendment_composer.py`.

**Bounded historical records/catalogue:** `processed/canonical/article_versions_expansion_records.py`, `processed/canonical/build_verified_dataset.py`, `processed/canonical/build_constitution_catalogue.py`, `processed/canonical/article_versions_expansion_proposed.json`, `processed/canonical/article_versions_verified.json`, `processed/canonical/constitution_catalogue.json`, `processed/canonical/README.md`, `systems/README.md`, `tests/test_constitution_catalogue.py`, `tests/test_temporal_expansion_records.py`.

**Inventory overlay:** `processed/full_corpus/build_inventory_v3_identity.py`, `processed/full_corpus/inventory_v3/provision_inventory.jsonl`, `processed/full_corpus/inventory_v3/candidate_identity_manifest.json`, `processed/full_corpus/test_inventory_v3_identity.py`.

**Reports:** `results/evaluation/temporal_existence_state_report.md`, `results/evaluation/partial_amendment_composition_report.md`, `results/evaluation/current_text_inventory_repair_report.md`, `results/evaluation/additional_historical_coverage_report.md`, `results/evaluation/retrieval_and_citation_quality_report.md`, `results/evaluation/next_stage_quality_assurance_report.md`, `results/evaluation/temporal_rag_generalisation_report.md`, and the candidate-ranking addendum in `results/evaluation/next_historical_article_candidates.md`.

The `.building` SQLite temporary and journal files are intentionally not listed as deliverables and were not altered.
