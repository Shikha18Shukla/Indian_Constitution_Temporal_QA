# Final Author Checklist

**Release:** final_integrated_release
**Date:** 2026-12-06

## Before supervisor review

- [ ] Confirm author names, affiliations and contact details on the title page.
- [ ] Confirm the target venue or submission format (research report / conference / journal).
- [ ] Confirm the three pending reference items (LEXTREME; Ross et al. 2024; project self-citation). See `FINAL_REFERENCES_AUDIT.md`.
- [ ] Confirm that the project's earlier manuscript, DOCX and PDF are treated as superseded and are not submitted.
- [ ] Confirm whether Appendix B (claim-to-evidence summary) stays in the paper or moves to supplementary material.
- [ ] Confirm whether the held-out limitations statement (prospective, not blinded, gold circularity) is acceptable to the supervisor as written.

## Items already resolved (no action needed)

- [x] Table I values re-verified from `scored_results.json` (all candidate figures confirmed; A values added; B citation 4/6 added).
- [x] Table II counts reproduced from the annotation CSV with 32 passing checks.
- [x] E6 composition (7 = 2 incorrect + 5 missing) documented and validated.
- [x] E4/B reported as 0/7 with three NR cases, not 0/10.
- [x] C-baseline, C-structured and C-full kept separate in the diagnostic table.
- [x] 75 vs 72 discrepancy explained (three distinct benchmark populations; the 75-row CSV is a different question set).
- [x] E3/temporal-validity identity disclosed (E3 = answered and not temporally valid).
- [x] Two misattributed references corrected (LegalBench; SummEval).
- [x] Fix 1 described as code-verified only.
- [x] Constitution-wide coverage claim absent; corpus scope figures defined.
- [x] Markdown, DOCX and PDF generated from one source and checked for agreement.

## Items for the supervisor

- [ ] Discuss whether n = 10 on one article is sufficient for the intended contribution, or whether the paper should be framed primarily as a system-and-audit study.
- [ ] Discuss whether the E01-E24 diagnostic belongs in the main paper or an appendix.
- [ ] Discuss whether the unresolved end-to-end Fix 1 execution should be completed before submission.

## Release notes

The release directory `results/final_submission/final_integrated_release/` contains the final Markdown, DOCX and PDF plus the evidence, claim, reference and author audits and the release manifest. Original benchmark files, evaluation outputs, manuscript, DOCX and PDF in other directories were not modified.
