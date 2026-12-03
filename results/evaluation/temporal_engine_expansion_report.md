# Temporal Engine Review and Bounded Improvements

**Scope:** Generic temporal corpus/index/System C behavior, with attention to the verified Article 134A pre-insertion state. No canonical datasets, schemas, catalogue, benchmark, static index, or run artifacts were changed. No live API calls were made.

## Findings

### State distinctions

The engine already enforces verified-only selection, half-open legal intervals, and inclusive evidence cutoffs before retrieval. It also supports explicit null-text states (`not_in_force`, `omitted`) and refuses to generate when no evidence is retrieved.

The previous abstention diagnostics did not distinguish several materially different cases:

| Evidence condition | Prior handling | Updated handling |
|---|---|---|
| Verified record explicitly describes a not-in-force state | Generic `selected_version_is_not_in_force_or_has_no_text` | `provision_not_in_force`, with `temporal_state: verified_not_in_force_state`; no chunks are indexed or sent to generation |
| Evidence missing or cutoff exceeded | Already distinguished | Preserved as `missing_evidence_coverage` / `beyond_evidence_coverage`; `temporal_state: evidence_unavailable` |
| Candidate interval is applicable but record is partial/unverified | Generic `no_verified_legal_version` | `historical_version_unverified`; still excluded before retrieval |
| No temporal record for the requested provision | Generic `no_verified_legal_version` | `no_temporal_version_record`; this explicitly does **not** claim the provision never existed |
| Verified text was retrieved | Implied by retrieved chunks | `temporal_state: verified_text` |

For Article 134A, the pre-44th record is a verified null-text `not_in_force` state for `[1950-01-26, 1979-08-01)`. Its source locator says the original Constitution has Article 134 followed by Article 135, with no Article 134A in that sequence. System C now abstains with `provision_not_in_force`, records `verified_not_in_force_state`, and sends no Article 134A text to retrieval or generation. On 1979-08-01, the inserted Article 134A version is selected and its text is retrieved.

**Model limitation:** The current record schema has `provision_status` values `in_force`, `not_in_force`, and `omitted`, but no explicit `existence_status`. For Article 134A, the source notes support the historical absence claim, but the engine reports the broader `not_in_force` state. A missing Article/version record cannot safely be interpreted as proof that the provision did not exist; it is reported as `no_temporal_version_record`. Do not label other `not_in_force` records “did not exist” without an explicit, source-backed existence claim. A future schema extension would be required to represent “did not yet exist” separately from “existed but was not in force” across provisions.

### Fail-closed index construction

`TemporalArticleIndex` independently checked verification status, legal interval, evidence cutoff, and coverage provenance, but direct construction did not reject malformed provision-status/text combinations or multiple simultaneously eligible records for the same exact provision. It could also fail with incidental key errors for absent provenance rather than a clear refusal.

The constructor now rejects:

- malformed or non-positive legal intervals and records outside the requested date;
- missing provision identifiers;
- multiple eligible records for the same exact `provision_id` at one date;
- inconsistent `in_force`, `not_in_force`, and `omitted` operation/text states;
- missing source document or locator;
- missing, invalid, inconsistent, or unprovenanced evidence coverage;
- unverified records and reference dates beyond the inclusive cutoff.

This is a defensive check at the retrieval boundary; the canonical validator remains authoritative for complete dataset-level validation.

## Date comparisons and version composition

The existing API already supports a two-date comparison. Each side is selected and indexed independently. The run record now includes `comparison_temporal_state`, so the second date’s gap or evidence state is visible separately. The comparison prompt is only constructed when both sides have retrieved evidence; one-sided evidence cannot be presented as a complete comparison.

The engine selects complete version records by date; it does not apply amendment patches or merge partial clause substitutions into a full provision. Each version must therefore contain the complete operative text for the relevant provision. Renumbering, split/merged provisions, and partial-substitution lineage are not inferred by this engine and need explicit source-backed records/relationships before retrieval can handle them reliably.

## Changes made

- `systems/system_c.py`: more precise abstention reasons and `temporal_state`; side-specific comparison state; a comparison prompt now requires evidence for both dates.
- `systems/temporal_index.py`: direct-construction validation for legal interval, state/text consistency, provenance, and duplicate eligible provision versions.
- `tests/test_system_c.py`: coverage for unknown timelines, unverified historical records, invalid state/provenance, and multiple eligible versions.
- `tests/test_article_134a_temporal_records.py`: asserts the pre-insertion no-text state is not retrieved and is reported distinctly.
- `tests/test_constitution_wide_temporal.py`: asserts comparison-side temporal diagnostics.
- `tests/test_web_api.py`: aligns the API expectation with the clearer unverified-history abstention reason.

## Validation

Using `C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe`:

- Focused temporal/API suites: **66 tests passed**.
- Full project suite: **151 tests passed**.
- No Gemini calls, benchmark execution, index rebuild, or canonical data changes were made.

## Remaining engine/data-model gaps

1. Add a future explicit, provenance-backed existence state if the project must distinguish nonexistence from a provision that exists but is not in force. Until then, keep the engine’s generic `not_in_force` wording.
2. The four high-level evidence states are now distinguishable in run diagnostics, except that specific nonexistence versus other not-in-force situations remains schema-limited as described above.
3. Version records are full-text snapshots; patch composition for partial amendments is not implemented and must not be assumed.
4. Multiple versions of one provision are safely handled when their intervals partition time; simultaneous eligible versions for the same exact provision now fail closed. The engine does not resolve conflicting legal evidence or reconcile overlapping source claims.
5. These changes improve generic safeguards and diagnostics; they do not add historical coverage or make unverified Article records eligible.
