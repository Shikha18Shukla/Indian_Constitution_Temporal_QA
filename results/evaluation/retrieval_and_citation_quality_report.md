# Retrieval and Citation Quality Review

**Date:** 2026-12-03 (Asia/Kolkata)  
**Scope:** Review of the existing System B static retrieval path, System C temporal selection/index path, API citation resolution and the React citation/temporal display. No prompts, models, benchmark data, frozen index, or System A/B retrieval behavior were changed.

## Retrieval ordering and evidence scope

- **System B** retains the frozen static corpus and hybrid lexical/dense retrieval. Explicit Article identifiers are detected and matching Article passages are prioritized; tests cover Articles 14, 19, 21 and 21A, including suffix disambiguation. It remains static and does not apply date filtering.
- **System C** resolves the requested provision, filters by verification status, half-open legal interval and evidence coverage, then constructs `TemporalArticleIndex` only from eligible records. The temporal filter therefore precedes semantic/lexical search. Direct index construction independently rejects ineligible, out-of-interval, missing-coverage and malformed records.
- Two-date CLI comparisons select/index each date independently and require evidence on both sides before generating a comparison answer. The web interface still accepts one reference date at a time.
- The new temporal-resolution state object distinguishes `not_yet_inserted`, `in_force_verified`, `omitted_or_repealed`, `historical_text_unverified`, `evidence_unavailable`, and `outside_evidence_coverage`. A verified explicit null-text pre-insertion or omission record supplies no passage.

## Citation identity and provenance

System B and C return actual retrieval chunk IDs and source metadata. The API extracts citation IDs from the generated answer and resolves each only against the passage set supplied to generation. Missing IDs receive `evidence: null` and `found_in_retrieved_evidence: false`; no synthetic citation mapping is created. Temporal evidence retains version ID, legal interval, evidence cutoff, and canonical source provenance. Article 21A/45 partial records cannot be selected or exposed by System C.

The React disclosure now shows the returned ID, source document, Article/section, PDF page when available, exact returned passage, and temporal version/interval/coverage. Missing metadata is explicitly labeled. It also explains that an ID-to-passage match establishes run provenance only; it does not independently prove that every generated claim is entailed by that passage.

## What is and is not measured

The existing API and tests verify citation resolution and provenance integrity. They do **not** establish claim-level semantic support. A matched chunk ID is not a legal support judgment. Claim-level evaluation still requires a human-coded claim/evidence assessment or a separately validated method with examples and adjudication. No claim extraction, LLM judge, or semantic-support score was added in this stage.

The current-text candidate retriever remains separate from verified historical retrieval. Its 91/100 target hits in the cited v2 diagnostic are candidate-retrieval measurements only; they are not legal accuracy, gold recall, or historical retrieval performance. The v3 candidate index build is incomplete and no v3 retrieval results are claimed.

## Validation

- Existing explicit-Article System B regression tests remain in the full suite.
- System C state and cutoff tests cover pre-insertion, legal interval and evidence boundaries.
- API tests verify citation-to-prompt passage resolution, temporal metadata preservation, and exclusion of ineligible temporal records.
- Frontend production build runs `tsc -b` and Vite; visual browser interaction could not be established in this environment because localhost socket probes are restricted.

No live API call, benchmark run, index rebuild or frozen experiment modification was made.
