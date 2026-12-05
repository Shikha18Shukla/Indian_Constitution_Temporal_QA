# Metrics and limitations (release audit, 2026-12-05)

All numbers recomputed this audit (`results/evaluation/release_audit_2026-12-05/`).
Denominators are stated for every figure; metrics with different scopes are
never averaged together.

## Definitions

- **Version-selection accuracy:** gold expected version(s) selected by the
  temporal gate for the routed provision on the reference date.
- **Chunk Recall@K:** fraction of gold-version chunks (in the deployed
  index) appearing in the top‑K retrieved evidence. Deployed Recall@10 =
  Recall@5 by construction (only top‑5 reaches the prompt).
- **Provision Recall@5:** fraction of gold provisions present in top‑5 evidence.
- **Strict accuracy:** selection correct **and** (text gold → a gold chunk
  in evidence; abstention gold → abstained).
- **Answered-only accuracy:** strict-correct ÷ answered questions.
- **Coverage:** answered ÷ all questions in the set.
- **Correct abstention:** expected-abstain questions that abstained ÷ such questions.
- **Citation correctness (plumbing):** a synthetic answer citing the top
  retrieved chunk validates — this checks citation plumbing only, **not**
  live-generation quality. No live generation was run for the new benchmark.

## A/B/C — frozen Article 174 subset (same 11 eligible questions, saved live runs)

| System | Temporal-validity pass | Wilson 95% CI | Substantive correct | Wilson 95% CI |
|---|---:|---|---:|---|
| A (LLM only) | 7/11 = 0.636 | [0.354, 0.848] | 4/11 = 0.364 | [0.152, 0.646] |
| B (static RAG) | 5/11 = 0.455 | [0.213, 0.720] | 3/11 = 0.273 | [0.097, 0.566] |
| C (temporal RAG) | 11/11 = 1.000 | [0.741, 1.000] | 11/11 = 1.000 | [0.741, 1.000] |

Nominal paired exact McNemar (descriptive only — single Article, items not
independent, questions authored after development): C vs A p=0.125 (4 discordant),
C vs B p=0.03125 (6 discordant), A vs B p=0.5. **Do not claim confirmatory
significance.** Correct-abstention control Q032 is excluded from these 11.

System C failure classification, all 25 eligible frozen questions
(reproduced identically): 11 correct verified answers (Q021–Q031);
1 coverage-abstention pass (Q032); 6 abstentions — no verified version
(Q001–Q003, Q006, Q007, Q020); 5 — requested version partially verified
(Q004, Q005, Q008, Q009, Q019); 2 — Amendment Act text outside the Article
corpus (Q010, Q011). **Wrong-version selections: 0.**

## Retrieval metrics by scope (deployed path, top‑K=5, dense available)

| Set | n (scorable) | Selection | Chunk R@1 | R@5 | MRR@10 | nDCG@5 | Strict | Coverage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Frozen Article 174 | 11 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| Newly verified Articles* | 31 (24 text) | 1.000 | 0.950 | 1.000 | 1.000 | 1.000 | 1.000 | 0.645† |
| Verified Schedules | 3 (2 text) | 1.000 | 0.667 | 1.000 | 1.000 | 1.000 | 1.000 | 0.667† |
| Synthetic diagnostics | 8 (7 text) | 1.000 | 0.905 | 1.000 | 1.000 | 1.000 | 1.000 | 0.875† |

\* verified-expansion benchmark + manual questions of the expansion benchmark.
† Coverage <1 because verified absence/omitted states and expected
abstentions correctly produce no text evidence — not failures.

Ranking-only ablation (tier bypassed, n=24): BM25‑600 R@5 0.877, MRR 0.734,
nDCG@5 0.724; RRF‑w4‑1800 R@5 0.944; dense‑1800 R@5 0.500. Static-index
ablation (frozen gold chunk IDs, 14 scorable): deployed System B ordering
R@5 0.929 vs BM25 0.714 vs dense 0.250 — different corpus/task, not comparable
to the temporal numbers above.

## Circularity — read this before quoting any number

Gold evidence for the expansion/verified sets was **generated from the same
verified records that form the retrieval index** (expected version IDs and
texts are pulled from those records). Perfect selection/recall therefore
demonstrates that routing + date filtering + ranking plumbing work on
known records; it is **not** independent evidence of legal-question
answering accuracy or generalisation. The only independently authored gold
is the frozen benchmark (whose temporal overlay also keys to the same
canonical records, and whose 11 questions were authored after development
for a single Article). Synthetic diagnostics measure boundary plumbing only.
The new 20 manual legal questions have **retrieval/selection evaluation
only — no A/B/C live answers exist for them**, and no live generation was
run in this audit. Results are not comparable to any external benchmark
(different questions/schema).

## Limitations and unresolved coverage

- Verified history exists only for: Articles 32A, 39A, 43A, 48A, 50, 51,
  51A, 52, 56, 57, 63, 85, 134A, 174 (full or bounded timelines as recorded),
  Article 334 from 1980, and First/Fourth Schedules 1956–59/60. Everything
  else (incl. Articles 19/21/21A/45 where 21A/45 are partially verified only,
  Article 334 pre-1980, Schedules 2–3 and 5–12) correctly abstains.
- Several "no-change" baselines (50/51/52/56/57/63) rest on the official
  consolidated footnote convention, not an exhaustive Act-by-Act negative
  search — each record discloses this.
- Commencement for delegated‑commencement provisions rests on official
  consolidated annotations (underlying Gazette notifications not inspected),
  except where the enacted text itself fixes the date or a Gazette
  facsimile was inspected (42nd Amendment, First/Fourth Schedules' boundaries).
- Live answer quality, latency and real-user behaviour were not re-evaluated;
  frontend was build-verified only (no browser testing claimed).

## Addendum — final held-out experiment (local gemma3:4b, Q033–Q042)

A/B/C were actually run on all 10 held-out questions with one shared local
generator (`results/evaluation/held_out_final_evaluation/`, Tables I–II in
`HELD_OUT_TABLE_I.md` / `HELD_OUT_TABLE_II.md`). Headlines: temporal validity
A 2/10, B 3/10, C 4/10; answer correctness identical counts; citations
B 4/6, C 23/23; unsupported A 7/10, B 6/10, C 3/10; correct abstention
unavailable (0/0 — no held-out question requires abstention). These are
generation-inclusive results with a 4B local model and must not be pooled
with the earlier Gemini runs. The 20 manual legal questions of the expansion
benchmark still have retrieval/selection evaluation only (no live A/B/C
generation), as stated above.
