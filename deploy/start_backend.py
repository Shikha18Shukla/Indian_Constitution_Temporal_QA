"""Render start hook: create the separate current-text candidate index if absent."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    os.chdir(ROOT)
    index_path = Path(os.getenv("SYSTEM_B_INDEX_PATH", "/var/data/current_text_candidates.sqlite3"))
    cache_path = Path(os.getenv("FASTEMBED_CACHE_PATH", "/var/data/fastembed-cache"))
    os.environ["FASTEMBED_CACHE_PATH"] = str(cache_path)
    if not index_path.is_file():
        inventory = ROOT / "processed" / "full_corpus" / "provision_inventory.jsonl"
        if not inventory.is_file():
            raise SystemExit(f"Current-text inventory missing from deployment: {inventory}")
        manifest = index_path.with_name("current_text_index_manifest.json")
        command = [
            sys.executable, "-m", "systems.current_text_index",
            "--index-path", str(index_path), "--inventory-path", str(inventory),
            "--manifest-path", str(manifest),
        ]
        # The builder uses BGE model weights, cached on the persistent disk.
        subprocess.run(command, cwd=ROOT, check=True, env=os.environ.copy())
    return subprocess.call(
        [sys.executable, "-m", "uvicorn", "webapp.app:app", "--host", "0.0.0.0", "--port", os.getenv("PORT", "10000")],
        cwd=ROOT,
        env=os.environ.copy(),
    )


if __name__ == "__main__":
    raise SystemExit(main())
