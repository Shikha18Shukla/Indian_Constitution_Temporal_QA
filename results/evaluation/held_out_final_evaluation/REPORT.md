# Held-out final experiment — report (Q033–Q042, local gemma3:4b)

## Benchmark and gold
Held-out set `benchmark/held_out_article174_questions.json` (SHA-256
`b02f76053afb96ec56477c3097e683eac0b4c3af7ad2de97bb3fdca6cdcfd7a9`):
Q033–Q042, all `suitable_for_evaluation`, all Article 174, reference dates
1950-05-01…2026-05-01, expected versions `174_original_1949` (Q033–Q036) /
`174_first_amendment_s8` (Q037–Q042; Q040–Q042 compare both eras).
Every question has expected answer, key facts, evaluation criteria and
gold evidence snippets. **Missing-evidence note:** gold `chunk_id` is null
for this benchmark (version-level gold), so System B gold chunks were
derived by snippet containment in the static index (3 questions have no
such chunk — see Table II category 2). Gold independence: **not independent**
— expected versions/texts come from the same canonical records System C
retrieves from; questions were authored after system development.
Results therefore measure plumbing + generation on known records, not
legal generalisation.

## Systems and configuration (identical generator)
- Generator (all systems): **gemma3:4b** via local Ollama
  (`127.0.0.1:11434/api/generate`), temperature 0, seed 42, num_predict 512.
  No external/paid API contacted. Embeddings (B/C): local FastEmbed
  BAAI/bge-small-en-v1.5 (cached).
- A: `systems/system_a.run_experiment` — question+date prompt only, no retrieval.
- B: `systems/system_b.run_experiment` — frozen static index
  (`processed/static_rag/index.sqlite3`), top_k=5, 4000-token whole-block
  budget, no date filtering (by design).
- C: `systems/system_c.run_experiment` — Stage-2 verified corpus (36 Article
  + 40 Schedule records), temporal gate before retrieval, integrated
  BM25+dense RRF ranking with exact-provision tier, top_k=5, verified-only
  abstention policy (unused here: all questions require answers).
- Context limits differ by design (A none; B token budget; C chunk count) —
  disclosed; generator/wording/dates identical.

## Execution
Runner: `evaluation/held_out_final_experiment.py` (one Q033/C smoke run first,
79s incl. model load). Full run: **30/30 generations succeeded** (10 per system,
0 failures/abstentions), raw outputs in `system_a/b/c_runs.jsonl` here,
generation summary in `generation_summary.json`. Scorer:
`evaluation/score_held_out_final.py` (rules fixed in its docstring before
scoring; two scorer defects found in self-review — quote-sensitive
prohibition matching and a missed `174(1)` locator — were fixed and the
set re-scored; both defects and fixes are documented in the script history
of this directory's outputs).

## Results
Table I: A temporal 2/10, B 3/10, C 4/10; correctness identical counts;
citations B 4/6, C 23/23, A n/a; recall@5 B 7/7 scorable, C 10/10;
unsupported A 7/10, B 6/10, C 3/10; correct abstention unavailable (0/0).
Table II: see `results/final_submission/HELD_OUT_TABLE_II.md` (multi-label;
unique questions with errors A 10/10, B 8/10, C 6/10).
Machine-readable: `table1.csv`, `table2.csv`, `scored_results.json`.

## Fairness verification (`fairness_audit.json`)
Identical Q033–Q042 in all systems; same model string/settings in every
record; A prompt sample contains no expected-answer text; C selected
exactly the expected era version on every question; B/C retrieved chunk
IDs recorded per run; no duplicate scoring (10 unique IDs per system);
frozen benchmark and saved historical runs hash-identical to the release
audit (`da991b43…`, `fac22af4…`, `689affa9…`, `1fcee55d…`); historical
Gemini held-out comparison preserved untouched (`27227da3…`).

## Deviations / unavailable cells
- Correct abstention: unavailable for all systems (no abstention-required
  held-out questions) — reported as 0/0, never imputed.
- A citation/recall: unavailable by design (no retrieval); A citations 0/0.
- B recall: 3/10 questions unscorable (original-version snippets absent
  from static index) — reported as missing-amendment errors, excluded
  from recall denominators.
- Compare questions Q040–Q042: C by temporal design cannot retrieve the
  original version at post-1951 dates; scored on both-era facts as
  published, penalising C — disclosed, not adjusted.
- Local 4B generator differs from the historical Gemini runs in Table 1 of
  the paper; the two experiments are reported separately, never pooled.

## Reproducibility
```
ollama serve   # or confirm local server on 127.0.0.1:11434; model gemma3:4b already pulled
python evaluation/held_out_final_experiment.py --output-dir results/evaluation/held_out_final_evaluation
python evaluation/score_held_out_final.py
```
Generation is seed-pinned (42) but local-runtime determinism across
hardware/versions is not guaranteed; elapsed times vary (A ≈5–30s,
B ≈69–150s, C ≈33–262s per question on this machine).
