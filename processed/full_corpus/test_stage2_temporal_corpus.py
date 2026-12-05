import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from processed.full_corpus.validate_stage2_temporal_corpus import validate
from systems.generation_settings import GenerationSettings
from systems.temporal_corpus import DEFAULT_DATASET_PATH, load_temporal_corpus
from systems.temporal_index import TemporalArticleIndex
from systems.system_c import run_experiment

ROOT = Path(__file__).resolve().parents[2]


class Stage2TemporalCorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(DEFAULT_DATASET_PATH.read_text(encoding="utf-8"))
        cls.corpus = load_temporal_corpus()

    def test_dataset_manifest_and_all_source_references_validate(self):
        self.assertEqual(validate(), [])
        self.assertEqual(self.manifest["dataset_id"], "indian-constitution-stage2-temporal-corpus-v1")
        self.assertEqual(self.manifest["interval_convention"], "[effective_from, effective_to)")

    def test_full_inventory_and_event_candidate_counts_are_reconciled(self):
        counts = self.manifest["counts"]
        self.assertEqual(counts["inventory_records"], 3304)
        self.assertEqual(counts["candidate_provision_records"], 2744)
        self.assertEqual(counts["temporal_event_candidate_records"], 1040)
        self.assertEqual(counts["temporal_event_type_counts"], {
            "amendment_act_source_slot": 106,
            "amendment_operation_candidate": 160,
            "amendment_section_locator_candidate": 654,
            "commencement_review": 106,
            "gazette_notification_lead": 14,
        })
        self.assertFalse(self.manifest["runtime_eligibility"]["audit_candidates_retrievable"])

    def test_runtime_corpus_is_broader_than_pilot_and_keeps_verified_gate(self):
        self.assertEqual(self.corpus.dataset_id, self.manifest["dataset_id"])
        # 36 canonical Article records + 40 verified Schedule records
        # (First: 1 whole + 20 entries; Fourth: 1 whole + 18 entries).
        self.assertEqual(len(self.corpus.records), 76)
        self.assertEqual(Counter(row["verification_status"] for row in self.corpus.records),
                         Counter({"verified": 69, "partially_verified": 7}))
        self.assertEqual(self.manifest["counts"]["runtime_version_records"], 36)
        self.assertEqual(self.manifest["counts"]["verified_schedule_versions"], 2)
        self.assertEqual(self.manifest["counts"]["verified_whole_schedule_versions"], 2)
        self.assertEqual(self.manifest["counts"]["verified_schedule_entry_versions"], 38)
        self.assertEqual(self.manifest["counts"]["runtime_verified_article_identifiers"], 15)
        self.assertEqual(self.manifest["counts"]["runtime_partially_verified_article_identifiers"], 3)
        self.assertEqual(len(self.corpus.audit_candidates), 2744)
        eligible = self.corpus.select("2020-01-01", article_numbers=["174"])
        self.assertEqual([row["version_id"] for row in eligible], ["174_first_amendment_s8"])

    def test_unverified_current_and_schedule_candidates_never_become_retrieval_text(self):
        eligible, excluded = self.corpus.select_with_exclusions("2020-01-01", article_numbers=["19"])
        self.assertEqual(eligible, [])
        self.assertTrue(excluded)
        self.assertTrue(all(row["exclusion_reason"] == "verification_status_below_threshold" for row in excluded))
        self.assertTrue(all("text" not in row for row in excluded))
        with self.assertRaisesRegex(ValueError, "non-verified"):
            TemporalArticleIndex(list(self.corpus.candidates_for(provision_ids=["article:19"])), "2020-01-01")

        schedule_candidates = self.corpus.candidates_for(provision_ids=["schedule:first"])
        self.assertTrue(schedule_candidates)
        schedule_eligible = self.corpus.select("2020-01-01", provision_ids=["schedule:first"])
        self.assertEqual(schedule_eligible, [])
        # Verified First Schedule records are now among the candidates, but
        # their interval ended 1959-10-01; audit candidates stay unverified.
        verified_schedule = [row for row in schedule_candidates
                             if row.get("record_level") in {"whole_schedule", "entry"}]
        self.assertEqual(len(verified_schedule), 21)
        self.assertTrue(all(row["verification_status"] == "verified" for row in verified_schedule))
        audit_schedule = [row for row in schedule_candidates
                          if row.get("record_type") == "audit_only_current_text_candidate"]
        self.assertTrue(audit_schedule)
        self.assertTrue(all(row["verification_status"] == "unverified" and "text" not in row
                            for row in audit_schedule))

    def test_article_19_abstains_without_sending_candidate_text_to_generation(self):
        called = []
        with tempfile.TemporaryDirectory() as directory:
            result = run_experiment(
                question_id="STAGE2-ARTICLE19",
                question="What does Article 19 provide?",
                reference_date="2020-01-01",
                settings=GenerationSettings(),
                api_key="not-used",
                corpus=self.corpus,
                generate=lambda *args: called.append(args) or "must not run",
                output_path=Path(directory) / "system_c.jsonl",
            )
        self.assertEqual(result["run_status"], "abstained")
        self.assertEqual(result["abstention_reason"], "no_verified_legal_version")
        self.assertEqual(result["retrieved_chunk_ids"], [])
        self.assertFalse(called)
        self.assertTrue(result["excluded_candidate_versions"])

    def test_schedule_history_abstains_without_candidate_text_reaching_generation(self):
        called = []
        with tempfile.TemporaryDirectory() as directory:
            result = run_experiment(
                question_id="STAGE2-SCHEDULE-FIRST",
                question="What does the First Schedule provide?",
                reference_date="2020-01-01",
                settings=GenerationSettings(),
                api_key="not-used",
                corpus=self.corpus,
                generate=lambda *args: called.append(args) or "must not run",
                output_path=Path(directory) / "system_c_schedule.jsonl",
            )
        self.assertEqual(result["run_status"], "abstained")
        self.assertEqual(result["abstention_reason"], "legal_interval_mismatch")
        self.assertEqual(result["retrieved_chunk_ids"], [])
        self.assertFalse(called)
        self.assertTrue(result["excluded_candidate_versions"])
        self.assertTrue(all("text" not in row for row in result["excluded_candidate_versions"]))
        # The verified 1956-1959 Schedule versions are excluded by date in
        # 2020, never by verification status, and never reach generation.
        self.assertTrue(any(row["verification_status"] == "verified"
                            and row["exclusion_reason"] == "legal_interval_mismatch"
                            for row in result["excluded_candidate_versions"]))

    def test_article_174_uses_only_verified_version_and_not_snapshot_candidate(self):
        eligible = self.corpus.select("2020-01-01", article_numbers=["174"])
        index = TemporalArticleIndex(eligible, "2020-01-01")
        evidence = index.search("What powers does the Governor have under Article 174?", article_numbers=["174"])
        self.assertTrue(evidence)
        self.assertEqual({item.metadata["version_id"] for item in evidence}, {"174_first_amendment_s8"})
        self.assertTrue(all(item.metadata["verification_status"] == "verified" for item in evidence))

    def test_article_334_verified_boundaries_select_exact_version(self):
        expected = {
            "1980-01-25": "334_45th_s2",
            "1989-12-19": "334_45th_s2",
            "1989-12-20": "334_62nd_s2",
            "2000-01-24": "334_62nd_s2",
            "2000-01-25": "334_79th_s2",
            "2010-01-24": "334_79th_s2",
            "2010-01-25": "334_95th_s2",
            "2020-01-24": "334_95th_s2",
            "2020-01-25": "334_104th_s2",
            "2026-05-01": "334_104th_s2",
        }
        for day, version_id in expected.items():
            with self.subTest(day=day):
                eligible = self.corpus.select(day, article_numbers=["334"])
                self.assertEqual([row["version_id"] for row in eligible], [version_id])
                self.assertTrue(all(row["verification_status"] == "verified" for row in eligible))

    def test_article_334_partial_intervals_abstain_before_1980(self):
        for day in ("1950-01-26", "1960-01-04", "1960-01-05", "1970-01-22", "1970-01-23", "1980-01-24"):
            with self.subTest(day=day):
                eligible, excluded = self.corpus.select_with_exclusions(day, article_numbers=["334"])
                self.assertEqual(eligible, [])
                self.assertTrue(excluded)
                self.assertTrue(any(row["verification_status"] == "partially_verified"
                                    for row in excluded))
                self.assertTrue(all(row["verification_status"] != "verified"
                                    or row["exclusion_reason"] == "legal_interval_mismatch"
                                    for row in excluded))
                called = []
                with tempfile.TemporaryDirectory() as directory:
                    result = run_experiment(
                        question_id=f"STAGE2-ARTICLE334-{day}",
                        question="What period did Article 334 prescribe on this date?",
                        reference_date=day,
                        settings=GenerationSettings(),
                        api_key="not-used",
                        corpus=self.corpus,
                        generate=lambda *args: called.append(args) or "must not run",
                        output_path=Path(directory) / "system_c_334.jsonl",
                    )
                self.assertEqual(result["run_status"], "abstained")
                self.assertTrue(result["abstention_status"])
                self.assertEqual(result["selected_version_ids"], [])
                self.assertEqual(result["retrieved_chunk_ids"], [])
                self.assertFalse(called)
                self.assertIn(result["temporal_state"], {
                    "historical_version_unverified", "no_version_for_reference_date",
                })

    def test_schedule_history_candidates_remain_unverified_and_non_retrievable(self):
        from processed.full_corpus.validate_schedule_history_candidates import validate as validate_schedule

        self.assertEqual(validate_schedule(), [])
        self.assertEqual(self.manifest["counts"]["schedule_history_candidate_records"], 1)
        self.assertEqual(self.manifest["counts"]["verified_schedule_versions"], 2)
        self.assertEqual(self.manifest["counts"]["verified_schedule_entry_versions"], 38)
        schedule_candidates = self.corpus.candidates_for(provision_ids=["schedule:first"])
        self.assertTrue(schedule_candidates)
        audit_schedule = [row for row in schedule_candidates
                          if row.get("record_type") == "audit_only_current_text_candidate"]
        self.assertTrue(audit_schedule)
        self.assertTrue(all(row["verification_status"] == "unverified" and "text" not in row
                            for row in audit_schedule))
        self.assertEqual(self.corpus.select("2020-01-01", provision_ids=["schedule:first"]), [])


if __name__ == "__main__":
    unittest.main()
