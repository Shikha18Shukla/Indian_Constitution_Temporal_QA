# Live application smoke test

- Comparison ID: `53095d7b-5c34-44dd-80a6-d96b5d89dd35`
- Question: For Article 174, how long can a State Legislature go without being called into a new session?
- Reference date: `2026-05-01`
- Scope: one non-benchmark live question, same wording/date to A/B/C.
- Model: `gemini-3.5-flash-lite`.
- System B used the separate unverified candidate index snapshot `2ff6e95ee88a5df03ccc66b513ab43e04ab7c0b28f3629c6a5b630cc454e555f`; the frozen research index was not used or changed.

| System | Status | Elapsed | Retrieved evidence | Temporal selection |
|---|---:|---:|---:|---|
| A | completed | 3.636s | 0 | — |
| B | completed | 2.353s | 5 | — |
| C | completed | 1.969s | 1 | 174_first_amendment_s8 |

This is an application smoke check, not a scored evaluation. No answer correctness claim is made. System B evidence came from unverified current-text extraction candidates; System C used the verified Article 174 version within its evidence cutoff. SDK token-usage values were not available.

Raw JSONL files are isolated in this directory. The manifest records hashes and does not include secrets.

Generation settings were identical across A/B/C: 1,024 output tokens, 45-second per-attempt timeout, up to 2 transient retries, 1.0-second retry backoff. The configured temperature is 0.0, but the existing Gemini 3.5 Flash Lite compatibility behavior does not send temperature.
