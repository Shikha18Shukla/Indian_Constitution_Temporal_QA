# Documentation consistency report

## Documents reviewed and reconciled

- `README.md`
- `DEPLOYMENT.md`
- `systems/README.md`
- `docs/base_paper_methodology_mapping.md`
- `processed/full_corpus/README.md`
- `submission/project_completion_status.md`
- Workstream reports for current text, amendment coverage, temporal engine and this execution plan.
- Canonical pilot, separate verified dataset, Phase 0/source manifests and inventory-v2 reports.

## Consistent project claims

- Systems A, B and C remain the approved three conditions. B retains the frozen fixed-corpus index; C filters verified versions by half-open legal intervals and inclusive evidence cutoff before retrieval.
- Runtime legal-history coverage is four verified records across Articles 85 and 174, plus four partially verified Article 21A/45 records in the eight-record runtime dataset. The six-record pilot remains two verified and four partially verified. Only the four verified 85/174 records are eligible.
- Current-text coverage is separate: 506 Article identifier candidates and 2,744 provision candidates; all current-text candidate records remain unverified. The v2 candidate index is engineering-only and is not used by C.
- Local amendment coverage is incomplete: 18 Act PDFs available of Acts 1–106, of which 14 have text layers and four do not; 88 are missing locally. The 160 operation mappings across 123 Articles are unverified metadata candidates.
- The current-text A/B/C 100-question run is an unscored diagnostic, not a benchmark: A and B each completed 69/100 with 31 rate-limit/empty response failures; C abstained on all 100 for lack of eligible versions. No answer accuracy was adjudicated.
- Existing development, prospective held-out outputs, benchmark gold answers, raw runs and frozen index remain separate and unchanged.

## Documentation updates in this continuation

- `README.md` now distinguishes the original 2,998-chunk candidate index from corrected v2 (3,004 chunks) and reports the v3 retrieval diagnostic as 91/100 with complete top-five provenance, while explicitly labeling it unverified and not answer accuracy.
- `submission/project_completion_status.md` now records the latest Python 3.10.9 project suite (142/142), separate full-corpus tests, canonical/inventory checks, and frontend build. It notes that live visual browser checks were blocked in this execution environment.
- `results/evaluation/current_text_coverage_report.md` was reconciled to corrected inventory/index v2, visual Schedule findings, v3 probe results and the explicit extraction/verification boundary.
- `DEPLOYMENT.md` and `render.yaml` retain the frozen index default and point System C to `article_versions_verified.json`, which includes Article 85 as well as Article 174. The Vercel origin and API key remain owner-supplied deployment settings.

## Remaining documentation/deployment limits

- The actual browser integration walkthrough could not be run because localhost was unreachable from the browser tool. Do not describe UI behavior as visually verified here.
- The owner still must set the exact Vercel origin in Render CORS and enter the Gemini key as a provider secret. No production deployment is evidenced.
- Current-text extraction and retrieval diagnostics do not establish complete, correct current constitutional law. Historical coverage remains limited to two Articles and does not support a Constitution-wide historical-performance claim.
