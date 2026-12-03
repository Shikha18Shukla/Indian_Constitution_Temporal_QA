# Constitution-wide Temporal Expansion — Consolidated Report

**Prepared:** 2026-12-03 (Asia/Kolkata)  
**Scope:** Resume and complete source-supported bounded expansion, current-text and engine review, controlled runtime integration, tests and frontend build. This is not a claim of full Constitution temporal coverage.

## Outcome

Four newly reviewed Articles were integrated into System C's bounded runtime dataset: **39A, 43A, 48A and 52**. The runtime file now contains **17 records: 13 verified records for seven Articles, and four partially verified Article 21A/45 records that remain excluded**. Existing verified Articles 85, 134A and 174 were preserved. The six Article 21A/45 partial statuses, legal text, dates and evidence were not upgraded or rewritten.

All 13 verified records have evidence cutoffs. The pre-insertion records for 39A, 43A and 48A cover through 1977-01-02; their inserted text records begin 1977-01-03 and have evidence through 2026-05-01. Article 52 is bounded through 2026-05-01. Article 85, 134A and 174 retain their existing cutoffs. A null legal end does not imply validity after an evidence cutoff. Six transitions are represented across Articles 39A, 43A, 48A, 85, 134A and 174.

The four new Article chains are verified under the repository's established bounded-evidence standard: exact operative wording from the visually inspected local Act/original scan, the relevant Article-specific effective-date or history evidence from the official consolidated Constitution, and a finite snapshot cutoff. The official consolidated Constitution is an official Government of India source, but it is not the underlying Gazette commencement instrument. That limitation is preserved in the records. If the verification policy is later tightened to require inspection of every delegated commencement Gazette notice, the three 42nd Amendment insertion chains would need review before continuing to treat them as verified.

## Candidate and source decisions

### Added

- **Article 39A:** Original sequence has Article 39 followed by Article 40; 42nd Amendment Act section 8 supplies the insertion; official consolidated Article footnote gives 1977-01-03. The original and inserted states are separately bounded.
- **Article 43A:** Original sequence has Article 43 followed by Article 44; 42nd Amendment Act section 9 supplies the insertion; consolidated footnote gives 1977-01-03. Text uses the Act's hyphen-minus typography; the consolidation renders an em dash. The source difference is documented, not normalized.
- **Article 48A:** Original Article 48 is followed by Article 49; 42nd Amendment Act section 10 supplies the insertion (text spans PDF pages 6–7); consolidated footnote gives 1977-01-03.
- **Article 52:** One baseline record, original text `52. There shall be a President of India.` Article 394 supports the 1950-01-26 initial boundary; the official consolidated page dated 2026-05-01 reproduces it with no Article 52-specific amendment annotation. No cessation date is inferred.

The primary source page images, text, effective dates, evidence coverage and unresolved provenance are recorded in `processed/canonical/article_versions_expansion_records.py` and the generated runtime dataset. `results/evaluation/next_historical_article_candidates.md` records other screened candidates and their disposition.

### Blocked or not selected

- **Article 243P:** Remains blocked. The Gazette S.O. 346(E), dated 1 June 1993, was not located as an official facsimile and not visually inspected. The 74th Amendment Act section 1(2) delegates commencement to an Official Gazette notification. The selected local Amendment Act set and operation parser are not exhaustive. Official consolidation corroborates but does not substitute for the missing notification under the user’s specific safeguard. No Article 243P records were created.
- **Article 51A:** Not added. The 42nd Amendment scan reads “sprit” in clauses (e) and (h), while the official consolidated text reads “spirit”. No inspected corrigendum or primary evidence resolves the conflict.
- **Articles 243Q, 243ZF, 243B and 243C:** Not added. They need independent full-chain source and commencement review; 243Q/243ZF share the 74th Amendment delegated commencement gap, while 243B/243C require their own 73rd Amendment chain checks.
- **Article 21A and Article 45:** Four records remain partially verified and ineligible. No evidence coverage or status changes were made.

The 42nd Amendment's scanned copy and official consolidation supplied the reviewed text for new insertion records. The underlying delegated commencement Gazette facsimile (identified in prior research as S.O. 26(E)) and explicit assent/Gazette-publication evidence were not inspected. These are stated as provenance limitations; the effective date used is the official consolidated Article footnote, not the Act’s printed title date.

## Temporal engine and current text

The engine review in `temporal_engine_expansion_report.md` established the existing fail-closed distinctions between no temporal record, unverified historical version, evidence cutoff/missing coverage, and an explicit null-text not-in-force state. Article 134A pre-insertion specifically selects its verified null-text state but sends no passage to retrieval or generation. The engine cannot currently label every not-in-force record as “did not exist” because the schema has no separate existence-status field; absence must not be inferred from a missing record. It selects complete version snapshots and does not compose partial amendment patches.

The current-text audit found 2,744 candidate provisions, 2,731 with text, 133 duplicate provision-ID groups (368 extra rows), 13 Contents-only Article placeholders, and Schedule-root boundary misclassification. The separate current-text diagnostic found 90/100 target hits in top five; this is not legal accuracy. `current_text_correction_proposal.md` specifies a non-destructive correction path. No current-text candidate inventory was rewritten and no frozen Static RAG index content was changed.

## Verification and test results

- Canonical validator: **17 records valid**.
- Focused Article expansion, Article 134A and catalogue tests: **27/27 passed**.
- Full Python test suite, Python 3.10.9: **158/158 passed**.
- Frontend: `npm.cmd run build` passed `tsc -b` and Vite production build (1,579 modules).
- No Gemini calls, benchmark runs, frozen-index rebuilds, benchmark modifications, or commits/pushes were performed.
- Local application port connectivity could not be determined: `Test-NetConnection` failed to query CIM resources and the Python TCP socket check was denied with WinError 10013. No service configuration was changed.

## Frozen artifact integrity

| Artifact | SHA-256 / ID | Status |
|---|---|---|
| Frozen Static RAG SQLite index | `42502e3cc66fa72bd4c288c440098b2a1e617e291a96cf9aad22acd4f2587adb` | Matches the recorded frozen file hash. Not rebuilt. |
| Static corpus snapshot | `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424` | Unchanged. |
| Development benchmark | `benchmark/questions.json` SHA `da991b43f616bbe9c48c56f7335ea09c5773d9a60e0fd02e362331202865ee1a` | Unchanged. |
| Prospective held-out benchmark | `benchmark/held_out_article174_questions.json` SHA `b02f76053afb96ec56477c3097e683eac0b4c3af7ad2de97bb3fdca6cdcfd7a9` | Unchanged. |
| Preserved pilot | `processed/canonical/article_versions_pilot.json` SHA `c15a559cd91bd364a7408983ff86f3fbbfa75ba72d151828fedd7497df596611` | Unchanged. |

## Changed and created files for this integration

- `processed/canonical/article_versions_expansion_records.py` — source-reviewed candidate records for Articles 39A, 43A, 48A and 52.
- `processed/canonical/build_verified_dataset.py` — deterministic builder now includes the reviewed expansion records and supports proposal-only output.
- `processed/canonical/article_versions_expansion_proposed.json` — separate 17-record proposal retained for provenance.
- `processed/canonical/article_versions_verified.json` — regenerated runtime dataset, 17 validated records.
- `processed/canonical/build_constitution_catalogue.py` and `processed/canonical/constitution_catalogue.json` — catalogue rebuilt with actual runtime counts.
- `processed/canonical/README.md`, `systems/README.md` — bounded record coverage and remaining limits documented.
- `tests/test_constitution_catalogue.py`, `tests/test_temporal_expansion_records.py` — updated counts and new transition, retrieval, cutoff, provenance and partial-status regression tests.
- `results/evaluation/next_historical_article_candidates.md` — ranked next candidates.
- `results/evaluation/current_text_correction_proposal.md` — non-destructive inventory correction plan.
- `results/evaluation/next_stage_full_test_report.md` — environment and validation details.
- `results/evaluation/constitution_wide_temporal_expansion_report.md` — this consolidated report.

Earlier source-review and audit reports were preserved and read; they were not rewritten to make their prior read-only scope statements retrospective integration claims.

## Remaining work

1. Obtain and inspect the official S.O. 346(E) Gazette facsimile and complete Article 243P's source history before adding any Article 243P canonical record.
2. Resolve the 51A `sprit`/`spirit` discrepancy from an official source before reconstructing it.
3. Decide whether the project’s verification threshold will continue to accept official consolidated Article annotations for delegated effective dates; otherwise re-review 39A/43A/48A (and existing analogues) pending direct Gazette instruments.
4. Perform the proposed page-anchored inventory repair separately, preserving all candidate rows and the frozen index.
5. Extend historical coverage Article by Article; 17 records across seven Articles remain a small, selective corpus, not full-Constitution history support.
