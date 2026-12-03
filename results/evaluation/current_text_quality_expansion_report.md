# Current-Text Quality and Expansion Audit

**Prepared:** 2026-12-03  
**Scope:** Read-only audit of the current-text inventory, TOC reconciliation, separate candidate index and the existing 100-probe retrieval diagnostic. No provision inventory, candidate index, frozen Static RAG index, benchmark, canonical history record, or experiment output was changed.

## Executive findings

The project has a large, page-addressable current-text extraction candidate set, but its internal provision hierarchy is not yet reliable enough to describe as Constitution-wide verified extraction or to support unqualified provision-level citations. The existing candidate index is distinct from the frozen Static RAG index and explicitly labels its text as legally unverified.

| Measure | Observed count | Interpretation |
|---|---:|---|
| Current provision candidate rows | 2,744 | Extraction/inventory rows, not verified legal provisions. |
| Text-bearing candidates | 2,731 | 13 Article placeholders have no operative body text. |
| Distinct candidate provision IDs | 2,376 | IDs are not unique per candidate row. |
| IDs shared by multiple candidate rows | 133 | Includes 108 Schedule-entry IDs and 25 Article clause/subclause IDs. |
| Extra rows under those duplicate IDs | 368 | 0 duplicate-ID groups had identical extracted text in the checked rows; multiple distinct passages collide under one identifier. |
| Article identifier union from TOC and body parser | 506 | 493 body heading candidates plus 13 Contents-only unresolved identifiers. |
| Current candidate retrieval chunks | 2,998 | 2,731 text-bearing candidates, BGE small embeddings. |
| Retrieval probe target found in top 5, revised run | 90/100 (90%) | Retrieval diagnostic only; no answer correctness or legal accuracy claim. |
| Top-five chunks with complete recorded provenance | 100/100 | The diagnostic reports source/page metadata for every returned chunk. This does not verify extracted wording. |

The candidate index hash is `47503ea3e71605df4abd5e5e6afe7fd1c1948cb167c4b9931d21990dce837974`; corpus snapshot is `2ff6e95ee88a5df03ccc66b513ab43e04ab7c0b28f3629c6a5b630cc454e555f`. The frozen Static RAG index was not rebuilt or changed by this audit.

## Method

Counts were read from `processed/full_corpus/coverage_report.json`, `current_text_index_manifest.json`, `article_toc_reconciliation.json`, and `diagnostics/retrieval_probe_run_manifest_v2.json`. The inventory JSONL was counted after filtering to `record_type == provision` so page-only rows were not mistaken for provision rows. Duplicate groups were compared by exact `extracted_text`. Probe results were classified using `target_found_at_k`, category, expected provision ID and the recorded top-five provision IDs. Schedule boundaries were cross-checked against the candidate page ranges and the consolidated edition's schedule positions recorded in the inventory. This was not a visual page-by-page legal proofreading exercise.

## Article identification and missing body text

The table-of-contents reconciliation reports 504 distinct Article identifiers, the body parser reports 493 distinct Article heading candidates, and the union contains 506 identifiers. There are no duplicate Article identifiers in that reconciliation. Two body-only candidates, `132A` and `371B`, are not present in the Contents identifier list and remain flagged for review.

The 13 Contents-only identifiers are:

`31D, 32A, 238, 239A, 243Z-I, 259, 268A, 272, 329A, 330A, 359A, 370, 371-I`.

They have Contents locators but no body text resolved by the present body parser, so 13 are textless in the candidate index. The Contents excerpts visibly label seven of these as omitted (`31D, 238, 259, 268A, 272, 329A, 359A`); this report does not independently determine the legal status of any of them. The remaining six must not be treated as omitted merely because extraction failed. `239A`, `243Z-I`, `330A`, `370`, and `371-I` are plausible parser-recovery targets based on the Contents titles, but their body text and locator need page-level review before any correction. `32A` also remains unresolved. The inventory correctly preserves these as null-text placeholders rather than inventing wording.

The current inventory stores source document and source page information for candidate rows. The index manifest and probe results show complete recorded source/page provenance for 100/100 top-five retrieval result sets. A page locator is traceability metadata, not proof that the text boundary or quotation is correct.

## Clause and subclause identifier collisions

The current parser emits 1,368 heuristic Article clause/subclause candidates. Among these are 25 duplicate identifier groups (13 subclause, 8 clause, and 4 sub-subclause groups), adding 43 extra rows. The groups have distinct text, indicating that an ordinal-only ID such as `article:3/(a)` is insufficient when the same label recurs in separate operative provisions or amendment/footnote material.

Examples from the inventory:

- `article:3/(a)` maps to separate passages on PDF pages 33 and 34, both under Article 3 but with different text.
- `article:22/(3)/(a)` maps both to a short enemy-alien clause fragment and to a substantially longer Advisory Board provision on PDF p. 43.
- `article:171/(3)` has one candidate spanning pages 109–110 and another on p. 109; the parser has produced overlapping, differently bounded text for the same clause label.
- `article:323B/(2)` occurs once as a short ending fragment and once as the following matters-list clause.

These examples establish a parser/identifier collision problem, not which candidate is the legally correct segmentation. Until manually reviewed, retrieval and citation should retain chunk IDs and source pages and avoid implying that the shared provision ID uniquely resolves one complete clause.

## Schedule boundaries and hierarchy

The inventory contains 12 Schedule heading candidates and 858 heuristic Schedule entry/subentry candidates. The Schedule heading page ranges overlap or do not match visible schedule boundaries. For example, the `schedule:seventh` heading candidate spans PDF pages 316–356, although page 316 is within the Sixth Schedule and the Seventh Schedule begins later in the document (the candidate text for Schedule Seventh appears around p. 341). The Sixth Schedule candidate similarly ends at p. 316 despite its extracted content and descendant entries continuing through approximately p. 340. The Eighth Schedule begins on p. 356, overlapping the Seventh heading candidate's final page.

This is confirmed as a hierarchy defect by descendants labelled `schedule:seventh/...` on pages 318–340 whose text is clearly under Sixth Schedule paragraphs, such as paragraph 3B or paragraph 20. Consequently, repeated identifiers like `schedule:seventh/(2)` are especially unsafe: 108 duplicated Schedule-entry ID groups account for 325 extra rows, with different text under the same ID. The 12 heading candidates do not include a resolved Second Schedule heading in the extracted text layer; it is a sequence-gap candidate, so the Schedule 2 heading still needs direct page review.

The 100-probe test includes Schedule questions and records top-five retrieval, but it does not validate the correctness of the assigned Schedule hierarchy. In particular, a retrieved row tagged as Schedule Seventh can actually be from Schedule Six. Four Schedule probes fail target top-five retrieval (RP036, RP078, RP081, RP082); RP036's target mapping itself is not trustworthy until the Schedule hierarchy and expected identifier are resolved.

## Retrieval diagnostics

The revised diagnostic run is `processed/full_corpus/diagnostics/retrieval_probe_results_v2.jsonl`, manifest `retrieval_probe_run_manifest_v2.json`, top-k 5. It uses the separate candidate index and a fixed set of 100 extraction-derived probes. It records 90 target hits and complete source/page provenance for all returned top-five chunks. These are target retrieval counts, not answer accuracy, legal correctness, or gold-evidence recall.

The 10 misses are:

| Probe | Category | Expected ID | Observed issue |
|---|---|---|---|
| RP034 | Clause hierarchy | `article:169/(3)` | Fragmentary query lacks an explicit Article/clause identifier; top results are other constitutional amendment provisions. |
| RP035 | Clause hierarchy | `article:25/(2)` | Query fragment is semantically close to equality/restriction provisions; top five return Article 19/305 passages. |
| RP036 | Schedule | `schedule:seventh/(2)` | Expected Schedule ID is invalidated by the Sixth/Seventh Schedule boundary misclassification. Do not treat as a pure ranking miss. |
| RP041 | Direct Article | `article:280` | Topic-only question does not identify Article 280; top five include related finance provisions, including Article 281. |
| RP048 | Direct Article | `article:367` | Generic topic label “Interpretation” is ambiguous; top five include unrelated constitutional interpretation/jurisdiction passages. |
| RP072 | Direct Article | `article:380` | Topic-only question is underspecified and targets a provision whose candidate status requires historical/legal context; top results are unrelated presidential provisions. |
| RP078 | Schedule | `schedule:ninth/(274)` | Broad Tamil Nadu Land Reforms topic; no Act/year discriminator. |
| RP081 | Schedule | `schedule:ninth/(177)` | Same broad topic as RP078, but mapped to a different Ninth Schedule entry; the question does not uniquely identify the target. |
| RP082 | Schedule | `schedule:ninth/(229)` | Broad Madhya Pradesh ceiling-law query; retrieved neighboring entries. |
| RP091 | Clause hierarchy | `article:320/(3)` | Fragmentary topic query lacks a precise clause reference; top five return general Public Service Commission provisions. |

The earlier v1 diagnostic reported 89/100. A previously implemented explicit Article-identifier parsing correction allowed the multi-letter suffix in Article 243ZF; revised v2 reports 90/100. This is one additional retrieval hit, not a broad measured improvement. The other misses include underspecified probes and invalid/unresolved target hierarchy, so changing ranker weights alone is not supported by this evidence.

## Safe targeted quality improvements

These recommendations are supported by the observed collisions and misses. They are not applied here.

1. **Separate stable row identity from legal locator.** Preserve `provision_id` as a best-effort hierarchy label, but give every extracted row a unique stable row ID. For repeated clauses/entries, include parent path, source page/span, record role (operative text versus annotation), and deterministic occurrence index. Do not merge distinct text solely because its ordinal label matches.
2. **Rebuild Schedule hierarchy only after visual boundary review.** Anchor Schedule roots to inspected heading pages, propagate the active root by page and heading structure, and represent Schedule amendment footnotes/annotations separately from operative entries. Retain the current malformed mapping for audit until corrected rows have page evidence.
3. **Add Part metadata as explicit provenance.** The current provision rows do not carry a `part` field. Detect Part headings and propagate the current Part across pages only after checking boundary transitions; leave the value unresolved where extraction is ambiguous.
4. **Recover Contents-only body provisions conservatively.** Search the consolidated PDF body for each missing identifier, inspect candidate pages, and fill only text actually present in the source. Keep explicitly omitted entries as null-text legal-state placeholders until their status is separately represented and evidenced.
5. **Improve clause probes using exact identifiers.** Retain the existing natural-language probes but add a separate diagnostic stratum with explicit Article and clause labels. This distinguishes ranking defects from under-specified query/target pairs without rewriting frozen benchmark questions.
6. **Keep Schedule probes out of quality claims until mappings are corrected.** RP036 and Schedule entry retrieval should be scored only after the Schedule-root and entry mappings are page-checked. Do not tune against potentially erroneous IDs.
7. **Use human-verified extraction examples before promoting text.** For representative Articles, clauses, and Schedule pages, compare extracted text to rendered PDF pages; log glyph, punctuation, line-order, and boundary differences. Do not auto-normalize legal wording.

## Limitations and disposition

- This report uses repository artifacts and targeted structural checks, not full visual/legal proofreading of all 2,744 rows.
- Candidate extraction status remains unverified. The retrieval diagnostics carry no gold answer and do not establish legal accuracy.
- The current candidate index is separate from the frozen Static RAG index. Neither its retrieval success nor source-page metadata promotes the text to verified legal evidence.
- No source dataset, index, benchmark, canonical historical record, system behavior, or frozen experiment output was modified. No rebuild or external call was performed for this report.
