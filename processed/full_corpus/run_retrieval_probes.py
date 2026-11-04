"""Run local retrieval-only diagnostics; this does not generate or score answers."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from systems.current_text_index import DEFAULT_CURRENT_TEXT_INDEX_PATH, _sha256
from systems.static_index import DEFAULT_EMBEDDING_MODEL, FastEmbedEncoder, SQLiteVectorIndex

ROOT = Path(__file__).resolve().parents[2]
PROBES = ROOT / "processed" / "full_corpus" / "diagnostics" / "retrieval_probes.jsonl"
OUT = ROOT / "processed" / "full_corpus" / "diagnostics" / "retrieval_probe_results.jsonl"
MANIFEST = ROOT / "processed" / "full_corpus" / "diagnostics" / "retrieval_probe_run_manifest.json"


def run(probes: list[dict], index: SQLiteVectorIndex, top_k: int = 5) -> list[dict]:
    results = []
    for probe in probes:
        hits = index.search(probe["question"], top_k=top_k)
        hit_ids = [hit.metadata.get("provision_id") for hit in hits]
        targets = probe.get("target_candidate_provision_ids") or [probe["target_candidate_provision_id"]]
        matched = sorted(set(targets) & set(hit_ids))
        results.append({
            **probe, "retrieved_chunk_ids": [hit.metadata.get("chunk_id") for hit in hits],
            "retrieved_provision_ids": hit_ids,
            "target_found_at_k": len(matched) == len(set(targets)),
            "target_candidate_provision_ids": targets,
            "target_retrieved_provision_ids": matched,
            "retrieved_chunk_provenance_complete": [bool(hit.metadata.get("chunk_text")
                and hit.metadata.get("source_document") and hit.metadata.get("page_number")) for hit in hits],
            "retrieved": [{"chunk_id": hit.metadata.get("chunk_id"), "provision_id": hit.metadata.get("provision_id"),
                           "score": hit.score, "source_document": hit.metadata.get("source_document"),
                           "page_number": hit.metadata.get("page_number"),
                           "chunk_text": hit.metadata.get("chunk_text")} for hit in hits],
            "evaluation_note": "Retrieval diagnostic only. Candidate wording and target metadata are unverified; no answer correctness is scored.",
        })
    return results


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probes", type=Path, default=PROBES)
    parser.add_argument("--index", type=Path, default=DEFAULT_CURRENT_TEXT_INDEX_PATH)
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    args = parser.parse_args(argv)
    probes = [json.loads(line) for line in args.probes.read_text(encoding="utf-8").splitlines() if line.strip()]
    metadata_index = SQLiteVectorIndex(args.index, embedder=None)
    if metadata_index.metadata.get("embedding_model") != DEFAULT_EMBEDDING_MODEL:
        raise ValueError("Candidate index embedding model does not match the expected BGE configuration")
    index = SQLiteVectorIndex(args.index, FastEmbedEncoder(metadata_index.metadata["embedding_model"]))
    results = run(probes, index, args.top_k)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in results), encoding="utf-8")
    successes = sum(row["target_found_at_k"] for row in results)
    resolved = sum(all(row["retrieved_chunk_provenance_complete"]) for row in results)
    manifest = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "probe_sha256": _sha256(args.probes), "index_sha256": _sha256(args.index),
        "corpus_snapshot": metadata_index.metadata.get("corpus_snapshot"),
        "embedding_model": metadata_index.metadata.get("embedding_model"),
        "top_k": args.top_k, "probe_count": len(results),
        "target_retrieved_count": successes, "target_retrieval_rate": successes / len(results) if results else None,
        "queries_with_complete_top_k_chunk_provenance": resolved,
        "answer_correctness": "not evaluated; probes derive from unverified extraction candidates",
        "systems_tested": ["System B retrieval component only"],
        "results_file": str(args.output),
    }
    args.manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
