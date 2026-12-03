# Current-Text Inventory Repair and Quality Report

**Prepared:** 2026-12-03 (Asia/Kolkata)  
**Scope:** source-page review of the corrected `inventory_v2` schedule boundaries; a non-destructive row-identity layer for candidate rows; preservation of unresolved candidates; no changes to canonical legal histories, benchmark/results, Systems A/B, or the frozen Static RAG index.

## Results

The existing v2 inventory and its separate candidate index were validated, and a new `inventory_v3` identity overlay was created. The overlay preserves all **3,601 input rows** (2,744 provision rows plus source-page rows), preserves the original text and page references, adds **2,744 unique `candidate_record_id` values**, and does not merge or drop any rows. It retains **139 duplicate legal provision-ID groups / 360 extra rows** as separate candidates. IDs remain best-effort legal locators; the new candidate ID identifies a source occurrence and must not be mistaken for a verified legal provision ID.

All candidates remain `legal_verification_status: unverified`. The 13 Contents-only Article placeholders remain null-text. Seven Contents excerpts visibly include an “Omitted” marker; v3 records only that the marker occurs in the Contents source. It does not assign an operative legal omission status or date. The other six placeholders remain unresolved; no wording was inferred. The Article identifier reconciliation contains 506 distinct candidates with no duplicate Article heading IDs, but two body-only identifiers (132A and 371B) need review against the Contents and legal history.

## Source-page Schedule review

I rendered and inspected pages from `raw/constitution/Constitution_of_India_2024.pdf` (official consolidated edition dated 2026-05-01). The source page images confirm the key v2 boundary correction:

| Candidate root | PDF pages assigned in v2 | Source-page observations |
|---|---:|---|
| Sixth Schedule | 311–340 | PDF p. 311 visibly begins the Sixth Schedule; p. 340 visibly contains its closing paragraphs and “Amendment of the Schedule”. |
| Seventh Schedule | 341–355 | PDF p. 341 visibly begins the Seventh Schedule; p. 355 continues its List II. |
| Eighth Schedule | 356–357 | PDF p. 356 visibly begins the Eighth Schedule; p. 357 continues its language list. |
| Eleventh / Twelfth Schedules | 380 / 381 | The respective page images show those Schedule headings and lists. |
| Second Schedule | 294–299 | The v2 inventory marks this as `schedule_sequence_gap_candidate`. On PDF p. 294 the page begins with the bracketed Article locator and Part A, but the “Second Schedule” heading is not visible/extracted. The sequence candidate is retained and is not represented as a visually established heading. |

The v2 ranges correctly move the Seventh Schedule start from the defective v1 range (which included Sixth Schedule pages) to PDF p. 341. Descendants on PDF pp. 318–340 are assigned to `schedule:sixth`; pp. 341–355 to `schedule:seventh`; and p. 356 to `schedule:eighth`. The tested correction is limited to these source-confirmed ranges; it does not prove all 858 Schedule-entry boundaries or every parent assignment.

The Schedule Ninth entry candidate `schedule:ninth/(229)` is assigned PDF p. 371 and its extracted/visible passage ends after “(Amendment)”; PDF p. 372 begins entry 230. Entry 229 is therefore incomplete in this candidate extraction and must not be cited as a complete legal entry. The existing v2 tests also retain it as unverified.

## Duplicate IDs, clauses, parts and completeness

- The earlier v1 audit found 133 shared IDs / 368 extra rows; v2 reports 139 / 360. These are version-specific inventory counts after parser and Schedule-boundary changes, not evidence that one legal clause was duplicated or may be deleted. In the v2 inventory, Article headings remain unique, while clause/subclause labels and Schedule entry numbers collide across distinct source passages.
- Examples already identified include `article:3/(a)` on PDF pp. 33 and 34, `article:22/(3)/(a)` with distinct passages on PDF p. 43, and overlapping candidate segmentation for `article:171/(3)`. V3 assigns separate source-occurrence IDs but does not merge or adjudicate the passages.
- The inventory has 1,368 heuristic Article clause/subclause candidates and 858 heuristic Schedule entry/subentry candidates. These are boundaries proposed by the parser, not a complete or source-verified clause hierarchy. Provisos/explanations are not comprehensively enumerated as separate legal units.
- The inventory does not carry reliable Part assignments. V3 leaves Part assignment explicitly unresolved; it does not derive Parts from page ranges alone. Parser-suggested parent links remain review candidates. No uncertain Schedule entry, clause or parent was silently corrected.
- The 13 Contents-only placeholders remain distinct from omissions: the seven printed “Omitted” markers are merely Contents evidence; the other six are extraction gaps. Current operative wording and legal status require body-page and amendment evidence.

## Index state and retrieval diagnostic

The existing v2 separate candidate index has SHA-256 `0c5251d3a2c25dad99d6237907654cca3f4dc60bea8a9aa7a0973b34274132fa`, corpus snapshot `461354254bffc6f8fb482a615b8626adc02fbf392d057422666ca99a9f77fc96`, and 3,004 chunks. Its prior v3 probe run returned **91/100** target candidate IDs in top five and complete recorded provenance for 100/100 probe result sets. Those are unverified extraction-candidate diagnostics, not legal recall or answer correctness.

A new index build from `inventory_v3` was attempted at `processed/full_corpus/current_text_candidates_v3.sqlite3`, but did not complete in the available run: the builder left a locked `.building` SQLite temporary file, and a second invocation failed with Windows `PermissionError: [WinError 32]`. No usable v3 index or v3 retrieval result is claimed. The existing v2 candidate index and all frozen Static RAG files remain untouched. Do not delete the locked temporary file until the owning process/session is confirmed stopped.

## Validation and tests

- `validate_inventory.py --data-dir processed/full_corpus/inventory_v2 --phase0-manifest processed/full_corpus/phase0_reproducibility_manifest.json`: **Inventory validation OK**.
- Existing full-corpus inventory suite: **11/11 passed** using `python -m unittest discover -s processed/full_corpus -p 'test_full_corpus_inventory.py' -v`.
- New `test_inventory_v3_identity.py`: **5/5 passed**. It checks lossless row/text hashing, unique source-occurrence IDs, duplicate retention, Article heading uniqueness, placeholder handling, page provenance, v2 Schedule mappings, and unverified status.
- Frozen index not rebuilt. The Phase 0 inventory validator confirms the current frozen index hash/snapshot against its manifest; this work added no path pointing at or writing to that index.

## New files

- `processed/full_corpus/build_inventory_v3_identity.py`
- `processed/full_corpus/inventory_v3/provision_inventory.jsonl`
- `processed/full_corpus/inventory_v3/candidate_identity_manifest.json`
- `processed/full_corpus/test_inventory_v3_identity.py`
- `results/evaluation/current_text_inventory_repair_report.md`

The v3 index build is incomplete as described above; its `.building` temporary file is not a deliverable. The base v1/v2 inventories, candidate indexes, frozen Static RAG index, benchmark, and historical records were not overwritten.

## Recommended follow-up

1. Confirm/stop the outstanding v3 build session, then rebuild only the separate v3 candidate index with an observable foreground process; rerun the frozen probe file to produce a distinct manifest/result if the build succeeds.
2. Keep source-occurrence IDs distinct from legal provision IDs and citation IDs in any UI or API.
3. Visually inspect additional Contents-only body locations, Schedule boundary pages, and candidate passages before changing extraction text or hierarchy.
4. Retain the Ninth Schedule 229 incomplete candidate and add a review flag rather than expanding its text from neighboring material.
5. Resolve Part/parent structure and clause/proviso completeness in a reviewed inventory revision; preserve all earlier revisions and no legal-verification status upgrades.
