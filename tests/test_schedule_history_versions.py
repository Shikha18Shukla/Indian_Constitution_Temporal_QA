import json
import tempfile
import unittest
from pathlib import Path

from processed.full_corpus.validate_schedule_history_versions import validate
from systems.generation_settings import GenerationSettings
from systems.temporal_corpus import load_temporal_corpus
from systems.temporal_index import TemporalArticleIndex
from systems.system_c import identify_provision_ids, run_experiment

ROOT = Path(__file__).resolve().parents[1]
SCHEDULE_DATASET = ROOT / "processed" / "full_corpus" / "schedule_history_versions.json"


class ScheduleHistoryVersionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus = load_temporal_corpus()
        cls.schedule_only = load_temporal_corpus(SCHEDULE_DATASET)
        cls.records = {row["version_id"]: row for row in cls.schedule_only.records}

    def test_validator_and_record_counts(self):
        self.assertEqual(validate(), [])
        dataset = json.loads(SCHEDULE_DATASET.read_text(encoding="utf-8"))
        whole = [r for r in dataset["records"] if r["record_level"] == "whole_schedule"]
        entries = [r for r in dataset["records"] if r["record_level"] == "entry"]
        self.assertEqual(len(whole), 2)
        self.assertEqual(len(entries), 38)
        self.assertEqual({r["provision_id"] for r in whole}, {"schedule:first", "schedule:fourth"})
        self.assertTrue(all(r["verification_status"] == "verified" for r in dataset["records"]))
        self.assertTrue(all(r["effective_from"] == "1956-11-01" for r in dataset["records"]))
        first = [r for r in dataset["records"] if r["provision_id"].startswith("schedule:first")]
        fourth = [r for r in dataset["records"] if r["provision_id"].startswith("schedule:fourth")]
        self.assertEqual(len(first), 21)
        self.assertEqual(len(fourth), 19)
        self.assertTrue(all(r["effective_to"] == "1959-10-01" for r in first))
        self.assertTrue(all(r["evidence_coverage"]["verified_through"] == "1959-09-30" for r in first))
        self.assertTrue(all(r["effective_to"] == "1960-04-01" for r in fourth))
        self.assertTrue(all(r["evidence_coverage"]["verified_through"] == "1960-03-31" for r in fourth))

    def test_whole_text_is_complete_and_pre_1959_entries(self):
        whole = self.records["schedule_first_7th_s2_1956"]["text"]
        for name in ("Andhra Pradesh", "Assam", "Bihar", "Bombay", "Kerala", "Madhya Pradesh",
                     "Madras", "Mysore", "Orissa", "Punjab", "Rajasthan", "Uttar Pradesh",
                     "West Bengal", "Jammu and Kashmir", "Delhi", "Himachal Pradesh",
                     "Manipur", "Tripura", "The Andaman and Nicobar Islands",
                     "The Laccadive, Minicoy and Amindivi Islands"):
            self.assertIn(name, whole)
        # The 1959 transfer language must not leak into the pre-1959 text.
        self.assertNotIn("Rajasthan and Madhya Pradesh (Transfer of Territories) Act, 1959", whole)
        mp = self.records["schedule_first_7th_s2_1956_state_6"]["text"]
        raj = self.records["schedule_first_7th_s2_1956_state_11"]["text"]
        self.assertTrue(mp.endswith("States Reorganisation Act, 1956."))
        self.assertTrue(raj.endswith("States Reorganisation Act, 1956."))

    def test_boundaries_before_on_and_after(self):
        cases = {
            "1956-10-31": 0,
            "1956-11-01": 21,
            "1957-06-01": 21,
            "1959-09-30": 21,
            "1959-10-01": 0,
            "1959-10-02": 0,
            "2020-01-01": 0,
        }
        for day, expected in cases.items():
            with self.subTest(day=day):
                selected = self.schedule_only.select(day, provision_ids=["schedule:first"])
                self.assertEqual(len(selected), expected)

    def test_fourth_schedule_boundaries_and_total(self):
        for day, expected in (("1956-10-31", 0), ("1956-11-01", 19),
                              ("1960-03-31", 19), ("1960-04-01", 0)):
            with self.subTest(day=day):
                selected = self.schedule_only.select(day, provision_ids=["schedule:fourth"])
                self.assertEqual(len(selected), expected)
        whole = self.records["schedule_fourth_7th_s3_1956"]["text"]
        self.assertIn("Total: 220", whole)
        self.assertIn("7. Madras: 17", whole)
        madras = self.records["schedule_fourth_7th_s3_1956_entry_7"]["text"]
        self.assertEqual(madras, "7. Madras: 17")

    def test_entry_selection_excludes_siblings(self):
        selected = self.schedule_only.select(
            "1957-06-01", provision_ids=["schedule:first/states/5"])
        self.assertEqual(
            [row["version_id"] for row in selected],
            ["schedule_first_7th_s2_1956", "schedule_first_7th_s2_1956_state_5"],
        )

    def test_article_clause_selection_still_returns_containing_article(self):
        # Regression guard for the provision-matching fix: a descendant
        # request must still select the whole-article record.
        selected = self.corpus.select("2020-01-01", provision_ids=["article:174/(1)"])
        self.assertEqual([row["version_id"] for row in selected], ["174_first_amendment_s8"])

    def test_unsupported_schedule_history_abstains(self):
        for question, day in (
            ("What does the Second Schedule provide?", "1957-06-01"),
            ("What does the First Schedule provide?", "1956-10-31"),
            ("What does the First Schedule provide?", "1959-10-01"),
            ("What does the First Schedule provide?", "2020-01-01"),
        ):
            with self.subTest(question=question, day=day):
                self.assertEqual(
                    self.corpus.select(day, provision_ids=identify_provision_ids(question)), [])
                called = []
                with tempfile.TemporaryDirectory() as directory:
                    result = run_experiment(
                        question_id="SCHEDULE-ABSTAIN",
                        question=question,
                        reference_date=day,
                        settings=GenerationSettings(),
                        api_key="not-used",
                        corpus=self.corpus,
                        generate=lambda *args: called.append(args) or "must not run",
                        output_path=Path(directory) / "runs.jsonl",
                    )
                self.assertEqual(result["run_status"], "abstained")
                self.assertTrue(result["abstention_status"])
                self.assertEqual(result["retrieved_chunk_ids"], [])
                self.assertFalse(called)

    def test_verified_first_schedule_reaches_generation_only_in_interval(self):
        prompts = []

        def fake_generate(prompt, settings, api_key):
            prompts.append(prompt)
            return "Kerala entry cited."

        with tempfile.TemporaryDirectory() as directory:
            result = run_experiment(
                question_id="SCHEDULE-FIRST-1957",
                question="Which territories comprise Kerala in the First Schedule?",
                reference_date="1957-06-01",
                settings=GenerationSettings(),
                api_key="fake-for-test",
                corpus=self.corpus,
                generate=fake_generate,
                output_path=Path(directory) / "runs.jsonl",
            )
        self.assertEqual(result["run_status"], "succeeded")
        self.assertIn("schedule_first_7th_s2_1956", result["selected_version_ids"])
        self.assertEqual(len(prompts), 1)
        self.assertIn("schedule_first_7th_s2_1956", prompts[0])
        self.assertIn("Kerala", prompts[0])
        self.assertIn("[1956-11-01, 1959-10-01)", prompts[0])

    def test_citation_diagnostics_recorded_without_changing_status(self):
        selected = self.corpus.select("1957-06-01", provision_ids=["schedule:first"])
        chunk_id = TemporalArticleIndex(selected, "1957-06-01").chunks[0]["chunk_id"]
        outcomes = {
            "valid": f"Answer [{chunk_id}].",
            "missing": "Answer with no citation.",
            "invalid": "Answer [temporal-000000000000000000000000].",
        }
        for label, answer in outcomes.items():
            with self.subTest(label=label):
                with tempfile.TemporaryDirectory() as directory:
                    result = run_experiment(
                        question_id=f"SCHEDULE-CITE-{label}",
                        question="Which territories comprise Kerala in the First Schedule?",
                        reference_date="1957-06-01",
                        settings=GenerationSettings(),
                        api_key="fake-for-test",
                        corpus=self.corpus,
                        generate=lambda *args, a=answer: a,
                        output_path=Path(directory) / "runs.jsonl",
                    )
                self.assertEqual(result["run_status"], "succeeded")
                if label == "valid":
                    self.assertEqual(result["citation_validation"], "valid")
                    self.assertEqual(result["cited_chunk_ids"], [chunk_id])
                elif label == "missing":
                    self.assertEqual(result["citation_validation"], "missing_citation")
                else:
                    self.assertEqual(result["citation_validation"], "invalid_citation_present")
                    self.assertEqual(result["invalid_citation_ids"],
                                     ["temporal-000000000000000000000000"])

    def test_audit_schedule_candidates_refused_by_index(self):
        audit = [row for row in self.corpus.candidates_for(provision_ids=["schedule:first"])
                 if row.get("record_type") == "audit_only_current_text_candidate"]
        self.assertTrue(audit)
        with self.assertRaisesRegex(ValueError, "non-verified"):
            TemporalArticleIndex(audit[:1], "1957-06-01")

    def test_index_evidence_uses_whole_schedule_chunks(self):
        # Ranked path (2026-12-05 integration): the whole-Schedule chunks
        # form the exact-provision tier and lead the evidence; remaining
        # top-K slots are filled by ranked entry chunks. Default top_k=5.
        selected = self.corpus.select("1959-09-30", provision_ids=["schedule:first"])
        index = TemporalArticleIndex(selected, "1959-09-30")
        evidence = index.search(
            "Which territories comprise Kerala in the First Schedule?",
            provision_ids=["schedule:first"],
        )
        self.assertEqual(len(evidence), 5)
        self.assertTrue(all(item.metadata["version_id"] == "schedule_first_7th_s2_1956"
                            for item in evidence[:3]))
        self.assertTrue(all(item.article_match for item in evidence[:3]))
        self.assertTrue(all(item.metadata["verification_status"] == "verified" for item in evidence))

    def test_canonical_article_dataset_still_loads_unchanged(self):
        article_corpus = load_temporal_corpus(
            ROOT / "processed" / "canonical" / "article_versions_verified_v2.json")
        self.assertEqual(len(article_corpus.records), 36)
        self.assertEqual(
            [row["version_id"] for row in article_corpus.select("2024-01-01", article_numbers=["50"])],
            ["50_original_1949"])
        self.assertEqual(
            [row["version_id"] for row in article_corpus.select("2024-01-01", article_numbers=["51"])],
            ["51_original_1949"])
        self.assertTrue(all(row.get("article_number") for row in article_corpus.records))


if __name__ == "__main__":
    unittest.main()
