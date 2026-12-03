# Independent Article 51A history review

**Review date:** 2026-12-03  
**Decision:** The Article 51A history has a well-supported two-stage outline, but I do **not** recommend adding verified canonical records yet. There is an exact-wording conflict between the visually inspected 42nd Amendment Act page and the official 2026 consolidated text: the Act scan reads “sprit” in clauses (e) and (h), while the consolidation reads “spirit.” No amendment footnote explains those corrections. The underlying commencement Gazette instruments also were not inspected. Under the project's prior Article 174-style rule, the consolidated footnotes support the effective dates, but the text discrepancy must be resolved before claiming an exact historical transcription.

No canonical/runtime data, benchmark, source file, or System C code was changed in this review.

## Sources inspected

| Source | Integrity | Locator inspected | Evidence and limits |
|---|---|---|---|
| Original Constitution scan, `raw/sources/Constitution_of_India_English_1949.pdf` | SHA-256 `9d907654a9f8000c0629000b6011e8b112a2d2b7f599a3130c618235b2b38f007`; 213,220,509 bytes | PDF p. 41, printed p. 24; PDF p. 42, printed p. 25; Article 394, PDF p. 250 | The 1949 scan shows Article 51 under Part IV, followed on the next page by Article 52 under Part V. There is no original Article 51A or Part IVA in that sequence. Article 394 lists the provisions effective immediately and says the remaining provisions commence on 26 January 1950; Article 51 was not listed among the provisions effective immediately. Pages were rendered and visually inspected. This establishes the original sequence and general initial effective date, not the later amendment dates. |
| Constitution (Forty-second Amendment) Act, 1976, `raw/amendments/042_Amendment_1976.pdf` | SHA-256 `9148fe881a4565beac0a545f710bf351e44ea551d1893b39875af8acb66ffc9f`; 112,438 bytes | Section 1, PDF p. 4; section 11, PDF p. 7 | Section 11 inserts Part IVA and Article 51A, clauses (a)–(j). The section 11 page was visually inspected. Section 1(2) delegates commencement to a Central Government Official Gazette notification and permits different dates for different provisions. The title page prints `[18th December, 1976.]`; the inspected copy does not provide an assent recital or Gazette publication masthead. The printed date is not treated as commencement. |
| Constitution (Eighty-sixth Amendment) Act, 2002, `raw/amendments/086_Amendment_2002.pdf` | SHA-256 `588aa67f5dc92dba88553ab0348aad7f9eed36b71305997cd21fe5837525f854`; 31,954 bytes | Section 1(2) and section 4, PDF p. 1 | Section 4 adds clause (k) after clause (j): “(k) who is a parent or guardian to provide opportunities for education to his child or, as the case may be, ward between the age of six and fourteen years.” The page was visually inspected. Section 1(2) delegates commencement to a date appointed by Gazette notification. The title prints `[12th December, 2002.]`, which is not itself commencement evidence. The actual S.O. 427(E) page was not re-inspected for this review. |
| Official consolidated Constitution, `raw/constitution/Constitution_of_India_2024.pdf` | SHA-256 `4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b`; 2,684,622 bytes | Cover PDF p. 1; Preface PDF p. 2; Article 51A PDF p. 56 | Cover says “As on 1st May, 2026.” The Preface says amendments through the 106th Amendment Act, 2023 are incorporated and amendment footnotes identify the Acts making changes. Article 51A was rendered and visually inspected. Its two footnotes identify the 42nd Amendment Act, section 11, effective 3 January 1977, and the 86th Amendment Act, section 4, effective 1 April 2010. No additional Article 51A amendment is annotated on this page. This is an official bounded consolidation, not the underlying commencement Gazette instruments and not evidence after 1 May 2026. |

## Amendment chain and intervals supported by the inspected sources

| Proposed state | Half-open legal interval | Operative event | Date basis and evidence coverage |
|---|---|---|---|
| Article 51A absent | `[1950-01-26, 1977-01-03)` | Original Constitution has Article 51 followed by Part V/Article 52; Part IVA and Article 51A are inserted later | Article 394 supports the initial date; the official consolidated Article 51A footnote identifies insertion under 42nd Amendment section 11 effective 1977-01-03. A bounded absence record could be evidenced through 1977-01-02 if the amendment-text discrepancy is resolved. |
| Article 51A, clauses (a)–(j) | `[1977-01-03, 2010-04-01)` | Inserted by 42nd Amendment Act, section 11 | The 42nd Act supplies the text and the official consolidated footnote supplies the effective date. The 86th Amendment Act, section 4, adds clause (k), and the official footnote gives 2010-04-01. A bounded prior-version record could be evidenced through 2010-03-31 once the exact text discrepancy is resolved. |
| Article 51A, clauses (a)–(k) | `[2010-04-01, null)` | Clause (k) added by 86th Amendment Act, section 4 | The amendment Act supplies clause (k); the official consolidated Article page supplies the full compiled text and the 2010-04-01 annotation. Evidence could be bounded through 2026-05-01 inclusive. `effective_to: null` would not establish validity beyond that snapshot. |

These are candidate intervals, not canonical records. The date facts are taken from the official consolidated annotations, consistent with the project's accepted Article 174/134A bounded-date method. No date is inferred from an Act title line or metadata export.

## Exact-text discrepancy requiring resolution

The visually inspected local 42nd Amendment Act section 11 page reads “the **sprit** of common brotherhood” in clause (e), and “the **sprit** of inquiry and reform” in clause (h). The official consolidated Article 51A page reads “the **spirit** of common brotherhood” and “the **spirit** of inquiry and reform.” The two spellings are different words in the source image. The 86th Amendment Act section 4 changes only by adding clause (k), and the consolidated Article page contains no footnote indicating a correction to clauses (e) or (h).

Do not silently use one spelling for both versions. Before canonical records are built, compare the local 42nd Act against the Gazette-published original Act and check for an official corrigendum/erratum or other authoritative correction. Preserve the source-specific transcriptions and explain the resolution if a primary correction exists. Until then, the exact initial text and its correspondence to the consolidated text are not fully reconciled.

## Commencement, assent and publication distinctions

- **42nd Amendment:** the local Act prints 18 December 1976 beneath its title. Section 1(2) delegates commencement. The official consolidated Article 51A footnote gives 3 January 1977 as the effective date. The Gazette notification appointing commencement (metadata leads refer to S.O. 26(E)) was not locally available or inspected. An explicit primary assent record and Gazette publication locator were not established.
- **86th Amendment:** the local Act prints 12 December 2002 beneath its title. Section 1(2) delegates commencement. The official consolidated Article 51A footnote gives 1 April 2010 as the effective date. The actual S.O. 427(E) notification page was not inspected as part of this review; the repository has earlier recorded official India Code indexed text-view evidence, but that is not a visually inspected Gazette page. An explicit primary assent record and Act Gazette publication locator are not established here.
- These printed Act dates, assent dates, Gazette publication dates, notification dates, and appointed effective dates are separate facts. This review verifies only the printed title dates and the effective dates shown by the official consolidated footnotes; it does not convert one date type into another.

The missing notification page is a primary-provenance limitation under the already applied bounded standard, because the official consolidated Article-specific footnotes state both effective dates. It is a hard blocker if the project's policy changes to require the underlying notification facsimile for every delegated commencement. The **text-spelling discrepancy is the present blocker even under the existing standard**.

## Independent history and completeness assessment

The official consolidated edition states that it incorporates amendments through the 106th Amendment Act, 2023 and that footnotes below constitutional text identify Amendment Acts making amendments. Article 51A page 56 has two change notes: insertion under the 42nd Act, section 11, and insertion of clause (k) under the 86th Act, section 4. The local selected operation records also identify those two events, but they are parser-derived and do not independently establish completeness. The consolidation provides strong official Article-specific evidence that these are the two annotated changes through 1 May 2026; this does not claim legal validity after the snapshot date.

No Article 51A omission, repeal, or additional amendment is indicated in the checked official consolidated page. The 42nd Act insertion and 86th Act clause addition have both been visually inspected at the cited pages. The specific Gazette notifications for the two delegated commencement dates and the Gazette-published Act pages were not inspected.

## Recommendation

Article 51A is a strong next candidate with a compact, two-transition history, original absence evidence, both amendment texts, effective dates in an official consolidated source, and a bounded current-text snapshot. **Do not yet add verified records.** Resolve the “sprit”/“spirit” source conflict using the Gazette-published 42nd Amendment Act and any official corrigendum first. Also obtain/inspect S.O. 26(E) and S.O. 427(E) if the project requires instrument-level commencement provenance; retain explicit assent and publication fields as unknown until supported by primary records.

No canonical version records were created, and no project data was changed.
