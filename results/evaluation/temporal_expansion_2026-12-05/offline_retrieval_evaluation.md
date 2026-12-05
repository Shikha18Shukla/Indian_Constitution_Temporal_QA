# Offline retrieval evaluation (2026-12-05)

No API call was made. Local embeddings (`BAAI/bge-small-en-v1.5`) query the frozen
Static RAG index; relevance labels are the benchmark's verified gold chunk IDs.

- Scorable questions: **14** of 32
- Unscorable questions: **18** (no verified gold chunk in the index)
- Index SHA-256: `42502e3cc66fa72bd4c288c440098b2a1e617e291a96cf9aad22acd4f2587adb`
- Benchmark SHA-256: `da991b43f616bbe9c48c56f7335ea09c5773d9a60e0fd02e362331202865ee1a`

## Aggregate metrics

| Method | Recall@1 | Recall@5 | Recall@10 | Hit@5 | Article Recall@5 | MRR@10 | nDCG@5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dense cosine | 0.214 | 0.250 | 0.250 | 0.286 | 0.286 | 0.250 | 0.242 |
| BM25 lexical | 0.357 | 0.714 | 0.714 | 0.714 | 0.643 | 0.506 | 0.558 |
| RRF (lexical weight 4) | 0.250 | 0.536 | 0.714 | 0.571 | 0.536 | 0.396 | 0.397 |
| RRF (equal weight) | 0.214 | 0.393 | 0.500 | 0.429 | 0.393 | 0.302 | 0.305 |
| Deployed RRF + Article priority | 0.821 | 0.929 | 1.000 | 0.929 | 1.000 | 0.938 | 0.929 |

## Per-question gold rank

| ID | Gold chunks | Dense | BM25 | RRF weighted | Deployed |
|---|---:|---:|---:|---:|---:|
| Q001 | 1 | 32 | 15 | 9 | 1 |
| Q002 | 3 | 2 | 59 | 35 | 1 |
| Q003 | 1 | 1 | 1 | 1 | 1 |
| Q004 | 1 | 105 | 1 | 2 | 1 |
| Q005 | 1 | 459 | 1 | 4 | 1 |
| Q006 | 1 | 1 | 1 | 1 | 1 |
| Q007 | 1 | 1 | 1 | 1 | 1 |
| Q019 | 2 | 35 | 2 | 1 | 1 |
| Q020 | 2 | 122 | 41 | 39 | 1 |
| Q024 | 1 | 299 | 2 | 3 | 1 |
| Q025 | 1 | 139 | 2 | 5 | 1 |
| Q026 | 1 | 1000 | 15 | 23 | 1 |
| Q027 | 1 | 255 | 3 | 7 | 8 |
| Q031 | 1 | 950 | 4 | 11 | 1 |

## Unscorable questions

| ID | Reason |
|---|---|
| Q008 | no verified gold chunk mapped into the frozen static index |
| Q009 | no verified gold chunk mapped into the frozen static index |
| Q010 | no verified gold chunk mapped into the frozen static index |
| Q011 | no verified gold chunk mapped into the frozen static index |
| Q012 | no verified gold chunk mapped into the frozen static index |
| Q013 | no verified gold chunk mapped into the frozen static index |
| Q014 | no verified gold chunk mapped into the frozen static index |
| Q015 | no verified gold chunk mapped into the frozen static index |
| Q016 | no verified gold chunk mapped into the frozen static index |
| Q017 | no verified gold chunk mapped into the frozen static index |
| Q018 | no verified gold chunk mapped into the frozen static index |
| Q021 | no verified gold chunk mapped into the frozen static index |
| Q022 | no verified gold chunk mapped into the frozen static index |
| Q023 | no verified gold chunk mapped into the frozen static index |
| Q028 | no verified gold chunk mapped into the frozen static index |
| Q029 | no verified gold chunk mapped into the frozen static index |
| Q030 | no verified gold chunk mapped into the frozen static index |
| Q032 | no verified gold chunk mapped into the frozen static index |

## Limitations

- Only questions whose verified gold chunk IDs exist in the frozen static index are scored.
- Gold sets are small and questions are not independently sampled; report descriptive, not inferential, results.
- The static index is not the System C temporal corpus; these results do not measure temporal version selection.
- Article-priority ranking is the deployed System B ordering; the other four methods are pure scoring comparisons.
- No cross-encoder reranker was evaluated because no suitable local reranker is installed and validated.
