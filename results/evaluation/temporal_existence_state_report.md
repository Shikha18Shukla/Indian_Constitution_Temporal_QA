# Temporal existence-state implementation

**Scope:** Generic System C run diagnostics. No canonical dataset, verification status, legal date/text, benchmark, static index, or experiment output was modified.

## State model

System C now appends a `temporal_resolution` object to each run record. It uses six stable state codes:

| State | Meaning / retrieval treatment |
|---|---|
| `not_yet_inserted` | A verified explicit null-text state is legally selected and is followed immediately by a verified insertion record for the same provision. No passage is indexed or sent to generation. |
| `in_force_verified` | A verified in-force record is legally selected, within evidence coverage, and supplies retrieved evidence. |
| `omitted_or_repealed` | A verified omitted state is selected. No text is indexed or sent to generation. |
| `historical_text_unverified` | A partially verified/unverified candidate covers the requested legal date. It remains ineligible and is excluded before indexing. |
| `evidence_unavailable` | No timeline establishes the date, coverage is missing, or a valid state cannot otherwise be established. The explanation expressly avoids concluding that the provision did not exist. |
| `outside_evidence_coverage` | A verified legal interval covers the requested date, but its inclusive evidence cutoff has passed. The record is excluded before indexing. |

The run field also carries a plain-language explanation and the applicable version IDs/evidence chunk IDs. Two-date System C comparisons carry an independently computed `comparison_temporal_resolution` for the second date. Existing `temporal_state`, `abstention_reason`, status, interval and coverage fields remain intact for backward compatibility.

## Backward compatibility and existence safeguard

No new required record field or schema migration was introduced; all 17 canonical records remain unchanged. Older datasets and records therefore continue to load. `not_yet_inserted` is derived only when a verified, explicit `not_in_force` null-text state is adjacent to a verified `inserted` version for the same provision. A missing Article/version record is never taken as proof of non-existence. A standalone `not_in_force` record with no matching insertion evidence is not labelled `not_yet_inserted`.

## Tests

Added `tests/test_temporal_states.py` using the actual verified Article 134A records and synthetic fixtures labelled as non-legal test data. Tests cover:

- Article 134A before insertion (1979-07-31): state is `not_yet_inserted`; no chunks or generation.
- Article 134A on insertion (1979-08-01): state is `in_force_verified`; only its inserted version is retrieved.
- Synthetic omission and synthetic repeal fixture: both return `omitted_or_repealed`; no text is retrieved.
- Partially verified Article 21A: `historical_text_unverified`.
- Missing timeline and missing evidence coverage: `evidence_unavailable`.
- Article 174 on 2026-05-02: `outside_evidence_coverage`.
- Article 85's adjacent versions at the 1951-06-18 boundary: each side receives an independently computed `in_force_verified` state.
- Distinctness of all six public state codes.

Command: `C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe -m unittest tests.test_temporal_states -v`

Result: **10/10 passed**. No Gemini call was made. The full project suite must be rerun after the other workstreams are integrated.

## Limitations

- The canonical schema still uses `provision_status: not_in_force` for a no-text state and does not persist a dedicated legal `existence_status`. The run-time classifier is conservative, but a future schema could represent existence as source-backed record data.
- The schema has no separate `repealed` operation code; the resolution state groups verified omission/repeal. The synthetic repeal fixture uses the existing omitted record shape and does not claim any actual constitutional repeal.
- The API now returns `temporal_resolution` and the React view displays the state code as a readable label with the backend explanation. The frontend still supports one reference date per request; the CLI can log independent state objects for a two-date comparison.
