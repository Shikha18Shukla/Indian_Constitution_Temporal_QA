# Article 174 historical timeline source verification

**Review date:** 31 October 2026  
**Scope:** Original Article 174, its First Amendment substitution, legal dates, and the current consolidated text. This note records the 31 October 2026 source review; the later canonical verification decision is reconciled in the status note below.

> **Status reconciliation (2026-12-02):** This note records the 31 October 2026 source review. The project subsequently applied its bounded Article-specific verification standard: `source_verification_ledger.json` → `article174_timeline_review.canonical_readiness` states that both Article 174 records meet the text, interval, and evidence-coverage requirements and are verified only through their stated cutoffs; `article_versions_pilot.json` marks them `verified`. The stricter recommendation in the “Recommendation” section below was not adopted as the project’s controlling standard. The unresolved Gazette, assent, and exhaustive-history gaps remain provenance limitations, and the open legal end date is not a claim of validity after 2026-05-01.

## Sources inspected

| Source | Locator and inspection | Integrity / limit |
|---|---|---|
| `raw/sources/Constitution_of_India_English_1949.pdf` | Article 174: PDF p. 106, printed p. 89 (already visually verified and transcribed in the source ledger). Article 394: PDF p. 250; visually rendered and inspected for this review. | SHA-256 `9d907654a9f8000c0629000b6011e8b112a2d2b7f599a3130c618235b2b38f007`. Article 394's printed page 233 comes from the contents locator; it is not visible on the inspected leaf. |
| `raw/amendments/001_Amendment_1951.pdf` | Section 1: PDF p. 2. Section 8 and its replacement Article 174: PDF p. 4. Both page images visually inspected. No printed folio visible on those pages. | 176,266 bytes; SHA-256 `316dae4a42e11ccab825e47b495a8bf2ff0bebbb8877cfe61ba0756c19d1e9c9`. |
| `raw/constitution/Constitution_of_India_2024.pdf` | Article 174 and footnote 1: PDF p. 111; image visually inspected. Cover dates edition “as on 1st May, 2026”. | SHA-256 `4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b`. The inspected page has no visible printed folio. It is a finite consolidated snapshot. |
| Official Legislative Department First Amendment Act copy | Official online copy: [The Constitution (First Amendment) Act, 1951](https://www.legislative.gov.in/static/uploads/2025/07/f3789482ad0dfee795e54fb88c0401e6.pdf). The title date is shown as 18 June 1951; section 1 is a short-title provision. | Primary official Act text. The local scan is the bytes hashed above. |
| Official consolidated Constitution | [Legislative Department consolidated Constitution extract](https://www.legislative.gov.in/static/uploads/2025/07/88cca69e868e50b217f855be2fb8bdba.pdf). It identifies Article 174's replacement by First Amendment Act, section 8, w.e.f. 18-6-1951. | Primary official consolidation annotation. Local full consolidated page p. 111 was separately inspected. |
| Parliamentary compilation | [Constitution Amendment in India, Lok Sabha Secretariat (2008)](https://eparlib.sansad.in/bitstream/123456789/63/1/Constitution_Amendment_India_LS_2008.pdf). First Amendment entry reports assent, Gazette notification, and commencement each as 18 June 1951. | Official parliamentary secondary compilation, not the Gazette itself. |
| Bombay High Court library amendment table | [Constitutional Amendments](https://bombayhighcourt.gov.in/bhc/libweb/misc/coi/New-constitution_amendment.html). Lists Gazette of India Extraordinary, Part II, Section 1, Issue No. 21, 18 June 1951; also reports assent and enforcement on that date. | Corroborative institutional table; Gazette facsimile not inspected. |

## A. First Amendment operation and exact wording

The image of local Amendment Act PDF p. 4 shows Section 8 headed “Amendment of article 174.” Its operative direction is: “For article 174 of the Constitution, the following article shall be substituted, namely:-”. This is a **substitution/replacement**, not merely an unspecified amendment. The operation dataset's generic label `amended` is less precise than the enacted wording.

The replacement Article text, preserving its substantive wording, clause numbering and the separator punctuation visible in the Act scan, is:

> 174. Sessions of the State Legislature, prorogation and dissolution.-(1) The Governor shall from time to time summon the House or each House of the Legislature of the State to meet at such time and place as he thinks fit, but six months shall not intervene between its last sitting in one session and the date appointed for its first sitting in the next session. (2) The Governor may from time to time- (a) prorogue the House or either House; (b) dissolve the Legislative Assembly.

Line wraps in the scan have been joined. The hyphen-minus after “dissolution” and after “time to time” is present in the 1951 print and is retained above. The quoted provision ends with the period after “Assembly”; the quotation mark and final punctuation that close Section 8's quoted enactment are not part of Article 174.

The current consolidated text on PDF p. 111 reads:

> 174. Sessions of the State Legislature, prorogation and dissolution.—(1) The Governor shall from time to time summon the House or each House of the Legislature of the State to meet at such time and place as he thinks fit, but six months shall not intervene between its last sitting in one session and the date appointed for its first sitting in the next session. (2) The Governor may from time to time—(a) prorogue the House or either House; (b) dissolve the Legislative Assembly.

**Comparison:** the operative words, clause numbering, and sentence content match. The observed differences are typographic dash forms: the 1951 scan prints hyphen-minus separators, while the consolidated edition prints em dashes. No lexical difference was observed. This transcription preserves the distinct source forms rather than normalizing them silently.

## B. Legal dates and Article 394

### Section 1 and commencement

Section 1 on local Act PDF p. 2 reads: “1. Short title.-This Act may be called the Constitution (First Amendment) Act, 1951.” It contains **no commencement provision** and no delegation to a notification. Therefore no commencement date is being inferred from a commencement clause in the Act.

The official consolidated Constitution's Article 174 footnote on local PDF p. 111 states: “Subs. by the Constitution (First Amendment) Act, 1951, s. 8, for art. 174 (w.e.f. 18-6-1951).” This is direct official evidence that the Section 8 substitution took effect on **18 June 1951**. The official Act copy prints “18th June, 1951” beneath its title. The date on that line is not itself labelled “assent.” The Lok Sabha Secretariat compilation separately identifies 18 June 1951 as the President's assent date, Gazette notification date, and commencement date; this is corroborative institutional evidence. The First Amendment Gazette page itself was not inspected, so its publication details are not established here from the primary Gazette page.

| Date type | Date supported | Evidence and status |
|---|---|---|
| Act date printed below title | 18 June 1951 | Printed in official Act copy; direct date, but not labelled “assent” on the page. |
| President's assent | 18 June 1951 | Reported by Parliamentary compilation and Bombay High Court table; primary assent record not separately inspected. |
| Gazette publication / notification | Reported 18 June 1951 | Parliamentary compilation and Bombay High Court table identify this date and Gazette citation. The original Gazette page/facsimile was not inspected; page-level primary publication verification remains open. |
| Section 8 legal effective date | 18 June 1951 | Official consolidated Article 174 footnote explicitly says section 8 substitution was effective w.e.f. 18-6-1951. |

### Initial effective date

Article 394 on original Constitution PDF p. 250 was visually inspected. It puts Article 394 and a listed set of provisions into force “at once,” then provides that the remaining provisions come into force on 26 January 1950. Article 174 is not in the at-once list. Accordingly, the original Article 174 became effective on **26 January 1950**. This is a direct application of the original Constitution's commencement text, not an assumption from the Constitution's adoption date.

## C. Later Article 174 history

The current official consolidated Constitution on PDF p. 111 reproduces the replacement text and its footnote identifies the First Amendment Act, section 8, as the Article 174 substitution effective 18 June 1951. The Article 174 page has no annotation of a later Article 174 change. Thus the current official consolidation supports the statement that the displayed text is the consolidated text as of **1 May 2026** and that the page's amendment annotation identifies the 1951 substitution. It is not evidence of a legal end date after that snapshot.

The repository's `processed/amendment_operations.json` has 160 operations and exactly one Article 174 record: Amendment 1, section 8, parser operation `amended`. The repository has PDFs for only 18 selected Amendment Acts. This local corpus is **not a complete review of every Amendment Act**. The Article-specific annotation in the official current consolidation is the strongest evidence found for the disclosed change history through its date; no separate page-by-page review of all 106 Acts was performed. Do not describe the local operation search alone as proof of a complete history.

## Timeline (half-open intervals)

| Version | Effective from | Effective to | Operation | Evidence status |
|---|---:|---:|---|---|
| Original Article 174 | 1950-01-26 | 1951-06-18 (exclusive) | Initial text; replaced at the boundary by First Amendment Act, section 8 | Original text and start are supported by the 1949 Constitution; transition date is supported by the official consolidated footnote. |
| Section 8 replacement text | 1951-06-18 | Not established; no cessation date found | Substitution/replacement | Act text visually inspected and compared with current consolidation; effective-from date supported by official consolidated footnote. Current edition attests text as of 2026-05-01 only. |

The null/not-established end in the table means no cessation date has been established in this review. It does **not** assert perpetual validity, nor prove dates after the 1 May 2026 evidence snapshot.

## Unresolved evidence gaps

1. Inspect the primary First Amendment Gazette publication page (reported as Gazette of India Extraordinary, Part II, Section 1, Issue No. 21, dated 18 June 1951) to verify publication date and printed page/issue locators directly.
2. Obtain primary assent evidence if the project requires assent to be established independently of the Act's printed date and the Parliamentary compilation.
3. If canonical verification requires an exhaustive independent amendment-history review, inspect the missing Amendment Act sources or obtain an authoritative complete-history attestation. The local corpus contains only 18 selected Acts. The current consolidation's Article 174 annotation names the 1951 substitution but is a snapshot annotation, not a separately inspected exhaustive index of all Acts.
4. No legal cessation date is known. Do not assign a finite `effective_to` from the 2026 snapshot; do not treat the snapshot as proof beyond 2026-05-01.

## Recommendation

Under a stricter completeness standard requiring an inspected Gazette facsimile, an explicit primary assent record, and an exhaustive independent amendment-history review, Article 174 would not yet be ready to mark verified. The project instead adopted the bounded Article-specific standard recorded in the ledger: both records are verified only through their stated cutoffs, with those provenance gaps preserved as limitations. The two-state boundaries (1950-01-26 and 1951-06-18) and the open legal end date remain unchanged.

The ledger update records these findings in `article174_timeline_review` and adds the First Amendment source while preserving the existing Article 21A and Article 45 version records and their statuses. The ledger’s `canonical_readiness` field records the controlling bounded-standard decision described above.
