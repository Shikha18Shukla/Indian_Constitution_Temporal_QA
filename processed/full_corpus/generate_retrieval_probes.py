"""Generate seeded retrieval-only probes from extracted (unverified) candidates."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from systems.current_text_index import INVENTORY_PATH, _read_inventory, _sha256

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "processed" / "full_corpus" / "diagnostics" / "retrieval_probes.jsonl"
TOKEN = re.compile(r"[A-Za-z][A-Za-z'-]{2,}")
STOP = {"the", "and", "that", "this", "from", "with", "shall", "such", "which", "where", "under", "into", "thereof", "article", "articles", "clause", "clause", "state", "states"}
TYPE_BUCKETS = {
    "article": {"article"},
    "clause": {"clause", "subclause", "sub_subclause"},
    "schedule": {"schedule", "schedule_entry", "schedule_subentry", "schedule_sub_subentry"},
}


def _topic(row: dict) -> str:
    heading = row.get("title_candidate")
    text = str(heading or row.get("extracted_text") or "")
    tokens = [word for word in TOKEN.findall(text) if word.casefold() not in STOP]
    return " ".join(tokens[:7]) or row.get("provision_id", "constitutional provision")


def generate_probes(rows: list[dict], count: int = 100, seed: int = 174) -> list[dict]:
    candidates = [row for row in rows if row.get("record_type") == "provision"
                  and row.get("source_document") == "raw/constitution/Constitution_of_India_2024.pdf"
                  and isinstance(row.get("extracted_text"), str) and row["extracted_text"].strip()]
    if count < 1 or count > len(candidates):
        raise ValueError(f"count must be between 1 and the number of text-bearing candidates ({len(candidates)})")
    by_bucket = {bucket: [row for row in candidates if row.get("provision_type") in kinds]
                 for bucket, kinds in TYPE_BUCKETS.items()}
    rng = random.Random(seed)
    # Reserve one tenth for explicit multi-Article retrieval probes, then
    # sample Article, clause/subclause and Schedule candidates.
    comparison_count = min(10, count // 10)
    article_count = round((count - comparison_count) * .45)
    clause_count = round((count - comparison_count) * .35)
    schedule_count = count - comparison_count - article_count - clause_count
    article_by_id = {}
    for row in by_bucket["article"]:
        if row.get("provision_id"):
            article_by_id.setdefault(row["provision_id"], row)
    article_rows = list(article_by_id.values())
    if len(article_rows) < comparison_count * 2:
        raise ValueError("Not enough distinct Article candidates for comparison probes")
    rng.shuffle(article_rows)
    pairs = [(article_rows[i], article_rows[i + 1])
             for i in range(0, comparison_count * 2, 2)]
    selected: list[tuple[list[dict], str]] = [([a, b], "multi_article_comparison") for a, b in pairs]
    used = {row["provision_id"] for pair in pairs for row in pair}
    for bucket, desired, category in (
        ("article", article_count, "direct_article"),
        ("clause", clause_count, "clause_hierarchy"),
        ("schedule", schedule_count, "schedule"),
    ):
        unique = {}
        for row in by_bucket[bucket]:
            if row.get("provision_id") and row["provision_id"] not in used:
                unique.setdefault(row["provision_id"], row)
        options = list(unique.values())
        sample = rng.sample(options, min(desired, len(options)))
        selected.extend(([row], category) for row in sample)
        used.update(row.get("provision_id") for row in sample)
    if len(selected) < count:
        remaining = [row for row in candidates if row.get("provision_id") not in used]
        deficit = count - len(selected)
        additions = rng.sample(remaining, min(deficit, len(remaining)))
        if len(additions) < deficit:
            additions.extend(rng.choices(candidates, k=deficit - len(additions)))
        selected.extend(([row], "additional_provision") for row in additions)
    rng.shuffle(selected)
    output = []
    source_hashes = {row.get("source_sha256") for row in candidates}
    if len(source_hashes) != 1:
        raise ValueError("Candidate rows do not share one consolidated Constitution source hash")
    for ordinal, (target_rows, category) in enumerate(selected, start=1):
        row = target_rows[0]
        pid = row["provision_id"]
        kind = row.get("provision_type")
        topic = _topic(row)
        if category == "multi_article_comparison":
            other = target_rows[1]
            question = (f"Compare Article {row['article_number']} ({topic}) with Article "
                        f"{other['article_number']} ({_topic(other)}) by their stated subjects.")
        elif kind == "article":
            question = f"What constitutional rule is stated under the topic {topic}?"
        elif kind.startswith("schedule"):
            schedule = (row.get("schedule_id") or "").replace("schedule:", "")
            question = f"What does the {schedule.title() or 'listed'} Schedule state about {topic}?"
        else:
            question = f"What does the provision discuss about {topic}?"
        pages = row.get("pdf_pages") or []
        payload = {
            "probe_id": f"RP{ordinal:03d}", "question": question,
            "target_candidate_provision_id": pid, "provision_type": kind,
            "target_candidate_provision_ids": [item["provision_id"] for item in target_rows],
            "probe_category": category, "reference_date": "2026-05-01",
            "source_references": [{"source_document": item["source_document"],
                                   "source_pages": item.get("pdf_pages") or [],
                                   "provision_id": item["provision_id"]} for item in target_rows],
            "candidate_text_sha256s": [hashlib.sha256(item["extracted_text"].encode("utf-8")).hexdigest()
                                       for item in target_rows],
            "article_number": row.get("article_number"), "parent_provision_id": row.get("parent_provision_id"),
            "source_document": row["source_document"], "source_pages": pages,
            "candidate_text_sha256": hashlib.sha256(row["extracted_text"].encode("utf-8")).hexdigest(),
            "source_snapshot_sha256": next(iter(source_hashes)),
            "verification_status": "unverified", "probe_type": "retrieval_only_no_gold_answer",
        }
        output.append(payload)
    return output


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--seed", type=int, default=174)
    parser.add_argument("--inventory", type=Path, default=INVENTORY_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args(argv)
    rows = _read_inventory(args.inventory)
    probes = generate_probes(rows, args.count, args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(probe, ensure_ascii=False, sort_keys=True) + "\n" for probe in probes)
    args.output.write_text(text, encoding="utf-8")
    print(json.dumps({"probe_count": len(probes), "seed": args.seed,
                      "inventory_sha256": _sha256(args.inventory),
                      "probe_file": str(args.output), "verification_status": "unverified"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
