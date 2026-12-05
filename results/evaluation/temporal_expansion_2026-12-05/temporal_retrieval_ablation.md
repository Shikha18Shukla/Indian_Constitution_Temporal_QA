# Temporal retrieval ablation (verified gold, offline)

- Gold questions: **29**
- Deployed version-selection accuracy: **1.0** (29/29)
- Deployed evidence coverage (mean, text gold): 1.0
- Dense model available locally: True

## Ranking-only ablation (shortcut bypassed)

| Method | n | Recall@1 | Recall@5 | Recall@10 | MRR@10 | nDCG@5 |
|---|---:|---:|---:|---:|---:|---:|
| bm25_chunk1800 | 24 | 0.208 | 0.944 | 0.958 | 0.597 | 0.676 |
| bm25_chunk600 | 24 | 0.386 | 0.877 | 0.907 | 0.734 | 0.724 |
| dense_chunk1800 | 24 | 0.292 | 0.500 | 0.819 | 0.446 | 0.413 |
| dense_chunk600 | 24 | 0.208 | 0.477 | 0.697 | 0.408 | 0.398 |
| rrf_deployed_w4_chunk1800 | 24 | 0.236 | 0.944 | 0.958 | 0.604 | 0.662 |
| rrf_deployed_w4_chunk600 | 24 | 0.303 | 0.835 | 0.907 | 0.675 | 0.662 |
| rrf_equal_w1_chunk1800 | 24 | 0.333 | 0.764 | 0.972 | 0.539 | 0.562 |
| rrf_equal_w1_chunk600 | 24 | 0.299 | 0.710 | 0.924 | 0.589 | 0.561 |

## Limitations

- Ranking ablation bypasses the deployed exact-provision priority tier and top-K; deployed System C (since the 2026-12-05 integration) ranks within the tier with this same BM25/dense/RRF fusion and applies top-K, so these metrics approximate deployed order but without the tier boost.
- Gold relevance is version-level: a chunk is relevant iff its version_id equals the gold expected_version_id. Entry-level chunks duplicating whole-Schedule text count as non-relevant for whole-Schedule gold queries (strict).
- First Schedule gold queries are synthetic, derived from the verified record text; they are reported under their own gold_source and are not an external benchmark.
- Verified absence-state gold questions (no operative text) are scored for version selection only and excluded from ranking metrics.
