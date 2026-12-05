# Project status — Temporal-Aware Legal QA (release audit, 2026-12-05)

Independent re-verification performed for this audit; numbers below were
recomputed from the current tree, not copied from earlier reports.
Outputs: `results/evaluation/release_audit_2026-12-05/`.

## Architecture and actual request flow

Systems: A = direct LLM (no retrieval), B = static RAG over current text,
C = temporal RAG over verified historical versions. The web app
(`webapp/app.py`) routes System C as follows (verified by inspection +
`tests/test_web_api.py`):

1. Parse explicit Article/provision IDs from the question; otherwise
   resolve headings only (`ProvisionResolver`, never answer evidence).
2. **Temporal gate first:** `TemporalCorpus.select[_with_exclusions]`
   keeps only `verified` records whose half-open interval
   `[effective_from, effective_to)` contains the reference date **and**
   whose `evidence_coverage.verified_through` covers it. Assent/print
   dates in provenance are never used as effective dates.
3. Build `TemporalArticleIndex` over those eligible records only
   (constructor refuses unverified/out‑of‑date records).
4. **Ranking (integrated 2026‑12‑05):** BM25 always; dense cosine when the
   local FastEmbed encoder is loaded (web app loads it iff eligible
   in‑force text exists); RRF fusion K=60, lexical weight 4 — the same
   constants as `SQLiteVectorIndex` (asserted in tests). Exact
   provision/article matches form a priority tier ordered by this ranking.
5. **Top‑K (default 5) applied**; comprehensive queries ("all/list…")
   expand to all chunks of selected versions (documented exception).
6. Generation prompt contains only ranked evidence with version/interval/
   source provenance; run records store `cited_chunk_ids`,
   `invalid_citation_ids`, `citation_validation`. The web layer separately
   resolves `[chunk‑id]` citations against retrieved evidence and replaces
   unresolved ones.

Earlier defect (now fixed and regression‑tested): matched provisions
short‑circuited ranking entirely (`score=1.0`, all chunks, top‑K ignored).

## Verified historical corpus scope (recomputed)

Canonical Articles — **36 records: 29 verified, 7 partially verified**
(SHA-256 `39bd563f…d7a9`):

| Article | Verified intervals (evidence through) |
|---|---|
| 32A | absent 1950‑01‑26→1977‑02‑01; inserted →1978‑04‑13; omitted →2026‑05‑01 |
| 39A, 43A, 48A | absent →1977‑01‑03; inserted →2026‑05‑01 |
| 50, 51, 52, 56, 57, 63 | original text 1950‑01‑26→2026‑05‑01 (no-change basis disclosed in records) |
| 51A | absent →1977‑01‑03; (a)–(j) →2010‑04‑01; (a)–(k) →2026‑05‑01 |
| 85, 174 | original →1951‑06‑18; substituted →2026‑05‑01 |
| 134A | absent →1979‑08‑01; inserted →2026‑05‑01 |
| 334 | verified only 1980‑01‑25→2026‑05‑01 (45th/62nd/79th/95th/104th); 1950–1980 partially verified, excluded |
| 21A, 45 | both versions **partially verified only** (no evidence coverage; excluded) |

Schedules — **40 records, all verified**: First (1 whole + 20 entries,
[1956‑11‑01, 1959‑10‑01)) and Fourth (1 whole + 18 entries,
[1956‑11‑01, 1960‑04‑01)). Schedules 2, 3, 5–12: **none verified**.

Audit material correctly remains unverified: 2,744 provision candidates
(0 verified) and 1,040 event candidates (all `legal_operation_status =
unverified`). No record claims coverage beyond its interval/coverage cutoff.

## Implemented vs verified vs evaluated (do not conflated)

- *Implemented:* temporal selection, ranked retrieval with tier+top‑K,
  citation diagnostics, abstention states, web API/frontend.
- *Verified legal data:* only the 69 records above (29 Article + 40 Schedule),
  each with enacted‑text page evidence, hashes, commencement and boundary
  evidence (see each record). Everything else in the corpus is candidate text.
- *Experimentally evaluated:* retrieval/selection metrics on gold derived
  from those same verified records (**circularity — see Metrics**), and the
  saved live A/B/C run on the frozen 11‑question Article 174 subset.
  No live generation was run for the new benchmark.

## Reproducibility (recomputed this audit)

- Full test suite (`tests processed/full_corpus benchmark`):
  **344 passed, 0 failed, 0 skipped** (85 subtests). The 21 earlier Windows
  SQLite‑cleanup failures are fixed (`closing()` on all production/test
  connections); affected suites pass repeatedly.
- Validators OK: canonical Articles (36), Schedule versions/candidates,
  Stage‑1, Stage‑2, inventory, frozen benchmark (32 questions; 25 suitable).
- Frontend production build (`tsc -b && vite build`): **succeeds**.
- Deterministic builders re‑run with **byte‑identical outputs** (6/6 files,
  hashes in `release_audit_2026-12-05/builder_hashes.json`): canonical
  Articles, Schedule versions, Stage‑2 manifest + events, expansion benchmark.
- Hashes re‑verified: frozen benchmark `da991b43…`, adjudicated CSV
  `dbbf2542…`, saved runs A `fac22af4…`, B `689affa9…`, C `1fcee55d…`,
  frozen v1 Articles `69b5a2fe…`, consolidated Constitution `4c8e9368…` —
  all unchanged. Nothing staged/committed (see final git summary in chat).

## Discrepancies found by this audit

1. The task brief's "24‑question failure classification" is actually
   **25 classified eligible questions** (24 substantive + Q032 coverage
   control). Counts: 11 correct, 1 coverage pass, 6 no‑verified‑version,
   5 partially‑verified abstentions, 2 Amendment‑Act‑text abstentions.
2. Fourth Schedule end‑boundary enacted evidence is a High‑Court‑hosted
   reprint (India Code host repeatedly timed out); the official
   consolidated footnote independently gives the same 1‑4‑1960 boundary.
   Disclosed in the records; not silently upgraded.
3. Gold-evidence circularity (below) — earlier headline metrics must be
   read as plumbing/selection correctness on record-derived gold, not as
   independent legal accuracy.

## Addendum — final held-out experiment executed

All 10 held-out questions (Q033–Q042) were run through A, B and C with the
same local generator (gemma3:4b via Ollama, temperature 0, seed 42):
30/30 generations succeeded. Temporal validity: A 2/10, B 3/10, C 4/10
(descriptive only, n=10 single Article). Tables I–II and full provenance
are in `HELD_OUT_TABLE_I.md`, `HELD_OUT_TABLE_II.md` and
`results/evaluation/held_out_final_evaluation/REPORT.md`; the paper DOCX
was updated with §6.5, Tables 3–4, corrected source‑inventory/limitations
text, and a conclusion using these measured values (pre‑update backup in
the evaluation directory). Two scorer defects found in self‑review
(quote‑sensitive prohibition matching; missed `174(1)` locator) were fixed
and the set re‑scored before publication.
