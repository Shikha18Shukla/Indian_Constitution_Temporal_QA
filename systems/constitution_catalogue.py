"""Read-only access to the Constitution-wide evidence catalogue.

The catalogue is an evidence map. Its default mode refuses to describe any
amendment relationship as verified; callers that need legal answers must keep
using the verified version corpus.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CATALOGUE_PATH = ROOT / "processed" / "canonical" / "constitution_catalogue.json"


class CatalogueError(ValueError):
    """Raised when the catalogue fails structural validation."""


@dataclass(frozen=True)
class ConstitutionCatalogue:
    data: dict

    @property
    def counts(self) -> dict:
        return self.data["counts"]

    @property
    def articles(self) -> list[dict]:
        return self.data["articles"]

    @property
    def schedules(self) -> list[dict]:
        return self.data["schedules"]

    @property
    def amendments(self) -> list[dict]:
        return self.data["amendments"]

    @property
    def amendment_events(self) -> list[dict]:
        return self.data["amendment_events"]

    def article(self, number: str) -> dict | None:
        target = str(number).strip().upper()
        return next((row for row in self.articles if row["article_number"] == target), None)

    def events_for_article(self, number: str) -> list[dict]:
        target = str(number).strip().upper()
        return [row for row in self.amendment_events if row["article_number"] == target]

    def events_for_act(self, number: int) -> list[dict]:
        return [row for row in self.amendment_events if row["amendment_number"] == number]

    def amendment(self, number: int) -> dict | None:
        return next((row for row in self.amendments if row["amendment_number"] == number), None)

    def verified_versions(self) -> list[dict]:
        return [
            row for row in self.data["historical_versions"]["verified_dataset"]
            if row.get("verification_status") == "verified"
        ]

    def partially_verified_versions(self) -> list[dict]:
        return [
            row for row in self.data["historical_versions"]["verified_dataset"]
            if row.get("verification_status") == "partially_verified"
        ]

    def coverage_summary(self) -> dict:
        counts = self.counts
        return {
            "articles_with_text_pct": round(
                100 * counts["article_identifiers_with_text"] / counts["article_identifiers"], 1
            ),
            "provision_records_with_text_pct": round(
                100 * counts["provision_records_with_text"] / counts["provision_records"], 1
            ),
            "articles_with_amendment_evidence_pct": round(
                100 * counts["articles_with_any_amendment_evidence"] / counts["article_identifiers"], 1
            ),
            "verified_historical_versions": counts["verified_dataset_verified"],
            "verified_historical_article_count": len({
                row["article_number"] for row in self.verified_versions()
            }),
            "amendment_events": counts["amendment_events"],
            "amendment_events_with_primary_act_text": counts["amendment_events_with_primary_act_text"],
        }


def validate_catalogue(data: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["catalogue must be an object"]
    if data.get("catalogue_id") != "indian-constitution-constitution-wide-catalogue-v1":
        errors.append("unexpected catalogue_id")
    if data.get("status") != "extraction_and_candidate_map_not_legal_verification":
        errors.append("catalogue must not claim legal verification")
    for key in ("articles", "schedules", "amendments", "amendment_events", "counts"):
        if not isinstance(data.get(key), list if key != "counts" else dict):
            errors.append(f"{key} has the wrong type")
    if errors:
        return errors

    counts = data["counts"]
    expected = {
        "article_identifiers": len(data["articles"]),
        "schedules": len(data["schedules"]),
        "amendment_events": len(data["amendment_events"]),
        "amendment_acts_in_scope": len(data["amendments"]),
    }
    for key, actual in expected.items():
        if counts.get(key) != actual:
            errors.append(f"{key} count mismatch: {counts.get(key)} != {actual}")

    article_ids = [row.get("article_number") for row in data["articles"]]
    if len(article_ids) != len(set(article_ids)):
        errors.append("duplicate article identifiers")
    known_articles = set(article_ids)
    act_numbers = [row.get("amendment_number") for row in data["amendments"]]
    if act_numbers != list(range(1, 107)):
        errors.append("amendments must cover 1..106 exactly once")

    for event in data["amendment_events"]:
        if event.get("verification_status") != "unverified_candidate":
            errors.append(f"{event.get('event_id')}: amendment event must remain an unverified candidate")
        if event.get("article_number") not in known_articles:
            errors.append(f"{event.get('event_id')}: unknown article")
        if not isinstance(event.get("amendment_number"), int):
            errors.append(f"{event.get('event_id')}: missing amendment number")
        if not any(
            isinstance(item, dict) and item.get("source_type") in {"consolidated_footnote", "structured_operation"}
            for item in event.get("provenance", [])
        ):
            errors.append(f"{event.get('event_id')}: missing provenance")

    for row in data["historical_versions"]["verified"]:
        if row.get("verification_status") != "verified":
            errors.append(f"{row.get('version_id')}: verified list contains non-verified row")
    for row in data["historical_versions"]["partially_verified"]:
        if row.get("verification_status") != "partially_verified":
            errors.append(f"{row.get('version_id')}: partial list contains wrong status")
    return errors


def load_catalogue(path: Path = DEFAULT_CATALOGUE_PATH) -> ConstitutionCatalogue:
    path = Path(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CatalogueError(f"Cannot read catalogue {path}: {exc}") from exc
    errors = validate_catalogue(data)
    if errors:
        preview = "; ".join(errors[:5])
        suffix = f" (and {len(errors) - 5} more)" if len(errors) > 5 else ""
        raise CatalogueError(f"Catalogue failed validation: {preview}{suffix}")
    return ConstitutionCatalogue(data)
