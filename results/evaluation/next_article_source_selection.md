# Next Article source selection

**Scope:** Read-only screening of local amendment sources, operation candidates, the 1949 Constitution scan, the 1 May 2026 official consolidated edition, and source availability records. No canonical records or statuses were changed. This is a candidate ranking for the independent source audit, not legal verification.

## Recommendation

**Lead candidate: Article 243P (definitions in Part IXA), inserted by Section 2 of the Constitution (Seventy-fourth Amendment) Act, 1992.** It has the clearest locally inspectable single insertion operation among the screened candidates: the local Act contains the complete insertion text, and the official consolidated edition shows the Article and an amendment annotation identifying the same section and an effective date. The Act itself also states that commencement is by Gazette notification.

Article 243P is **not ready to be added as a verified record** on this screening alone. The Section 1(2) appointed-date Gazette notification has not been located locally, and the original 1949 scan has not yet been visually inspected at a locator establishing the pre-insertion constitutional structure. The date in the official consolidation is strong official evidence, but the delegated notification should be obtained and checked before the final verification decision. The independent audit should resolve these points before canonical work begins.

## Evidence for the lead candidate

| Claim | Evidence observed | Status / limitation |
|---|---|---|
| Exact insertion text | `raw/amendments/074_Amendment_1992.pdf`, Section 2, PDF p. 3 and continuation on p. 4. Page 3 says a “new Part IXA” is to be inserted after Part IX and begins Article 243P; p. 4 continues definitions and proceeds to Article 243Q. Pages 3–4 were visually inspected. | Local Act text supports the insertion operation and wording. The operation-map row for Article 243P (74th Act, s. 2, `inserted`) is only a discovery aid; it remains unverified metadata. |
| Source identity | Local file `raw/amendments/074_Amendment_1992.pdf`; 66,822 bytes; SHA-256 `049e28f7cff79720c5a298e9facc5fdc7eaecdb78a707baad0504b214a788fd3`. The PDF has 13 pages and an extractable text layer. | The local source register labels the document copy unreviewed. The inspected operative pages match the named Act, but assent/publication provenance is not established by the title date alone. |
| Commencement mechanism | Section 1(2), PDF p. 3: the Act comes into force on a date the Central Government appoints by notification in the Official Gazette. The same page prints `[20th April, 1993.]` under the Act title. | The printed date is not labelled as the appointed commencement date and is not treated here as assent or Gazette publication. |
| Effective date annotation | `raw/constitution/Constitution_of_India_2024.pdf`, PDF p. 158, printed p. 127. The page image shows Article 243P and the note “Part IXA ins. by the Constitution (Seventy-fourth Amendment) Act, 1992, s. 2 (w.e.f. 1-6-1993).” Page image visually inspected. The edition snapshot is as of 2026-05-01; PDF SHA-256 `4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b`. | Official consolidated evidence supports `effective_from = 1993-06-01` and current wording as of the snapshot. It is not the Gazette facsimile required by Section 1(2). No legal validity after 2026-05-01 is implied. |
| Pre-insertion state | The amendment’s operative text calls Part IXA “new” and directs its insertion after Part IX. The 1949 scan exists at `raw/sources/Constitution_of_India_English_1949.pdf`, SHA-256 `9d907654a9f8000c0629000b6011e8b112a2d2b7f599a3130c618235b2b38f007`. | The original scan has not yet been visually inspected at the relevant Part/Article locator in this workstream. Do not claim a located original page or a verified null-text interval until that review is done. |
| Subsequent history through snapshot | The official consolidated edition is dated 2026-05-01 and its preface states it incorporates amendments through the 106th Amendment Act, 2023; the Article/Part annotation shown on p. 158 identifies the 74th Act insertion. | This is the strongest local current-history evidence, but the independent audit should examine the Preface and complete Article/Part footnotes. The selected 18-Act local set and operation map do not independently prove exhaustive history. |

## Ranked candidates

| Rank | Candidate | Local amendment evidence | Why it ranks here | Main gap before canonical verification |
|---:|---|---|---|---|
| 1 | **Article 243P** | 74th Amendment Act, s. 2, PDF pp. 3–4; official consolidated edition PDF p. 158 / printed p. 127, w.e.f. 1 June 1993. | The complete Article definition text is supplied in one insertion; one Act-wide appointed date applies under s. 1(2); current official annotation identifies the event. | Obtain/inspect the Section 1(2) Gazette notification and inspect the original Constitution at a direct Part/Article locator. Independently confirm no later Article-specific operation and bounded history through 2026-05-01. |
| 2 | Article 134A | 44th Amendment Act, s. 20, local PDF p. 9; official consolidated edition PDF p. 94 footnote gives w.e.f. 1 August 1979. | A single short inserted Article and a direct current footnote; original Article 134 provides a nearby structural anchor. | The 44th Act has staggered commencement provisions; the Section 20 notification is not in the local files. Original scan locator and full amendment chain need review. |
| 3 | Article 243Q | 74th Amendment Act, s. 3, local Act; official consolidated edition at PDF p. 158 and subsequent page(s). | Same Act/date evidence as Article 243P and a clear inserted provision. | Longer provision, clause-level history and exact page coverage require review; same missing appointed-date Gazette notification and exhaustive-history check. |
| 4 | Article 243ZF | 74th Amendment Act, s. 8, local Act; consolidated Part IXA annotation supplies the appointed date. | Local insertion and official consolidated annotation are available. | Transitional/continuance wording may have date-specific effects; more interpretive complexity than a definition clause, and the notification gap remains. |

The operation export also lists candidates such as Articles 40 and 326, but those rows are not reliable evidence by themselves. For example, the local 73rd Amendment Act contains a statement discussing Article 40, while its operative Section 2 inserts Part IX; the operation map labels Article 40 as amended by Section 2. That mismatch is a reason to reject parser/legacy operation rows as sole grounds for selecting a candidate.

## Source availability and limits

- Local numbered Amendment Act PDFs: **18 of 106**; **14** have text layers and **4** do not; **88** are absent. The 74th Act PDF is local; a Gazette notification under its Section 1(2) is not in `raw/sources/` or the other local source PDFs.
- The amendment operation export has 160 candidates across 123 Article identifiers. Its mappings and dates remain unverified; matches to Article IDs do not establish that a particular history is complete.
- The official consolidated edition is a useful official source for its current text and footnote, but it does not replace checking a delegated commencement notification when Section 1(2) makes one the legal instrument appointing commencement.
- The original Constitution scan is image-based. No locator for Article 243P’s pre-insertion absence is asserted in this report.

## Handoff to independent audit

Audit Article 243P first. Verify Sections 1(2) and 2 visually against the local 74th Act, locate the official notification appointing 1 June 1993, inspect the relevant original Constitution pages to establish the pre-insertion state, and examine the 2026 consolidated Preface and Part IXA annotations. If the notification or source completeness cannot be established, keep the candidate out of the verified dataset and report the gap rather than inferring it.
