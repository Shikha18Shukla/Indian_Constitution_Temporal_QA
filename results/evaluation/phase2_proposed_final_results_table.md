# Proposed Final Results Table — Research Paper

**Status:** Proposed; awaiting approval. Derived from saved experiment data only. No new API calls, no index change, no raw-output edit.

**Runs:** Development `20261031T073135193342Z-58165fa8` (25 eligible); prospective held-out `20261031T084946583103Z-5efff8b3` (10 eligible).  
**Scoring:** Adjudicated layer is authoritative; Q032 is a coverage control and is excluded from substantive n=24. Frozen n=25 values are shown separately and should not be mixed with n=24 values.

## Table 1. Primary accuracy and temporal results

| Metric | System A (Base LLM) | System B (Static RAG) | System C (Temporal RAG) |
|---|---:|---:|---:|
| **Development, frozen pre-adjudication, n=25** | 16/25 (64.0%) | 15/25 (60.0%) | 9/25 (36.0%) |
| **Development, adjudicated substantive, n=24 (Q032 excluded)** | 16/24 (66.7%) | 14/24 (58.3%) | 11/24 (45.8%) |
| Development, adjudicated answered-only | 16/24 (66.7%) | 14/17 (82.4%) | 11/11 (100.0%) |
| **Article 174 temporal validity, Q021–Q031** | 7/11 (63.6%) | 5/11 (45.5%) | 11/11 (100.0%) |
| **Article 174 temporal substantive correctness, Q021–Q031** | 4/11 (36.4%) | 3/11 (27.3%) | 11/11 (100.0%) |
| **Held-out, strict, n=10** | 5/10 (50.0%) | 2/10 (20.0%) | 6/10 (60.0%) |
| Held-out, answered-only | 5/9 (55.6%) | 2/5 (40.0%) | 6/7 (85.7%) |
| Held-out, correct/expected abstentions | 0/1 | 5/5 | 3/3 |

Primary paired tests (exact McNemar, two-sided):

| Comparison | Metric | Discordant pairs (b/c) | p |
|---|---|---:|---:|
| A vs C | Development substantive, n=24 | 12 / 7 | 0.359 |
| B vs C | Development substantive, n=24 | 11 / 8 | 0.648 |
| A vs C | Temporal substantive, Q021–Q031 | 0 / 7 | 0.0156 |
| B vs C | Temporal substantive, Q021–Q031 | 0 / 8 | 0.0078 |
| A vs C | Temporal validity, Q021–Q031 | 0 / 4 | 0.125 |
| B vs C | Temporal validity, Q021–Q031 | 0 / 6 | 0.0313 |
| A vs C | Held-out strict, n=10 | 0 / 1 | 1.000 |
| B vs C | Held-out strict, n=10 | 0 / 4 | 0.125 |

## Table 2. Citation, retrieval, and claim diagnostics

| Metric | System A | System B | System C |
|---|---:|---:|---:|
| Citation-bearing development answers | N/A | 18 responses | 9 of 11 substantive answers |
| Citation IDs resolve to retrieved evidence | N/A | 18/18 (100.0%) | 11/11 retrieved version evidence is the expected version; 9/11 answers cite it (proxy) |
| Fully supported citations, development | N/A | 14/18 (77.8%) | 9/11 (81.8%) |
| Fully supported citations, Q021–Q031 | N/A | 3/11 (27.3%); 3/8 among citation-bearing | 9/11 (81.8%) |
| Chunk Recall@5, 14 questions with gold chunk IDs | N/A | 12/14 (85.7%) | Not applicable / NOT RECORDED |
| Evidence-at-5, Q021–Q031, fully sufficient | N/A | 4/11 (36.4%); full or partial 6/11 (54.5%) | Version retrieval 11/11 (100.0%) |
| Held-out retrieval recall / version mapping | N/A | NOT RECORDED | 10/10 version mapping (proxy) |
| Unsupported-claim rate, main runs | NOT RECORDED | NOT RECORDED | NOT RECORDED |
| Unsupported-claim rate, preliminary 13-question pilot | 2/13 (15.4%) | 0/13 (0.0%) | Not measurable (no substantive answers) |
| API/token/cost usage | NOT RECORDED | NOT RECORDED | NOT RECORDED |

## Table 3. Wrapper execution time

| Metric | System A | System B | System C |
|---|---:|---:|---:|
| Development, all 25: mean / median seconds | 5.75 / 4.50 | 6.81 / 6.85 | 3.30 / 4.99 |
| Development, answered only: mean / median | 5.73 / 4.49 (n=24) | 6.87 / 6.81 (n=18) | 5.29 / 5.33 (n=11) |
| Held-out, all 10: mean / median seconds | 4.80 / 4.55 | 6.18 / 6.26 | 5.37 / 5.05 |

Wrapper time includes orchestration and is not isolated model latency. C's development mean is lowered by 10 run-level abstentions that skip generation; use answered-only rows for a fairer comparison.

## Notes for the paper

1. **Use one scoring layer.** The authoritative substantive comparison is adjudicated n=24. The frozen n=25 row is retained for reproducibility; do not average or mix the two.
2. **Q032 is a coverage control.** It tests expected abstention beyond the 2026-05-01 evidence cutoff, not substantive legal correctness. Exclude it from substantive denominators.
3. **Temporal validity is not answer accuracy.** C's 11/11 on Q021–Q031 is version-selection validity; its substantive correctness is also 11/11, but the two metrics are distinct.
4. **Held-out is prospective, not independent.** The Article 174 versions and boundary behavior were developed before Q033–Q042 were authored.
5. **Do not claim general superiority.** The overall n=24 and held-out paired differences are not statistically significant. The temporal-subset results are significant only in unadjusted exact tests; they are fragile under multiplicity correction and small n.
6. **Do not claim Recall@K where it was not recorded.** B's held-out retrieval arrays were not persisted; C's historical evidence is version-based, not static chunk-based.
7. **Do not report token or cost.** No such fields exist in the raw run records.
8. **Refusal counts are not failures.** Development C has 10 run-level abstentions and 4 content refusals; held-out B has 5 scored content refusals; held-out C has 3 appropriate abstentions. These are distinct from API/runner failures, which were zero.

## Suggested caption

> Table X. Development and prospective held-out results for the base LLM (A), static RAG (B), and temporal RAG (C). Development substantive accuracy uses the adjudicated n=24 layer excluding the Q032 coverage control; the frozen n=25 layer is shown separately. Temporal validity and temporal substantive correctness cover Q021–Q031. Held-out results cover Q033–Q042. Intervals and exact McNemar tests are reported in the accompanying evaluation report. "NOT RECORDED" indicates the saved experiment data do not contain the required field; no value was imputed.
