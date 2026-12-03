"""Render start hook: serve the configured System B SQLite index."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    os.chdir(ROOT)
    index_config = os.getenv("SYSTEM_B_INDEX_PATH", "").strip()
    index_path = (
        Path(index_config).expanduser()
        if index_config else ROOT / "processed" / "static_rag" / "index.sqlite3"
    )
    if not index_path.is_absolute():
        index_path = ROOT / index_path
    cache_path = Path(os.getenv("FASTEMBED_CACHE_PATH", "/var/data/fastembed-cache"))
    os.environ["FASTEMBED_CACHE_PATH"] = str(cache_path)
    if not index_path.is_file():
        raise SystemExit(
            f"Configured System B SQLite index is missing: {index_path}. "
            "Startup will not build or replace an index."
        )
    return subprocess.call(
        [sys.executable, "-m", "uvicorn", "webapp.app:app", "--host", "0.0.0.0", "--port", os.getenv("PORT", "10000")],
        cwd=ROOT,
        env=os.environ.copy(),
    )


if __name__ == "__main__":
    raise SystemExit(main())
