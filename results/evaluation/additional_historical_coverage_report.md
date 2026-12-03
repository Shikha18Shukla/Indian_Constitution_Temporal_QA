# Additional Historical Coverage Report

**Date:** 2026-12-03 (Asia/Kolkata)  
**Scope:** Screened more than ten Article histories against local original/Amendment sources and the official consolidated Constitution as on 2026-05-01. Only bounded candidates with source text, initial/transition evidence, and consolidated-history support were integrated. Parser operation data was used only as a locator.

## Integrated records

Three additional Articles were integrated after the previous 17-record state:

| Article | Version record(s) | Source support and bounded coverage |
|---|---|---|
| 56 | `56_original_1949` | Original scan PDF p. 44 / printed p. 27 matches official consolidation PDF p. 58; Article 394 supports 1950-01-26; evidence through 2026-05-01. |
| 57 | `57_original_1949` | Original scan PDF p. 44 / printed p. 27 matches official consolidation PDF p. 59; Article 394 supports 1950-01-26; evidence through 2026-05-01. The nearby annotation on the consolidated page belongs to Article 58's Explanation, not Article 57. |
| 63 | `63_original_1949` | Original scan PDF p. 47 / printed p. 30 matches official consolidation PDF p. 60; Article 394 supports 1950-01-26; evidence through 2026-05-01. |

Text excludes marginal headings and retains operative words. The official consolidation's cover and preface establish its snapshot/history scope. No Article-specific change annotation appears for these three Articles. The bounded no-change finding uses the same official consolidated annotation standard already applied to Article 52; it is not a separate exhaustive search of every Amendment Act. No claim after the snapshot is made.

The current runtime dataset consequently contains **20 records, 16 verified across ten Articles, and four partially verified Article 21A/45 records**. Six multi-version histories have an explicit transition boundary (Articles 39A, 43A, 48A, 85, 134A and 174); Articles 52, 56, 57 and 63 are single-baseline histories. No Article 243P or 51A record was added.

## Candidate screen (15 Articles)

| Candidate | Decision | Main source finding / outstanding work |
|---|---|---|
| 39A | Integrated | 42nd Amendment s.8 insertion text visually checked; consolidated footnote states effective 1977-01-03; original 39/40 sequence shows pre-insertion absence. |
| 43A | Integrated | 42nd Amendment s.9 insertion text visually checked; consolidated footnote states effective 1977-01-03; original 43/44 sequence shows pre-insertion absence. |
| 48A | Integrated | 42nd Amendment s.10 insertion text visually checked on pp. 6–7; consolidated footnote states effective 1977-01-03; original 48/49 sequence shows pre-insertion absence. |
| 52 | Integrated | Original one-sentence text and Article 394 initial date; consolidated page matches, no Article-specific change annotation. |
| 56 | Integrated | Full original and consolidated Article text visually matched; no Article-specific change annotation. |
| 57 | Integrated | Original and consolidated sentence visually matched; no Article-specific change annotation. |
| 63 | Integrated | Original and consolidated sentence visually matched; no Article-specific change annotation. |
| 53 | Candidate only | Article page appears unannotated in the consolidated edition, but complete operative text was not independently transcribed and compared for canonical inclusion. |
| 60 | Candidate only | Text spans adjacent source pages; full exact transcription/whole-provision comparison was not completed. |
| 61 | Candidate only | Long multi-clause provision; full exact transcription and whole-provision comparison were not completed. |
| 62 | Candidate only | Multi-clause vacancy timing provision; exact text/date chain not completed. |
| 67 | Candidate only | Full text and amendment-history review not completed. |
| 69 | Candidate only | Oath provision and its full source sequence were not completely transcribed/compared. |
| 58 | Not an unchanged baseline | Official consolidated page carries a Seventh Amendment omission annotation in its Explanation; requires multi-version clause history rather than a one-version record. |
| 51A | Blocked | The 42nd Amendment scan reads “sprit” in clauses (e) and (h), while the consolidation reads “spirit”. No inspected corrigendum or Gazette-published Act resolves the conflict. |
| 243P | Blocked | S.O. 346(E) Gazette facsimile unavailable and later-history coverage is incomplete; see the dedicated Article 243P reports. |
| 243Q / 243ZF / 243B / 243C | Not ready | These share 73rd/74th Amendment commencement and history-coverage work not completed as a source-specific chain. |

The screen included more than ten candidates, but only the seven new Article records described above met the evidence standard applied in this repository. Candidates with incomplete full-text comparison were not promoted to canonical records.

## Evidence files and provenance gaps

The visually reviewed local source files remain unchanged:

- `raw/sources/Constitution_of_India_English_1949.pdf`, SHA-256 `9d907654a9f8000c0629000b6011e8b112a2d2b7f599a3130c618235b2b38f007`.
- `raw/amendments/042_Amendment_1976.pdf`, SHA-256 `9148fe881a4565beac0a545f710bf351e44ea551d1893b39875af8acb66ffc9f`.
- `raw/constitution/Constitution_of_India_2024.pdf`, official consolidated snapshot dated 2026-05-01, SHA-256 `4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b`.

No primary source PDFs were newly acquired. The actual Official Gazette commencement instrument for 42nd Amendment sections 8, 9 and 10 and explicit Act assent/publication records remain uninspected. Their effective dates are sourced from the official consolidated Article footnotes, not inferred from the Act's printed title date. Article 243P's separate S.O. 346(E) blocker remains unresolved. These source/provenance limits are retained in the version records.

## Validation

- Proposed expansion dataset: 20 records validated before runtime integration.
- Runtime dataset: 20 records pass the canonical validator.
- Article 56/57/63 selection, retrieval, coverage cutoff and source-locator tests are in `tests/test_temporal_expansion_records.py`.
- Existing partially verified Article 21A/45 records remain ineligible.

This report does not claim Constitution-wide historical coverage. It identifies a small set of verified bounded histories and the next source gaps.
