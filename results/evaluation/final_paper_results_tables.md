# Paper-ready results tables and text

These tables distinguish the final development run from the prospective held-out set. They do not pool the two. “Accuracy” is manual/rule-assisted answer adjudication against the same benchmark gold/key facts for A, B and C. Abstentions are not correct in strict accuracy. Article 174 temporal validity is a separate primary metric from answer correctness and version-selection accuracy.

## Table 1. Run accounting and benchmark scope

| Evaluation layer | Benchmark records | Eligible/executed | Pending/skipped | A completed | B completed | C completed | C run-level abstentions | Failures |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Development Q001–Q032 | 32 | 25 | 7 (Q012–Q018) | 25 | 25 | 15 | 10 | 0 |
| Prospective held-out Q033–Q042 | 10 | 10 | 0 | 10 | 10 | 10 | 0 | 0 |

Development run: `20261031T073135193342Z-58165fa8`. Held-out run: `20261031T084946583103Z-5efff8b3`. The held-out set is prospective, not fully independent/blinded, because Article 174 and System C were developed and tested before its questions were authored.

## Table 2. Development answer correctness and temporal validity

| Metric | A — Base LLM | B — Static RAG | C — Temporal RAG |
|---|---:|---:|---:|
| Strict substantive correctness, Q001–Q031 eligible subset | 16/24 (66.7%) | 14/24 (58.3%) | 11/24 (45.8%) |
| Incorrect substantive answer | 8/24 (33.3%) | 3/24 (12.5%) | 0/24 (0%); 13/24 answer-content abstentions |
| Answer-content abstentions | 0/24 | 7/24 | 13/24 |
| Answered-only correctness | 16/24 (66.7%) | 14/17 (82.4%) | 11/11 (100%) |
| Temporal validity, Article 174 Q021–Q031 (PRIMARY) | 7/11 (63.6%) | 5/11 (45.5%) | 11/11 (100%) |
| Substantive answer correctness, Q021–Q031 | 4/11 (36.4%) | 3/11 (27.3%) | 11/11 (100%) |
| Expected version selected, Q021–Q031 | Not applicable | Not applicable | 11/11 (100%) |
| Fully supported answer citations, Q021–Q031 | Not applicable | 3/11 (27.3%) | 9/11 (81.8%) |

Q032 is excluded from the 24-question substantive denominator as a distinct evidence-cutoff control. On Q032 alone, C correctly abstained after the Article 174 evidence cutoff (1/1); this is not a substantive answer. The 10 C run-level abstentions in the full 25-question run are Q001–Q009 and Q032. Four additional completed C responses (Q010, Q011, Q019, Q020) are textual refusals and are counted as answer-content abstentions, not API failures.

## Table 3. Prospective held-out Article 174 results

| Metric, Q033–Q042 | A | B | C |
|---|---:|---:|---:|
| Strict answer correctness | 5/10 (50.0%) | 2/10 (20.0%) | 6/10 (60.0%) |
| Answer-content refusals | 1/10 | 5/10 | 3/10 |
| Answered-only correctness | 5/9 (55.6%) | 2/5 (40.0%) | 6/7 (85.7%) |
| C selected expected date-eligible version | Not applicable | Not applicable | 10/10 (100%) |
| Answer-level temporal validity | Not separately adjudicated | Not separately adjudicated | Not separately adjudicated |
| Citation support / retrieval recall@k | Not applicable | Not consistently adjudicated | Not consistently adjudicated |

C's three held-out content refusals are Q040–Q042. These questions require cross-version comparison, but the existing date-filtered temporal retrieval provides the version applicable on the reference date, not both versions. They are completed model responses, not runner-level abstentions. C's Q038 is partial, so strict correct is 6/10 while answered-only correct is 6/7.

## Table 4. Citation and retrieval evidence (development Article 174 subset)

| Evidence measure | System B | System C | Scope and limitation |
|---|---:|---:|---|
| Citation IDs resolving to a passage retrieved in the same run | 18/18 | Citation IDs map to retrieved version evidence for all 11 temporal questions | Resolution does not itself establish support for the cited claim. |
| Fully supported answer citations | 3/11 | 9/11 | Q021–Q031; C has no answer-level citation on Q023/Q025. |
| Partially supported cited answers | 3/11 | 0/11 among cited answers | B: Q022 (original rule absent), Q028 (operation but not effective date), Q031 (rule but not version identity); Q026 support corrected to full for legal content, although its exact quote retains extraction brackets. |
| Complete required evidence among B top-5 | 4/11 | 11/11 expected version passages retrieved | B manual question-level evidence check: Q024–Q027 complete; Q030/Q031 partial; remaining cases missing/insufficient. C retrieval measure is version-specific evidence presence, not conventional static chunk recall. |
| Operative Article 174 text among B top-5 | 5/9 target cases | N/A | Manually defined subset Q021–Q026 and Q029–Q031; not a benchmark-native recall@k metric. |

No comparable held-out claim-support or retrieval recall@k score is reported. No unsupported-claim rate is available because claims were not annotated with a consistent protocol and denominator.

## Table 5. Observed failure categories

| Evaluation layer | Observed category | Count / examples | Interpretation |
|---|---|---|---|
| Development Q021–Q031 | Temporal validity failures | A 4/11; B 6/11 (including no-answer cases); C 0/11 | C selected expected version 11/11; A/B errors include wrong historical state, erroneous rule/date or abstention when evidence was absent. |
| Development Q001–Q031 | Substantive wrong answers | A 8; B 3; C 0 | Distinct from refusals. C's 13 non-answers are not correct substantive answers. |
| Development Q001–Q031 | Answer-content abstentions | A 0; B 7; C 13 | Counts text refusals as well as structured temporal abstentions; statuses must be reported separately. |
| Development Q032 control | Evidence beyond coverage | C 1/1 expected abstention; B gave current text; A refused | Control result, excluded from answer-accuracy denominator. |
| Prospective Q033–Q042 | Strict non-correct | A 5/10; B 8/10; C 4/10 | C includes one partial and three evidence-scope refusals. Small, one-Article prospective set. |
| Prospective Q033–Q042 | Cross-version comparison limitation | C Q040–Q042 abstained | Current one-date temporal retrieval does not assemble both historical states. |

These categories overlap in meaning and are not a mutually exclusive error taxonomy suitable for an overall rate. They are reported only as counts tied to the saved adjudications.

## Publication-ready result text

### Abstract

In the 11-question Article 174 development subset, temporal-validity accuracy was 7/11 (63.6%) for the Base LLM, 5/11 (45.5%) for Static RAG, and 11/11 (100%) for Temporal RAG. Temporal RAG selected the expected Article version in all 11 cases. Its result is a small, single-Article development finding, not evidence of general superiority. On ten prospective—but not independent or blinded—Article 174 questions, strict answer correctness was 5/10 for the Base LLM, 2/10 for Static RAG, and 6/10 for Temporal RAG. Three Temporal RAG responses appropriately declined cross-version comparisons that its date-filtered evidence did not contain. The broader hypothesis remains inconclusive.

### Section III-C — Benchmark

The development benchmark contains 32 questions, of which 25 were eligible and seven remained pending source verification. The eligible questions target six Article identifiers (14, 19, 21, 21A, 45 and 174), but the frozen temporal dataset used in the experiment contained verified historical versions only for Article 174. A separate prospective set contains ten Article 174 questions. Because Article 174 and System C had already been developed and tested, this set is prospective rather than fully independent or blinded.

### Section VI-A — Main comparison

On the adjudicated development set excluding the Q032 evidence-cutoff control, strict answer correctness was 16/24 (66.7%) for A, 14/24 (58.3%) for B, and 11/24 (45.8%) for C; C abstained on 13 of those questions because verified temporal evidence was unavailable or the answer required evidence outside its one-date retrieval. Answered-only results were 16/24, 14/17, and 11/11 respectively. On the primary date-dependent Article 174 subset, temporal validity was 7/11, 5/11 and 11/11. These descriptive results answer different questions: selective abstention lowers strict accuracy, while temporal validity measures whether the applicable legal state was handled correctly. They do not establish a general ranking across constitutional provisions.

### Section VI-B — Article 174 analysis

The verified Article 174 timeline comprises the original version `[1950-01-26, 1951-06-18)` with evidence coverage through 1951-06-17, and the First Amendment replacement `[1951-06-18, null)` with evidence coverage through 2026-05-01. The half-open boundary assigns 17 June to the original wording and 18 June to the replacement. C selected the expected version for all 11 development temporal questions and all ten prospective questions. Correct selection did not solve every task: C declined Q040–Q042 because those questions required both versions, whereas the condition retrieved only the version eligible at the supplied date.

### Section VI-C / Table II — Errors

Observed errors included Base LLM wrong-version/date claims in the development Article 174 subset; Static RAG retrieval of current/substituted text when original wording was requested, plus missing transition-date evidence; and Temporal RAG abstention where the verified corpus did not contain the required Article or comparison-side evidence. On Q032, C abstained because 2026-05-02 fell after the evidence cutoff of 2026-05-01. Structured abstentions, completed textual refusals, and API failures were counted separately; successful runs had no API/runner failures.

### Section VII — Discussion and limitations

The evidence supports a narrow observation: in the Article 174 development subset, version-aware retrieval aligned answers with the date-eligible version more consistently than the two baselines. The experiment is small, the only verified temporal history in the frozen study corpus is one Article with one transition, and the prospective questions were authored after system development. Held-out answer-level temporal validity, citation support and recall@k were not consistently scored; unsupported-claim rate, API token usage and cost were not measured. The experiment therefore cannot establish broad performance across the Constitution or legal QA generally.

### Section IX — Conclusion

The results are supportive of temporal version selection on the bounded Article 174 cases, but inconclusive for the general research hypothesis. Temporal RAG selected the expected version in all tested Article 174 dates, while answer-generation limitations remained, particularly for comparisons requiring multiple historical versions. A confirmatory conclusion requires a genuinely independent set of source-verified multi-Article timelines and predeclared claim-level citation and abstention scoring.
