# Constitution-Wide Corpus Audit and Implementation Plan

**Prepared:** 2026-12-03
**Scope:** Full locally available Constitution corpus. This document reports what exists, what is verified, and what can realistically be built today. It does not modify any raw benchmark, run, index, or score artifact.

**Rule applied throughout:** extraction is not verification. A provision is "verified" only when official primary evidence establishes both its operative text (or legal state) and its full applicable interval. Nothing below upgrades an unverified record.

---

## 1. Headline numbers

| Item | Count | Status |
|---|---:|---|
| Amendment Acts in scope (1st–106th) | **106** | 106 identified; 18 locally available; 88 absent |
| Article identifiers extracted | **506** | extraction only; not legally verified |
| Distinct numbered Article slots | **395** (1–395) | 394 present; Article 232 absent (omitted) |
| Sub-lettered Article identifiers (e.g. 21A, 243Z-I) | **112** | included in the 506 |
| Article identifiers with body text | **493 / 506** | 13 unresolved extraction gaps |
| Provision records (articles, clauses, sub-clauses, schedules, schedule entries) | **2,744** | 2,731 have text |
| Distinct provision IDs | **2,376** | 368 duplicate-ID rows need de-duplication |
| Schedules | **12** | all 12 present |
| Parts detected | **25** | Parts I–XXII plus IVA, IXA, IXB, XIVA |
| Current-text index chunks | **2,998** | built from 2,731 text-bearing provisions |
| Amendment transition candidates (article, act, section) | **483** | unverified candidates |
| Amendment Acts represented in those candidates | **81** | 25 Acts have no local PDF and no extracted note |
| Articles with any amendment mapping evidence | **215 / 506** | 42.5% |
| Articles with at least one dated amendment note | **140 / 506** | 27.7% |
| Historical version records (beyond current snapshots) | **166** | 2 verified, 4 partially verified, 160 unverified |
| Fully verified historical versions | **2** | both Article 174 |
| Partially verified historical versions | **4** | Articles 21A and 45 |
| Verified historical Article coverage | **1 / 506** | 0.2% |

The single most important number: **only 2 historical versions are fully verified today.** The 2,744 current-text provisions are extraction records, not legally verified versions.

---

## 2. What "current-text coverage" means here

The 2024 official consolidated edition (as on 2026-05-01) is the source for current text. The inventory extracted:

- **506** article identifiers, including inserted articles such as 21A, 31A–31D, 243ZA–243Z-I, 371-I, and 239AA.
- **616** clause records and **752** sub-clause records.
- **12** schedules with **858** schedule entry/sub-entry records.

Extraction coverage is **493/506 article identifiers (97.4%)** and **2,731/2,744 provision records (99.5%)**.

The 13 article records with no body text are:

`31D, 32A, 238, 239A, 243Z-I, 259, 268A, 272, 329A, 330A, 359A, 370, 371-I`

This set mixes genuinely omitted articles (for example 31D, 238, 259, 268A, 272, 329A, 359A) with articles that exist but were not captured by the line-boundary extractor (for example 239A, 243Z-I, 370, 371-I). Each must be classified as `omitted_in_source` or `extraction_gap` before any claim of "complete current-text coverage".

**Current-text status: near-complete extraction, not legally verified.** The consolidated edition is official, but the extraction itself has not been checked article-by-article against the page image. It is suitable as a current-text retrieval corpus with an explicit unverified-extraction caveat; it is not a verified historical version.

---

## 3. Amendment Act coverage

### 3.1 Local availability

| Availability | Acts | Count |
|---|---|---:|
| Local PDF with extractable text | 1, 24, 25, 42, 44, 52, 61, 73, 74, 86, 91, 93, 104, 106 | **14** |
| Local PDF without extractable text | 101, 102, 103, 105 | **4** |
| Not available locally | all others | **88** |

OCR is unavailable in the current environment, so the four text-less PDFs and the image-only 1949 original require visual inspection or an OCR tool before machine extraction.

### 3.2 Mapping evidence

Two legacy sources exist:

- `processed/amendment_notes.json`: **855** rows, of which **384** carry a named amending Act across **80** Act numbers; **438** rows carry an effective date.
- `processed/amendment_operations.json`: **160** structured operations across **18** Acts.

Their union yields:

- **483** distinct `(article, act, section)` transition candidates.
- **81** Acts represented.
- **215** Articles represented.
- **267** transitions with an effective date from the notes.
- Only **25** transitions corroborated by both a note and a structured operation.

### 3.3 Mapping gaps

- **88** Acts have no local PDF.
- **63** of those 88 still have at least footnote-level mapping evidence in the consolidated edition.
- **25** Acts have neither a local PDF nor an extracted named-note mapping:

`2, 3, 8, 9, 10, 12, 17, 21, 29, 34, 37, 47, 48, 53, 55, 56, 66, 71, 72, 76, 78, 92, 96, 98, 100`

- **291 / 506** article identifiers have no amendment mapping in the current evidence set. This does **not** prove they were never amended; it means the local evidence does not record an amendment.

### 3.4 Attribution defect found during audit

The footnote-derived notes are not reliably aligned to the correct Article. Example: the First Amendment footnotes for Article 85 (s.6) and Article 87 (s.7) were captured under Article 88. Therefore the existing notes cannot be used as a verified mapping source without page-level footnote alignment.

**Amendment mapping status: broad but unverified.** It is a candidate catalogue, not a legal crosswalk.

---

## 4. Historical versions: what is actually verified

### 4.1 Version records

`processed/full_corpus/provision_versions.json` contains **2,910** rows:

| Record type | Count | Text | Verification |
|---|---:|---|---|
| Current-text snapshots | 2,744 | 2,731 with text | all `unverified` |
| Amendment version candidates | 160 | 0 with text | all `unverified` |
| Canonical pilot versions | 6 | 5 with text | 2 verified, 4 partially verified |

### 4.2 Fully verified

Only **Article 174** has two fully verified versions, each with explicit evidence coverage:

- Original: `[1950-01-26, 1951-06-18)`, covered through 1951-06-17.
- First Amendment s.8: `[1951-06-18, null)`, covered through 2026-05-01.

### 4.3 Partially verified

- Articles **21A** and **45**: four records. Dates are known, but full interval/text continuity is not established, and `evidence_coverage` is absent. They remain excluded from verified retrieval.

### 4.4 Unverified

- **160** amendment-version candidates have dates but **no reconstructed text**. They are transition placeholders, not usable versions.
- **2,744** current-text snapshots are extraction records. They may be used for current-text retrieval with an unverified-extraction warning, but must not be presented as verified historical law.

**Historical version status: 2 verified versions; 160 date-only candidates; everything else unverified.**

---

## 5. What can realistically be verified today

Full historical reconstruction is **not possible with the current local corpus**. For any Article amended by one of the 88 missing Acts, the pre-amendment text cannot be reconstructed word-for-word from official evidence unless the missing Act is acquired or the text is independently archived.

The only tractable path is a **closed-set strategy**: verify Articles whose entire documented amendment history uses only Acts whose text is locally available, and whose base text is evidenced by the 1949 original or a verified prior version.

Applying that filter to the current mapping data:

- **26** Articles have a documented amendment set drawn only from the 14 locally text-available Acts (an upper bound, because the notes are incomplete and misattributed).
- Only **3** Articles are documented as amended **only** by the First Amendment: **88, 176, 377**.
- Articles **85, 87, 31B** were visually confirmed during this audit as First-Amendment-only candidates, but the note set missed them; they require page-level confirmation before being added.

A realistic verified-version target for the next batch is therefore **single-digit to low double-digit Articles**, not hundreds. That is the honest ceiling until the missing Acts and OCR are resolved.

---

## 6. Priorities and batch plan

### Batch 0 — Current-text completeness (0.5–1 day)

1. Classify all 13 text-less article records as omitted or extraction gap.
2. Repair extraction for existing Articles (239A, 243Z-I, 370, 371-I, 330A).
3. Validate every Article against the consolidated table of contents.
4. Rebuild the current-text index without touching the frozen Static RAG index.
5. Record extraction status per Article; keep legal status `unverified`.

**Exit criterion:** 100% of non-omitted Articles have text and a page locator; current index builds cleanly.

### Batch 1 — Amendment event catalogue (2–3 days)

1. Build a canonical `amendment_events` table from notes + operations + local Act texts.
2. Normalize Article identifiers, Act numbers, section references, and dates.
3. Align footnotes to the correct Article using page position, not proximity heuristics alone.
4. Record provenance (`source_document`, page, section, footnote text) for every event.
5. Mark every event `unverified_candidate` unless the Act text and date are directly checked.
6. Produce a coverage report by Act and by Article.

**Exit criterion:** one catalogue row per candidate transition, with provenance and explicit status; no silent merges.

### Batch 2 — Verified versions, closed-set first (1–2 weeks, verification-bound)

1. Start with First-Amendment-only Articles: 85, 87, 31B, then 88, 176, 377 after page checks.
2. For each, capture the 1949 original text and the amending section text, and confirm no intervening amendment.
3. Add records only with `effective_from`, `effective_to`, `amendment_source`, `source_locator`, `verification_status`, and `evidence_coverage`.
4. Expand to the remaining closed-set Articles among the 26 candidates, one Article per reviewed batch.
5. Keep 21A/45 at `partially_verified` until their full intervals are evidenced.

**Exit criterion:** each new version passes the same evidence standard as Article 174; failed candidates stay unverified.

### Batch 3 — Corpus acquisition (blocked, ongoing)

1. Acquire the 88 missing official Amendment Acts, prioritizing Acts that close amendment chains for high-value Articles.
2. OCR or visually transcribe Acts 101, 102, 103, 105 and the 1949 original.
3. Re-run Batch 1 and Batch 2 as documents arrive.

**Blocker:** no OCR and no local copies for 88 Acts. This is acquisition-bound, not code-bound.

### Batch 4 — Temporal RAG integration (2–3 days)

1. Keep the existing fail-closed eligibility gate.
2. Add multi-version retrieval per Article and explicit two-date comparison.
3. Add opt-in unverified current-text fallback, clearly labelled; never admit fallback text as verified.
4. Add citation rendering with version ID, interval, source locator, and verification label.
5. Add telemetry for eligible versions, retrieved version, fallback use, and abstention reason.

**Exit criterion:** date queries retrieve only eligible versions; comparison queries retrieve both dates' versions; fallback never masquerades as verified.

### Batch 5 — Constitution-wide tests and evaluation (3–5 days)

1. Tests for historical date selection, amendment boundaries, multiple amendments, comparisons, missing evidence, unverified versions, retrieval failure, citation correctness, and abstention.
2. Preserve all existing tests and frozen results.
3. Build a new evaluation set spanning multiple Articles and dates; do not reuse Article-174-only questions as if they were constitution-wide.
4. Report correctness, temporal validity, citation correctness, Recall@K, unsupported-claim rate, abstention, latency, and token usage where recorded.

**Exit criterion:** reproducible results with per-question outputs and an explicit limitations section.

---

## 7. Realistic completion estimate

| Milestone | Realistic timing | Dependency |
|---|---|---|
| Complete current-text extraction | 1 day | extraction fixes |
| Full unverified amendment catalogue | 3 days | footnote alignment |
| 10–20 verified historical versions | 1–2 weeks | page-level review |
| Verified history for all amended Articles | Not achievable with current corpus | 88 missing Acts + OCR |
| Constitution-wide Temporal RAG integration | 3 days after catalogue | Batch 1 |
| Constitution-wide evaluation | 3–5 days | integration + new questions |

**Bottom line:** a reusable Constitution-wide architecture can be built now. Complete verified historical coverage cannot. The system must expose that boundary rather than hide it.

---

## 8. Guardrails

- No Article is marked verified without primary text and a fully evidenced interval.
- No missing text, amendment relationship, or commencement date is invented.
- The frozen Static RAG index and all saved experiment results remain untouched.
- Current-text retrieval is labelled as unverified extraction.
- Partially verified and unverified records never enter verified retrieval.
- Benchmark scores are never adjusted to reward coverage.

---

## Appendix A — Closed-set candidate Articles

Articles whose documented amendment set (from the current note extraction) uses only the 14 locally text-available Acts:

`22, 31, 39, 43, 51A, 75, 77, 88, 102, 105, 119, 137, 140, 176, 189, 191, 194, 197, 208, 227, 257, 280, 323A, 352, 358, 377`

This is a candidate list, not a verification list. The note extraction is incomplete and contains misattributions, so each Article must be re-checked against the consolidated page.

## Appendix B — Sources of the counts

- `processed/full_corpus/provisions.jsonl` — 2,744 provision records.
- `processed/full_corpus/provision_versions.json` — 2,910 version rows.
- `processed/full_corpus/current_text_index_manifest.json` — 2,998 chunks.
- `processed/full_corpus/amendment_source_coverage.json` — 106 Act records and availability counts.
- `processed/amendment_notes.json` — 855 rows, 384 named.
- `processed/amendment_operations.json` — 160 operations.
- `processed/canonical/article_versions_pilot.json` — 6 pilot records.
- `raw/constitution/Constitution_of_India_2024.pdf` — current consolidated text.
- `raw/sources/Constitution_of_India_English_1949.pdf` — image-only original.
