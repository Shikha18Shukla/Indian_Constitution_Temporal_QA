"""Tests for explicit System C temporal-resolution states."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from systems.generation_settings import GenerationSettings
from systems.system_c import run_experiment
from systems.temporal_corpus import TemporalCorpus, load_temporal_corpus
from systems.temporal_states import TemporalResolutionState


ROOT = Path(__file__).resolve().parents[1]
RUNTIME_DATASET = ROOT / "processed" / "canonical" / "article_versions_verified.json"


def synthetic_omission_record() -> dict:
    """A fictional fixture only; it is not evidence of a real amendment."""
    return {
        "article_number": "999",
        "version_id": "SYNTHETIC_OMITTED_v1",
        "text": None,
        "effective_from": "2020-01-01",
        "effective_to": None,
        "source_amendment": {
            "amendment_number": 998,
            "title": "Synthetic test amendment only",
            "act_date": "2019-01-01",
        },
        "source_section": "Synthetic section; test fixture only",
        "source_reference": {
            "source_document": "SYNTHETIC FIXTURE ONLY",
            "page_or_locator": "No legal source; test fixture.",
            "commencement_evidence": {
                "source_document": "SYNTHETIC FIXTURE ONLY",
                "page_or_locator": "No legal source; test fixture.",
                "effective_date": "2020-01-01",
            },
        },
        "operation_type": "omitted",
        "verification_status": "verified",
        "verification_notes": "Synthetic omission fixture only; not real legal history.",
        "provision_status": "omitted",
        "evidence_coverage": {
            "verified_through": "2099-12-31",
            "source_references": [{
                "source_document": "SYNTHETIC FIXTURE ONLY",
                "page_or_locator": "No legal source; test fixture.",
                "claim": "Synthetic test coverage only; not legal evidence.",
            }],
        },
    }


class TemporalStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus = load_temporal_corpus(RUNTIME_DATASET)

    def run_mocked(self, question_id, question, reference_date, corpus=None):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_experiment(
                question_id, question, reference_date, GenerationSettings(), "mock-key",
                corpus or self.corpus,
                generate=lambda *args: "Synthetic test answer.",
                output_path=Path(tmp) / "runs.jsonl",
            )
            return json.loads(json.dumps(result))

    def test_article_134a_before_insertion_is_not_yet_inserted_and_no_text_escapes(self):
        result = self.run_mocked(
            "STATE-134A-PRE", "What does Article 134A provide?", "1979-07-31"
        )
        self.assertEqual(result["temporal_resolution"]["state"], TemporalResolutionState.NOT_YET_INSERTED.value)
        self.assertEqual(result["selected_version_ids"], ["134A_pre_44th"])
        self.assertEqual(result["retrieved_chunks"], [])
        self.assertEqual(result["run_status"], "abstained")
        self.assertEqual(result["temporal_resolution"]["version_ids"], ["134A_pre_44th"])

    def test_article_134a_after_insertion_is_verified_and_retrieved(self):
        result = self.run_mocked(
            "STATE-134A-POST", "What does Article 134A provide?", "1979-08-01"
        )
        self.assertEqual(result["temporal_resolution"]["state"], TemporalResolutionState.IN_FORCE_VERIFIED.value)
        self.assertEqual(result["selected_version_ids"], ["134A_44th_s20"])
        self.assertTrue(result["retrieved_chunks"])
        self.assertEqual(result["temporal_resolution"]["version_ids"], ["134A_44th_s20"])

    def test_synthetic_omission_is_distinct_from_not_yet_inserted(self):
        fixture = synthetic_omission_record()
        fixture_corpus = TemporalCorpus("synthetic-omission-only", (fixture,))
        result = self.run_mocked(
            "STATE-SYNTHETIC-OMITTED", "What does Article 999 provide?", "2025-01-01",
            fixture_corpus,
        )
        self.assertEqual(result["temporal_resolution"]["state"], TemporalResolutionState.OMITTED_OR_REPEALED.value)
        self.assertEqual(result["retrieved_chunks"], [])
        self.assertEqual(result["run_status"], "abstained")

    def test_synthetic_repeal_fixture_maps_to_omitted_or_repealed_state(self):
        fixture = synthetic_omission_record()
        fixture.update({
            "article_number": "998",
            "version_id": "SYNTHETIC_REPEALED_v1",
            "verification_notes": "Synthetic repeal fixture only; not real legal history.",
        })
        fixture_corpus = TemporalCorpus("synthetic-repeal-only", (fixture,))
        result = self.run_mocked(
            "STATE-SYNTHETIC-REPEALED", "What does Article 998 provide?", "2025-01-01",
            fixture_corpus,
        )
        self.assertEqual(result["temporal_resolution"]["state"], TemporalResolutionState.OMITTED_OR_REPEALED.value)
        self.assertEqual(result["retrieved_chunks"], [])
        self.assertEqual(result["run_status"], "abstained")

    def test_partial_version_is_historical_text_unverified(self):
        result = self.run_mocked(
            "STATE-21A-PARTIAL", "What does Article 21A provide?", "2020-01-01"
        )
        self.assertEqual(result["temporal_resolution"]["state"], TemporalResolutionState.HISTORICAL_TEXT_UNVERIFIED.value)
        self.assertEqual(result["retrieved_chunks"], [])

    def test_missing_timeline_is_evidence_unavailable_not_nonexistence(self):
        result = self.run_mocked(
            "STATE-NO-TIMELINE", "What does Article 999 provide?", "2020-01-01"
        )
        self.assertEqual(result["temporal_resolution"]["state"], TemporalResolutionState.EVIDENCE_UNAVAILABLE.value)
        self.assertIn("does not establish", result["temporal_resolution"]["explanation"])

    def test_missing_coverage_is_evidence_unavailable(self):
        source = next(row for row in self.corpus.records if row["version_id"] == "174_first_amendment_s8")
        candidate = dict(source)
        candidate.pop("evidence_coverage")
        result = self.run_mocked(
            "STATE-MISSING-COVERAGE", "What does Article 174 provide?", "2020-01-01",
            TemporalCorpus("synthetic-missing-coverage", (candidate,)),
        )
        self.assertEqual(result["temporal_resolution"]["state"], TemporalResolutionState.EVIDENCE_UNAVAILABLE.value)
        self.assertEqual(result["abstention_reason"], "missing_evidence_coverage")
        self.assertEqual(result["retrieved_chunks"], [])

    def test_date_after_evidence_cutoff_is_outside_evidence_coverage(self):
        result = self.run_mocked(
            "STATE-174-CUTOFF", "What does Article 174 provide?", "2026-05-02"
        )
        self.assertEqual(result["temporal_resolution"]["state"], TemporalResolutionState.OUTSIDE_EVIDENCE_COVERAGE.value)
        self.assertEqual(result["retrieved_chunks"], [])
        self.assertEqual(result["run_status"], "abstained")

    def test_two_date_comparison_reports_state_independently_for_each_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_experiment(
                "STATE-COMPARE-85", "Compare Article 85 on the two dates.", "1951-06-17",
                GenerationSettings(), "mock-key", self.corpus,
                generate=lambda *args: "Synthetic comparison answer.",
                output_path=Path(tmp) / "runs.jsonl", comparison_date="1951-06-18",
            )
        self.assertEqual(result["temporal_resolution"]["state"], TemporalResolutionState.IN_FORCE_VERIFIED.value)
        self.assertEqual(result["comparison_temporal_resolution"]["state"], TemporalResolutionState.IN_FORCE_VERIFIED.value)
        self.assertEqual(result["selected_version_ids"], ["85_original_1949"])
        self.assertEqual(result["comparison_selected_version_ids"], ["85_first_amendment_s6"])

    def test_all_six_public_state_codes_are_distinct(self):
        self.assertEqual(
            {state.value for state in TemporalResolutionState},
            {
                "not_yet_inserted", "in_force_verified", "omitted_or_repealed",
                "historical_text_unverified", "evidence_unavailable",
                "outside_evidence_coverage",
            },
        )


if __name__ == "__main__":
    unittest.main()
