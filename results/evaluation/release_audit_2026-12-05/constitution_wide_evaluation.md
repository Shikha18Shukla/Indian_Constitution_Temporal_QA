# Constitution-wide evaluation (deployed path, verified gold)

- Dense (local FastEmbed) available: True; top-K = 5

## Summary by category

| Category | n | Selection acc | Chunk R@1 | R@5 | R@10 | Prov R@5 | MRR@10 | nDCG@5 | Strict | Answered-only | Coverage | Correct abstention |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| frozen_article174 | 11 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | n/a |
| newly_verified_articles | 31 | 1.000 | 0.950 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.645 | 1.000 |
| synthetic_diagnostic | 8 | 1.000 | 0.905 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.875 | 1.000 |
| verified_schedules | 3 | 1.000 | 0.667 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.667 | 1.000 |
| _overall_excluding_synthetic | 45 | 1.000 | 0.949 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.733 | 1.000 |

## A/B/C on the frozen adjudicated Article 174 subset only (same eligible questions)

| System | n | Temporal pass | Correct |
|---|---:|---:|---:|
| system_a | 11 | 7 | 4 |
| system_b | 11 | 5 | 3 |
| system_c | 11 | 11 | 11 |

## Limitations

- Synthetic diagnostic questions measure selection plumbing only and are excluded from the overall legal-gold summary; they do not establish legal benchmark accuracy.
- A/B/C comparison uses only the frozen adjudicated eligible set (saved CSV); the new benchmark is System-C-only because A/B have no temporal version selection to compare.
- Citation correctness is a plumbing check (fake answer citing the top chunk), not a generation-quality measurement; no live generation was run.
- Gold relevance is version-level (chunk version_id equals expected version). Deployed chunk Recall@10 equals Recall@5 by construction because only the top-5 evidence ever reaches the prompt; ranking-only Recall@10 is reported separately in temporal_retrieval_ablation.
- Results are not comparable to any external paper benchmark with different questions.
