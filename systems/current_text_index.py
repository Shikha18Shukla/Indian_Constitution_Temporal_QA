"""Build an expanded, provenance-rich index from current-text extraction candidates.

This is intentionally separate from the frozen System B index. Inventory rows
remain marked unverified and are never admitted to System C by this module.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys

from systems.static_corpus import _split_spans
from systems.static_index import (
    DEFAULT_EMBEDDING_MODEL,
    DEFAULT_FASTEMBED_CACHE_PATH,
    FastEmbedEncoder,
    SQLiteVectorIndex,
    build_index,
)


ROOT = Path(__file__).resolve().parents[1]
INVENTORY_PATH = ROOT / "processed" / "full_corpus" / "provision_inventory.jsonl"
DEFAULT_CURRENT_TEXT_INDEX_PATH = ROOT / "processed" / "full_corpus" / "current_text_candidates.sqlite3"
MANIFEST_PATH = ROOT / "processed" / "full_corpus" / "current_text_index_manifest.json"
CURRENT_CONSTITUTION = "raw/constitution/Constitution_of_India_2024.pdf"
SNAPSHOT_AS_OF = "2026-05-01"
CHUNK_SIZE = 1800
CHUNK_OVERLAP = 200
PROVISION_TYPES = {
    "article", "clause", "subclause", "sub_subclause", "schedule",
    "schedule_entry", "schedule_subentry", "schedule_sub_subentry",
}


@dataclass(frozen=True)
class CurrentTextChunk:
    chunk_id: str
    chunk_text: str
    chunk_metadata: dict

    def metadata(self) -> dict:
        return {**self.chunk_metadata, "chunk_id": self.chunk_id, "chunk_text": self.chunk_text}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _label_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(path.resolve())


def _read_inventory(path: Path) -> list[dict]:
    records = []
    with path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid inventory JSON at line {line_number}: {exc}") from exc
            if isinstance(row, dict):
                records.append(row)
    return records


class _ProgressEmbedder:
    """Report completed batches without changing the embedding algorithm."""

    def __init__(self, inner, total: int, batch_size: int):
        self.inner = inner
        self.total = total
        self.batch_size = batch_size
        self.completed = 0

    def embed_documents(self, texts: list[str]):
        vectors = self.inner.embed_documents(texts)
        self.completed += len(texts)
        print(f"Embedded {self.completed}/{self.total} current-text candidate chunks", file=sys.stderr, flush=True)
        return vectors

    def embed_query(self, text: str):
        return self.inner.embed_query(text)


def prepare_current_text_chunks(
    rows: list[dict],
    inventory_sha256: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> tuple[list[CurrentTextChunk], dict]:
    """Turn current Constitution rows into traceable chunks without legal promotion."""
    if chunk_size < 200 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size >= 200 and 0 <= overlap < chunk_size")
    current_rows = [
        row for row in rows
        if row.get("record_type") == "provision"
        and row.get("source_document") == CURRENT_CONSTITUTION
        and row.get("provision_type") in PROVISION_TYPES
    ]
    source_hashes = {row.get("source_sha256") for row in current_rows if row.get("source_sha256")}
    if len(source_hashes) != 1:
        raise ValueError("Current Constitution candidate rows must share one source SHA-256")
    source_hash = next(iter(source_hashes))
    if any(row.get("legal_verification_status") != "unverified" for row in current_rows):
        raise ValueError("Current-text candidate builder refuses rows not labelled unverified")

    id_counts = Counter(row.get("provision_id") for row in current_rows)
    id_occurrences: defaultdict[str, int] = defaultdict(int)
    chunks: list[CurrentTextChunk] = []
    included_rows = 0
    empty_text_rows = []
    replacement_character_rows = 0

    for row_ordinal, row in enumerate(current_rows, start=1):
        provision_id = row.get("provision_id")
        text = row.get("extracted_text")
        if not isinstance(text, str) or not text.strip():
            empty_text_rows.append({
                "provision_id": provision_id,
                "extraction_status": row.get("extraction_status"),
                "source_locator": row.get("source_locator"),
            })
            continue
        included_rows += 1
        id_occurrences[str(provision_id)] += 1
        occurrence = id_occurrences[str(provision_id)]
        contains_replacement = "\ufffd" in text
        replacement_character_rows += int(contains_replacement)
        page_numbers = row.get("pdf_pages") or []
        if not page_numbers:
            raise ValueError(f"Candidate {provision_id} lacks a source PDF page locator")
        source_locator = row.get("source_locator") or "PDF page locator not available"
        if len(page_numbers) > 1:
            source_locator = "PDF pages " + ", ".join(str(page) for page in page_numbers)
        text_sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
        candidate_identity = "\0".join((
            inventory_sha256, str(row_ordinal), str(provision_id), text_sha,
        ))
        candidate_id = "candidate-" + hashlib.sha256(candidate_identity.encode("utf-8")).hexdigest()[:24]
        spans = _split_spans(text, chunk_size, overlap)
        for chunk_number, (start, end) in enumerate(spans, start=1):
            passage = text[start:end]
            chunk_id_source = "\0".join((candidate_id, str(start), str(end), passage))
            chunk_id = "fulltext-" + hashlib.sha256(chunk_id_source.encode("utf-8")).hexdigest()[:24]
            metadata = {
                "document_id": "constitution-current-2026-05-01-candidates",
                "source_document": row["source_document"],
                "source_type": "constitution_current_text_candidate",
                "source_sha256": source_hash,
                "source_page_sha256": None,
                "page_number": page_numbers[0],
                "source_pdf_pages": page_numbers,
                "source_locator": source_locator,
                "article_number": row.get("article_number"),
                "section_or_heading": row.get("title_candidate") or row.get("clause_label"),
                "provision_id": provision_id,
                "provision_type": row.get("provision_type"),
                "parent_provision_id": row.get("parent_provision_id"),
                "clause_label": row.get("clause_label"),
                "schedule_id": row.get("schedule_id"),
                "title_candidate": row.get("title_candidate"),
                "candidate_record_id": candidate_id,
                "candidate_record_ordinal": row_ordinal,
                "candidate_occurrence_for_provision_id": occurrence,
                "duplicate_provision_id_count": id_counts.get(provision_id, 1),
                "candidate_chunk_number": chunk_number,
                "candidate_chunk_count": len(spans),
                "candidate_text_sha256": text_sha,
                "text_integrity": "replacement_character_present" if contains_replacement else "not_visually_verified",
                "extraction_status": row.get("extraction_status"),
                "verification_status": "unverified",
                "legal_verification_status": "unverified",
                "verification_note": row.get("verification_note"),
                "snapshot_as_of": SNAPSHOT_AS_OF,
                "corpus_snapshot": None,
                "chunk_start_character": start,
                "chunk_end_character": end,
                "chunk_text": passage,
            }
            chunks.append(CurrentTextChunk(chunk_id, passage, metadata))

    counts_by_type = Counter(row.get("provision_type") for row in current_rows)
    report = {
        "current_provision_candidates": len(current_rows),
        "text_bearing_provision_candidates": included_rows,
        "candidate_rows_without_text": len(empty_text_rows),
        "candidate_rows_with_replacement_character": replacement_character_rows,
        "provision_ids": len(id_counts),
        "duplicate_provision_ids": sum(1 for count in id_counts.values() if count > 1),
        "duplicate_provision_id_extra_rows": sum(count - 1 for count in id_counts.values() if count > 1),
        "records_by_provision_type": dict(counts_by_type),
        "chunk_count": len(chunks),
        "excluded_textless_candidates": empty_text_rows,
        "legal_verification_status": "unverified",
        "legal_status_note": "Candidate text extracted from the consolidated PDF text layer; headings, glyph fidelity, hierarchy, and operative status have not received full visual/legal review. Do not treat this index as a verified legal corpus or historical source.",
    }
    return chunks, report


def build_current_text_index(
    index_path: Path = DEFAULT_CURRENT_TEXT_INDEX_PATH,
    inventory_path: Path = INVENTORY_PATH,
    manifest_path: Path = MANIFEST_PATH,
    embedder=None,
    embedding_model: str = DEFAULT_EMBEDDING_MODEL,
    batch_size: int = 32,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> dict:
    """Build a separate BGE/SQLite candidate index; never overwrite Static RAG."""
    index_path = Path(index_path).resolve()
    frozen_path = (ROOT / "processed" / "static_rag" / "index.sqlite3").resolve()
    if index_path == frozen_path:
        raise ValueError("Refusing to overwrite the frozen Static RAG index")
    inventory_path = Path(inventory_path).resolve()
    if not inventory_path.is_file():
        raise FileNotFoundError(f"Current-text inventory not found: {inventory_path}")
    rows = _read_inventory(inventory_path)
    inventory_hash = _sha256(inventory_path)
    source_hash = next((row.get("source_sha256") for row in rows
                        if row.get("source_document") == CURRENT_CONSTITUTION and row.get("source_sha256")), None)
    if not source_hash:
        raise ValueError("Inventory has no hash for the consolidated Constitution source")
    snapshot_input = "\0".join((
        "indian-constitution-current-text-candidates-v1", source_hash, inventory_hash,
        str(chunk_size), str(overlap),
    ))
    snapshot = hashlib.sha256(snapshot_input.encode("utf-8")).hexdigest()
    chunks, report = prepare_current_text_chunks(rows, inventory_hash, chunk_size, overlap)
    chunks = [CurrentTextChunk(c.chunk_id, c.chunk_text,
                              {**c.chunk_metadata, "corpus_snapshot": snapshot}) for c in chunks]
    source_manifest = [
        {"source_document": CURRENT_CONSTITUTION, "sha256": source_hash,
         "source_role": "current consolidated text snapshot; not historical proof"},
        {"source_document": _label_path(inventory_path),
         "sha256": inventory_hash, "source_role": "extraction candidate inventory"},
    ]
    excluded_sources = [{
        "source_document": CURRENT_CONSTITUTION,
        "reason": "Textless Contents-only Article candidates are retained in the inventory but excluded from text retrieval.",
        "candidate_count": report["candidate_rows_without_text"],
    }]
    if embedder is None:
        embedder = FastEmbedEncoder(embedding_model)
    progress_embedder = _ProgressEmbedder(embedder, len(chunks), batch_size)
    print(f"Building separate candidate index: {len(chunks)} chunks; model={embedding_model}", file=sys.stderr, flush=True)
    built = build_index(
        index_path=index_path,
        chunks=chunks,
        embedder=progress_embedder,
        embedding_model=embedding_model,
        corpus_snapshot=snapshot,
        source_manifest=source_manifest,
        excluded_sources=excluded_sources,
        batch_size=batch_size,
    )
    result = {
        "manifest_version": "1.0",
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "index_path": index_path.relative_to(ROOT).as_posix() if index_path.is_relative_to(ROOT) else str(index_path),
        "index_sha256": _sha256(index_path),
        "inventory_path": _label_path(inventory_path),
        "inventory_sha256": inventory_hash,
        "corpus_snapshot": snapshot,
        "embedding_model": embedding_model,
        "embedding_cache_path": str(Path(os.getenv("FASTEMBED_CACHE_PATH", str(DEFAULT_FASTEMBED_CACHE_PATH))).resolve()),
        **report,
        "static_index_path": "processed/static_rag/index.sqlite3",
        "static_index_overwritten": False,
        "build_result": built,
    }
    Path(manifest_path).parent.mkdir(parents=True, exist_ok=True)
    Path(manifest_path).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main(argv=None) -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Build the separate current-text candidate SQLite index.")
    parser.add_argument("--index-path", type=Path, default=DEFAULT_CURRENT_TEXT_INDEX_PATH)
    parser.add_argument("--inventory-path", type=Path, default=INVENTORY_PATH)
    parser.add_argument("--manifest-path", type=Path, default=MANIFEST_PATH)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--chunk-size", type=int, default=CHUNK_SIZE)
    parser.add_argument("--overlap", type=int, default=CHUNK_OVERLAP)
    args = parser.parse_args(argv)
    result = build_current_text_index(
        index_path=args.index_path, inventory_path=args.inventory_path,
        manifest_path=args.manifest_path,
        batch_size=args.batch_size, chunk_size=args.chunk_size, overlap=args.overlap,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
