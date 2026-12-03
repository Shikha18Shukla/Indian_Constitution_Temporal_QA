# Independent history review: Articles 39A and 48A

**Prepared:** 2026-12-03  
**Scope:** Read-only source review of Articles 39A and 48A from the original Constitution through the official consolidated Constitution snapshot dated 2026-05-01. No canonical/runtime records, benchmark, static index, or source PDF were changed.

## Decision

Articles **39A** and **48A** are both strong, bounded next-version candidates under the project's established Article 174/134A evidence standard:

- The visually inspected original 1949 Constitution contains Article 39 followed by Article 40 and Article 48 followed by Article 49; neither inserted Article existed in the original sequence.
- The locally available 42nd Amendment Act contains the only identified insertion provision for each: section 8 for Article 39A and section 10 for Article 48A. The complete operative wording was visually inspected on the Act pages.
- The official consolidated Constitution, as on 2026-05-01, contains each provision and gives an Article-specific insertion footnote effective 1977-01-03. Its Preface states that amendments through the 106th Amendment Act, 2023 are incorporated and describes amendment footnotes as identifying changes.
- The underlying delegated-commencement Gazette instrument, an explicit assent record and Gazette publication locator were not inspected. These are provenance limitations under the project's previously accepted bounded standard, which relies on an official consolidated Article footnote for the effective boundary. If policy now requires the underlying notification facsimile, keep both candidates blocked until it is obtained.

The review did not create version records or independently modify any verification decision. Main-agent integration and dataset validation remain separate steps.

## Source identity and inspection

| Source | Size / SHA-256 | Pages visually inspected | Finding |
|---|---|---|---|
| Original Constitution, `raw/sources/Constitution_of_India_English_1949.pdf` | 213,220,509 bytes; `9d907654a9f8000c0629000b6011e8b112a2d2b7f599a3130c618235b2b38f007` | Article 39 sequence: PDF p. 38, printed page not legible in this scan rendering; Article 40 begins PDF p. 39, printed p. 22. Article 48 sequence: PDF p. 40, printed p. 23; continuation/next Article PDF p. 41, printed p. 24. Article 394: PDF p. 250. | Original scan shows Articles 39 and 40 in sequence, with no Article 39A. It shows Articles 46–51 on printed p. 23, including Article 48; Article 49 follows Article 48, with no Article 48A. Article 394 says remaining provisions came into force on 26 January 1950. |
| Constitution (Forty-second Amendment) Act, 1976, `raw/amendments/042_Amendment_1976.pdf` | 112,438 bytes; `9148fe881a4565beac0a545f710bf351e44ea551d1893b39875af8acb66ffc9f` | PDF p. 4 (title/date and section 1(2)); PDF p. 6 (sections 8 and 10). Section 10 text continues onto PDF p. 7. | Section 1(2) delegates commencement to one or more Central Government Official Gazette notifications, potentially with different dates for different provisions. Section 8 inserts Article 39A after Article 39. Section 10 inserts Article 48A after Article 48. The pages carry no Gazette masthead or explicit assent recital. |
| Official consolidated Constitution, local `raw/constitution/Constitution_of_India_2024.pdf` | 2,684,622 bytes; `4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b` | Cover PDF p. 1; Preface PDF p. 2; Article 39A PDF p. 53; Article 48A PDF p. 54. The Article pages were rendered and visually inspected. | The cover identifies the edition as of 1 May 2026. The Preface states amendments through the 106th Amendment Act, 2023 are incorporated and amendment footnotes identify changes. Both Article pages show the relevant 42nd Amendment insertion note and 1977-01-03 effective date; neither shows a later Article-specific change annotation. |

No printed page number was visible on the consolidated Article 39A/48A pages in the inspected rendering; PDF page numbers are therefore the locators used here. No unavailable printed folio is inferred.

## Article 39A

### Evidence and exact operation

The original scan's Article 39 appears on PDF p. 38 and Article 40 starts on PDF p. 39 / printed p. 22. The original sequence contains no Article 39A. Article 394, PDF p. 250, provides that provisions other than the enumerated provisions that came into force at once commenced on 26 January 1950.

Section 8 of the 42nd Amendment Act, PDF p. 6, is headed “Insertion of new article 39A” and says it is inserted after Article 39. The visually inspected operative wording is:

> 39A. Equal justice and free legal aid.-The State shall secure that the operation of the legal system promotes justice, on a basis of equal opportunity, and shall, in particular, provide free legal aid, by suitable legislation or schemes or in any other way, to ensure that opportunities for securing justice are not denied to any citizen by reason of economic or other disabilities.

The text above follows the Act's source punctuation, including the hyphen-minus between the marginal heading and operative text. Line layout is joined; words, capitalization and punctuation are not modernized.

The official consolidated Constitution, PDF p. 53, shows the same substantive text and footnote: “Ins. by s. 8, ibid. (w.e.f. 3-1-1977).” Its Article-specific annotation is the evidence for the 1977-01-03 effective boundary and for the absence of a later Article 39A operation in this edition's annotated history.

### Bounded proposed timeline

| Proposed state | Half-open interval | Evidence cutoff | Support |
|---|---|---|---|
| Article 39A did not exist / not in force | `[1950-01-26, 1977-01-03)` | 1977-01-02 inclusive | Original Article 39/40 sequence; Article 394 commencement; official consolidated insertion footnote. The pre-insertion state should have `text: null`, not a legal passage. |
| Article 39A inserted by 42nd Amendment section 8 | `[1977-01-03, null)` | 2026-05-01 inclusive | Exact section 8 text; official consolidated Article 39A and its effective-date footnote; official edition Preface and snapshot date. |

The null legal end records no cessation boundary. It does not establish validity after the evidence cutoff.

## Article 48A

### Evidence and exact operation

The original Constitution scan shows Article 48 on PDF p. 40 / printed p. 23, followed by Article 49 on the same page, with no Article 48A in between. Article 394, PDF p. 250, supplies the Constitution's initial commencement date of 26 January 1950 for remaining provisions.

Section 10 of the 42nd Amendment Act begins on PDF p. 6, is headed “Insertion of new article 48A”, and directs insertion after Article 48. Its text continues through PDF p. 7. The visually inspected operative wording is:

> 48A. Protection and improvement of environment and safeguarding of forests and wild life.-The State shall endeavour to protect and improve the environment and to safeguard the forests and wild life of the country.

The transcription follows the Act typography, including `wild life` as two words and the hyphen-minus after the heading; no modernization or punctuation normalization is applied.

The official consolidated Constitution, PDF p. 54, shows the same substantive provision and footnote: “Ins. by the Constitution (Forty-second Amendment) Act, 1976, s. 10 (w.e.f. 3-1-1977).” No later Article 48A-specific change annotation appears on that page.

### Bounded proposed timeline

| Proposed state | Half-open interval | Evidence cutoff | Support |
|---|---|---|---|
| Article 48A did not exist / not in force | `[1950-01-26, 1977-01-03)` | 1977-01-02 inclusive | Original Article 48/49 sequence; Article 394 commencement; official consolidated insertion footnote. The pre-insertion state should have `text: null`. |
| Article 48A inserted by 42nd Amendment section 10 | `[1977-01-03, null)` | 2026-05-01 inclusive | Exact section 10 text; official consolidated Article 48A and its effective-date footnote; official edition Preface and snapshot date. |

Again, the null legal end is not a claim of validity after 2026-05-01.

## Date and provenance issues applying to both Articles

| Date/provenance claim | Evidence | Decision |
|---|---|---|
| Printed Act date | The 42nd Amendment Act PDF p. 4 prints `[18th December, 1976.]` under its title. | Verified as the printed title date only. Do not label it assent, publication or commencement solely from this page. |
| Commencement mechanism | The same page, section 1(2), states commencement occurs on date(s) appointed by Central Government notification in the Official Gazette. | Primary Act evidence that the printed title date is not itself the legal commencement date and that different provisions may have different appointed dates. |
| Article-specific effective date | Official consolidated Article footnotes on PDF pp. 53 and 54 each state 3-1-1977 for sections 8 and 10 respectively. | Official primary consolidated evidence supports `effective_from: 1977-01-03`. It does not provide the underlying Gazette notification page. |
| Assent and Gazette publication | Neither the inspected Act-only local PDF nor the consolidated Article pages provide an explicit assent recital or Gazette issue/masthead for publication of the Act. | Unresolved provenance limitations. No assent/publication date is asserted here. |
| Commencement notification | The notification instrument appointing commencement for sections 8 and 10 was not present among inspected local files. The consolidated footnotes provide the Article-specific dates. | Under the already applied Article 174/134A bounded standard, this is a provenance limitation. Under a stricter underlying-instrument requirement, both candidates must remain blocked until the actual Gazette notification is obtained and inspected. |
| History completeness | The official consolidated edition states its 2026-05-01 snapshot and that amendments through the 106th Act, 2023 are incorporated; each Article page has only the 42nd Amendment insertion note. | Supports these Article-specific compiled histories through 2026-05-01. It is not evidence after the snapshot date. No parser-only operation map is used as proof. |

## Comparison and recommendation

Both Articles have the same simple shape: original absence, one 42nd Amendment insertion, and no later Article-specific change annotated in the official 2026 consolidated edition. Section 8 and section 10 text was inspected separately; their source pages and locators are not interchangeable. On the project's established bounded standard, **both are eligible to proceed to proposed canonical reconstruction**, subject to a separate integration review and tests. Do not create records by copying one Article's text or locator into the other.

If the evidence policy is tightened to require direct Gazette inspection for a delegated commencement date, **neither should be marked verified yet**. In either policy, the exact remaining document is the Official Gazette notification appointing commencement for the relevant provisions of the 42nd Amendment Act, together with a locally preserved source copy and page/hash provenance. Explicit assent and Act publication provenance should also be recorded as unresolved; they must not be filled from the printed title date.

No Article 39A or 48A canonical records were created in this independent review.
