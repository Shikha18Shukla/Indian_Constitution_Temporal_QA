# Current-text retrieval-only diagnostics

This is an engineering diagnostic over extraction candidates, not an answer-quality benchmark. Every candidate is marked unverified; the probe set contains no gold answer and makes no legal correctness claim.

- Seed: `174`; probes: **100**; snapshot reference date: `2026-05-01`.
- Current-text index snapshot: `2ff6e95ee88a5df03ccc66b513ab43e04ab7c0b28f3629c6a5b630cc454e555f`; index SHA-256: `47503ea3e71605df4abd5e5e6afe7fd1c1948cb167c4b9931d21990dce837974`.
- Embedding: `BAAI/bge-small-en-v1.5`; top-k: 5.
- System B retrieval component found the target provision candidate in the top 5: **89/100 (89.0%)**.
- Queries for which every returned top-k chunk had passage text, source document and PDF page metadata: **100/100**.
- Systems tested: System B retrieval component only. No Gemini generation, System A, or System C call was made for these probes.

| Probe category | Questions | All targets found in top 5 | Rate |
|---|---:|---:|---:|
| clause_hierarchy | 31 | 28 | 90.3% |
| direct_article | 40 | 37 | 92.5% |
| multi_article_comparison | 10 | 9 | 90.0% |
| schedule | 19 | 15 | 78.9% |

## Interpretation limits

- Target IDs come from unverified extraction metadata, not human-reviewed legal labels.
- Questions are generated from extracted headings or text topics and have no gold answer.
- A target hit measures retrieval consistency at k=5. It does not prove complete, visually faithful, legally operative wording or answer correctness.
- Thirteen textless candidates were not probed because there is no passage to retrieve.
- A source-backed 100-question answer-quality evaluation remains blocked until provisions and gold evidence receive visual/legal review.

## Reproduction

```powershell
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' processed/full_corpus/generate_retrieval_probes.py --count 100 --seed 174
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' processed/full_corpus/run_retrieval_probes.py --top-k 5
```

Question set: `retrieval_probes.jsonl`; per-query retrieved passages: `retrieval_probe_results.jsonl`; run manifest: `retrieval_probe_run_manifest.json`.
