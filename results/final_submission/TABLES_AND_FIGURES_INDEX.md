# Tables and Figures Index

This file indexes all tables and figures referenced in the manuscript, with notes on whether they are implemented, planned, or derived from existing artifacts.

## Tables in the Manuscript

| Table Number | Title | Source / Derivation | Status |
|-------------|-------|---------------------|--------|
| Table 1 | Corpus composition and verified coverage | `corpus_coverage_audit.json`; ConstitutionCatalogique counts | Implemented from audit data |
| Table 2 | Benchmark composition (E01-E24 / D01-D24) | `benchmark.json`; Stage 3 benchmark; 24 questions | Implemented |
| Table 3 | Experimental configurations (A, B, C-baseline, C-structured, C-full) | `run_stage1_dev.py`; `experiment_inventory.json` | Implemented |
| Table 4 | Baseline comparison: answer correctness, temporal validity, citation correctness | Evaluation results Stages 1–3; `final_metrics.json` | Implemented |
| Table 5 | Temporal validity and answer correctness by question | Stage 3 E01-E24 results; `question_level_results.json` | Implemented |
| Table 6 | Citation correctness and unsupported claims | `final_metrics.json`; `error_analysis.json` | Implemented |
| Table 7 | Recall@5 across configurations | Stage 1–3 evaluation; consistent 80% on answerable questions | Implemented |
| Table 8 | Abstention behavior: before/after Fix 1 | `fix1_execution_validation.json`; `final_metrics.json`; 0/3 → 3/3 on E22-E24 | Implemented |
| Table 9 | Error categories and counts | \error_analysis.json\; \TABLE_II_ERROR_COUNTS.json\; \TABLE_II_QUESTION_LEVEL_ANNOTATIONS.csv\; \TABLE_II_ERROR_COUNT_AUDIT.md\ | Implemented; Q033-Q042 primary and E01-E24 supplementary (C-baseline/C-structured/C-full separate); E3 displayed as "Answered but temporally invalid" (source label incorrect_effective_date) |
| Table 10 | Metric definitions and denominators | `metric_reconciliation.json` | Implemented |
## Figures in the Manuscript

| Figure Number | Title | Implementation | Status |
|--------------|-------|----------------|--------|
| Figure 1 | Overall system architecture | `systems/system_c.py` architecture; `reproducibility_audit.json` | Implemented; reflects actual System C architecture |
| Figure 2 | Legal source verification and corpus construction workflow | `corpus_coverage_audit.json`; `source_provenance_audit.json` | Implemented from audit data |
| Figure 3 | Temporal version eligibility and reference-date filtering | `temporal_corpus.py` `select` method; eligibility check logic (`prov == "in_force" and verif == "verified" and at_ref`) | Implemented; reflects actual code |
| Figure 4 | Retrieval-to-generation evidence pipeline | `run_stage1_dev.py` question loop; Retrieval → Eligibility Filter → Generation → Abstention Logic | Implemented; documents actual pipeline flow |
| Figure 5 | Evaluation methodology | `experiment_inventory.json`; all six stages and execution status | Implemented |
| Figure 6 | Error-analysis summary | `error_analysis.json`; error categories documented | Implemented |

## Derived Tables from Artifacts

| Artifact | Tables Derived |
|----------|---------------|
| `corpus_coverage_audit.json` | Table 1 (corpus composition), Table 2 (benchmark composition indirectly) |
| `experiment_inventory.json` | Table 3 (experimental configurations), supports all section references |
| `metric_reconciliation.json` | Table 10 (metric definitions and denominators), supports Section 11 |
| `final_metrics.json` | Tables 4–9 (all experimental results) |
| `question_level_results.json` | Table 5 (temporal validity and answer correctness by question) |
| `claim_evidence_matrix.json` | Supports claim-to-evidence mapping in CLAIM_TO_EVIDENCE_MAP.md |
| `limitations_and_threats.md` | Informs discussion in Section 16 (Limitations and Threats to Validity) |

## Figures Not Yet Implemented as Graphics

The following figures are referenced in the manuscript but have not been rendered as standalone graphics:
- Figure 1: System architecture diagram (described in text; code structure available)
- Figure 2: Corpus construction workflow (data available in audit JSON files)
- Figure 3: Eligibility filtering logic (code available in `temporal_corpus.py`)
- Figure 4: Evidence pipeline (process described in Sections 7–8)
- Figure 5: Evaluation methodology flowchart (available in `experiment_inventory.json`)
- Figure 6: Error summary (categories documented in `error_analysis.json`)

These figures can be generated using the project's Python code and the audit JSON data, but no external diagram-generation tools were used in this writing session.