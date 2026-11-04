"""Lightweight topic-to-provision routing from extracted headings only.

This resolver selects candidate identifiers for System C. It does not return
provision text and its candidates are never answer evidence.
"""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INVENTORY = ROOT / "processed" / "full_corpus" / "provision_inventory.jsonl"
TOKEN = re.compile(r"[a-z0-9]+", re.I)
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "compare", "difference",
    "do", "does", "explain", "for", "from", "how", "in", "is", "it", "of", "on",
    "or", "say", "the", "to", "under", "what", "which", "with", "provide", "provision",
    "provisions", "constitution", "indian", "tell", "me", "about", "all", "list", "every",
}
SYNONYMS = {
    "equal": {"equal", "equality"},
    "equality": {"equal", "equality"},
    "freedom": {"freedom", "freedoms", "liberty"},
    "liberty": {"freedom", "freedoms", "liberty"},
    "emergency": {"emergency", "proclamation"},
    "emergencies": {"emergency", "proclamation"},
    "duties": {"duties", "duty"},
    "duty": {"duties", "duty"},
    "president": {"president", "executive"},
    "executive": {"president", "executive"},
    "parliament": {"parliament", "house", "states"},
    "schedule": {"schedule"},
}


class ProvisionResolver:
    """Resolve natural topics to Article/Schedule IDs from headings only."""

    def __init__(self, rows: list[dict]):
        entries = []
        for row in rows:
            if row.get("record_type") != "provision" or row.get("source_document") != "raw/constitution/Constitution_of_India_2024.pdf":
                continue
            kind = row.get("provision_type")
            if kind == "article" and row.get("title_candidate"):
                entries.append({
                    "provision_id": row.get("provision_id"),
                    "provision_type": kind,
                    "article_number": row.get("article_number"),
                    "title": row.get("title_candidate"),
                    "source_document": row.get("source_document"),
                    "source_locator": row.get("source_locator"),
                    "verification_status": row.get("legal_verification_status", "unverified"),
                })
            elif kind == "schedule":
                schedule_id = row.get("schedule_id") or row.get("provision_id", "").removeprefix("schedule:")
                entries.append({
                    "provision_id": row.get("provision_id"),
                    "provision_type": kind,
                    "article_number": None,
                    "title": f"{schedule_id} Schedule",
                    "source_document": row.get("source_document"),
                    "source_locator": row.get("source_locator"),
                    "verification_status": row.get("legal_verification_status", "unverified"),
                })
        self.entries = tuple(entries)

    @classmethod
    def load(cls, path: Path = DEFAULT_INVENTORY) -> "ProvisionResolver":
        rows = []
        with Path(path).open("r", encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                if not line.strip():
                    continue
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid provision inventory JSON at line {line_number}: {exc}") from exc
        return cls(rows)

    @staticmethod
    def _tokens(text: str) -> set[str]:
        raw = {token.casefold() for token in TOKEN.findall(text)}
        terms = raw - STOPWORDS
        expanded = set(terms)
        for term in terms:
            expanded.update(SYNONYMS.get(term, ()))
        return expanded

    def resolve(self, question: str, limit: int = 5) -> dict:
        """Return ranked identifier candidates and an explicit confidence label."""
        query = self._tokens(question)
        if not query:
            return {"status": "unresolved", "provision_ids": [], "candidates": [], "basis": "heading_only_lexical"}
        scored = []
        for entry in self.entries:
            title_terms = self._tokens(entry["title"])
            overlap = query & title_terms
            if not overlap:
                continue
            precision = len(overlap) / max(1, len(query))
            title_coverage = len(overlap) / max(1, len(title_terms))
            score = precision * 0.7 + title_coverage * 0.3
            scored.append((score, entry))
        scored.sort(key=lambda item: (-item[0], item[1]["provision_id"]))
        # Duplicate heading candidates do not create duplicate routed IDs.
        ranked = []
        seen = set()
        for score, entry in scored:
            if entry["provision_id"] in seen:
                continue
            seen.add(entry["provision_id"])
            ranked.append({**entry, "score": round(score, 6)})
            if len(ranked) >= limit:
                break
        if not ranked or ranked[0]["score"] < 0.18:
            status = "unresolved"
            chosen = []
        else:
            best = ranked[0]["score"]
            # Preserve near-tied candidates for comparisons; avoid pretending
            # a single heading is certain where the question fits several.
            chosen = [row for row in ranked if row["score"] >= max(0.18, best * 0.72)]
            status = "resolved" if len(chosen) == 1 else "ambiguous"
        return {
            "status": status,
            "basis": "unverified_current_text_headings_used_for_routing_only",
            "provision_ids": [row["provision_id"] for row in chosen],
            "candidates": ranked,
            "warning": "Heading candidates are unverified and are not passed as temporal answer evidence.",
        }
