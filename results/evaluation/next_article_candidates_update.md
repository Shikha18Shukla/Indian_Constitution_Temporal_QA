# Next Article Candidate Update: Article 134A

**Scope:** Focused candidate search for an Article other than 243P whose initial state, single insertion, commencement date, and subsequent history can be supported by the available primary-source corpus. This is a research recommendation only: no canonical record is created or upgraded here.

## Recommendation

**Article 134A is the strongest next candidate.** Its life history is unusually compact: it is absent from the original Constitution, inserted once by section 20 of the Constitution (Forty-fourth Amendment) Act, 1978, and the official consolidated Constitution dated 1 May 2026 shows the Article with a single insertion footnote identifying the effective date as 1 August 1979. The official consolidation's Preface says that the text incorporates amendments through the 106th Amendment Act, 2023 and that footnotes identify the Amendment Acts making changes. This supports an Article-specific history through the snapshot date.

The local original Gazette facsimile for the commencement notification was **not located**. The 1 August 1979 date is nevertheless explicitly stated in the visually inspected official consolidated text's Article 134A footnote. A search result surfaced a transcription of G.S.R. 383(E) in a nonofficial-hosted compilation; it was not treated as primary evidence. To improve instrument-level provenance, obtain the official Gazette facsimile before preparing final canonical records if the project's verification standard requires the underlying notification image.

## Evidence reviewed

| Claim | Evidence and locator | Assessment |
|---|---|---|
| Article 134A was absent from the original Constitution | `raw/sources/Constitution_of_India_English_1949.pdf`, PDF p. 87, printed p. 70. The scanned page visibly contains Article 134 and Article 135 in sequence; it does not contain Article 134A. The next page (PDF p. 88, printed p. 71) continues Article 135. This is visual evidence from the original Constitution scan, not parser output. | Primary source visually inspected. Establishes absence in the original text. Article 394 separately governs the Constitution's commencement; the canonical start boundary should cite its inspected source locator rather than infer it from this Article page. |
| Section 20 inserts Article 134A and supplies its text | `raw/amendments/044_Amendment_1978.pdf`, PDF p. 9, section 20, “Insertion of new article 134A”. The section was visually inspected. It directs insertion after Article 134 and provides the Article 134A wording. SHA-256: `428d3b207e4b62ab1568de542b45efe72e3ba75c69ebc60807e1567fabe2098d`. The official Legislative Department's Act copy is also available at [The Constitution (Forty-fourth Amendment) Act, 1978](https://www.legislative.gov.in/static/uploads/2025/07/376b37bf0ae18f1d9276ce226d0e67a1.pdf). | Primary Act text; local scan visually inspected. The Act's printed date under its title is 30 April 1979. The inspected local Act scan does not itself label that line as an assent date or provide a Gazette publication locator; those should not be inferred from the title line. Both are distinct from the Article's commencement date. |
| Commencement is 1 August 1979 | `raw/constitution/Constitution_of_India_2024.pdf`, PDF p. 94: the Article 134A footnote states it was inserted by the 44th Amendment Act, section 20, “w.e.f. 1-8-1979.” The local page image was rendered and inspected. | Direct evidence in an official Government of India consolidated Constitution. This supports the Article-specific effective-from date. The underlying G.S.R. 383(E) Gazette facsimile was not found among local files or retrieved from an official archive during this focused search. |
| Text/history after insertion through the snapshot | The same Article 134A page (PDF p. 94) contains the consolidated text and its insertion footnote. The edition cover (PDF p. 1) says “As on 1st May, 2026”; the Preface (PDF p. 2) says the edition incorporates amendments through the 106th Amendment Act, 2023 and that amendment footnotes identify Acts making changes. No later Article 134A amendment annotation appears on its page. SHA-256 of the local snapshot: `4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b`. | Primary official consolidation, visually checked at Article 134A. It supports the displayed wording and Article-specific amendment annotation through 1 May 2026. It does not establish legal status after that snapshot date. |
| Local operation index | `processed/amendment_operations.json` has one Article 134A candidate operation: insertion under Amendment 44, section 20. | Corroborative only. This parser-derived inventory is not treated as proof of exhaustive history. The official consolidation is the basis for coverage through its stated snapshot. |

The local original Constitution scan has SHA-256 `9d907654a9f800c0629000b6011e8b112a2d2b7f599a3130c618235b2b38f007`.

## Timeline supported by the reviewed evidence

| State/version | Proposed half-open legal interval | Operation | Evidence status for candidate assessment |
|---|---|---|---|
| Article 134A absent | `[1950-01-26, 1979-08-01)` | No Article 134A in the original text; later inserted | Original Article 134/135 sequence visually confirms absence; Constitution commencement date should be cited to Article 394 evidence when creating a record. End boundary is supported by the official Article 134A footnote. |
| Article 134A text inserted by section 20 | `[1979-08-01, null)` | Insertion | Exact text is in the local 44th Amendment Act scan; official consolidated footnote supports 1 August 1979; official consolidated text and preface support the snapshot through 2026-05-01. `null` must mean no cessation date established, not proof of validity after the snapshot. |

This table is a candidate reconstruction, not canonical data. For a production record, attach evidence coverage through `2026-05-01` only to the operative Article version and cite the consolidated snapshot as the support for that finite cutoff. Do not claim coverage beyond that date. The absence state should be represented using the project's existing not-in-force/null-text convention if that convention is accepted for inserted provisions.

## Other candidates and why they rank lower

- **Articles 243Q and 243ZF:** share the 74th Amendment's commencement-notification gap with Article 243P; they are not a genuinely independent way around it.
- **Articles 243B–243I:** local operation candidates under the 73rd Amendment, but their specific commencement notification and full source chain require separate verification. They are less ready than Article 134A on the present reviewed evidence.
- **Article 134:** it has a related section 19 change and is already entangled with the same 44th Amendment commencement instrument; it is not simpler than the inserted Article 134A and needs its own full initial-text/history audit.
- **Articles already represented in the verified runtime catalogue (85 and 174):** excluded from “next” candidates.
- **Article 243P:** remains blocked pending the actual S.O. 346(E) commencement evidence and independent history coverage; it is not used to support this recommendation.

## Remaining verification work before canonical records

1. Preserve the source locator/hash for the inspected original Constitution and local 44th Amendment Act in a dedicated Article 134A evidence ledger entry.
2. Cite Article 394's original Constitution page for the initial legal commencement boundary `1950-01-26`.
3. If the verification policy requires inspection of the commencement instrument itself, obtain and visually inspect the official Gazette copy of **G.S.R. 383(E), dated 19 June 1979**, under section 1(2) of the 44th Amendment Act. Do not substitute the nonofficial-hosted compilation surfaced during search.
4. Compare the complete section 20 text against the full consolidated Article 134A wording at PDF p. 94, preserving source typography and recording any purely typographic differences.
5. Keep the supported later-history cutoff at `2026-05-01`; conduct a new official-source check before extending it.

**Decision:** Recommend Article 134A as the next Article to prepare for canonical reconstruction. Its wording, single insertion operation, insertion date, and Article-specific history through the current local consolidated snapshot are independently supported by original/Act/official consolidated sources. The Gazette facsimile remains a provenance enhancement and should be obtained if the project's final verification gate requires the underlying notification rather than the official consolidated date annotation.

