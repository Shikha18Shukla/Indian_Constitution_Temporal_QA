# Temporal expansion — implementation report (2026-12-05)

## 1. Verified record counts (new totals)

- Canonical Article records: **36** (29 verified, 7 partially verified) across
  17 Article identifiers (15 verified). Previously 30 (23 verified).
- Schedule records: **40** (2 whole-Schedule + 38 entry-level), all verified.
  Previously 21 (1 whole + 20 entries).
- Stage-2 corpus therefore holds 76 records (69 verified, 7 partially
  verified, excluded from retrieval).

## 2. Historical timelines added

| Provision | Timeline | Key sources |
|---|---|---|
| Article 32A | absent [1950-01-26, 1977-02-01) → inserted [1977-02-01, 1978-04-13) → omitted [1978-04-13, …) | 1949 scan PDF pp.35–36; Gazette 42nd Act printed p.1485 §6; 43rd Act §3 PDF p.2; consolidated PDF p.50 |
| Article 51A | absent [1950-01-26, 1977-01-03) → (a)–(j) [1977-01-03, 2010-04-01) → (a)–(k) [2010-04-01, …) | 1949 scan PDF pp.40–42; Gazette printed p.1486 §11 (**"spirit"** — resolves prior discrepancy; retyped compilation's "sprit" rejected); 86th Act §4 PDF p.1; consolidated PDF p.56 |
| Fourth Schedule | whole + 18 entries [1956-11-01, 1960-04-01), Total 220 | 7th Act §3(2) PDF pp.9–10 (visual); consolidated footnotes PDF pp.304–306 (earliest later: Act 56 of 1959 §8, 1-4-1960) |

Articles 21A/45 remain partially verified (S.O. 427(E) facsimile still not
locally obtainable — host timeouts; not promoted). Schedules 2, 3, 5–12
remain unverified audit material.

## 3. Deployed retrieval: proof

Trace (before): `corpus.select_with_exclusions` (temporal filter) →
`TemporalArticleIndex` → `search` **returned all matched chunks with
score 1.0, bypassing BM25/dense/RRF/top-K** whenever a provision/article
was routed. Offline ablations measured code paths the deployed system
never reached for routed questions.

Integration (`systems/temporal_index.py`): ranking is now always computed
over date-eligible chunks (BM25; dense cosine when an embedder is supplied;
RRF K=60, lexical weight 4 — constants asserted equal to
`SQLiteVectorIndex`'s). Exact provision/article matches form a priority
tier ordered by that ranking; **top-K is a hard cap** except the documented
comprehensive-query completeness rule. Tests
(`tests/test_temporal_retrieval_path.py`) prove on the real
`run_experiment` path: RRF constants match the measured implementation,
top-K respected within tier, temporal filter precedes ranking (old-version
text cannot surface after expiry), dense ranks populated only with an
embedder, citations validate. The web app (`webapp/app.py`) calls the same
`run_system_c` with an encoder when in-force text is eligible, so the
deployed application uses this path. Citation validation is diagnostic
(non-blocking) and recorded per run.

## 4. Retrieval metrics before / after

Before (standalone diagnostics only): static BM25 R@5 0.714; temporal
ranking-only BM25-1800 R@5 0.944 — neither described deployed evidence.

After (deployed path, `constitution_wide_evaluation`): frozen-174,
newly-verified articles and verified schedules all selection 1.000,
chunk R@5 1.000, MRR 1.000; synthetic probes selection 1.000 (plumbing
only). Ranking-only ablation re-run on the enlarged corpus
(`temporal_retrieval_ablation`): BM25-600 R@5 0.877/MRR 0.734/nDCG 0.724;
RRF-w4-1800 R@5 0.944; dense weakest. No reranker added.

## 5. A/B/C diagnosis (frozen set only, same eligible questions)

Article 174 subset Q021–Q031: A temporal-pass 7/11 (correct 4), B 5/11
(correct 3), C 11/11 (correct 11). System C failure-by-failure on all 25
eligible frozen questions: 11 correct, 1 coverage-abstention pass (Q032),
6 no-verified-version, 5 partially-verified abstentions, 2 Amendment-Act
-text abstentions — **zero wrong-version selections**. New-benchmark
results are System-C-only by design (A/B have no temporal selection) and
are never pooled into the A/B/C comparison.

## 6. Tests — 21 Windows failures resolved

Root cause: `with sqlite3.connect(...)` in Python does not close the
connection; leaked connections held temp DBs locked on Windows
(`WinError 32` in `TemporaryDirectory` cleanup). Fixed with
`contextlib.closing(...)` in `systems/static_index.py` (2 sites),
`systems/current_constitution_corpus.py` (4 sites), and the two test
files' own connections. No assertions weakened, nothing skipped.
Affected suites pass repeatedly (29/29 twice; 42/42 with benchmark tests).
**Full suite: 344 passed, 0 failed, 0 skipped** (85 subtests).
Validators OK: canonical Articles (36), Schedules (versions + candidates),
Stage-1, Stage-2, frozen benchmark. Frontend `npm run build` succeeds.
Application probes (real `run_experiment`): First Schedule 1957, Fourth
Schedule 1959 (Madras 17), Article 334 1989-12-19 vs 12-20 boundary,
Article 51A 2000 (no (k)) vs 2015 (has (k), "spirit"), Article 32A 1977
answered vs 2020 omitted-abstention, Second Schedule abstention — all correct.

## 7. New benchmark

`benchmark/questions_temporal_expansion_v1.json` (28 questions; manifest
with SHA-256): 20 manual legal + 8 synthetic diagnostics. Types: current 3,
historical 3, amendment-operation 2, commencement 2, inserted 1, omitted 1,
schedule-entry 2, cross-article 2, unsupported/unverified abstentions 4,
synthetic boundary probes 8. Every scored question carries exact record
text/state + source reference pulled programmatically from verified
records (`build_temporal_expansion_benchmark.py`); frozen/Phase-8/held-out
benchmarks untouched.

## 8. Changed files / Git

This session: `systems/temporal_index.py`, `systems/system_c.py`,
`systems/static_index.py`, `systems/current_constitution_corpus.py`,
`systems/temporal_corpus.py` (prior session), canonical expansion records
+ builder + regenerated dataset, schedule builder + regenerated dataset,
Stage-2 builder/validator/tests/manifest, benchmark builder + benchmark +
manifest, evaluation scripts (`constitution_wide_evaluation.py`,
`temporal_retrieval_ablation.py` wording), new tests
(`test_temporal_retrieval_path.py`, `test_article_expansion_records.py`,
`test_temporal_expansion_benchmark.py`), SQLite closing fixes in
`tests/test_system_b.py`/`test_benchmark.py`, fetched Gazette/42nd PDFs,
and `results/evaluation/temporal_expansion_2026-12-05/` outputs.
Nothing staged/committed/pushed; frozen benchmarks and saved runs untouched
(read-only reproduction, hashes recorded).

## 9. Teacher-facing summary

System C now answers only from legally verified, date-eligible provision
versions (36 Article + 40 Schedule records), filters by date *before*
retrieval, ranks evidence with the same BM25/dense/RRF fusion that was
measured offline, respects top-K, abstains instead of guessing when no
verified version covers the requested date, and records whether its
citations actually point at retrieved evidence. It is exact for the
11 frozen Article 174 questions and for the newly verified provisions
(Articles 32A, 50, 51, 51A histories; First and Fourth Schedules 1956–59/60).
Remaining limits: most Articles/Schedules have no verified history yet
(notably Articles 19/21/21A/45 and Schedules 2, 3, 5–12), so the system
abstains there by design; generation itself was not re-run live (no API
calls), and synthetic probes measure plumbing, not legal accuracy.
