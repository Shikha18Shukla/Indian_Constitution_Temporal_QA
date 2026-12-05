"""Held-out A/B/C final experiment with one shared LOCAL generator.

Generator: gemma3:4b via a local Ollama server (127.0.0.1:11434) —
no external/paid API is contacted. Temperature 0, seed 42,
num_predict 512 for every system. A = no retrieval, B = static index
(top_k=5, deployed 4000-token whole-block budget), C = temporal corpus
(verified-only gate, integrated ranking, top_k=5). Identical question
wording/dates/gold files are read-only inputs; outputs go to the dated
held_out_final_evaluation directory. Historical Gemini-era runs are
preserved untouched elsewhere.

Usage:
  python evaluation/held_out_final_experiment.py [--smoke] [--systems A B C]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from systems.generation_settings import GenerationSettings  # noqa: E402
from systems.static_index import FastEmbedEncoder, SQLiteVectorIndex  # noqa: E402
from systems.system_a import run_experiment as run_a  # noqa: E402
from systems.system_b import run_experiment as run_b  # noqa: E402
from systems.system_c import run_experiment as run_c  # noqa: E402
from systems.temporal_corpus import load_temporal_corpus  # noqa: E402

MODEL = "gemma3:4b"
SETTINGS = GenerationSettings(
    model_name="gemma3:4b (ollama local, temp0 seed42)",
    temperature=0.0, max_output_tokens=512,
    request_timeout_seconds=300, max_retries=0, retry_backoff_seconds=0.0,
)


def ollama_generate(prompt, settings, api_key):
    payload = json.dumps({
        "model": MODEL, "prompt": prompt, "stream": False,
        "options": {"temperature": 0.0, "seed": 42, "num_predict": 512},
    }).encode("utf-8")
    req = urllib.request.Request(
        "http://127.0.0.1:11434/api/generate", data=payload,
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    text = data.get("response") or ""
    if not text.strip():
        raise RuntimeError(f"Ollama returned empty response: {str(data)[:300]}")
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="one question (Q033), System C only")
    parser.add_argument("--systems", nargs="+", default=["A", "B", "C"], choices=["A", "B", "C"])
    parser.add_argument("--output-dir", type=Path,
                        default=ROOT / "results" / "evaluation" / "held_out_final_evaluation")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    data = json.loads((ROOT / "benchmark" / "held_out_article174_questions.json").read_text(encoding="utf-8"))
    questions = data["questions"]
    if args.smoke:
        questions = [q for q in questions if q["question_id"] == "Q033"]
        args.systems = ["C"]
    encoder = FastEmbedEncoder()
    static_index = SQLiteVectorIndex(ROOT / "processed" / "static_rag" / "index.sqlite3", encoder)
    corpus = load_temporal_corpus()
    summary = {"model": MODEL, "settings": vars(SETTINGS), "runs": []}
    for system in args.systems:
        out = args.output_dir / f"system_{system.lower()}_runs.jsonl"
        if out.exists():
            out.unlink()
        for q in questions:
            started = time.time()
            common = dict(question_id=q["question_id"], question=q["question"],
                          reference_date=q["reference_date"], settings=SETTINGS,
                          api_key="local-ollama", generate=ollama_generate, output_path=out)
            if system == "A":
                record = run_a(**common)
            elif system == "B":
                record = run_b(index=static_index, top_k=5, **common)
            else:
                record = run_c(corpus=corpus, embedder=encoder, top_k=5, **common)
            summary["runs"].append({
                "system": system, "question_id": q["question_id"],
                "run_status": record.get("run_status"),
                "elapsed_seconds": round(time.time() - started, 2)})
            print(system, q["question_id"], record.get("run_status"),
                  str(record.get("raw_answer"))[:80].replace("\n", " "), flush=True)
    (args.output_dir / "generation_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary["runs"], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
