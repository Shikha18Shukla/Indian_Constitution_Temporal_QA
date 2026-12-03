# Project completion status for submission

**Project:** Temporal-Aware Evidence-Grounded Retrieval for Legal Question Answering: An Indian Constitution Law Study Comparing a Base LLM, Static RAG, and Temporal RAG

## Implemented and demonstrated

- Three comparison conditions are implemented: Base LLM (A), fixed-corpus Static RAG (B), and verified-version Temporal RAG (C), with shared Gemini generation settings.
- FastAPI backend and React/TypeScript frontend are present. The saved UI/API integration and citation provenance work are part of the existing project; no new frontend behavior is claimed in this report.
- Static index snapshot `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424` contains 1,123 chunks and was not rebuilt during the expansion work.
- The default verified dataset has four verified records across Articles 85 and 174. Each has an original interval `[1950-01-26, 1951-06-18)` evidenced through 1951-06-17 and a First Amendment replacement interval `[1951-06-18, null)` evidenced through 2026-05-01. System C enforces legal intervals and evidence cutoffs; no validity after 2026-05-01 is claimed. The six-record Article 21A/45/174 pilot remains unchanged.
- The canonical pilot has six records: two verified Article 174, four partially verified Article 21A/45.
- A reproducibility manifest and an extraction-only full-corpus inventory exist in `processed/full_corpus/`, including a Contents/body reconciliation, 106-Act source register, and human review queue.
- The source register records three official-domain PDF URL discovery leads for Acts 1, 2 and 106. They remain unacquired and unverified; local DNS blocked retrieval. The official catalogue's indexed count does not establish complete coverage of Acts 1–106. `missing_amendment_sources.json` lists the 88 absent Acts.
- System C now has an additive generic provision-version schema and loader path for Article, clause/subclause, and Schedule IDs. It retains the same verified-only, half-open interval, and evidence-coverage gates; the extraction candidates are not auto-loaded as evidence. Article 85 is the only newly eligible Article beyond Article 174; no clause or Schedule history has been reconstructed or made eligible.
- Full-corpus version-candidate dataset has 2,910 records: six canonical records, 2,744 unverified current-text candidates (including 13 null-text Contents-only placeholders), and 160 unverified amendment-event candidates. Status totals are 2 verified, 4 partially verified, and 2,904 unverified records. No generated candidate is automatically made eligible.

## Corpus scope counts

The consolidated PDF Contents list yields 504 distinct Article identifier candidates, excluding an explanatory annotation. The body parser yields 493 heading candidates. Thirteen Contents-only identifiers are retained as null-text placeholders; two body-only identifiers (132A and 371B) remain flagged. Their union is 506 candidates, not a final count of legally operative Articles. The inventory also contains 1,368 heuristic Article clause/sub-clause candidates, 12 Schedule heading/sequence candidates, and 858 heuristic Schedule-entry candidates. Among 106 numbered Amendment Acts, 18 files are available locally (14 with a text layer and 4 without) and 88 are absent. Text-layer availability does not establish legal verification. The 1949 Constitution source is image-only.

Legacy JSON reconciliation: `articles.json` has 274 records and `articles_clean.json` has 421; they share 272 identifiers, 263 overlapping texts differ after whitespace collapse and nine compare equal. Neither source is promoted as authoritative. No whole-inventory provision has completed full structural and legal human review (0 legally validated from the 2,744 candidates).

## Saved experimental evidence

- Development benchmark: 32 questions total, 25 eligible and seven pending. On the 25 eligible questions, frozen pre-adjudication strict answer correctness is A 16/25 (64%), B 15/25 (60%), C 9/25 (36%). The adjudicated overlay excluding the Q032 coverage control gives A 16/24 (66.7%), B 14/24 (58.3%), C 11/24 (45.8%). This is answer accuracy, not temporal validity.
- Article 174 development temporal subset Q021–Q031: A 7/11 (63.6%), B 5/11 (45.5%), C 11/11 (100%). The sample is one Article and one transition; C's selected-version evidence is citation-audit based because separate selector telemetry was not persisted.
- Prospective set Q033–Q042: successful execution `20261031T084946583103Z-5efff8b3`, 30 completed, zero failed, ten per system. Conservative strict answers: A 5/10, B 2/10, C 6/10. It was prospective but not independent or blinded; Article 174 was used during system development.
- C’s 14 development answer-content abstentions comprise 10 wrapper-level abstentions for missing verified versions/cutoff (Q001–Q009 and Q032) and four completed answers that refused in text (Q010, Q011, Q019, Q020). Prospective run has three C answer-content refusals (Q040–Q042); all 30 wrapper runs completed.
- Development System B citation audit: among 18 citation-bearing responses, 14 fully supported and four partially supported. The adjudicated overlay reclassifies Q026 as fully supported and Q031 as partial; the aggregate remains 14 fully supported and four partial. On Q021–Q031, B had 3/11 fully supported and C 9/11.
- API token/cost usage is unavailable. Recorded execution time is wrapper time, not isolated Gemini latency.

## Not completed / requires human or legal review

- Whole-Constitution historical timelines are not established. Current-text and amendment operation candidates require structural correction, primary-source review, and interval/evidence validation.
- Missing Amendment Acts and commencement evidence block exhaustive histories for most provisions.
- OCR remains unavailable: no OCR executable or Python OCR package was present, and no OCR package was installed. The 355 consolidated pages without extractable text and four textless local amendment PDFs remain unresolved.
- Article 21A and Article 45 records remain partially verified and are excluded by System C.
- A qualified constitutional-law reviewer has not independently approved all benchmark gold answers or the Article 174 adjudications.
- A genuinely independent, blinded held-out evaluation across multiple verified Articles has not been performed.

No paper-level generalization to the full Constitution is warranted from these data.

## Final package checks

For the 2026-12-03 continuation, Python 3.10.9 passed 142/142 project tests; additional full-corpus inventory tests passed 11/11 and current-text diagnostic tests passed 3/3. The candidate-index module also passed 8/8 when run separately (its cases are included in the project suite). The pilot and separate verified datasets both pass the canonical validator; the corrected v2 inventory validator passes. Development benchmark validation passes at 32 questions/25 eligible/7 pending. The frontend production build passes `tsc -b` and `vite build`. Live browser interaction/visual review could not be completed because the local app ports were unreachable from the browser/execution environment. The static index file SHA-256 remains `42502e3cc66fa72bd4c288c440098b2a1e617e291a96cf9aad22acd4f2587adb`, and its corpus snapshot remains `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424`.

