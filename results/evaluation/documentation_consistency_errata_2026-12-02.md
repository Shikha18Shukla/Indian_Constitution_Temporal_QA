# Documentation consistency errata — 2026-12-02

**Scope:** Documentation, manifest-status, and provenance-metadata corrections only. No raw run JSONL, benchmark question, canonical record, frozen index, per-question score CSV, or metrics JSON was edited. No experiment was rerun and no API call was made.

## Authoritative values used

- Frozen original development scores, n=25: A 16/25 (64.0%), B 15/25 (60.0%), C 9/25 (36.0%).
- Adjudicated substantive scores, n=24 after excluding Q032: A 16/24 (66.7%), B 14/24 (58.3%), C 11/24 (45.8%).
- Article 174 Q021–Q031 temporal validity: A 7/11, B 5/11, C 11/11. Substantive correctness: A 4/11, B 3/11, C 11/11.
- Held-out B content refusals: five scored `content_refusal=True` rows (Q033, Q035, Q036, Q040, Q042). Q041 is refusal-like but scored `partial`; Q034 is scored `incorrect_wrong_version`. The earlier “7” counted refusal-like language rather than the scored flag.
- Python 3.10.9 tests: 119 project, 19 canonical, 11 full-corpus (9 inventory + 2 current-text evaluation). Historical 83/95/102 values are retained as historical where they appear.

## Files changed

| File | Pre-edit SHA-256 | Post-edit SHA-256 |
|---|---|---|
| `README.md` | `3c0a342e574cd3c2742b3ad2e59903296753411370118023875ba9c484f4d604` | `be70b8916f26bf697b8e6847b6ee2e33da2ac73aed6adf28a4b6a510c9605b82` |
| `submission/project_completion_status.md` | `cde67006f1660f47ee6283383cb0e21f41a0a309f9527c7ccebb1a16f13791d6` | `daf6214c2abbbbd9e57670e425842b01a9693fdfc862594c0b04839d57bc3fd6` |
| `submission/final_submission_checklist.md` | `92beb106a70d48be2c1436082d8c5e9ab4ac0e6d0101a9f74c725f4a3628e03f` | `89e902e5cc3a3d3804ab56bdd56fc583391749de3d64855305dfaf8804fdc4be` |
| `submission/presentation_speaker_notes.md` | `1625fc4926cc455c2659954c9eea8b6c1d6d5023f3819797f3831584d8bf19fd` | `446144ed25b08946c9dec4ba1b72d7969e01ce9a77789541c8617706fa83ced8` |
| `results/evaluation/full_corpus/final_result_report.md` | `e21279b0e2e3aef6886090c3b23b2d0af2f6270d80e2fcf52b5d0be76df8b22e` | `3c00f272f6b4d80ac92cc9537f1a3b8e70a60b71c229909dd480ee932aaf677c` |
| `results/evaluation/full_corpus/error_analysis.md` | `e067887c24029bf35f81782322811aae2834006105c6f493a96106279a3ee5a3` | `164ba2ebc8c256b3d0b7012cabd5d764807d69d33b0fac3ff2438a7a47f8d9aa` |
| `results/evaluation/full_corpus/result_analysis.md` | `78c533642b4faa6fc11afd1062b9f219c652ad26e1915ea6c008ebc0bbc0bad9` | `486b484bcd3ab5900f5d1208417bc31542362287ade62ea54856bffd25172684` |
| `results/evaluation/final_live_evaluation.md` | `00bc7466a1ef22bd3bd59ff8ee4d2a2af87cb28d3341df9e49e4876ae3f64e91` | `7e22193f1f7c1695bcd673fe9a6704488a3767581228d58ca0e3fcd0781e0f2c` |
| `results/evaluation/final_failure_analysis.md` | `f3764404745bb10e8f0f8c73599a6cc8b19fd00bb016facfb7f89fd86bb4da5c` | `958e07be7d04ecbe1e14e024848b8edeefca2f3fde19eba424a0fed391171cc8` |
| `results/evaluation/scoring_methodology_note.md` | `2eef3519c9c603a3f69af517a447a355dbf60e923a7dcc96b638aa9be5e5a9ef` | `5f996253d39a56f2c872050013804841244395de36026ba0108f1d136dd45c04` |
| `results/evaluation/citation_provenance_audit.md` | `6c7d6c011d05d5eae7ded4bec97fabab0abdb58ca9d6f018df874a909fd10cdc` | `c37b1376f6a087301fab9c4346055573f06bf1a82a7d9a467c49871e77a1c6f9` |
| `results/evaluation/article_174_timeline_verification.md` | `d45d1207f5b806d451dff4465a44379646d106f7d17f93ddfeaf96c11bbf1b86` | `a8984e5dd68cdcf4e8880c7ec2e98650e9105f29657a609f1b1a21917fcfd8f5` |
| `results/evaluation/final_experiment_manifest.md` | `fe6fdead5df67692a5e527bbdbe91237feb95a60496414492063097b04934875` | `0a231c6fba81a619dc327d317353a8d22c617d53d1693edf47090f83d92f6d6b` |
| `results/evaluation/final_experiment_manifest.json` | `9e3293a7cb5b3fe99a85bacf19a52bf3d210812b617a03596dab61dbbd598b7c` | `19f72a378de459fbfcfe2caa4a91bc22986fd84213f57ec52307104f45fad638` |
| `results/evaluation/teacher_demonstration_report.md` | `a884387742393745d5a7c01cdadc53d08f1bbed0c784de219d6cb0024667dc78` | `414f0567cfd33338f5335d0bf40d8879dac42cec04f29877b83719aae5646d84` |
| `results/evaluation/updated_research_conclusion.md` | `3fc3b86d99a78fbb558223753a2f81469fa8588caecd55b9f7e536b1fdbfcbbe` | `3a9641d948ba2211ea7703adeb329d604194d67a7b3f253b4cc85e590238dc3c` |
| `results/evaluation/full_corpus/experiment_manifest.json` | `ada7f489900861c7e81af49956ee9d257bed7588bd93e55ef46af55120faec95` | `71639b58db0e572f9fc5613802b883cd6c8b7fc90f786138b96a0aeb4ab21238` |

## Provenance handling

- `processed/full_corpus/phase0_reproducibility_manifest.json` was **not** modified. It remains the pre-edit snapshot; its hashes for the documentation files above intentionally refer to the earlier bytes. Apply this errata when verifying current documentation.
- `results/evaluation/full_corpus/experiment_manifest.json` keeps every raw-run, benchmark, canonical, and metric hash unchanged. The edited teacher-report entry has a refreshed `sha256` plus `historical_sha256`, and a `documentation_errata_note` explains the refresh.
- `submission/Temporal_RAG_Result_Analysis.pptx` was not edited. Slide 9 remains the frozen pre-adjudication layer; the edited speaker notes now state that explicitly. Patching the slide itself would invalidate its finalization receipt and is deferred.
- `results/evaluation/held_out_article174_comparison.csv` was not renamed or deleted. README now identifies it as failed-run output and points to the successful held-out per-question scores. Renaming/removal is deferred.
