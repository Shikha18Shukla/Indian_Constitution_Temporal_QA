# Amendment Coverage and Historical-Version Expansion Report

**Prepared:** 2026-12-03  
**Scope:** Read-only review of the local amendment source register, operation map, canonical version records, Article 85/174 evidence records, and Phase 2 evaluation material. This report does not modify legal records or promote parser candidates.

## Findings

### Local Amendment Act coverage

The repository has local PDFs for 18 of the 106 numbered Constitution Amendment Acts represented in the source register. Fourteen have extractable text layers and four do not. The 88 missing local Acts are enumerated in `processed/full_corpus/amendment_source_coverage.json` and `processed/full_corpus/missing_amendment_sources.json`.

| Availability | Count | Consequence |
|---|---:|---|
| Local PDF, text layer available | 14 | Candidate text can be inspected, but the inventory labels these copies unreviewed; this does not itself verify operations or dates. |
| Local PDF, no extractable text layer | 4 | Text must be visually reviewed or transcribed; no OCR is recorded. |
| No local PDF | 88 | Primary operative text and any delegated commencement evidence must be obtained before affected histories can be closed. |

The 18 local files are Acts **1, 24, 25, 42, 44, 52, 61, 73, 74, 86, 91, 93, 101, 102, 103, 104, 105 and 106**. Acts 101, 102, 103 and 105 lack extractable text. The locally available set is not a complete or representative history for all constitutional provisions.

### Amendment mappings and event candidates

`processed/amendment_operations.json` contains 160 operation rows. The generated `processed/full_corpus/amendment_operation_map.jsonl` maps them to 123 distinct Article identifiers. All 160 are explicitly unverified candidates: the legacy operation source does not provide verbatim operative text, reliable source-page/section locators, or independently established commencement dates. The map reports 160/160 target identifiers as present in the current-text inventory, but identifier presence is not evidence that the mapping or operation is legally correct.

The source register additionally reports four amendment metadata rows with a null candidate commencement date (Acts 101 and 106 are explicitly listed; the remaining rows depend on the underlying register fields). Legacy dates remain metadata candidates rather than verified legal dates. The operation map has no operation rows for many possible changes; absence of a row cannot establish that an Article was never amended.

The local acquisition record says no document was downloaded during that inventory pass, and records DNS resolution failure. It separately notes official-domain catalog discovery, while warning that the displayed collection count is not a one-to-one verified inventory of Acts 1–106. A discovery URL is not a reviewed primary source.

### Historical-version records

The full-corpus generated version export has 2,910 rows: six copied canonical pilot records, 2,744 current-text snapshot candidates (13 of those have no text), and 160 textless amendment-version candidates. The 160 operation-derived entries are placeholders, not reconstructed Article texts. All 2,744 current-text candidates remain unverified extractions. They are not historical gold records.

The current added file `processed/canonical/article_versions_verified.json` contains eight records: the six-record pilot plus two Article 85 records. Its dataset note identifies bounded verified Article 85 and Article 174 intervals. This is distinct from `processed/canonical/article_versions_pilot.json`, which remains the six-record source pilot and still marks Article 21A and Article 45 records partially verified. The Article 85 record text reports visual inspection of the original Constitution, First Amendment Act, and consolidated edition locators; its code-generated dataset is evidence documentation, not proof that the rest of the Constitution has been reviewed.

| Article | Records represented in the new verified dataset | Bounded interval / evidence cutoff | Assessment |
|---|---:|---|---|
| 174 | 2 | Original `[1950-01-26, 1951-06-18)`, evidence through `1951-06-17`; replacement `[1951-06-18, null)`, evidence through `2026-05-01` | Verified in the existing pilot under the documented source standard. Open legal interval does not imply evidence beyond cutoff. |
| 85 | 2 | Original `[1950-01-26, 1951-06-18)`, evidence through `1951-06-17`; First Amendment s.6 replacement `[1951-06-18, null)`, evidence through `2026-05-01` | Added bounded records are marked verified in `article_versions_verified.json`; the evidence limitations and cutoff are recorded there. |
| 21A, 45 | 4 | As in the pilot | Partially verified; not eligible for verified-only temporal retrieval. |
| Other Articles | 0 verified historical records | — | Existing operation/current-text candidates do not constitute version histories. |

This yields **4 verified historical versions across 2 Articles** in the added dataset, while the six-record pilot itself remains at **2 verified and 4 partially verified**. No conclusion of exhaustive amendment history is supported for Articles generally. For Article 85, the bounded evidence is recorded through 2026-05-01; no post-cutoff legal validity is asserted.

## Expansion blockers

1. **Missing primary Acts:** 88 of 106 numbered Amendment Act PDFs are absent locally. For Articles whose amendment chains include these Acts, text and transition evidence cannot be closed from local files.
2. **Scanned Acts:** four local Amendment Act PDFs have no extractable text layer. Their operative provisions require visual page inspection or a documented transcription.
3. **Incomplete amendment crosswalk:** the 160 operation candidates cover 123 Article identifiers, but their mappings are unverified and lack complete source locators. Legacy amendment notes are known to contain alignment errors; they cannot be treated as an authoritative Article-to-Act map.
4. **Commencement evidence:** Act dates, assent, Gazette publication, and commencement are separate claims. The metadata register does not independently prove them. Each transition needs the Act's commencement clause or the relevant official notification.
5. **Base-text and continuity evidence:** an Article's current consolidated wording alone does not establish all prior wordings or continuous intervals. Each version needs source-backed text and boundaries, including evidence for omitted/inserted states where relevant.
6. **Current extraction is not verification:** inventory and index entries preserve source locators but remain unverified. They can support extraction diagnostics, not verified temporal answers.

## Practical expansion order

1. Reproduce source-register, operation-map and version-export counts from the manifests before a batch begins.
2. Choose one Article at a time only after comparing the consolidated Article's amendment footnotes with every available primary Act and identifying unavailable gaps.
3. Prioritize Articles for which the original Constitution page, every operative Amendment Act section, and every commencement source are locally available. Treat legacy notes as discovery leads only.
4. Visually compare legal wording and locators against source pages; record assent, publication, commencement and effective dates separately.
5. Add a version only after text and both interval boundaries are supported; add evidence coverage only through the last date supported by the checked sources. Keep incomplete chains excluded from verified retrieval.
6. Expand the generic temporal engine only against generic fixtures and independently checked records. Do not use extraction counts or live retrieval success to imply legal coverage.

## Scope limitation

This is a repository-state report, not an independent legal opinion. The available records support bounded Article 85 and Article 174 histories only. The 18 local Acts and 160 operation candidates are a partial source and mapping set; neither establishes comprehensive amendment history for all constitutional provisions. No raw source, canonical dataset, system, index, benchmark, or experiment output was changed for this report.
