# Current-text coverage and extraction assessment

**Prepared:** 2026-12-03. This report covers machine-extracted candidate text from the local 1 May 2026 consolidated Constitution PDF and retrieval-only diagnostics. It does not certify legal completeness or text fidelity.

## Inventory and candidate retrieval

The consolidated PDF `raw/constitution/Constitution_of_India_2024.pdf` has 402 pages; all 402 have a text layer. Across the 20 local source PDFs in aggregate, there are 857 pages: 502 with extractable text and 355 without. No OCR was performed. Source hashes are in `processed/full_corpus/source_document_inventory.json`.

| Measure | Count | Interpretation |
|---|---:|---|
| Distinct Article identifier candidates | 506 | 493 body candidates, 13 Contents-only placeholders; not a legal count of operative provisions. |
| Text-bearing Article/provision candidates | 2,731 | Of 2,744 total records; 13 placeholders have no operative text. |
| Clause, subclause and sub-subclause candidates | 1,368 | Heuristic hierarchy, not legally validated segmentation. |
| Schedule headings | 12 | The Second Schedule heading is a sequence-gap candidate, not an extracted heading. |
| Schedule entry/subentry candidates | 858 in the original v1 inventory | IDs and parent mappings contain duplicates/errors; v2 parser reclassification retains the total 2,744 provision rows, with updated hierarchy counts in its report. |
| Visually/legal-verified current-text candidates | 0 | All broad current-text candidates remain `unverified`. |

The original candidate index remains preserved at `processed/full_corpus/current_text_candidates.sqlite3` (2,998 chunks; SHA-256 `47503ea3e71605df4abd5e5e6afe7fd1c1948cb167c4b9931d21990dce837974`; snapshot `2ff6e95ee88a5df03ccc66b513ab43e04ab7c0b28f3629c6a5b630cc454e555f`). The corrected separate v2 inventory is under `processed/full_corpus/inventory_v2/`; its separate candidate index is `processed/full_corpus/current_text_candidates_v2.sqlite3` (3,004 chunks; SHA-256 `0c5251d3a2c25dad99d6237907654cca3f4dc60bea8a9aa7a0973b34274132fa`; snapshot `461354254bffc6f8fb482a615b8626adc02fbf392d057422666ca99a9f77fc96`). Both indexes are candidate engineering artifacts. The frozen Static RAG index was not rebuilt or modified.

The v2 index manifest records its input inventory path and SHA-256. Its embedding model is `BAAI/bge-small-en-v1.5`; 2,744 candidate records yielded 3,004 chunks. Thirteen textless Contents placeholders are retained in the inventory and excluded from retrieval. Duplicate identifiers remain distinct rows and need canonical identity review.

## Retrieval-only probes

The fixed 100-probe diagnostic was rerun against the corrected candidate index. Target metadata appeared in top five for 91/100 probes (91%); top-five passage/source/page provenance was complete for 100/100 queries. These are candidate-target retrieval diagnostics, not answer accuracy, legal recall, or evidence of verified current law.

| Probe version | Target in top five | Change/evidence |
|---|---:|---|
| Original | 89/100 | Baseline candidate index. |
| v2 | 90/100 | General parser fix recognized multi-letter Article suffixes, including RP008 Article 243ZF. |
| v3 | 91/100 | Corrected Schedule boundary parsing recovered RP078's target candidate; RP036's Schedule target remains suspect because the question/target mapping conflicts. |

The v3 artifacts are `processed/full_corpus/diagnostics/retrieval_probe_results_v3.jsonl` and `retrieval_probe_run_manifest_v3.json`. Nine probes still miss their metadata target: RP034, RP035, RP036, RP041, RP048, RP072, RP081, RP082 and RP091. Several are broad or omit Article identifiers, so misses are not all retriever defects. RP036 has a target/Schedule mismatch; RP082 points to an incomplete Ninth Schedule entry 229 extraction. The exact per-probe query, target, scores and passages are in the v3 JSONL.

The general parser update in `systems/static_index.py` handles inserted Article identifiers with multiple suffix letters. It does not promote current-text candidates to verified legal evidence and does not alter the frozen static index.

## Source spot checks and extraction defects

Four areas of the PDF were rendered and visually compared. This small sample does not establish representative fidelity across 2,744 candidates.

| PDF page (1-based) | Visual observation and consequence |
|---:|---|
| 40 | Articles 17–19 and footnotes are legible; Article 19's candidate spans pages 40–42. Only the sampled opening is checked. |
| 84 | Article 114/115 clause starts align with the extracted headings in the sampled segment. |
| 323 | Image shows Sixth Schedule paragraph 8. The v1 parser incorrectly attributed it under the Seventh Schedule due to a body mention. The corrected parser requires standalone uppercase Schedule headings; v2 places p.323 under Sixth and starts Seventh at p.341. |
| 371–372 | Ninth Schedule entry 229 is incomplete at the end of PDF p.371, ending in “(Amendment)”; p.372 begins entry 230. The candidate remains incomplete and unverified. No missing words were supplied. |

An earlier broad Schedule match allowed ordinary body references to begin/extend a Schedule. The parser now uses standalone uppercase headings. Tests inspect the actual PDF boundary. Page 323 is no longer attached to Seventh Schedule in v2. Entry 229's locator is restricted to the page contributing text; the extracted string retains PDF whitespace and remains incomplete. No OCR or legal correction was applied.

The extracted corpus reports zero Unicode replacement characters U+FFFD. That does not rule out other glyph/display conversion issues seen in extracted strings. Exact punctuation and typography still require page-level comparison.

## Current status and next steps

- Broad extraction and candidate retrieval exist; validated Constitution-wide current-text coverage does not.
- 13 Article Contents placeholders, two body-only identifiers (132A and 371B), duplicate IDs, heuristic clause nesting, Schedule hierarchy issues and incomplete page-spanning entries remain review items.
- The 100-probe run is useful for retrieval engineering, but targets come from unverified candidate metadata and the ambiguous probes should not be treated as gold test cases.
- The independent current-text 100-question A/B/C attempt is also unscored: A and B each completed 69/100, with 31 rate-limit/empty-response failures; C abstained on all 100 because no eligible verified versions covered those questions. No answer-correctness adjudication was performed.
- Four verified historical versions across Articles 85 and 174 are available in the separate runtime dataset. This is not Constitution-wide historical support; Article 21A and Article 45 remain partially verified.

The shortest defensible next step is stratified visual/legal review of candidate provisions and their hierarchy, beginning with source pages and stable identifiers. Add a version only after every relevant amendment text and effective boundary has primary-source support.

## Reproduction artifacts

- Source page/hash inventory: `processed/full_corpus/source_document_inventory.json`
- Original inventory and report: `processed/full_corpus/provision_inventory.jsonl`, `coverage_report.json`
- Corrected inventory: `processed/full_corpus/inventory_v2/`
- Candidate-index manifests: `current_text_index_manifest.json`, `current_text_index_manifest_v2.json`
- Probe versions: `retrieval_probe_run_manifest.json`, `retrieval_probe_run_manifest_v2.json`, `retrieval_probe_run_manifest_v3.json`
- Rendered review images: `tmp/pdf_review/constitution-page-40.png`, `constitution-page-84.png`, `constitution-page-323.png`, `constitution-page-371.png`, `constitution-page-372.png`

**Conclusion:** retrieval and extraction tooling now cover a broad candidate set, but all candidates remain unverified. Do not describe this as reliable Constitution-wide legal or historical coverage.
