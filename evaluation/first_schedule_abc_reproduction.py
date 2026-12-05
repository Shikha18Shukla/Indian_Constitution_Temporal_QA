"""Reproduce saved A/B/C adjudicated outcomes (read-only over frozen runs).

Reads results/evaluation/adjudicated_per_question_scores.csv and the three
saved run logs purely for hashing/counts. Never writes to frozen inputs.
Outputs a summary JSON+Markdown to the chosen output directory.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SCORES = ROOT / "results" / "evaluation" / "adjudicated_per_question_scores.csv"
RUNS = {
    "system_a": ROOT / "results" / "system_a" / "runs.jsonl",
    "system_b": ROOT / "results" / "system_b" / "runs.jsonl",
    "system_c": ROOT / "results" / "system_c" / "runs.jsonl",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path,
                        default=ROOT / "results" / "evaluation" / "first_schedule_2026-12-05")
    args = parser.parse_args()
    rows = list(csv.DictReader(DEFAULT_SCORES.open(encoding="utf-8-sig")))
    systems = {}
    for system in ("system_a", "system_b", "system_c"):
        sub = [r for r in rows if r["system"] == system]
        systems[system] = {
            "rows": len(sub),
            "temporal_validity_primary": dict(Counter(r.get("temporal_validity_primary") for r in sub)),
            "substantive_correctness_adjudicated": dict(Counter(
                r.get("substantive_correctness_adjudicated") for r in sub)),
            "run_status": dict(Counter(r.get("run_status") for r in sub)),
        }
    temporal_ids = {f"Q{i:03d}" for i in range(21, 32)}
    temporal = {}
    for system in ("system_a", "system_b", "system_c"):
        sub = [r for r in rows if r["system"] == system and r["question_id"] in temporal_ids]
        temporal[system] = {
            "n": len(sub),
            "pass": sum(r.get("temporal_validity_primary") == "pass" for r in sub),
            "correct": sum(r.get("substantive_correctness_adjudicated") == "correct" for r in sub),
        }
    run_hashes = {}
    for system, path in RUNS.items():
        lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        run_hashes[system] = {"path": str(path.relative_to(ROOT)), "sha256": sha256(path),
                              "nonempty_lines": len(lines)}
    report = {
        "report_type": "reproduction of saved adjudicated A/B/C outcomes (read-only)",
        "scores_csv": {"path": str(DEFAULT_SCORES.relative_to(ROOT)), "sha256": sha256(DEFAULT_SCORES),
                       "rows": len(rows)},
        "saved_runs": run_hashes,
        "systems_all_questions": systems,
        "article174_temporal_subset_q021_q031": temporal,
        "note": (
            "Frozen saved runs and the adjudicated CSV were not modified. System C failure "
            "classification per question is in system_c_routing_audit.json (same output directory)."
        ),
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "abc_reproduction.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = ["# Saved A/B/C adjudicated reproduction (read-only)", "",
             f"- Scores CSV rows: {len(rows)} (`{report['scores_csv']['sha256']}`)", ""]
    for system, path in RUNS.items():
        info = run_hashes[system]
        lines.append(f"- {system}: {info['nonempty_lines']} saved run lines, SHA-256 `{info['sha256']}`")
    lines += ["", "## All adjudicated rows per system", "",
              "| System | Rows | Temporal validity | Substantive correctness | Run status |",
              "|---|---:|---|---|---|"]
    for system in ("system_a", "system_b", "system_c"):
        s = systems[system]
        lines.append(f"| {system} | {s['rows']} | {s['temporal_validity_primary']} | "
                     f"{s['substantive_correctness_adjudicated']} | {s['run_status']} |")
    lines += ["", "## Article 174 temporal subset (Q021-Q031)", "",
              "| System | n | Pass | Correct |", "|---|---:|---:|---:|"]
    for system in ("system_a", "system_b", "system_c"):
        t = temporal[system]
        lines.append(f"| {system} | {t['n']} | {t['pass']} | {t['correct']} |")
    lines += ["", report["note"], ""]
    (args.output_dir / "abc_reproduction.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
