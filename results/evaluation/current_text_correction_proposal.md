# Current-text inventory correction proposal

**Status:** proposed only. The extraction inventory and the frozen Static RAG index were not rewritten in this task.

## Observed defects

The current audit reports 2,744 provision candidate rows, 2,731 with text, 2,376 distinct IDs, 133 IDs shared by multiple rows (368 extra rows), and 13 Contents-only Article placeholders. Zero of the duplicate-ID groups compared in the audit had identical text across all rows. The 100-probe diagnostic found target passages in the top five for 90 probes, but this is retrieval diagnostics only, not legal-answer accuracy. It also reports complete recorded provenance for every returned top-five set.

The most material structural issue is Schedule scope: the candidate labelled Schedule Seventh begins too early, overlapping Sixth Schedule pages; Sixth descendants are mislabelled as Seventh through pages around 318–340. The extracted heading inventory has no resolved Second Schedule heading. The TOC-only Article placeholders include seven entries whose contents visibly mark them omitted and six whose body text remains unresolved. These categories must not be conflated.

## Proposed safe corrections, in dependency order

1. Preserve the raw candidate rows and create a new deterministic row identity using source file hash, PDF page/span, provision role, and occurrence index. Keep the legal `provision_id` as a non-unique locator until hierarchy review resolves collisions. Do not merge by identifier.
2. Visually review Schedule boundary pages in the consolidated PDF. Correct root ranges only in a versioned candidate inventory, and add boundary assertions for every Schedule transition, including Second, Sixth, Seventh and Eighth. Keep amendment notes/footnotes as separate annotation records, not Schedule entries.
3. Add Part/Schedule ancestry only after the heading transition is visually checked. Where the page sequence or heading is ambiguous, retain an unresolved parent instead of guessing.
4. Recover body text for Contents-only identifiers by searching and rendering likely body pages. Preserve explicit omitted placeholders as an extraction fact, but do not assign a legal omission interval without amendment evidence. For the six unresolved placeholders, null means extraction unresolved, not legally absent.
5. Resolve the 25 duplicated Article clause/subclause groups and 108 Schedule-entry groups as separate source-occurrence records. Add stable locator IDs and validate that selected operative text aligns to the rendered source page. Do not silently drop alternatives.
6. Add explicit-identifier and underspecified-query strata to future diagnostics. Keep the frozen 100 probes and current 90/100 result intact; the observed misses include query ambiguity and incorrect target mappings, so changing ranker weights alone is not supported.
7. Compare a stratified sample of extracted text to rendered original PDF pages before promoting any current text to verified legal text. Record exact spelling, punctuation, reading order, boundaries and replacement-glyph defects.

## Release gates

- Candidate inventory revision with old-to-new row mapping and preserved source/page provenance.
- No record loss; all 2,744 input candidates accounted for as retained, split, superseded-with-link, or unresolved.
- Manual page checks for changed provision text and all hierarchy boundary corrections.
- Tests for uniqueness of row IDs, parent-child consistency, page ranges, Schedule roots, Contents-only placeholders, and citations.
- Separate comparison to the frozen index hash. The Static RAG index itself must remain unchanged unless separately authorized.

This proposal does not claim that current extracted text is legally verified and makes no change to benchmark evidence or temporal records.
