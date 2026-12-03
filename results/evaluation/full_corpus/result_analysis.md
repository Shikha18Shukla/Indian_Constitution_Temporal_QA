# Results analysis — Indian Constitution Temporal QA

## Objective and conditions

The project asks whether temporal, evidence-grounded retrieval can improve date-valid legal answers relative to a base LLM and fixed-corpus Static RAG. A receives the question/date without retrieval; B searches the frozen static index; C filters verified canonical versions by legal interval and evidence cutoff before retrieval. The frozen index snapshot is `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424`.

## Results observed

| Set / metric | System A | System B | System C |
|---|---:|---:|---:|
| Development strict answer accuracy, frozen pre-adjudication, 25 eligible | 16/25 (64.0%) | 15/25 (60.0%) | 9/25 (36.0%) |
| Development adjudicated substantive accuracy, n=24 (Q032 excluded) | 16/24 (66.7%) | 14/24 (58.3%) | 11/24 (45.8%) |
| Development answered-only accuracy | 16/24 (66.7%) | 15/18 (83.3%) | 9/11 (81.8%) |
| Article 174 temporal validity Q021–Q031 | 7/11 (63.6%) | 5/11 (45.5%) | 11/11 (100%) |
| Prospective set strict answer accuracy, 10 questions | 5/10 (50.0%) | 2/10 (20.0%) | 6/10 (60.0%) |

The first two development rows are the frozen pre-adjudication layer; the n=24 row is the authoritative adjudicated overlay (Q032 excluded).

Abstentions are not counted as correct in strict accuracy. Answered-only metrics exclude answer-content refusals. C's ten run-level abstentions on the development set are mostly expected version-evidence gaps (Q001–Q009, plus Q032 cutoff); four additional C answers contain evidence-limitation refusals while wrappers completed. In the prospective run, all 30 wrappers completed, while three C responses declined the two-version comparison due to missing original text in eligible retrieved evidence.

## Interpretation

The Q021–Q031 development subset supports the hypothesis for one verified Article and one transition: C's date-version citations align with the expected Article 174 versions, and temporal validity is higher than A and B on these eleven questions. The Q033–Q042 prospective set shows that the versioned system can ground direct Article 174 answers on both sides of the transition, but also that date filtering to one version cannot by itself answer comparison questions requiring both versions. The small prospective set is neither independent nor blinded. It does not establish performance across other Articles.

## Coverage and limits

The consolidated Contents list contains 504 distinct Article identifier candidates. The body parser yields 493 Article heading candidates; 13 Contents-only identifiers have null text, and two body-only identifiers need review. The current-text inventory contains 2,744 candidates, including Articles, heuristic clauses, Schedules, and Contents placeholders; all remain unverified. The dataset has 2,910 records with status counts 2 verified, 4 partially verified, and 2,904 unverified. Only the two verified Article 174 versions are eligible. The 2026 consolidated PDF is a snapshot, not proof of complete continuous histories. There is no full-Constitution benchmark execution (0 new questions).

Full benchmark Q001–Q032: 25 suitable, 7 pending. Prospective Q033–Q042: 10 executed, but not independent. API usage and token/cost counts are unavailable; recorded latency is wrapper time and is not isolated model latency.

## Reproducibility and figures

Raw runs, manifests, evaluation source files and hashes are listed in `experiment_manifest.json`. Charts in `charts/` are generated from the saved metrics and use the denominators stated in their captions and alt text. No results were invented for unavailable full-corpus experiments.
