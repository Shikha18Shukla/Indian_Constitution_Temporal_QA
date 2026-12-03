# Independent history review: Article 43A candidate

**Decision:** Article 43A is a strong candidate for a bounded canonical timeline. The locally inspected original Constitution, the 42nd Amendment Act, and the official consolidated Constitution provide unusually direct support for the baseline absence, insertion text, commencement date annotation, and current text through 1 May 2026. Under the project’s existing Article 174 precedent—which accepts an official consolidated Article footnote for an effective-date boundary while retaining Gazette provenance as a limitation—the record appears to meet the existing bounded verification standard. If policy instead requires inspection of the underlying delegated-commencement Gazette notification as a hard requirement, the record must remain blocked until that instrument is obtained. No record was created or changed in this review.

## Sources inspected

| Source | Hash / size | Locator and inspection | Evidentiary value |
|---|---|---|---|
| `raw/sources/Constitution_of_India_English_1949.pdf` | SHA-256 `9d907654a9f8000c0629000b6011e8b112a2d2b7f599a3130c618235b2b38f007`; 213,220,509 bytes; 342 pages | Image scan, visually inspected PDF p. 39, printed p. 22. The same page visibly contains Article 43 followed by Article 44 and Article 45; there is no Article 43A in the sequence. Article 394 visually inspected at PDF p. 250 (printed p. 233 per contents; the page itself is not visibly foliated). | Primary source for original constitutional sequence and initial commencement rule. Article 394 says the remaining provisions came into force on 26 January 1950; Article 43A was not among the provisions listed as coming into force at once and did not yet exist in the original text. |
| `raw/amendments/042_Amendment_1976.pdf` | SHA-256 `9148fe881a4565beac0a545f710bf351e44ea551d1893b39875af8acb66ffc9f`; 112,438 bytes; 27 pages | Searchable-text PDF, visually inspected PDF p. 4 (Act title/date and section 1) and p. 6 (section 9). The Act title prints `[18th December, 1976.]`. Section 1(2) says commencement is on a date appointed by Central Government notification in the Official Gazette, with different dates possible for different provisions. Section 9 inserts Article 43A after Article 43. | Primary source for the insertion operation and exact wording; section 1(2) establishes that the printed Act date is not itself the commencement date. |
| `raw/constitution/Constitution_of_India_2024.pdf` | SHA-256 `4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b`; 2,684,622 bytes; 402 pages | Official consolidated edition dated “As on 1st May, 2026” on PDF p. 1. Preface PDF p. 2 says amendments through the 106th Amendment Act, 2023 are incorporated and footnotes indicate the Amendment Acts making amendments. Article 43A visually inspected on PDF p. 53; no printed page number was legible in that rendering. | Official consolidated evidence for the Article text and annotated Article-specific change history through 2026-05-01. Its Article 43A footnote states: “Ins. by s. 9, ibid. (w.e.f. 3-1-1977).” It is not a copy of the underlying Gazette appointment notification and says nothing about the period after its snapshot. |

The repository’s `processed/amendment_operations.json` identifies Article 43A as an insertion under section 9, and `processed/amendment_metadata.json` labels 1976-12-18 as assent and 1977-01-03 as commencement. These are parser/metadata leads, not independent evidence. The primary Act and official consolidation above—not those extracted fields—support the findings in this review.

## Exact text and operation

The visually inspected 42nd Amendment Act, section 9 (PDF p. 6), states:

> “43A. Participation of workers in management of industries.-The State shall take steps, by suitable legislation or in any other way, to secure the participation of workers in the management of undertakings, establishments or other organisations engaged in any industry.”

The official consolidated Article 43A page gives the same substantive wording, with its typographic heading dash rendered as “industries.—The” rather than the Act PDF’s “industries.-The”. Do not silently normalize punctuation when creating a canonical transcription; preserve the chosen source’s typography and record the consolidated rendering as comparison evidence.

The current consolidation footnote on Article 43A attributes the insertion to section 9 of the 42nd Amendment Act and gives the effective date as 3 January 1977. No later Article 43A amendment note appears on that page. The consolidation preface says it incorporates all amendments through the 106th Amendment Act, 2023, with footnotes identifying the Acts that made changes. On the project’s established bounded-source approach, this supports the Article-specific history through the edition date, 1 May 2026, without claiming anything later.

## Date distinctions and commencement evidence

| Date claim | What the inspected source says | Finding |
|---|---|---|
| Act year/title | “THE CONSTITUTION (FORTY-SECOND AMENDMENT) ACT, 1976” | Directly visible in the Act. |
| Date printed under Act title | `[18th December, 1976.]` on Act PDF p. 4 | Directly verified as the printed Act date. The page does not label it as the Act’s commencement date. The local PDF copy does not contain a Gazette masthead or an explicit assent recital. |
| Assent date | Local metadata says 1976-12-18 | Not independently established from an explicit assent recital in the inspected local copy. Treat as unverified provenance unless the Gazette-published Act front matter or other authoritative assent record is inspected. |
| Publication date | No Gazette issue date/masthead is present in the inspected Act-only PDF | Not established from the local primary copy. It must not be conflated with the printed title date. |
| Commencement mechanism | Act section 1(2), PDF p. 4: Central Government appoints date by Official Gazette notification; different dates may be appointed for different provisions | Directly verified primary evidence. |
| Article 43A effective date | Official consolidated Article 43A footnote, PDF p. 53: “w.e.f. 3-1-1977” | Official consolidated evidence for the effective date. The underlying commencement notification was not found locally. |

Because section 1(2) delegates commencement, the direct legal instrument would be the Gazette notification appointing commencement for section 9 (often identified in metadata as S.O. 26(E)); that notification was not present among the local PDFs reviewed. I do not treat the metadata entry as proof of the instrument. The official consolidated annotation independently states the effective date and is accepted for the project’s Article 174-style bounded record standard, but a strict primary-instrument-only rule would require the notification before verification.

## Timeline assessment

| Proposed state | Half-open interval | Evidence assessment |
|---|---|---|
| Article 43A absent / no operative text | `[1950-01-26, 1977-01-03)` | Original Constitution PDF p. 39/printed p. 22 shows Article 43 then Article 44, and Article 394 PDF p. 250 supports general commencement of the remaining provisions on 1950-01-26. The official consolidated footnote identifies the first insertion under 42nd Amendment section 9 effective 1977-01-03. This is supported through the official consolidated amendment-history convention; the actual appointment notification is not local. Text for the “not in force” state should be null, not a fabricated legal passage. |
| Article 43A inserted by section 9 | `[1977-01-03, null)` with evidence cutoff `2026-05-01` | Section 9 of the 42nd Amendment Act provides the exact operative text. The official consolidated footnote states the effective date and the Article page gives the current wording. The consolidated preface and absence of a later Article 43A annotation support the bounded history through 2026-05-01. A null legal end date must not be read as evidence of validity after the snapshot. |

## Remaining blockers and recommendation

1. **Underlying commencement Gazette:** The 42nd Amendment Act explicitly delegates the date to a notification. The local Gazette instrument appointing commencement for section 9 was not located or inspected. The official consolidated Constitution supplies the date `1977-01-03`; this gap is a provenance/primary-instrument limitation under the Article 174 precedent, but it becomes a hard verification blocker if project policy requires the delegated instrument itself.
2. **Assent and publication provenance:** The Act-only PDF prints `[18th December, 1976.]`, while local metadata labels that as assent. The inspected file does not independently establish assent or Gazette publication date. These are provenance gaps, not Article-specific interval gaps if the Article 174 standard is followed.
3. **Scope cutoff:** All conclusions stop at the official consolidated edition dated `2026-05-01`. No validity claim is made after that date. Do not assign coverage beyond this cutoff.
4. **Exact text punctuation:** The Act and consolidated rendering differ in dash typography. The canonical text must be transcribed from one declared source without silently normalizing that punctuation.

**Recommendation:** Article 43A is a practical next candidate and appears to satisfy the project’s existing Article 174-style standard for two bounded records, assuming the official consolidated footnote is accepted as evidence for the delegated effective date and the amendment-history completeness through its stated snapshot. If the standard is tightened to require the original Gazette commencement notice, keep the transition record unverified until the notification is obtained. Publication and explicit assent evidence should remain separately marked as provenance gaps; neither date should be substituted for 3 January 1977.
