"""Constitution-wide temporal behavior: multiple versions, comparisons, fallback."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from systems.generation_settings import GenerationSettings  # noqa: E402
from systems.system_c import (  # noqa: E402
    build_unverified_current_text_prompt,
    run_experiment,
)
from systems.temporal_corpus import TemporalCorpus  # noqa: E402
from systems.temporal_index import TemporalArticleIndex  # noqa: E402


def version(
    article="85", version_id="85_v1", text="85. Synthetic rule.",
    start="1950-01-26", end=None, status="verified", operation="baseline",
    provision_status="in_force", act_date=None, coverage_through="2099-12-31",
):
    source = {
        "source_document": f"SYNTHETIC TEST FIXTURE — {version_id}",
        "page_or_locator": "Synthetic fixture, paragraph 1; not legal evidence.",
        "commencement_evidence": {
            "source_document": "SYNTHETIC TEST FIXTURE — commencement",
            "page_or_locator": "Synthetic fixture boundary; not legal evidence.",
            "effective_date": start,
        },
    }
    if end:
        source["end_boundary_evidence"] = {
            "source_document": "SYNTHETIC TEST FIXTURE — end boundary",
            "page_or_locator": "Synthetic fixture boundary; not legal evidence.",
            "effective_date": end,
        }
    amendment = None
    section = None
    if operation in {"inserted", "substituted", "amended", "omitted"}:
        amendment = {
            "amendment_number": 999,
            "title": "Synthetic Amendment Act (test fixture only)",
            "act_date": act_date or "1949-01-01",
        }
        section = "Synthetic section (test fixture only)"
    return {
        "article_number": article,
        "version_id": version_id,
        "text": text,
        "effective_from": start,
        "effective_to": end,
        "source_amendment": amendment,
        "source_section": section,
        "source_reference": source,
        "evidence_coverage": {
            "verified_through": coverage_through,
            "source_references": [{
                "source_document": f"SYNTHETIC TEST FIXTURE — evidence coverage {version_id}",
                "page_or_locator": "Synthetic fixture, coverage note; not legal evidence.",
                "claim": "Synthetic fixture supports continuous coverage only through the stated test cutoff.",
            }],
        },
        "operation_type": operation,
        "verification_status": status,
        "verification_notes": "Synthetic test fixture; no legal-source verification is claimed.",
        "provision_status": provision_status,
    }


def corpus(*records):
    return TemporalCorpus("synthetic-constitution-wide-test-fixture", tuple(records))


class FakeFallbackIndex:
    def __init__(self, hits):
        self.hits = hits
        self.calls = []

    def search(self, question, top_k=5):
        self.calls.append((question, top_k))
        return self.hits[:top_k]


def fallback_hit(article="85", chunk_id="fulltext-current-85"):
    metadata = {
        "chunk_id": chunk_id,
        "article_number": article,
        "provision_id": f"article:{article}",
        "chunk_text": "UNVERIFIED CURRENT TEXT fixture for Article 85.",
        "snapshot_as_of": "2026-05-01",
        "source_document": "raw/constitution/Constitution_of_India_2024.pdf",
        "source_locator": "Synthetic fixture locator",
        "verification_status": "unverified",
    }
    return SimpleNamespace(metadata=metadata, score=1.0)


class ConstitutionWideTemporalTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.output = Path(self.temp_dir.name) / "runs.jsonl"
        self.settings = GenerationSettings(model_name="test-model")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_multiple_versions_of_one_article_are_selected_by_date(self):
        original = version("85", "85_original", "85. Original text.", "1950-01-26", "1951-06-18",
                           coverage_through="1951-06-17")
        amended = version("85", "85_first_amendment", "85. Amended text.", "1951-06-18", None,
                          operation="substituted", act_date="1951-05-18")
        rows = corpus(original, amended)
        self.assertEqual([row["version_id"] for row in rows.select("1951-06-17", ["85"])],
                         ["85_original"])
        self.assertEqual([row["version_id"] for row in rows.select("1951-06-18", ["85"])],
                         ["85_first_amendment"])
        self.assertEqual([row["version_id"] for row in rows.select("2020-01-01", ["85"])],
                         ["85_first_amendment"])

    def test_index_returns_only_the_date_eligible_version(self):
        original = version("85", "85_original", "85. Original text.", "1950-01-26", "1951-06-18",
                           coverage_through="1951-06-17")
        amended = version("85", "85_first_amendment", "85. Amended text.", "1951-06-18", None,
                          operation="substituted")
        rows = corpus(original, amended)
        index = TemporalArticleIndex(rows.select("1951-06-17", ["85"]), "1951-06-17")
        hits = index.search("What does Article 85 provide?", article_numbers=["85"])
        self.assertTrue(hits)
        self.assertEqual({hit.metadata["version_id"] for hit in hits}, {"85_original"})
        self.assertNotIn("Amended text", " ".join(hit.metadata["chunk_text"] for hit in hits))

    def test_two_date_comparison_uses_independent_evidence(self):
        original = version("85", "85_original", "85. Original text.", "1950-01-26", "1951-06-18",
                           coverage_through="1951-06-17")
        amended = version("85", "85_first_amendment", "85. Amended text.", "1951-06-18", None,
                          operation="substituted")
        seen = []

        def generate(prompt, settings, api_key):
            seen.append(prompt)
            return "Comparison answer [synthetic]"

        result = run_experiment(
            "Q-COMPARE-85", "Compare Article 85 on the two dates.", "1950-06-01",
            self.settings, "test-key", corpus(original, amended),
            generate=generate, output_path=self.output, comparison_date="2020-01-01",
        )
        self.assertEqual(result["run_status"], "succeeded")
        self.assertEqual(len(seen), 1)
        self.assertEqual(result["selected_version_ids"], ["85_original"])
        self.assertEqual(result["comparison_selected_version_ids"], ["85_first_amendment"])
        self.assertIn("=== FIRST DATE 1950-06-01 ===", seen[0])
        self.assertIn("=== SECOND DATE 2020-01-01 ===", seen[0])
        self.assertIn("Original text", seen[0])
        self.assertIn("Amended text", seen[0])
        self.assertEqual(result["retrieval_method"],
                         "temporal filter first, then BM25 ranking with exact-provision priority tier "
                         "over verified date-eligible versions; top-K applied")
        self.assertTrue(result["temporal_filtering_used"])

    def test_comparison_abstains_when_second_date_has_no_verified_version(self):
        original = version("85", "85_original", "85. Original text.", "1950-01-26", "1951-06-18",
                           coverage_through="1951-06-17")
        calls = []
        result = run_experiment(
            "Q-COMPARE-MISSING", "Compare Article 85 on the two dates.", "1950-06-01",
            self.settings, "test-key", corpus(original),
            generate=lambda *args: calls.append(args) or "must not run",
            output_path=self.output, comparison_date="2020-01-01",
        )
        self.assertEqual(calls, [])
        self.assertEqual(result["run_status"], "abstained")
        self.assertEqual(result["abstention_reason"], "comparison_date_has_no_verified_version")
        self.assertEqual(result["comparison_selected_version_ids"], [])
        self.assertEqual(result["comparison_temporal_state"], "no_version_for_reference_date")

    def test_comparison_requires_two_distinct_dates(self):
        with self.assertRaisesRegex(ValueError, "must differ"):
            run_experiment(
                "Q-COMPARE-SAME", "Compare Article 85.", "1950-06-01",
                self.settings, "test-key", corpus(version()),
                output_path=self.output, comparison_date="1950-06-01",
            )

    def test_unverified_fallback_is_labelled_and_never_claims_temporal_validity(self):
        fallback = FakeFallbackIndex([fallback_hit()])
        seen = []

        def generate(prompt, settings, api_key):
            seen.append(prompt)
            return "Current text only; unverified [fulltext-current-85]"

        result = run_experiment(
            "Q-FALLBACK-85", "What does Article 85 provide?", "1960-01-01",
            self.settings, "test-key", corpus(),
            generate=generate, output_path=self.output, fallback_index=fallback,
        )
        self.assertEqual(result["run_status"], "succeeded")
        self.assertTrue(result["fallback_used"])
        self.assertFalse(result["temporal_filtering_used"])
        self.assertEqual(result["fallback_verification_status"], "unverified_current_text")
        self.assertEqual(result["retrieved_chunk_ids"], ["fulltext-current-85"])
        self.assertEqual(fallback.calls, [("What does Article 85 provide?", 5)])
        self.assertIn("UNVERIFIED CURRENT TEXT", seen[0])
        self.assertIn("must never be presented as a verified historical version", seen[0])

    def test_fallback_is_not_used_when_verified_evidence_exists(self):
        fallback = FakeFallbackIndex([fallback_hit()])
        active = version("85", "85_verified", "85. Verified text.")
        result = run_experiment(
            "Q-NO-FALLBACK", "What does Article 85 provide?", "2020-01-01",
            self.settings, "test-key", corpus(active),
            generate=lambda *args: "Verified answer [synthetic]",
            output_path=self.output, fallback_index=fallback,
        )
        self.assertFalse(result["fallback_used"])
        self.assertTrue(result["temporal_filtering_used"])
        self.assertEqual(fallback.calls, [])

    def test_fallback_prompt_requires_explicit_unverified_label(self):
        prompt = build_unverified_current_text_prompt(
            "What does Article 85 provide?", "1960-01-01", [fallback_hit()],
        )
        self.assertIn("UNVERIFIED CURRENT TEXT", prompt)
        self.assertIn("do not assert that it applied", prompt)
        self.assertIn("1960-01-01", prompt)

    def test_cross_article_selection_is_not_limited_to_174(self):
        records = [
            version("85", "85_original", "85. Original.", "1950-01-26", "1951-06-18",
                    coverage_through="1951-06-17"),
            version("85", "85_amended", "85. Amended.", "1951-06-18", None,
                    operation="substituted"),
            version("87", "87_original", "87. Original.", "1950-01-26", "1951-06-18",
                    coverage_through="1951-06-17"),
            version("87", "87_amended", "87. Amended.", "1951-06-18", None,
                    operation="substituted"),
        ]
        rows = corpus(*records)
        self.assertEqual([row["version_id"] for row in rows.select("1950-06-01", ["85", "87"])],
                         ["85_original", "87_original"])
        self.assertEqual([row["version_id"] for row in rows.select("2020-01-01", ["85", "87"])],
                         ["85_amended", "87_amended"])


if __name__ == "__main__":
    unittest.main()
