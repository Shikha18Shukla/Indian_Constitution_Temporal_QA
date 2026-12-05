# Temporal retrieval ablation (verified gold, offline)

- Gold questions: **29**
- Deployed version-selection accuracy: **1.0** (29/29)
- Deployed evidence coverage (mean, text gold): 1.0
- Dense model available locally: True

## Ranking-only ablation (shortcut bypassed)

| Method | n | Recall@1 | Recall@5 | Recall@10 | MRR@10 | nDCG@5 |
|---|---:|---:|---:|---:|---:|---:|
| bm25_chunk1800 | 24 | 0.236 | 0.944 | 0.972 | 0.635 | 0.687 |
| bm25_chunk600 | 24 | 0.428 | 0.892 | 0.907 | 0.762 | 0.768 |
| dense_chunk1800 | 24 | 0.292 | 0.514 | 0.833 | 0.453 | 0.424 |
| dense_chunk600 | 24 | 0.208 | 0.481 | 0.701 | 0.422 | 0.409 |
| rrf_deployed_w4_chunk1800 | 24 | 0.236 | 0.917 | 0.972 | 0.601 | 0.655 |
| rrf_deployed_w4_chunk600 | 24 | 0.345 | 0.847 | 0.932 | 0.705 | 0.703 |
| rrf_equal_w1_chunk1800 | 24 | 0.361 | 0.792 | 0.972 | 0.587 | 0.597 |
| rrf_equal_w1_chunk600 | 24 | 0.341 | 0.763 | 0.928 | 0.610 | 0.611 |

## Limitations

- Ranking ablation bypasses the deployed provision shortcut; deployed System C returns all chunks of a matched provision, so ranking metrics do not describe deployed evidence order.
- Gold relevance is version-level: a chunk is relevant iff its version_id equals the gold expected_version_id. Entry-level chunks duplicating whole-Schedule text count as non-relevant for whole-Schedule gold queries (strict).
- First Schedule gold queries are synthetic, derived from the verified record text; they are reported under their own gold_source and are not an external benchmark.
- Verified absence-state gold questions (no operative text) are scored for version selection only and excluded from ranking metrics.
