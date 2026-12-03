"""Regression tests for the source-backed Article 134A timeline."""

import json
from pathlib import Path
import tempfile
import unittest

from processed.canonical.validate_article_versions import validate_dataset
from systems.generation_settings import GenerationSettings
from systems.system_c import run_experiment
from systems.temporal_corpus import load_temporal_corpus
from systems.temporal_index import TemporalArticleIndex


ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "processed" / "canonical" / "article_versions_verified.json"
DATASET_SCHEMA = ROOT / "processed" / "canonical" / "article_versions_dataset.schema.json"


class Article134ATemporalRecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = json.loads(DATASET.read_text(encoding="utf-8"))
        cls.records = [row for row in cls.dataset["records"] if row["article_number"] == "134A"]
        cls.by_id = {row["version_id"]: row for row in cls.records}
        cls.corpus = load_temporal_corpus(DATASET)

    def test_records_validate_and_preserve_exact_half_open_intervals(self):
        self.assertEqual(validate_dataset(self.dataset, DATASET_SCHEMA), [])
        self.assertEqual(set(self.by_id), {"134A_pre_44th", "134A_44th_s20"})
        self.assertEqual(
            (self.by_id["134A_pre_44th"]["effective_from"], self.by_id["134A_pre_44th"]["effective_to"]),
            ("1950-01-26", "1979-08-01"),
        )
        self.assertEqual(
            (self.by_id["134A_44th_s20"]["effective_from"], self.by_id["134A_44th_s20"]["effective_to"]),
            ("1979-08-01", None),
        )
        self.assertTrue(all(row["verification_status"] == "verified" for row in self.records))

    def test_not_in_force_state_is_selected_without_exposing_text(self):
        chosen = self.corpus.select("1979-07-31", ["134A"])
        self.assertEqual([row["version_id"] for row in chosen], ["134A_pre_44th"])
        self.assertIsNone(chosen[0]["text"])
        index = TemporalArticleIndex(chosen, "1979-07-31")
        self.assertEqual(index.chunks, [])

    def test_insertion_boundary_selects_and_retrieves_only_new_text(self):
        chosen = self.corpus.select("1979-08-01", ["134A"])
        self.assertEqual([row["version_id"] for row in chosen], ["134A_44th_s20"])
        evidence = TemporalArticleIndex(chosen, "1979-08-01").search(
            "What certificate may a High Court give?", article_numbers=["134A"]
        )
        self.assertTrue(evidence)
        self.assertEqual({item.metadata["version_id"] for item in evidence}, {"134A_44th_s20"})
        self.assertIn("Certificate for appeal to the Supreme Court.- Every High Court", evidence[0].metadata["chunk_text"])

    def test_evidence_coverage_cutoff_is_inclusive_and_next_day_is_excluded(self):
        self.assertEqual(
            [row["version_id"] for row in self.corpus.select("2026-05-01", ["134A"])],
            ["134A_44th_s20"],
        )
        selected, excluded = self.corpus.select_with_exclusions("2026-05-02", ["134A"])
        self.assertEqual(selected, [])
        self.assertIn("beyond_evidence_coverage", {row["exclusion_reason"] for row in excluded})

    def test_source_locators_and_uninspected_gazette_gap_are_explicit(self):
        pre = self.by_id["134A_pre_44th"]
        inserted = self.by_id["134A_44th_s20"]
        self.assertIn("PDF p. 87", pre["source_reference"]["page_or_locator"])
        self.assertEqual(pre["source_reference"]["end_boundary_evidence"]["effective_date"], "1979-08-01")
        self.assertIn("PDF p. 9", inserted["source_reference"]["page_or_locator"])
        self.assertEqual(inserted["source_reference"]["commencement_evidence"]["effective_date"], "1979-08-01")
        self.assertEqual(inserted["evidence_coverage"]["verified_through"], "2026-05-01")
        self.assertTrue(any("Gazette commencement notification facsimile" in gap
                            for gap in inserted["source_reference"]["unresolved_evidence_gaps"]))

    def test_system_c_uses_article_134a_text_only_on_and_after_insertion(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            prompts = []
            result = run_experiment(
                "TEST-134A-AFTER", "What does Article 134A provide?", "1979-08-01",
                GenerationSettings(), "test-key", self.corpus,
                generate=lambda prompt, settings, api_key: prompts.append(prompt) or "Synthetic test answer.",
                output_path=Path(temp_dir) / "after.jsonl",
            )
            self.assertEqual(result["run_status"], "succeeded")
            self.assertEqual(result["selected_version_ids"], ["134A_44th_s20"])
            self.assertTrue(result["retrieved_chunk_ids"])
            self.assertEqual(len(prompts), 1)
            self.assertIn("134A. Certificate for appeal", prompts[0])

            prompts.clear()
            before = run_experiment(
                "TEST-134A-BEFORE", "What does Article 134A provide?", "1979-07-31",
                GenerationSettings(), "test-key", self.corpus,
                generate=lambda prompt, settings, api_key: prompts.append(prompt) or "must not run",
                output_path=Path(temp_dir) / "before.jsonl",
            )
            self.assertEqual(before["run_status"], "abstained")
            self.assertEqual(before["selected_version_ids"], ["134A_pre_44th"])
            self.assertEqual(before["abstention_reason"], "provision_not_in_force")
            self.assertEqual(before["temporal_state"], "verified_not_in_force_state")
            self.assertEqual(before["retrieved_chunk_ids"], [])
            self.assertEqual(prompts, [])


if __name__ == "__main__":
    unittest.main()
