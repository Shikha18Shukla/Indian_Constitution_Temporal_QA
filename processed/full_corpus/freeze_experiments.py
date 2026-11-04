"""Create a read-only SHA-256 manifest of the pre-expansion project state.

The actual .env file is deliberately excluded and never opened. This script only
reads files and writes its manifest beneath processed/full_corpus/.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "processed" / "full_corpus" / "phase0_reproducibility_manifest.json"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _add_file(paths: set[Path], path: Path) -> None:
    if path.is_file():
        paths.add(path.resolve())


def inventory_paths(root: Path = ROOT) -> tuple[list[dict], list[dict]]:
    """Return hashed inputs and explicit missing-path entries, sorted by path."""
    paths: set[Path] = set()
    named = [
        "processed/articles.json", "processed/articles_clean.json",
        "processed/amendments.json", "processed/amendment_metadata.json",
        "processed/amendment_operations.json", "processed/article_versions.json",
        "processed/chunks.json", "processed/canonical/article_versions_pilot.json",
        "processed/canonical/article_version.schema.json",
        "processed/canonical/article_versions_dataset.schema.json",
        "processed/canonical/source_verification_ledger.json",
        "processed/static_rag/index.sqlite3", "processed/static_rag/static_index.sqlite3",
        "benchmark/questions.json", "benchmark/held_out_article174_questions.json",
        "benchmark/schema.json", "benchmark/README.md", "benchmark/run_benchmark.py",
        "benchmark/validate_benchmark.py", "requirements.txt", ".env.example",
        "systems/generation_settings.py", "systems/system_a.py", "systems/system_b.py",
        "systems/system_c.py", "systems/static_corpus.py", "systems/static_index.py",
        "systems/temporal_corpus.py", "systems/temporal_index.py", "systems/README.md",
        "webapp/app.py", "webapp/README.md", "README.md", ".gitignore",
    ]
    missing = []
    for relative in named:
        path = root / relative
        if path.is_file():
            paths.add(path.resolve())
        else:
            missing.append({"path": relative, "status": "not_present"})
    # Include all source PDFs, all result artifacts, and source/configuration code.
    for folder in ("raw", "results", "systems", "tests", "webapp", "benchmark", "frontend"):
        base = root / folder
        if not base.exists():
            continue
        for current, dirs, names in os.walk(base):
            dirs[:] = [d for d in dirs if d not in {"node_modules", "dist", ".git", ".venv", "__pycache__", ".pytest_cache"}]
            for name in names:
                path = Path(current) / name
                rel = path.resolve().relative_to(root.resolve()).as_posix()
                if rel.startswith("processed/full_corpus/") or name in {".env", ".env.local"}:
                    continue
                if path.is_file():
                    paths.add(path.resolve())
    for path in root.glob("*.py"):
        _add_file(paths, path)
    files = []
    for path in sorted(paths, key=lambda p: p.relative_to(root.resolve()).as_posix()):
        rel = path.relative_to(root.resolve()).as_posix()
        # A guard against accidentally adding the ignored key file by future edits.
        if path.name == ".env" or rel.endswith("/.env"):
            continue
        files.append({"path": rel, "size_bytes": path.stat().st_size, "sha256": sha256_file(path)})
    missing.sort(key=lambda item: item["path"])
    return files, missing


def build_manifest(root: Path = ROOT) -> dict:
    files, missing = inventory_paths(root)
    canonical = json.dumps(files, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    index_path = root / "processed" / "static_rag" / "index.sqlite3"
    frozen_index = None
    if index_path.is_file():
        # Open the existing index read-only. This captures its own frozen corpus
        # identifier without changing or rebuilding the database.
        connection = sqlite3.connect(f"file:{index_path.as_posix()}?mode=ro", uri=True)
        try:
            metadata = dict(connection.execute("SELECT key, value FROM metadata"))
            frozen_index = {
                "path": index_path.relative_to(root).as_posix(),
                "file_sha256": sha256_file(index_path),
                "corpus_snapshot": metadata.get("corpus_snapshot"),
                "embedding_model": metadata.get("embedding_model"),
                "chunk_count": int(metadata["chunk_count"]) if metadata.get("chunk_count", "").isdigit() else None,
            }
        except sqlite3.Error:
            frozen_index = {
                "path": index_path.relative_to(root).as_posix(),
                "file_sha256": sha256_file(index_path),
                "metadata_status": "unavailable",
            }
        finally:
            connection.close()
    return {
        "manifest_version": "1.0",
        "purpose": "Phase 0 freeze of existing datasets, benchmarks, code/configuration, source PDFs, SQLite indexes, and results before full-corpus work.",
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "root_relative_paths": True,
        "hash_algorithm": "SHA-256",
        "files_hashed": len(files),
        "files": files,
        "frozen_static_index": frozen_index,
        "missing_expected_paths": missing,
        "secret_exclusion": "The local .env file and its contents were not opened, statted, or hashed. .env.example is included; API-key values are excluded.",
        "content_manifest_sha256": hashlib.sha256(canonical).hexdigest(),
        "notes": [
            "The manifest does not include itself or files under processed/full_corpus/ so reruns do not create a recursive hash dependency.",
            "Hash changes identify byte changes; this manifest does not assert legal validity or source verification.",
            "The configured frozen Static RAG index is processed/static_rag/index.sqlite3. The separate zero-byte static_index.sqlite3 is recorded as found, without opening it for mutation.",
        ],
    }


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    manifest = build_manifest()
    OUT.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT).as_posix()}")
    print(f"Files hashed: {manifest['files_hashed']}; content manifest SHA-256: {manifest['content_manifest_sha256']}")
    print(f"Expected paths not present: {len(manifest['missing_expected_paths'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
