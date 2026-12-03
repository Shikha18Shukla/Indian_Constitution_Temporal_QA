# Temporal engine regression and capability audit

**Date:** 2026-12-03  
**Scope:** Read-only inspection of System C modules, canonical data, and mocked/local retrieval tests. No legal records or system code were changed. No Gemini calls were made.

## Runtime corpus and verified scope

`systems/temporal_corpus.py` loads `processed/canonical/article_versions_verified.json` by default. The dataset has eight records: four verified versions (two each for Articles 85 and 174) and four partially verified Article 21A/45 records. The loader validates the dataset, retains all records for diagnostics, and reports/skips non-verified records for selection. The verified intervals are:

| Article/version | Legal interval | Inclusive evidence cutoff | Runtime result |
|---|---|---|---|
| 85 `85_original_1949` | `[1950-01-26, 1951-06-18)` | 1951-06-17 | Eligible through cutoff. |
| 85 `85_first_amendment_s6` | `[1951-06-18, null)` | 2026-05-01 | Eligible through cutoff; no cessation is inferred. |
| 174 `174_original_1949` | `[1950-01-26, 1951-06-18)` | 1951-06-17 | Eligible through cutoff. |
| 174 `174_first_amendment_s8` | `[1951-06-18, null)` | 2026-05-01 | Eligible through cutoff; no cessation is inferred. |

All four Article 21A/45 pilot records remain `partially_verified`. Evidence coverage cannot promote them above that status.

## Selection, interval and coverage regression

`TemporalCorpus.select_with_exclusions()` requires `verification_status == "verified"`, a valid half-open legal interval containing the requested date, and an inclusive evidence cutoff on or after the date. It distinguishes `legal_interval_mismatch`, `missing_evidence_coverage`, and `beyond_evidence_coverage`. The temporal index independently rejects an unverified record, wrong-date record, missing/invalid coverage, coverage beyond a finite legal end, and coverage that does not include the requested date. Source references are checked before passages are built.

The real-data no-generation smoke check returned:

| Article/date | Selected version | Retrieved chunk | Result |
|---|---|---|---|
| 85, 1951-06-17 | `85_original_1949` | `temporal-88808d3fdff0099d616f7112` | Retrieved. |
| 85, 1951-06-18 | `85_first_amendment_s6` | `temporal-9e82ca481b81712884cdb3c2` | Retrieved. |
| 174, 1951-06-17 | `174_original_1949` | `temporal-b866c870df1726976fa0a678` | Retrieved. |
| 174, 1951-06-18 | `174_first_amendment_s8` | `temporal-52328e6b839e4aae3dd6b302` | Retrieved. |
| 85, 2026-05-02 | None | None | Excluded: `beyond_evidence_coverage`. |
| 174, 2026-05-02 | None | None | Excluded: `beyond_evidence_coverage`. |

This smoke check used the existing local verified dataset and lexical temporal index; it did not run the Gemini generator.

## Capability audit

| Capability | Status | Evidence / limit |
|---|---|---|
| Original and amended version selection | Implemented and tested | Real Articles 85/174 select original on 1951-06-17 and First Amendment version on 1951-06-18. |
| Half-open effective interval boundary | Implemented and tested | Tests reject a record before `effective_from` and on/after finite exclusive `effective_to`; same-day transition is covered. |
| Evidence-coverage boundary | Implemented and tested | Tests allow the inclusive cutoff date and reject the next day; direct temporal index construction repeats the guard. |
| Missing commencement/effective-boundary provenance | Validation gate | Dataset validator requires commencement evidence with a matching date/locator; tests cover empty/mismatched commencement evidence and assent not replacing the effective interval. The engine consumes the validated record; it cannot independently establish legal truth of a supplied source. |
| Multiple amendment transitions | Synthetic fixture support | Generic tests select between two versions of one provision and enforce the shared boundary. No real multiply-amended provision is currently verified. |
| Multi-date comparison | CLI/function implemented, API/UI not exposed | `run_experiment(..., comparison_date=...)` independently selects and retrieves each date and labels each context separately. Mock tests cover success, invalid same dates, and abstention when the second date lacks verified evidence. The FastAPI request/UI accept one `reference_date` only. |
| Article/clause/Schedule routing | Generic plumbing implemented | Explicit Article and provision IDs are parsed. A heading-only `ProvisionResolver` routes natural questions; heading text is not answer evidence. Current verified legal records are Articles only; there are no verified clause or Schedule histories. |
| Unknown/ambiguous provision handling | Fail-closed | Resolver tests and System C tests confirm unresolved/ambiguous requests abstain rather than selecting every record. |
| Evidence scoped to eligible versions | Implemented and tested | Tests ensure ineligible/unrelated records do not reach the temporal index or generator; retrieved citations carry version, legal interval, evidence coverage and source provenance. |
| Claim-level citation support | Not automatically verified | The prompt asks the model to cite retrieved IDs and logs resolve IDs to actual passages. Automated ID resolution does not prove every answer claim is supported by its cited passage; manual claim-to-passage evaluation remains required. |
| Unverified current-text fallback | Explicit opt-in diagnostic only | `--allow-unverified-fallback` is disabled by default and labels the prompt and record as `unverified_current_text`; it must not be reported as temporal legal evidence. |

## Regression test results

All commands used Python 3.10.9. No live generation or benchmark request was issued.

| Suite | Result |
|---|---:|
| `python -m unittest tests.test_system_c -v` | 34/34 passed |
| `python -m unittest tests.test_constitution_wide_temporal -v` | 9/9 passed |
| `python -m unittest tests.test_provision_resolver -v` | 2/2 passed |

The suites cover verified-only selection, original/amended boundary behavior, null open ends, evidence cutoffs, date validation, partial-status exclusion, direct-index bypass resistance, citation scoping, generic provision IDs, multi-date comparison, unsupported-date abstention, and ambiguous-resolution abstention.

## Remaining limitations

1. System C has only four eligible version records across Articles 85 and 174. It does not provide historical coverage for the full Constitution.
2. No real Article with multiple amendment transitions has a fully verified timeline in the active dataset; multiple-transition behavior is tested with synthetic fixtures only.
3. The API/frontend do not expose the CLI's two-date comparison input.
4. A retrieved/cited passage ID is provenance, not proof of claim-level support; citation support must still be adjudicated against each answer claim.
5. Legal verification remains an upstream source-review obligation. Passing schema/date checks cannot certify an incorrect legal transcription or commencement source.

**Conclusion:** The verified-only selector and index enforce legal intervals and evidence cutoffs for current records and generic fixtures. The engine is technically extensible, but Constitution-wide historical support is blocked by missing and unverified legal histories, not by an Article 174-specific retrieval assumption.
