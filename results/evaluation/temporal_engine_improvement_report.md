# Temporal RAG Engine: Current-State Review and Improvement Findings

**Scope:** Read-only review of the current temporal corpus, selector, index, System C, provision resolver, catalogue, API adapter, tests, and documentation. No code or data was changed for this report.

## Current implementation

System C is not hard-coded to Article 174 at the selector/index layer. `TemporalCorpus` accepts Article records and a generic provision dataset; the generic contract uses IDs such as `article:174/(1)` and `schedule:second/(1)`. The full-corpus candidate dataset can also be loaded for engineering inspection, but its records are deliberately marked `unverified` and have no asserted legal intervals or evidence coverage. The current configured verified dataset contains eight records: two verified versions each for Articles 174 and 85, plus four partially verified Article 21A/45 records. Only the four verified 85/174 records can enter retrieval.

For each requested date, the selector applies the half-open legal interval `[effective_from, effective_to)`, requires `verification_status == "verified"`, and requires a valid inclusive `evidence_coverage.verified_through` cutoff. Missing coverage and dates after the cutoff are excluded. The temporal index independently checks those gates before building passages, carries source/version/coverage metadata into chunk records, and indexes only the eligible in-force text. Current tests cover the interval boundaries, evidence cutoff, partial-status rejection, and that ineligible evidence does not reach generation.

The engine supports explicitly requested Article identifiers (including suffix and hyphenated forms), clauses/subclauses, Schedules, and multiple explicit identifiers. When a question has no explicit identifier, `ProvisionResolver` can route using extracted headings only; unresolved or ambiguous topic matches fail closed. The heading resolver is a routing aid, not answer evidence. For explicit Article requests, the index returns the matched eligible Article passages together so long provisions are not reduced to a single arbitrary chunk.

System C also has a CLI `--comparison-date` option. It independently selects and retrieves evidence for both dates, and the prompt labels each date's evidence separately. It abstains if either date lacks an eligible version/evidence. This is a two-date comparison feature; arbitrary periods or multi-date timelines are not implemented. The FastAPI `CompareRequest` and frontend request types currently accept only one `reference_date`, so this CLI capability is not exposed in the application.

## Evidence and scope status

The canonical `article_versions_verified.json` currently contains the two verified Article 174 records and two verified Article 85 records, with cutoffs respectively through 1951-06-17 and 2026-05-01. This bounds what System C can answer. The other four records remain `partially_verified` and are not usable by the temporal generator. The catalogue lists 2,904 unverified historical-version candidates; these are leads, not reconstructed or verified versions.

The Article 85 evidence is documented in the canonical records, including the visually inspected original Constitution locator (PDF p. 58, printed p. 41), First Amendment Act Section 6 (PDF p. 4), and consolidated-text footnote/wording (PDF p. 71). I did not find a standalone Article 85 verification report under `results/evaluation/`; the record-level notes are the available source-verification summary. Article 174 has separate timeline and evidence-gap reports.

## Findings and remaining engine risks

1. **Verified-only selection works for the current tested records, but coverage is narrow.** The generic schema and selector support other provision IDs technically; they do not supply verified histories for other provisions. System C should continue abstaining for candidates from the extraction inventory until source-backed version records exist.
2. **The current runtime's generic-record loader validates intervals and text/status combinations, but the verified canonical workflow remains primarily Article-oriented.** Future Schedule and clause version records need review of their own source locators, parent-child identity, amendment transitions, and historical evidence before they are treated as eligible. “Generic-compatible” must not be reported as “Constitution-wide historical support.”
3. **Topic routing depends on extracted headings.** Duplicate, broad, or damaged headings can produce ambiguity or a wrong single match if the resolver's confidence heuristic is insufficiently calibrated. Ambiguity is handled conservatively, but a resolved heading match is not itself proof the requested provision is semantically correct. Explicit provision IDs are safer.
4. **Single-date generation cannot establish a cross-version comparison.** Although the CLI offers a separately gated second date, the web API and React UI do not expose that argument. Questions that ask how wording changed across two dates can therefore receive only one date's evidence through the application interface.
5. **An opt-in unverified-current-text fallback exists in the CLI.** It is explicitly labelled in the prompt and run record and is disabled by default, so it is distinct from verified temporal retrieval. It should remain clearly separated in documentation and evaluation; results from this mode must never be described as System C historical answers or mixed with its verified-only condition.
6. **Citation IDs and provenance are traceable in run records, but citation support still needs answer-level evaluation.** Resolving an ID to a retrieved chunk proves provenance linkage, not that the passage supports every answer claim. The existing citation audit correctly treats those questions separately.
7. **No Article 85 standalone report was found.** The canonical record has detailed locators and verification notes, but a compact source-verification report would improve independent review. This is documentation/provenance work, not evidence that the dataset record is currently ineligible.

## Recommended bounded improvements

1. Keep the date/status/coverage selection gate unchanged and require source review before adding further verified records.
2. Add API/UI support for the already implemented two-date CLI mode only if a comparison is required in the demonstration; validate and log each date's selected IDs, intervals, coverage, and evidence separately.
3. Add tests for generic Schedule and clause records covering repeated amendment transitions, parent/child scoping, both sides of every interval boundary, and citation provenance. Keep fixtures synthetic and labeled.
4. Add regression fixtures for ambiguous and near-tied topic headings, including duplicate Schedule headings; unresolved cases should abstain.
5. Clearly separate the opt-in unverified-current-text diagnostic mode from the verified System C evaluation condition, or remove that mode from any user-facing entry point where the distinction could be missed.
6. Maintain separate counters for verified versions, partially verified records, unverified candidates, extraction candidates, and source-backed current-text candidates. Do not use a single “coverage” number for these unlike quantities.

## Limitations of this review

This was a code/data review, not a new legal-source inspection, live Gemini evaluation, benchmark rerun, or full-Article retrieval trial. No claim is made that Article 85 or Article 174 histories establish comprehensive constitutional coverage, or that temporal accuracy generalizes to unverified provisions.
