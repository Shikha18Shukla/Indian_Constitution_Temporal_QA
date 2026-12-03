# Article 243P Gazette verification and next Article expansion

**Prepared:** 2026-12-03  
**Scope:** Gazette evidence for Article 243P; bounded Article 243P history review; independent next-Article search; source-acquisition decision; controlled integration of the next supportable Article. No benchmark or Gemini runs were made.

## Executive decision

- **Article 243P remains blocked.** The 74th Amendment Act supplies Article 243P's insertion text, and the official consolidated Constitution dated 2026-05-01 gives the annotation `w.e.f. 1-6-1993`. The original S.O. 346(E) Gazette page was not located or inspected. The local amendment corpus and operation map are not exhaustive. No Article 243P version records were created.
- **Article 134A was the next Article supportable under the project's bounded-evidence standard.** Its original not-in-force state and 44th Amendment insertion were reconstructed from visually inspected primary Constitution/Act pages; the Article-specific effective date and post-insertion text through 2026-05-01 are supported by the visually inspected official consolidated Constitution. Two verified records were added to the runtime dataset, with a finite evidence cutoff and no assertion of validity after that cutoff.
- The underlying Gazette commencement facsimile for Article 134A and explicit assent/publication records were not inspected. These provenance gaps are recorded. The Article-specific date is supported by the official consolidated annotation, consistent with the evidence method used for the already verified Article 174 timeline.
- No additional Amendment Act PDFs were acquired: no official S.O. 346(E) facsimile was found, and no other missing Act was tied to the next selected Article by inspected primary evidence.

## Workstream A — S.O. 346(E)

The required evidence is the actual Government of India notification **S.O. 346(E), dated 1 June 1993**, under section 1(2) of the 74th Amendment Act. The needed document must show its heading/identifier, date, issuing authority, appointed-date wording, and Gazette issue and page details.

The local search of `raw/sources/` and `raw/amendments/` found no matching notification. The known `raw/amendments/074_Amendment_1992.pdf` is the Amendment Act, not the notification (SHA-256 `049e28f7cff79720c5a298e9facc5fdc7eaecdb78a707baad0504b214a788fd3`). Official e-Gazette, India Code, Legislative Department and Ministry-domain searches did not surface an inspectable copy. The official e-Gazette portal was inaccessible through the available web interface. A West Bengal State Election Commission compilation and other indexed references corroborate the identifier/date but are not the Gazette instrument.

**Result:** No Gazette URL, Gazette issue/page, exact notification wording, local file, retrieval timestamp, or notification hash can be reported. The claim that the notification itself appointed 1 June 1993 remains unverified from the instrument. The exact findings and searched sources are in [the Gazette verification note](article_243p_gazette_verification.md).

## Workstream B — Article 243P history

| Claim | Inspected evidence | Result / limit |
|---|---|---|
| Insertion wording | 74th Amendment Act, section 2, local PDF pp. 3–4; SHA-256 `049e28f7cff79720c5a298e9facc5fdc7eaecdb78a707baad0504b214a788fd3` | Primary Act text supplies Part IXA and Article 243P. Section 1(2) delegates commencement to a Gazette appointment. |
| Effective date | Official consolidated Constitution, as on 2026-05-01, PDF p. 158, printed p. 127; SHA-256 `4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b` | Its footnote says Part IXA was inserted under 74th Amendment section 2, effective 1 June 1993. This is official consolidation evidence, not inspection of S.O. 346(E). |
| Later changes through the snapshot | Consolidated edition Preface, PDF p. 2, and Article 243P page, PDF p. 158 | The Preface says amendments through the 106th Amendment Act, 2023 are incorporated and that footnotes identify amending Acts. The Article page shows only the Part IXA insertion annotation. No later change was identified in that official snapshot. |
| Independent completeness | Local `processed/amendment_operations.json` (160 selected operations) and 18 local Amendment Act PDFs; four local PDFs lack a searchable text layer | No later Article 243P operation was found in the checked local set, but this is not an exhaustive Act-by-Act search. No independent exhaustive official amendment-history register was located. |

The 74th Amendment text and official consolidation agree on the operative words, with typographic differences in dash/quote glyphs and line layout. The audit compared the text layer; it did not certify every glyph of the Act by rendered-page transcription. A defensible canonical Article 243P timeline still requires the actual S.O. 346(E) Gazette page and a history-completeness basis that meets the project standard. See [the complete-history audit](article_243p_complete_history_audit.md).

## Workstream C — next candidate and integration

Article 134A was selected based on the following inspected evidence:

1. The 1949 Constitution scan, PDF p. 87, printed p. 70, visibly shows Article 134 followed by Article 135 and no Article 134A. The scan SHA-256 is `9d907654a9f8000c0629000b6011e8b112a2d2b7f599a3130c618235b2b38f007`. Article 394, PDF p. 250, supports the initial constitutional effective date 1950-01-26.
2. The 44th Amendment Act, section 20, PDF p. 9, visually inserts a **new** Article 134A and supplies its complete operative text. The local Act SHA-256 is `428d3b207e4b62ab1568de542b45efe72e3ba75c69ebc60807e1567fabe2098d`.
3. The official consolidated Constitution page for Article 134A, PDF p. 94, was rendered and visually inspected. Its footnote states insertion under section 20 with effect from 1 August 1979. The same page contains the consolidated Article text. The edition cover is PDF p. 1, dated as on 1 May 2026; its Preface is PDF p. 2.
4. The Act scan's operative punctuation is retained in the canonical text (including its hyphen-minus separators). The consolidated page uses em-dash typography at those separators; no substantive word or clause difference was identified.

The Article-specific legal date is taken from the official consolidated footnote. The printed date beneath the 44th Amendment Act title, 30 April 1979, is recorded as a printed Act date only; it is not asserted as assent, publication, or commencement. The underlying commencement Gazette notification (reported in secondary leads as G.S.R. 383(E)) and explicit assent/publication records remain uninspected.

### Integrated Article 134A intervals

| Version ID | Legal interval | Evidence through | Operation/state | Status |
|---|---|---|---|---|
| `134A_pre_44th` | `[1950-01-26, 1979-08-01)` | 1979-07-31 inclusive | Not in force; `text: null` | verified |
| `134A_44th_s20` | `[1979-08-01, null)` | 2026-05-01 inclusive | Section 20 insertion | verified |

The null legal end means no cessation date is recorded. The evidence cutoff does not establish validity after 2026-05-01. Both records carry source locators, coverage references, and explicit unresolved provenance notes. System C excludes all four unchanged partially verified Article 21A/45 records.

## Workstream D — source acquisition

No new official PDF was acquired. The 74th Amendment Act and 2026 consolidated Constitution are already local and were sufficient for the available text/history review. The missing S.O. 346(E) notification was not located at an official source; no unofficial mirror was promoted to primary evidence. The local amendment inventory still has 18 Act PDFs (14 with text layers, four without) and 88 numbered Acts absent. That inventory is not evidence that every absent Act affects Articles 243P or 134A.

The official Act/consolidated source references and acquisition decisions are detailed in [the source-acquisition update](amendment_source_acquisition_update.md). No existing source file was overwritten, and no raw source was added.

## Integrated data and regression results

The deterministic runtime dataset builder now includes Article 134A's two records in addition to the unchanged six-record Article 21A/45/174 pilot and the two Article 85 records. `article_versions_pilot.json` itself was not modified. The runtime catalogue was regenerated after the version dataset was validated.

- Runtime dataset: **10 records total; 6 verified records across 3 Articles (85, 134A, 174); 4 partially verified records (21A and 45); 0 unverified records in this runtime dataset.** The separate Constitution-wide extraction catalogue still contains unverified candidates and is not a legal-version corpus.
- Article 243P: **0 records added.** Its Gazette commencement instrument remains missing and its amendment-history chain remains incomplete under the requested standard.
- Canonical validator: pilot dataset **6/6** records valid; runtime dataset **10/10** records valid.
- Article 134A focused tests: **6/6 passed**, including exact intervals, 1979-08-01 boundary selection, textless pre-insertion state, cutoff behavior, provenance, and mocked System C retrieval/generation gating.
- Full project tests: **148/148 passed** with Python 3.10.9. The suite includes System A/B/C, benchmark, canonical, catalogue and API regression tests. No live API call was made.
- Catalogue rebuild reports 106 Acts in scope, 18 local PDFs (14 searchable, four without text), 88 unavailable locally, and 3 Articles with verified runtime versions.
- Frozen Static RAG database `processed/static_rag/index.sqlite3` remains SHA-256 `42502e3cc66fa72bd4c288c440098b2a1e617e291a96cf9aad22acd4f2587adb`; the snapshot ID remains `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424`.
- Benchmark source hashes remain `benchmark/questions.json`: `da991b43f616bbe9c48c56f7335ea09c5773d9a60e0fd02e362331202865ee1a`, and `benchmark/held_out_article174_questions.json`: `b02f76053afb96ec56477c3097e683eac0b4c3af7ad2de97bb3fdca6cdcfd7a9`. No benchmark outputs were changed or rerun.

## Files changed or created

- `processed/canonical/build_verified_dataset.py` — reproducible Article 134A record definitions and coverage metadata.
- `processed/canonical/article_versions_verified.json` — rebuilt runtime dataset, now 10 records.
- `processed/canonical/build_constitution_catalogue.py` and `processed/canonical/constitution_catalogue.json` — updated runtime-version coverage summary/hash.
- `tests/test_article_134a_temporal_records.py` — six focused regression tests.
- `tests/test_constitution_catalogue.py` — count expectations updated to six verified versions across three Articles.
- `processed/canonical/README.md`, `systems/README.md` — describe the new bounded records and evidence limit.
- `results/evaluation/article_243p_gazette_verification.md`
- `results/evaluation/article_243p_complete_history_audit.md`
- `results/evaluation/next_article_candidates_update.md`
- `results/evaluation/amendment_source_acquisition_update.md`
- `results/evaluation/article_243p_and_next_expansion_report.md` (this report)

No changes were made to the Article 21A/45 records, benchmark questions/results, Systems A/B implementations, static index contents, `.env`, production database, or source PDFs. No commits or pushes were made.

## Remaining blockers and next action

1. Obtain and visually inspect the official Gazette page containing S.O. 346(E), including issue/page details, before revisiting Article 243P.
2. If the project requires underlying Gazette-level commencement and explicit assent/publication documentation for every record, obtain and inspect the corresponding Article 134A-era 44th Amendment Gazette materials before strengthening provenance; its current Article-specific effective date and bounded snapshot are sourced from the official consolidated Constitution.
3. Keep Article 21A and Article 45 excluded until their separate continuous-history and source gaps are resolved.

**Next practical step:** acquire the actual official S.O. 346(E) Gazette issue/page from the e-Gazette archive or an official government library, preserve its bytes and checksum, then independently verify its appointment wording. Do not add Article 243P records before that check.
