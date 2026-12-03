"""Tests for the Constitution-wide evidence catalogue."""

from __future__ import annotations

import copy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from systems.constitution_catalogue import (  # noqa: E402
    CatalogueError,
    load_catalogue,
    validate_catalogue,
)


class CatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = load_catalogue()

    def test_headline_counts(self):
        counts = self.catalogue.counts
        self.assertEqual(counts["amendment_acts_in_scope"], 106)
        self.assertEqual(counts["article_identifiers"], 506)
        self.assertEqual(counts["article_identifiers_with_text"], 493)
        self.assertEqual(counts["article_identifiers_without_text"], 13)
        self.assertEqual(counts["schedules"], 12)
        self.assertEqual(counts["provision_records"], 2744)
        self.assertEqual(counts["provision_records_with_text"], 2731)

    def test_every_amendment_act_is_present_once(self):
        numbers = [row["amendment_number"] for row in self.catalogue.amendments]
        self.assertEqual(numbers, list(range(1, 107)))

    def test_all_amendment_events_remain_unverified_candidates(self):
        events = self.catalogue.amendment_events
        self.assertEqual(len(events), 483)
        self.assertTrue(all(row["verification_status"] == "unverified_candidate" for row in events))
        self.assertTrue(all(row["provenance"] for row in events))

    def test_event_dates_are_only_candidates(self):
        dated = [row for row in self.catalogue.amendment_events if row["effective_from_candidate"]]
        self.assertEqual(len(dated), 267)
        for row in dated:
            from datetime import date
            date.fromisoformat(row["effective_from_candidate"])
            self.assertFalse(row["verification_status"] == "verified")

    def test_first_amendment_article_85_is_a_candidate(self):
        events = self.catalogue.events_for_article("85")
        self.assertTrue(events)
        first = next(row for row in events if row["amendment_number"] == 1)
        self.assertEqual(first["source_section"], "6")
        self.assertTrue(first["has_primary_act_text"])
        self.assertEqual(first["verification_status"], "unverified_candidate")

    def test_verified_dataset_contains_sixteen_bounded_versions(self):
        verified = self.catalogue.verified_versions()
        self.assertEqual(len(verified), 16)
        self.assertEqual(
            {row["article_number"] for row in verified},
            {"174", "85", "134A", "39A", "43A", "48A", "52", "56", "57", "63"},
        )
        self.assertTrue(all(row["verification_status"] == "verified" for row in verified))
        self.assertEqual(
            {row["version_id"] for row in verified},
            {"174_original_1949", "174_first_amendment_s8",
             "85_original_1949", "85_first_amendment_s6",
             "134A_pre_44th", "134A_44th_s20",
             "39A_pre_42nd", "39A_42nd_s8",
             "43A_pre_42nd", "43A_42nd_s9",
             "48A_pre_42nd", "48A_42nd_s10", "52_original_1949",
             "56_original_1949", "57_original_1949", "63_original_1949"},
        )

    def test_partial_versions_stay_partial(self):
        partial = self.catalogue.partially_verified_versions()
        self.assertEqual(len(partial), 4)
        self.assertEqual({row["article_number"] for row in partial}, {"21A", "45"})

    def test_current_text_gaps_are_explicit(self):
        gaps = self.catalogue.data["current_text_gaps"]
        self.assertEqual(len(gaps), 13)
        self.assertIn("370", {row["article_number"] for row in gaps})

    def test_acts_without_any_local_evidence(self):
        missing = self.catalogue.data["acts_without_local_pdf_or_note_evidence"]
        self.assertEqual(len(missing), 25)
        self.assertIn(2, missing)
        self.assertIn(100, missing)

    def test_closed_set_candidates_use_only_local_acts(self):
        local_acts = {
            row["amendment_number"] for row in self.catalogue.amendments
            if row["local_text_extractable"]
        }
        closed = set(self.catalogue.data["closed_set_candidate_articles"])
        self.assertEqual(len(closed), 87)
        for article in closed:
            events = self.catalogue.events_for_article(article)
            self.assertTrue(events)
            self.assertTrue({row["amendment_number"] for row in events} <= local_acts)

    def test_coverage_summary_is_not_promotional(self):
        summary = self.catalogue.coverage_summary()
        self.assertEqual(summary["verified_historical_versions"], 16)
        self.assertEqual(summary["verified_historical_article_count"], 10)
        self.assertLess(summary["articles_with_amendment_evidence_pct"], 100)

    def test_tampered_status_is_rejected(self):
        data = copy.deepcopy(self.catalogue.data)
        data["status"] = "verified"
        self.assertIn("catalogue must not claim legal verification", validate_catalogue(data))

    def test_verified_event_is_rejected(self):
        data = copy.deepcopy(self.catalogue.data)
        data["amendment_events"][0]["verification_status"] = "verified"
        errors = validate_catalogue(data)
        self.assertTrue(any("must remain an unverified candidate" in error for error in errors))

    def test_missing_file_raises(self):
        with self.assertRaises(CatalogueError):
            load_catalogue(ROOT / "processed" / "canonical" / "does_not_exist.json")


if __name__ == "__main__":
    unittest.main()
