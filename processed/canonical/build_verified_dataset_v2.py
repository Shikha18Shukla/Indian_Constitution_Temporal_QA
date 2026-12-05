"""Build the 36-record runtime dataset: frozen 20 plus Article 334, Articles 50/51, Articles 32A/51A.

The frozen ``article_versions_verified.json`` is read only; its SHA-256 is
asserted before and after so the preserved artifact cannot drift. The new file
is written alongside it and validated with the project's Article-version
validator.
"""

from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from processed.canonical.article_versions_334_records import ARTICLE_334_RECORDS
from processed.canonical.article_versions_50_51_records import ARTICLE_50_51_RECORDS
from processed.canonical.article_versions_expansion_records import ARTICLE_EXPANSION_RECORDS

FROZEN = ROOT / "processed" / "canonical" / "article_versions_verified.json"
OUTPUT = ROOT / "processed" / "canonical" / "article_versions_verified_v2.json"
FROZEN_SHA256 = "69b5a2fedcceb25a44f4873afedf1b375238fc80c4de0d501668353ad6126313"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build() -> dict:
    before = _sha256(FROZEN)
    if before != FROZEN_SHA256:
        raise SystemExit(
            f"Frozen runtime dataset hash changed: {before} != {FROZEN_SHA256}"
        )
    frozen = json.loads(FROZEN.read_text(encoding="utf-8"))
    if len(frozen["records"]) != 20:
        raise SystemExit("Frozen runtime dataset is expected to contain 20 records")

    records = (
        list(frozen["records"]) + list(ARTICLE_334_RECORDS)
        + list(ARTICLE_50_51_RECORDS) + list(ARTICLE_EXPANSION_RECORDS)
    )
    dataset = {
        "dataset_id": "indian-constitution-article-version-verified-v2",
        "schema_file": "article_version.schema.json",
        "interval_convention": (
            "Half-open [effective_from, effective_to); a null effective_to means no known end."
        ),
        "coverage_note": (
            "This bounded dataset preserves the frozen 20-record v1 runtime dataset unchanged and "
            "adds eight Article 334 interval records for [1950-01-26, 2026-05-01]. Five of the "
            "Article 334 records (45th, 62nd, 79th, 95th and 104th Amendments) have page-verified "
            "operative substitutions and express or consolidated-footnote commencement dates and "
            "are verified. The 1949 baseline, Eighth Amendment (1960) and Twenty-third Amendment "
            "(1970) records are partially verified because those Acts have no commencement clause "
            "and the General Clauses Act 1897 s.5 default rule was not page-inspected locally; the "
            "original 1949 scan is also image-only. Article 334 operative texts before 2020 are "
            "reconstructed by reversing the explicitly page-verified phrase substitutions; the "
            "2020 text is the verbatim consolidated wording. Marginal headings are excluded from "
            "operative text by project convention. Article 21A and Article 45 remain partially "
            "verified and excluded from retrieval. Two further baseline records (Articles 50 and 51, original 1949 "
            "wording visually transcribed and reproduced without amendment annotation in the official consolidated "
            "edition) are verified with evidence coverage through 2026-05-01, on the same bounded basis as the "
            "existing Article 52/56/57/63 baselines. Complete bounded timelines for Article 32A "
            "(absent 1950-1977, inserted 1977-1978, omitted from 1978-04-13; Gazette-verified text) "
            "and Article 51A (absent 1950-1977, clauses (a)-(j) 1977-2010, clauses (a)-(k) from "
            "2010-04-01; 'spirit' spelling verified against the Gazette facsimile) are likewise "
            "verified. No validity after 2026-05-01 is claimed."
        ),
        "records": records,
    }

    from processed.canonical.validate_article_versions import validate_dataset
    errors = validate_dataset(dataset)
    if errors:
        raise SystemExit("Dataset validation failed:\n" + "\n".join(errors[:20]))

    if _sha256(FROZEN) != FROZEN_SHA256:
        raise SystemExit("Frozen runtime dataset changed during the build")
    return dataset


def main() -> int:
    dataset = build()
    OUTPUT.write_text(
        json.dumps(dataset, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    statuses = Counter(row["verification_status"] for row in dataset["records"])
    articles = {row["article_number"] for row in dataset["records"]}
    verified_articles = {
        row["article_number"]
        for row in dataset["records"]
        if row["verification_status"] == "verified"
    }
    print(f"Wrote {OUTPUT} with {len(dataset['records'])} records")
    print(f"Records by status: {dict(statuses)}")
    print(f"Article identifiers: {len(articles)}; verified: {len(verified_articles)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
