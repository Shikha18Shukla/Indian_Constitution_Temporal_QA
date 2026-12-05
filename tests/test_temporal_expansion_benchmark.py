import hashlib
import json
import unittest
from pathlib import Path

from systems.temporal_corpus import load_temporal_corpus

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "benchmark" / "questions_temporal_expansion_v1.json"
MANIFEST = ROOT / "benchmark" / "questions_temporal_expansion_v1_manifest.json"


class TemporalExpansionBenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = json.loads(BENCH.read_text(encoding="utf-8"))
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.corpus = load_temporal_corpus()
        cls.by_version = {r["version_id"]: r for r in cls.corpus.records}

    def test_manifest_hash_and_counts(self):
        digest = hashlib.sha256(BENCH.read_bytes()).hexdigest()
        self.assertEqual(digest, self.manifest["sha256"])
        self.assertEqual(self.manifest["question_count"], len(self.dataset["questions"]))
        self.assertEqual(self.manifest["question_count"], 28)

    def test_ids_unique_and_origins_labelled(self):
        ids = [q["question_id"] for q in self.dataset["questions"]]
        self.assertEqual(len(ids), len(set(ids)))
        for q in self.dataset["questions"]:
            self.assertIn(q["question_origin"],
                          {"manual_legal_question", "synthetic_diagnostic"})
            self.assertIn(q["expected_action"], {"answer", "abstain"})

    def test_every_gold_version_exists_and_text_matches_record(self):
        for q in self.dataset["questions"]:
            for evidence in q["gold_evidence"]:
                record = self.by_version[evidence["version_id"]]
                self.assertEqual(evidence["expected_text"], record.get("text"))
                self.assertEqual(evidence["effective_from"], record.get("effective_from"))
                self.assertEqual(evidence["provision_status"], record.get("provision_status"))
                self.assertTrue(evidence["source_reference"]["source_document"])
            if q["expected_action"] == "abstain":
                self.assertEqual(q["gold_evidence"], [])

    def test_required_question_types_present(self):
        types = {q["question_type"] for q in self.dataset["questions"]}
        for required in ("current_article", "historical_article", "amendment_operation",
                         "commencement", "inserted_provision", "omitted_provision",
                         "schedule_entry", "cross_article",
                         "unsupported_date_abstention", "unverified_interval_abstention"):
            self.assertIn(required, types)

    def test_frozen_benchmarks_untouched_ids(self):
        frozen = json.loads((ROOT / "benchmark" / "questions.json").read_text(encoding="utf-8"))
        frozen_ids = {q["question_id"] for q in frozen["questions"]}
        new_ids = {q["question_id"] for q in self.dataset["questions"]}
        self.assertFalse(frozen_ids & new_ids)


if __name__ == "__main__":
    unittest.main()
