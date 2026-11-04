"""Freeze a 100-case current-text diagnostic set with extracted source passages.

The set is not legal gold: all source extraction candidates remain unverified.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from systems.current_text_index import _read_inventory, _sha256

DIAGNOSTICS = ROOT / "processed" / "full_corpus" / "diagnostics"
PROBES = DIAGNOSTICS / "retrieval_probes.jsonl"
INVENTORY = ROOT / "processed" / "full_corpus" / "provision_inventory.jsonl"
INDEX_MANIFEST = ROOT / "processed" / "full_corpus" / "current_text_index_manifest.json"
OUTPUT = ROOT / "results" / "evaluation" / "full_corpus" / "current_text_evaluation_v1"


def _jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def build_evaluation_set(probes: list[dict], inventory: list[dict]) -> dict:
    by_hash = {}
    for row in inventory:
        text = row.get("extracted_text")
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest() if isinstance(text, str) and text else None
        if row.get("record_type") == "provision" and digest:
            by_hash.setdefault(digest, []).append(row)

    questions = []
    for ordinal, probe in enumerate(probes, 1):
        hashes = probe.get("candidate_text_sha256s") or [probe.get("candidate_text_sha256")]
        target_ids = probe.get("target_candidate_provision_ids") or [probe.get("target_candidate_provision_id")]
        if len(hashes) != len(target_ids):
            raise ValueError(f"{probe.get('probe_id')}: target IDs and evidence hashes do not align")
        evidence = []
        for target_id, digest in zip(target_ids, hashes):
            rows = [row for row in by_hash.get(digest, []) if row.get("provision_id") == target_id]
            if not rows:
                raise ValueError(f"{probe.get('probe_id')}: source passage not found for {target_id} / {digest}")
            if len(rows) != 1:
                raise ValueError(f"{probe.get('probe_id')}: source passage hash is ambiguous for {target_id}")
            row = rows[0]
            evidence.append({
                "provision_id": target_id,
                "candidate_text_sha256": digest,
                "evidence_text": row["extracted_text"],
                "source_document": row.get("source_document"),
                "source_pdf_pages": row.get("pdf_pages") or [],
                "source_locator": row.get("source_locator"),
                "source_sha256": row.get("source_sha256"),
                "extraction_status": row.get("extraction_status"),
                "verification_status": "unverified",
                "legal_verification_status": row.get("legal_verification_status", "unverified"),
            })
        questions.append({
            "question_id": f"CT{ordinal:03d}",
            "source_probe_id": probe["probe_id"],
            "question": probe["question"],
            "reference_date": probe["reference_date"],
            "question_category": probe["probe_category"],
            "target_provision_ids": target_ids,
            "expected_version_id": "not_applicable_current_snapshot",
            "expected_evidence": evidence,
            "expected_answer": None,
            "answer_correctness_status": "not_adjudicated_source_text_unverified",
            "target_mapping_status": "unverified_extraction_metadata",
            "verification_status": "unverified",
        })
    return {
        "dataset_id": "current_constitution_extraction_diagnostic_v1",
        "dataset_type": "source-passage retrieval and QA diagnostic; not a legal benchmark",
        "source_probe_seed": 174,
        "reference_snapshot_date": "2026-05-01",
        "questions": questions,
    }


def create(output_dir: Path = OUTPUT) -> dict:
    probes = _jsonl(PROBES)
    inventory = _read_inventory(INVENTORY)
    dataset = build_evaluation_set(probes, inventory)
    output_dir.mkdir(parents=True, exist_ok=True)
    dataset_path = output_dir / "questions.json"
    dataset_bytes = (json.dumps(dataset, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    dataset_path.write_bytes(dataset_bytes)
    index_manifest = json.loads(INDEX_MANIFEST.read_text(encoding="utf-8"))
    manifest = {
        "manifest_version": "1.0",
        "dataset_id": dataset["dataset_id"],
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "question_count": len(dataset["questions"]),
        "question_set_sha256": hashlib.sha256(dataset_bytes).hexdigest(),
        "source_probe_path": PROBES.relative_to(ROOT).as_posix(),
        "source_probe_sha256": _sha256(PROBES),
        "inventory_path": INVENTORY.relative_to(ROOT).as_posix(),
        "inventory_sha256": _sha256(INVENTORY),
        "consolidated_constitution_path": "raw/constitution/Constitution_of_India_2024.pdf",
        "consolidated_constitution_sha256": _sha256(ROOT / "raw" / "constitution" / "Constitution_of_India_2024.pdf"),
        "index_path": index_manifest["index_path"],
        "index_sha256": index_manifest["index_sha256"],
        "corpus_snapshot": index_manifest["corpus_snapshot"],
        "embedding_model": index_manifest["embedding_model"],
        "reference_date_policy": "All systems receive the fixed snapshot date 2026-05-01; this is not a legal effective-date finding.",
        "gold_policy": "Source passages are exact inventory text with local PDF locators. All are unverified text-layer candidates; no expected answer is asserted and correctness requires expert adjudication.",
        "systems": ["A", "B", "C"],
        "question_ids": [row["question_id"] for row in dataset["questions"]],
    }
    manifest_path = output_dir / "dataset_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"dataset_path": str(dataset_path), "manifest_path": str(manifest_path), **manifest}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT)
    args = parser.parse_args(argv)
    print(json.dumps(create(args.output_dir), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
