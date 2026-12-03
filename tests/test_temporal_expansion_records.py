"""Regression tests for the bounded source-reviewed Article expansion."""

from __future__ import annotations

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
DATASET_PATH = ROOT / "processed" / "canonical" / "article_versions_verified.json"
SCHEMA_PATH = ROOT / "processed" / "canonical" / "article_versions_dataset.schema.json"


class TemporalExpansionRecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
        cls.corpus = load_temporal_corpus(DATASET_PATH)
        cls.records = cls.dataset["records"]
        cls.by_id = {record["version_id"]: record for record in cls.records}

    def test_expansion_dataset_validates_and_contains_only_reviewed_candidates(self):
        self.assertEqual(validate_dataset(self.dataset, SCHEMA_PATH), [])
        self.assertTrue({
            "39A_pre_42nd", "39A_42nd_s8", "43A_pre_42nd", "43A_42nd_s9",
            "48A_pre_42nd", "48A_42nd_s10", "52_original_1949",
            "56_original_1949", "57_original_1949", "63_original_1949",
        } <= self.by_id.keys())
        self.assertNotIn("51A_42nd_s11", self.by_id)
        self.assertEqual(
            sum(record["verification_status"] == "verified" for record in self.records), 16
        )
        self.assertEqual(
            sum(record["verification_status"] == "partially_verified" for record in self.records), 4
        )

    def test_inserted_articles_have_exact_half_open_transition(self):
        for article, version_id in (
            ("39A", "39A_42nd_s8"),
            ("43A", "43A_42nd_s9"),
            ("48A", "48A_42nd_s10"),
        ):
            with self.subTest(article=article):
                before = self.corpus.select("1977-01-02", [article])
                on = self.corpus.select("1977-01-03", [article])
                self.assertEqual(len(before), 1)
                self.assertEqual(before[0]["provision_status"], "not_in_force")
                self.assertIsNone(before[0]["text"])
                self.assertEqual([row["version_id"] for row in on], [version_id])
                self.assertEqual(on[0]["operation_type"], "inserted")

    def test_ineligible_preinsertion_state_never_reaches_index_or_generator(self):
        for article in ("39A", "43A", "48A"):
            with self.subTest(article=article), tempfile.TemporaryDirectory() as temp_dir:
                selected = self.corpus.select("1977-01-02", [article])
                index = TemporalArticleIndex(selected, "1977-01-02")
                self.assertEqual(index.chunks, [])
                calls = []
                result = run_experiment(
                    f"TEST-{article}-PRE", f"What does Article {article} provide?", "1977-01-02",
                    GenerationSettings(), "mock-key", self.corpus,
                    generate=lambda *args: calls.append(args) or "must not run",
                    output_path=Path(temp_dir) / "runs.jsonl",
                )
                self.assertEqual(result["run_status"], "abstained")
                self.assertEqual(result["abstention_reason"], "provision_not_in_force")
                self.assertEqual(result["retrieved_chunk_ids"], [])
                self.assertEqual(calls, [])

    def test_inserted_text_is_retrievable_only_after_boundary(self):
        for article, version_id in (
            ("39A", "39A_42nd_s8"),
            ("43A", "43A_42nd_s9"),
            ("48A", "48A_42nd_s10"),
        ):
            with self.subTest(article=article):
                selected = self.corpus.select("1977-01-03", [article])
                hits = TemporalArticleIndex(selected, "1977-01-03").search(
                    f"What does Article {article} provide?", article_numbers=[article]
                )
                self.assertTrue(hits)
                self.assertEqual({hit.metadata["version_id"] for hit in hits}, {version_id})
                self.assertEqual({hit.metadata["article_number"] for hit in hits}, {article})

    def test_article_52_baseline_uses_original_date_and_evidence_cutoff(self):
        selected = self.corpus.select("2026-05-01", ["52"])
        self.assertEqual([row["version_id"] for row in selected], ["52_original_1949"])
        self.assertEqual(selected[0]["effective_from"], "1950-01-26")
        self.assertIsNone(selected[0]["effective_to"])
        hits = TemporalArticleIndex(selected, "2026-05-01").search(
            "Who is provided for in Article 52?", article_numbers=["52"]
        )
        self.assertTrue(hits)
        self.assertEqual({hit.metadata["version_id"] for hit in hits}, {"52_original_1949"})
        self.assertIn("There shall be a President of India", hits[0].metadata["chunk_text"])
        beyond, excluded = self.corpus.select_with_exclusions("2026-05-02", ["52"])
        self.assertEqual(beyond, [])
        self.assertIn("beyond_evidence_coverage", {row["exclusion_reason"] for row in excluded})

    def test_new_records_retain_source_and_cutoff_provenance(self):
        for version_id in (
            "39A_42nd_s8", "43A_42nd_s9", "48A_42nd_s10", "52_original_1949",
            "56_original_1949", "57_original_1949", "63_original_1949",
        ):
            with self.subTest(version_id=version_id):
                record = self.by_id[version_id]
                reference = record["source_reference"]
                self.assertTrue(reference["source_document"])
                self.assertTrue(reference["page_or_locator"])
                self.assertEqual(
                    reference["commencement_evidence"]["effective_date"],
                    record["effective_from"],
                )
                self.assertEqual(record["evidence_coverage"]["verified_through"], "2026-05-01")
                self.assertTrue(record["evidence_coverage"]["source_references"])

    def test_partial_pilot_records_remain_ineligible(self):
        self.assertEqual(self.corpus.select("2020-01-01", ["21A"]), [])
        self.assertEqual(self.corpus.select("2020-01-01", ["45"]), [])

    def test_articles_56_57_and_63_are_source_backed_baselines(self):
        for article, version_id, passage in (
            ("56", "56_original_1949", "President shall hold office for a term of five years"),
            ("57", "57_original_1949", "be eligible for re-election to that office"),
            ("63", "63_original_1949", "There shall be a Vice-President of India"),
        ):
            with self.subTest(article=article):
                chosen = self.corpus.select("2026-05-01", [article])
                self.assertEqual([row["version_id"] for row in chosen], [version_id])
                hits = TemporalArticleIndex(chosen, "2026-05-01").search(
                    f"What does Article {article} say?", article_numbers=[article]
                )
                self.assertTrue(hits)
                self.assertEqual({hit.metadata["version_id"] for hit in hits}, {version_id})
                self.assertIn(passage, " ".join(hit.metadata["chunk_text"] for hit in hits))
                expired, excluded = self.corpus.select_with_exclusions("2026-05-02", [article])
                self.assertEqual(expired, [])
                self.assertIn("beyond_evidence_coverage", {x["exclusion_reason"] for x in excluded})


if __name__ == "__main__":
    unittest.main()
