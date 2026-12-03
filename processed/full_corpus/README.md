# Full Constitution Phase 0/1 inventory

These artifacts freeze the project inputs and create a reproducible, extraction-only inventory from the locally available PDFs. They do not establish legal validity or complete amendment history.

## Reproduce

From the project root, using the existing Python 3.10 environment:

```powershell
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' processed/full_corpus/freeze_experiments.py
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' processed/full_corpus/build_inventory.py
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' processed/full_corpus/validate_inventory.py
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m unittest discover -s processed/full_corpus -p 'test_full_corpus_inventory.py' -v
```

The freeze script hashes existing source PDFs, input datasets, canonical records, benchmark files, system/configuration code, frontend/backend files, results and indexes. `.env` and `.env.local` are intentionally excluded and never opened. The manifest excludes its own output directory to avoid self-referential hashes. A missing expected path is reported rather than synthesized.

`build_inventory.py` reads PDFs and legacy JSON, then writes only inside `processed/full_corpus/`. PyMuPDF text-layer extraction is used; OCR is not performed. PDF page numbers are 1-based and retained separately for each record. Text fields contain the extracted PDF text without legal normalization. PDF text-layer extraction can still lose visual ordering or glyph fidelity, especially in tables and scans.

## Outputs

- `phase0_reproducibility_manifest.json`: SHA-256 paths and hashes for the pre-expansion experiment state.
- `source_document_inventory.json`: PDF title metadata, page counts, text extraction counts, file sizes and SHA-256 hashes.
- `provision_inventory.jsonl`: page records, current-text Article heading candidates, heuristic clause/subclause candidates, Schedule candidates and heuristic Schedule entries. Original scan pages remain represented even where no text layer exists.
- `amendment_operation_map.jsonl`: joins the existing operation metadata to target Articles and available local Acts. Every row remains an unverified candidate; no operation text, page locator or legal date is invented.
- `provisions.jsonl`: provision rows without the separate source-page rows.
- `amendment_events.jsonl`: the 160 unverified operation candidates in the requested event export.
- `provision_versions.json`: copies the six canonical pilot records unchanged, adds an unverified current snapshot candidate per extracted provision, and adds 160 textless amendment-version candidates. Null effective dates mean unknown; the 2026 snapshot date is not a validity boundary.
- `unresolved_evidence.json`: explicit missing source, locator, text-layer and date evidence.
- `legacy_article_dataset_reconciliation.json`: record/identifier/text comparison of `articles.json` and `articles_clean.json`.
- `coverage_report.json`: counts and known coverage limitations.
- `article_toc_reconciliation.json`: compares body-parser Article candidates with identifiers in the consolidated edition's Contents. Thirteen Contents-only identifiers are represented as null-text placeholders with page locators; two body candidates (132A and 371B) do not appear in the Contents list. The comparison is automated and still needs page-level human review.
- `amendment_source_coverage.json`: one row for each numbered Amendment Act 1–106, distinguishing local PDF availability, text-layer availability, unverified legacy metadata candidates, and missing official document/commencement evidence. Dates in `amendment_metadata.json` are not treated as verified.
- `missing_amendment_sources.json`: the exact 88 numbered Acts absent locally, with title/year candidates clearly labelled unverified, any official-domain PDF URL discovery leads, and the local acquisition result. A search result URL is not an obtained or reviewed source.
- `human_review_queue.json`: review tasks for partial canonical records, current-text candidates, amendment operations, and missing Act PDFs. Queue entries do not change verification status or System C eligibility.

## Current observed inventory counts

Counts are extraction/inventory counts, not a claim that the Constitution has been legally or structurally exhaustively parsed:

- Locally inspected PDF files: 20 (current consolidated edition, original image scan, and 18 Amendment Acts).
- Consolidated Contents Article identifiers: 504 distinct candidates, excluding the explanatory “Articles 230, 231 and 232…” note.
- Body parser Article heading candidates: 493. Thirteen Contents-only identifiers are carried as null-text placeholders; two body-only identifiers are 132A and 371B. The resulting inventory contains 506 distinct identifier candidates, not a final count of legally operative Articles.
- Schedule heading/sequence candidates: 12; the Second Schedule identifier is a sequence-gap candidate because its heading is absent from the extracted text layer.
- Heuristic Article clause/subclause candidates: 1,368.
- Heuristic Schedule entry/subentry candidates: 858.
- Amendment operation candidates: 160 across 123 Article identifiers; 156 target identifiers occur among the selected current-text Article candidates.
- Of numbered Amendment Acts 1–106, 18 are available locally and 88 are missing. Four local amendment PDFs (101, 102, 103 and 105) have no extractable text layer; OCR was not performed.
- The official Legislative Department collection page is identified as `https://www.legislative.gov.in/documents`. Its indexed result displayed 114 collection items, but that count is not a verified catalogue of Acts 1–106. Three individual official-domain PDF URLs were discovered for Acts 1, 2 and 106; no PDF was downloaded from these URLs or compared with local files in this pass. The local acquisition attempt failed at DNS resolution (`No such host is known`), so the 88 missing Acts remain missing. No new Amendment Act was obtained.
- OCR was unavailable in the current environment: neither a Tesseract executable nor a Python OCR package was present. No OCR was run or installed. The 355 consolidated Constitution pages without extractable text and four local amendment PDFs without a text layer remain unresolved.
- `articles.json`: 274 rows; `articles_clean.json`: 421 rows. They share 272 IDs; 263 overlapping texts differ after whitespace collapse and 9 compare equal. Neither legacy dataset is treated as authoritative.
- The original pilot remains six records across Articles 21A, 45 and 174: 2 verified Article 174 versions and 4 partially verified Article 21A/45 records. A separate `processed/canonical/article_versions_verified.json` now adds 2 bounded, verified Article 85 records; see that file's provenance fields. The inventory/version-export counts below intentionally remain frozen from the six-record pilot build.

The corrected Schedule parser run is kept separately under `processed/full_corpus/inventory_v2/`. It fixes the false Schedule boundary found on PDF page 323 without changing any legal verification status. The corrected candidate SQLite index is separately named `current_text_candidates_v2.sqlite3` and is not the default System B index.

The original `provision_versions.json` contains 2,910 records: 6 copied canonical pilot records, 2,744 unverified current-text candidates (including the 13 null-text Contents placeholders), and 160 unverified amendment-version candidates. That generated export predates the separate Article 85 dataset; the runtime default is `article_versions_verified.json`, which makes two versions each for Articles 85 and 174 eligible for System C. The four partially verified Article 21A/45 records and all generated candidates remain excluded.

`temporal_provision_versions.schema.json` and the generic dataset loader in `systems/temporal_corpus.py` provide a reviewed-version input contract for provision IDs such as `article:174/(1)` and `schedule:second/(1)`. This is a runtime/schema capability only: no generic Schedule or clause history has been reconstructed, and the inventory candidates are not accepted as verified historical records. Generic records still need exact source evidence, half-open intervals, and coverage provenance; System C continues to require `verification_status: verified` and a date within both legal validity and evidence coverage.

The amendment source register covers 106 numbered Acts: 18 local PDFs (14 with an extractable text layer and 4 without) and 88 Acts absent locally. The human review queue contains 2,996 tasks. These counts describe review workload, not completed legal verification.

## Separate current-text retrieval candidate index

`systems/current_text_index.py` builds `current_text_candidates.sqlite3` and `current_text_index_manifest.json`. It reads the current consolidated-text records from `provision_inventory.jsonl`, preserves duplicate candidates with stable per-row IDs and source/page/hierarchy metadata, and indexes 2,731 text-bearing candidates as 2,998 BGE chunks. The 13 textless Article candidates remain in the source inventory and are listed as excluded. Every indexed row is marked `legal_verification_status: unverified`; this index is not historical evidence and does not enter System C.

The original seeded retrieval-only probe run is in `diagnostics/`. Its original candidate index reported 89/100 targets in top five. A corrected v2 inventory/index and v3 rerun are separate: v2 has 3,004 chunks and v3 retrieves 91/100 target candidate IDs in top five, with complete top-five source/page metadata for 100/100 probes. These are diagnostics against unverified labels, not legal recall, answer correctness, or successful A/B/C tests. `RP082` remains incomplete at Ninth Schedule entry 229, and the RP036 target mapping needs review.

Reproduce the local build and probe diagnostics from the project root:

```powershell
python -m systems.current_text_index --batch-size 32
python processed/full_corpus/generate_retrieval_probes.py --count 100 --seed 174
python processed/full_corpus/run_retrieval_probes.py --top-k 5
```

To reproduce the corrected inventory without overwriting v1, use:

```powershell
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' processed/full_corpus/build_inventory.py --output-dir processed/full_corpus/inventory_v2
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' processed/full_corpus/validate_inventory.py --data-dir processed/full_corpus/inventory_v2 --phase0-manifest processed/full_corpus/phase0_reproducibility_manifest.json
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m systems.current_text_index --inventory-path processed/full_corpus/inventory_v2/provision_inventory.jsonl --index-path processed/full_corpus/current_text_candidates_v2.sqlite3 --manifest-path processed/full_corpus/current_text_index_manifest_v2.json
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' processed/full_corpus/run_retrieval_probes.py --probes processed/full_corpus/diagnostics/retrieval_probes.jsonl --index processed/full_corpus/current_text_candidates_v2.sqlite3 --top-k 5 --output processed/full_corpus/diagnostics/retrieval_probe_results_v3.jsonl --manifest processed/full_corpus/diagnostics/retrieval_probe_run_manifest_v3.json
```

All current-text candidates, clauses, schedules and operation mappings remain unverified. This inventory does not create historical Article versions or feed the records to System C. The frozen Static RAG index is read and hashed only; it is not rebuilt or modified.
