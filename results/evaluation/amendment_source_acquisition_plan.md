# Amendment-source acquisition and coverage report

**Prepared:** 2026-12-03  
**Scope:** Repository/source-availability audit and official-domain discovery for the Amendment Acts absent from the local source directory. No PDF was downloaded, no local source file or legal record was modified, and no commencement date was adjudicated.

## Summary

The inventory covers numbered Constitution Amendment Acts 1–106. Locally, 18 numbered Act PDFs are present; 14 expose text and four (101, 102, 103, 105) do not. The remaining **88** are not present in `raw/amendments/`. The exact missing numbers, taken from `processed/full_corpus/missing_amendment_sources.json`, are:

`2–23, 26–41, 43, 45–51, 53–60, 62–72, 75–85, 87–90, 92, 94–100`.

This list is an availability report, not a claim that every listed Act affects a currently selected Article. The local 160-row operation map covers selected local Acts only, maps to 123 distinct Article identifiers, and is explicitly unverified. It cannot establish which of the 88 absent Acts changes a given Article or whether that Article's history is complete.

The local missing-source register has no exact title or year candidates for any of its 88 rows. Those fields are null; I have not filled them from memory or parser-generated data. A direct official-domain PDF lead for Act No. 2 was independently opened during this investigation and does identify the title and year; this is an indexed/remote source check, not local acquisition or byte-level validation.

## Official-source findings

| Act/source | Official evidence observed | Availability/access result | Limits |
|---|---|---|---|
| Constitution (Second Amendment) Act, 1952 (No. 2) | Legislative Department-hosted PDF, two pages. Page 1 title says “THE CONSTITUTION (SECOND AMENDMENT) ACT, 1952”; the Act text begins on PDF page 2 and identifies section 2 as an amendment of Article 81. | The PDF is directly viewable through the official domain URL recorded in the local discovery register: [official PDF](https://www.legislative.gov.in/static/uploads/2025/07/38ef0247f825a631d62ae585a9bf529c.pdf). It is still absent locally. | No file was downloaded, local SHA-256 was not calculated, and no comparison to an official Gazette facsimile or another copy was made. The visible Act excerpt alone does not establish all commencement/assent/publication details for an Article-version record. |
| Constitution (One Hundred and Sixth Amendment) Act, 2023 (No. 106) | Legislative Department-hosted Gazette PDF identifies the Act and shows section 1(2) delegating commencement to a Central Government notification. | Official PDF is indexed and directly viewable: [official Gazette PDF](https://www.legislative.gov.in/static/uploads/2025/07/677f65dda7c606ba1d13b8430af70555.pdf). A local copy already exists as `raw/amendments/106_Amendment_2023.pdf`; therefore No. 106 is not in the missing-88 list. | This confirms the URL lead and illustrates why a commencement notification must be sought separately. It does not verify a commencement date. The local copy was not re-inspected in this workstream. |
| Legislative Department “The Constitution (Amendment) Acts” collection | The official collection landing page is indexed as a collection with 114 displayed items. | [Official collection page](https://www.legislative.gov.in/documents/constitution-of-india) is discoverable; its rendered page is not exposed as readable lines by the browser/search interface used here. | “114” is not evidence of a one-to-one official list of Acts 1–106. No complete inventory or all 88 direct file links were established. |

Search-engine indexing of a file hosted on an official government domain is treated as a discovery/access lead. It does not equal a local file with preserved retrieval date, checksum and visually inspected title, Act clauses and pagination. The official Second Amendment PDF is a useful next controlled acquisition, but the existence of a URL does not itself change local inventory status.

## Missing-Act catalogue state

For all 88 absent Acts, the current local register records `local_status: not_available_locally` and `legal_metadata_status: unverified_metadata_candidate`. Except the No. 2 URL lead above, the register contains no individually discovered direct official PDF URL. Its `title_candidate` and `year_candidate` fields are null for every missing row. Accordingly:

- Exact title/year for No. 2 is supported by the official PDF's indexed cover/title text as a discovery fact; local source provenance remains open.
- Exact titles, years, assent dates, publication dates and commencement mechanisms for the other 87 absent Acts remain unestablished by the inspected repository records in this task.
- The 106-item collection index is a navigation lead, not exhaustive amendment coverage.
- No unrelated commercial, private or unofficial copy was substituted for a primary source.

## Prioritization and controlled acquisition route

1. **Resolve affected-Article coverage first.** For the Article selected by the source-selection workstream, inspect the official consolidated Constitution's amendment footnotes and reconcile every cited Amendment Act against its candidate timeline. The 160 legacy operation records alone are not exhaustive.
2. **Acquire only source-required Acts.** For each cited Act, use the official Legislative Department or India Code record. Preserve the exact downloaded URL, retrieval timestamp, file size and SHA-256. Check the title page and complete relevant operative section/page, not just the search snippet.
3. **Collect date evidence separately.** Read the Act's own commencement clause. If it delegates commencement, locate the specific Official Gazette notification. Record printed Act date/assent, Gazette publication and commencement as separate claims; do not infer one from another.
4. **Compare duplicate copies.** If both an official departmental PDF and Gazette/India Code copy are available, compare bytes/hashes or document content and record the relationship. Do not overwrite an existing local source.
5. **Keep histories fail-closed.** A source Act without effective-date proof, or a current consolidated text without the full amendment chain, is insufficient to create a verified temporal version. No source acquisition in this report changes System C eligibility.

## Current local map and blockers

- Local PDFs: Acts `1, 24, 25, 42, 44, 52, 61, 73, 74, 86, 91, 93, 101, 102, 103, 104, 105, 106`.
- Textless local scans needing visual inspection: Acts 101, 102, 103 and 105.
- Missing locally: the 88-number list above.
- Selected existing operation candidates: 160 rows for 123 Article identifiers, with no established exhaustive mapping and no automatic verification.
- The presently available evidence does not support reconstructing a complete additional Article history merely by filling the missing-Act list. Article selection must be driven by verified amendment footnotes and source completeness.

## Recommended next action

Download and checksum the official Act No. 2 PDF to the existing source archive only after a controlled acquisition step, then visually inspect its official pages and separately identify any commencement evidence. In parallel, use the official consolidated edition's annotations for the candidate Article to determine the **specific** Acts that must be sourced. Do not bulk-download 88 Acts until relevance, official origin and integrity are recorded.
