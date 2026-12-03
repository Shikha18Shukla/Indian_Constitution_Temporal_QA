# Final submission checklist

## Research claims
- [x] Describe the work as a limited Article 174 temporal pilot plus a machine-extracted current-text inventory.
- [x] Do not claim full-Constitution historical version coverage.
- [x] Keep answer correctness, temporal validity, citation support, version-selection evidence, and abstentions distinct.
- [x] Identify Q033–Q042 as prospective but not independent/blinded.
- [x] Do not call the Q021–Q031 result a full-Constitution performance result.

## Data and provenance
- [x] Preserve the phase-0 manifest and frozen index snapshot ID `6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424`.
- [x] Keep 2,744 current-text inventory candidates (including 13 null-text Contents placeholders) and 160 amendment events labeled unverified unless separately reviewed.
- [x] Preserve Article 21A/45 partially verified statuses.
- [x] Do not infer validity beyond Article 174 evidence cutoff 2026-05-01.
- [x] Cite source page/section locators for legal claims and note the India Code notification evidence is indexed text-view evidence, not a locally inspected facsimile.

## Evaluation
- [x] State development eligible n=25/system, seven pending excluded.
- [x] State prospective Q033–Q042 n=10/system and execution ID `20261031T084946583103Z-5efff8b3`.
- [x] Label prospective judgments manual and conservative.
- [x] Do not represent unavailable token/cost usage or recall@k as measured.
- [x] Retain raw run files and prior evaluation files unchanged.

## Legal review and finalization
- [ ] Obtain teacher/legal reviewer comments; none are recorded yet.
- [ ] Resolve missing amendment sources and commencement dates before claiming additional versions verified.
- [ ] Verify all citations/quotes against the cited official page images before external publication.
- [x] Final PowerPoint passed Artifact Tool package import with 15 slides; all 15 rendered slides were inspected at presentation size.
- [x] Microsoft PowerPoint is not installed; LibreOffice Impress 25.8.4.2 converted the submitted deck to a 15-page PDF and the rendered pages were inspected. Artifact Tool import/layout validation also passes.

## Final validation
- [x] Python 3.10.9 project suite: 119/119 tests pass; canonical suite: 19/19; full-corpus suite: 11/11 (9 inventory + 2 current-text evaluation). Python 3.11 currently reports 20 teardown PermissionError errors on temporary SQLite files, with no assertion failures.
- [x] Development benchmark (32/25 eligible/7 pending) and prospective benchmark (10/10 eligible) validators pass.
- [x] React production build passes TypeScript and Vite.
- [x] Saved-run evaluation tables reconcile with 30 raw held-out records; 9 charts reviewed against their source metrics.
- [x] PPTX SHA-256 matches its finalization receipt; package contains 15 slides, 15 speaker-note parts and 5 charts; zero package/layout findings.
- [ ] Native Microsoft PowerPoint desktop launch remains unverified because PowerPoint is not installed.

