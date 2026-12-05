"""Read-only search over the 1 May 2026 current-text extraction candidates.

This small FTS index is separate from Systems A/B/C and from the frozen Static
RAG index. Results are explicitly unverified candidates; this module does not
select historical versions or present candidates as verified legal evidence.
"""
from __future__ import annotations

from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CORPUS_PATH = ROOT / "processed/full_corpus/current_text_provision_inventory.json"
DEFAULT_INDEX_PATH = ROOT / "processed/full_corpus/current_text_candidates_2026-05-01_fts_v1.sqlite3"
DEFAULT_MANIFEST_PATH = ROOT / "processed/full_corpus/current_text_candidates_2026-05-01_fts_v1_manifest.json"
INDEX_VERSION = "constitution-current-candidates-fts-v1"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _pages(row: dict[str, Any]) -> list[int]:
    values: set[int] = set()
    for key in ("source_pdf_pages", "pdf_pages", "body_pdf_pages"):
        value = row.get(key)
        if isinstance(value, list):
            values.update(int(p) for p in value if isinstance(p, int))
    if isinstance(row.get("contents_pdf_page"), int):
        values.add(int(row["contents_pdf_page"]))
    return sorted(values)


def _text(row: dict[str, Any]) -> str:
    for key in ("text", "extracted_text", "heading_text_candidate"):
        value = row.get(key)
        if isinstance(value, str):
            return value
    return ""


def _searchable_text(row: dict[str, Any]) -> str:
    parts = [
        row.get("record_id"), row.get("current_text_record_id"), row.get("candidate_record_id"),
        row.get("provision_id"), row.get("provision_type"), row.get("article_number"),
        row.get("part_identifier"), row.get("schedule_id"), row.get("clause_label"),
        row.get("title_candidate"), row.get("heading_text_candidate"), _text(row),
    ]
    return " ".join(str(p) for p in parts if p)


def build_candidate_index(
    corpus_path: Path = DEFAULT_CORPUS_PATH,
    index_path: Path = DEFAULT_INDEX_PATH,
    manifest_path: Path = DEFAULT_MANIFEST_PATH,
) -> dict[str, Any]:
    """Build a new versioned local FTS index. Existing indexes are never overwritten."""
    corpus_path, index_path, manifest_path = Path(corpus_path), Path(index_path), Path(manifest_path)
    if not corpus_path.is_file():
        raise FileNotFoundError(corpus_path)
    if index_path.exists() or manifest_path.exists():
        raise FileExistsError("Refusing to overwrite an existing current-text index or manifest")
    data = json.loads(corpus_path.read_text(encoding="utf-8"))
    records = data.get("records")
    if not isinstance(records, list):
        raise ValueError("Current-text corpus must contain a records array")
    corpus_sha = _sha256(corpus_path)
    source = data.get("source", {})
    source_hash = source.get("local_file_sha256")
    ids: set[str] = set()
    rows = []
    for ordinal, row in enumerate(records, 1):
        record_id = row.get("current_text_record_id") or row.get("record_id")
        if not record_id:
            raise ValueError(f"Record {ordinal} has no stable record identifier")
        record_id = str(record_id)
        if record_id in ids:
            raise ValueError(f"Duplicate current-text record ID: {record_id}")
        ids.add(record_id)
        text = _text(row)
        pages = _pages(row)
        page_locator = row.get("source_locator")
        if not page_locator and pages:
            page_locator = "PDF pages " + ", ".join(str(p) for p in pages)
        searchable = _searchable_text(row)
        metadata = {
            "record_type": row.get("provision_type"),
            "provision_id": row.get("provision_id"),
            "parent_provision_id": row.get("parent_provision_id"),
            "article_number": row.get("article_number"),
            "part_identifier": row.get("part_identifier"),
            "schedule_id": row.get("schedule_id"),
            "source_document": row.get("source_document", source.get("local_file_path")),
            "source_document_id": row.get("source_document_id", data.get("corpus_id")),
            "source_sha256": row.get("source_sha256", source_hash),
            "official_source_url": row.get("official_source_url", source.get("official_source_url")),
            "source_pdf_pages": pages,
            "source_locator": page_locator,
            "edition_as_of": row.get("edition_as_of", source.get("edition_as_of")),
            "legal_verification_status": row.get("legal_verification_status", "unverified"),
            "acceptance_status": row.get("acceptance_status", "unresolved_candidate"),
        }
        if metadata["legal_verification_status"] != "unverified":
            raise ValueError(f"Refusing non-unverified candidate record: {record_id}")
        rows.append((
            record_id, ordinal, json.dumps(metadata, ensure_ascii=False, sort_keys=True), text, searchable,
            metadata.get("provision_id"), metadata.get("parent_provision_id"), metadata.get("article_number"),
            metadata.get("schedule_id"), json.dumps(pages),
        ))

    index_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(index_path)) as conn:
        conn.execute("PRAGMA journal_mode=DELETE")
        conn.execute("CREATE TABLE records (record_id TEXT PRIMARY KEY, ordinal INTEGER NOT NULL, metadata_json TEXT NOT NULL, text TEXT NOT NULL, search_text TEXT NOT NULL, provision_id TEXT, parent_provision_id TEXT, article_number TEXT, schedule_id TEXT, source_pages_json TEXT NOT NULL)")
        conn.execute("CREATE VIRTUAL TABLE records_fts USING fts5(record_id UNINDEXED, search_text, tokenize='unicode61')")
        conn.executemany("INSERT INTO records VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
        conn.executemany("INSERT INTO records_fts(record_id, search_text) VALUES (?, ?)", [(r[0], r[4]) for r in rows if r[4].strip()])
        conn.execute("CREATE INDEX records_ordinal_idx ON records(ordinal)")
        conn.execute("CREATE INDEX records_parent_lookup_idx ON records(provision_id, article_number, schedule_id)")
        conn.commit()
    manifest = {
        "index_version": INDEX_VERSION,
        "index_path": index_path.resolve().relative_to(ROOT).as_posix() if index_path.resolve().is_relative_to(ROOT) else str(index_path.resolve()),
        "index_sha256": _sha256(index_path),
        "corpus_path": corpus_path.resolve().relative_to(ROOT).as_posix() if corpus_path.resolve().is_relative_to(ROOT) else str(corpus_path.resolve()),
        "corpus_sha256": corpus_sha,
        "source_sha256": source_hash,
        "records_total": len(rows),
        "records_text_bearing": sum(bool(r[3].strip()) for r in rows),
        "records_without_text_retained_but_not_searchable": sum(not r[3].strip() for r in rows),
        "index_kind": "SQLite FTS5 lexical candidate index",
        "verification_status": "all returned records are unverified source candidates",
        "frozen_static_index_modified": False,
        "systems_a_b_c_modified": False,
        "temporal_filtering": False,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


class CurrentConstitutionCorpus:
    """Search and resolve current-edition candidates with provenance intact."""

    def __init__(self, index_path: Path = DEFAULT_INDEX_PATH):
        self.index_path = Path(index_path)
        if not self.index_path.is_file():
            raise FileNotFoundError(self.index_path)

    @staticmethod
    def _fts_query(query: str) -> str:
        terms = re.findall(r"[A-Za-z0-9]+", query)
        if not terms:
            return ""
        # OR allows multi-provision queries to retrieve distinct passages.
        return " OR ".join('"' + t.replace('"', '""') + '"' for t in dict.fromkeys(terms))

    def search_candidates(self, query: str, limit: int = 5, provision_types: list[str] | None = None) -> list[dict[str, Any]]:
        if not isinstance(query, str) or not query.strip():
            raise ValueError("query must be non-empty")
        if limit < 1:
            raise ValueError("limit must be positive")
        expression = self._fts_query(query)
        if not expression:
            return []
        with closing(sqlite3.connect(self.index_path)) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT r.record_id,r.metadata_json,r.text,bm25(records_fts) AS rank "
                "FROM records_fts JOIN records AS r ON r.record_id=records_fts.record_id "
                "WHERE records_fts MATCH ? ORDER BY rank,r.ordinal LIMIT ?",
                (expression, max(limit * 8, limit)),
            ).fetchall()
        result = []
        allowed = set(provision_types or [])
        for row in rows:
            metadata = json.loads(row["metadata_json"])
            if allowed and metadata.get("record_type") not in allowed:
                continue
            resolved = self.resolve(row["record_id"])
            result.append({
                "record_id": row["record_id"],
                "text": row["text"],
                "metadata": metadata,
                "lexical_rank_score": float(row["rank"]),
                "evidence_status": "candidate_unverified_not_legal_gold",
                "parent_contexts": resolved.get("parent_contexts", []) if resolved else [],
                "parent_resolution_status": resolved.get("parent_resolution_status") if resolved else "record_unresolved",
            })
            if len(result) == limit:
                break
        return result

    def resolve(self, record_id: str) -> dict[str, Any] | None:
        with closing(sqlite3.connect(self.index_path)) as conn:
            row = conn.execute("SELECT metadata_json,text,provision_id,parent_provision_id,article_number,schedule_id,source_pages_json FROM records WHERE record_id=?", (record_id,)).fetchone()
        if row is None:
            return None
        metadata = json.loads(row[0])
        result = {"record_id": record_id, "metadata": metadata, "text": row[1], "parent_contexts": []}
        parent_id = row[3]
        child_pages = set(json.loads(row[6]))
        visited = {record_id}
        while parent_id and len(result["parent_contexts"]) < 4 and parent_id not in visited:
            visited.add(parent_id)
            with closing(sqlite3.connect(self.index_path)) as conn:
                candidates = conn.execute(
                    "SELECT record_id,metadata_json,text,parent_provision_id,source_pages_json "
                    "FROM records WHERE provision_id=? AND article_number IS ? AND schedule_id IS ? ORDER BY ordinal",
                    (parent_id, row[4], row[5]),
                ).fetchall()
            overlap = [c for c in candidates if child_pages.intersection(json.loads(c[4]))]
            if len(overlap) == 1:
                parent = overlap[0]
            elif not overlap and len(candidates) == 1:
                parent = candidates[0]
            else:
                result["parent_resolution_status"] = "ambiguous_or_missing_parent_occurrence"
                break
            parent_metadata = json.loads(parent[1])
            result["parent_contexts"].append({
                "record_id": parent[0], "metadata": parent_metadata, "text": parent[2],
            })
            child_pages = set(json.loads(parent[4]))
            parent_id = parent[3]
        else:
            result["parent_resolution_status"] = "resolved" if result["parent_contexts"] else "no_parent_record"
        return result
