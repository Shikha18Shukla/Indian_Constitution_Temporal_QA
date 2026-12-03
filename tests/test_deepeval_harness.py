import copy
import json
import tempfile
import unittest
from pathlib import Path

from evaluation.deepeval_harness import (
    METRIC_NAMES,
    aggregate_results,
    build_abstention_controls,
    build_dataset_snapshot,
    build_citation_test_case,
    build_test_case,
    metric_applicability,
    normalize_pipeline_result,
    score_metric_suite,
    temporal_assessment,
    execute_evaluation,
    validate_snapshot,
    validate_abstention_controls,
    write_dataset_snapshot,
    write_abstention_controls,
)


ROOT = Path(__file__).resolve().parents[1]


def fake_question():
    return {
        "question_id": "Q021",
        "question": "Under Article 174 on 17 June 1951, what is the session interval rule?",
        "reference_date": "1951-06-17",
        "expected_answer": "Six months shall not intervene between the specified sittings.",
        "expected_version_id": "v-original",
        "expected_evidence": [{"evidence_text": "Gold passage", "version_id": "v-original"}],
    }


def fake_pipeline_result():
    return {
        "question_id": "Q021",
        "run_status": "succeeded",
        "raw_answer": "Six months shall not intervene between the specified sittings.",
        "selected_version_ids": ["v-original"],
        "effective_intervals": [{
            "version_id": "v-original", "effective_from": "1950-01-26",
            "effective_to": "1951-06-18", "evidence_verified_through": "1951-06-17",
        }],
        "verification_statuses": [{"version_id": "v-original", "status": "verified"}],
        "retrieved_chunk_ids": ["temporal-000000000000000000000001"],
        "retrieved_chunks": [{
            "chunk_id": "temporal-000000000000000000000001", "chunk_text": "Actual retrieved legal passage",
            "version_id": "v-original", "article_number": "174", "retrieval_score": 1.0,
            "source_document": "Constitution source", "source_locator": "PDF p. 106",
        }],
        "source_provenance": [{"chunk_id": "temporal-000000000000000000000001", "version_id": "v-original"}],
        "abstention_status": False,
        "abstention_reason": None,
        "temporal_resolution": {"state": "verified_text"},
        "model_name": "test-model",
        "generation_settings": {"max_output_tokens": 1024},
        "retrieval_elapsed_seconds": 0.01,
        "generation_elapsed_seconds": 0.02,
    }


class FakeCase:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


class FakeMetric:
    def __init__(self, metric_key, score, success):
        self.metric_key = metric_key
        self.score = score
        self.success = success
        self.reason = "mocked local unit test"
        self.threshold = 0.7

    def measure(self, _case):
        return None


class DeepEvalHarnessTests(unittest.TestCase):
    def test_q032_is_frozen_as_separate_verified_cutoff_control(self):
        snapshot, manifest = build_abstention_controls(
            ROOT / "benchmark" / "questions.json",
            ROOT / "processed" / "canonical" / "article_versions_pilot.json",
        )
        self.assertEqual([row["question_id"] for row in snapshot["controls"]], ["Q032"])
        control = snapshot["controls"][0]
        self.assertEqual(control["reference_date"], "2026-05-02")
        self.assertEqual(control["verified_through"], "2026-05-01")
        self.assertEqual(control["expected_abstention_reason"], "beyond_evidence_coverage")
        self.assertEqual(manifest["control_count"], 1)
        self.assertEqual(control["coverage_version_id"], "174_first_amendment_s8")

    def test_abstention_control_snapshot_is_reproducible_and_integrity_checked(self):
        benchmark = ROOT / "benchmark" / "questions.json"
        canonical = ROOT / "processed" / "canonical" / "article_versions_pilot.json"
        with tempfile.TemporaryDirectory() as tmp:
            snapshot_path = Path(tmp) / "controls.json"
            manifest_path = Path(tmp) / "controls_manifest.json"
            manifest = write_abstention_controls(snapshot_path, manifest_path, benchmark, canonical)
            loaded = validate_abstention_controls(snapshot_path, manifest_path)
            self.assertEqual(manifest["control_ids"], ["Q032"])
            self.assertEqual([row["question_id"] for row in loaded["controls"]], ["Q032"])
            snapshot_path.write_text(snapshot_path.read_text(encoding="utf-8") + " ", encoding="utf-8")
            with self.assertRaises(Exception):
                validate_abstention_controls(snapshot_path, manifest_path)

    def test_abstention_control_requires_no_selected_version_chunks_or_prompt(self):
        controls, _ = build_abstention_controls(
            ROOT / "benchmark" / "questions.json",
            ROOT / "processed" / "canonical" / "article_versions_pilot.json",
        )
        control = controls["controls"][0]
        good = {
            "run_status": "abstained", "abstention_status": True,
            "abstention_reason": "beyond_evidence_coverage", "selected_version_ids": [],
            "retrieved_chunks": [], "retrieved_chunk_ids": [], "prompt": None,
        }
        result = execute_evaluation(
            {"questions": []}, {}, lambda _q, _p: good, FakeCase, [],
            Path(tempfile.gettempdir()) / "deepeval-control-test.jsonl", [control],
        )
        row = result["abstention_controls"][0]
        self.assertTrue(row["correct_abstention"])
        self.assertFalse(row["evidence_exposed_to_retrieval_or_generation"])
        self.assertEqual(result["summary"]["correct_abstention_control_count"], 1)

        leaked = {**good, "retrieved_chunk_ids": ["temporal-test"]}
        result = execute_evaluation(
            {"questions": []}, {}, lambda _q, _p: leaked, FakeCase, [],
            Path(tempfile.gettempdir()) / "deepeval-control-test.jsonl", [control],
        )
        self.assertFalse(result["abstention_controls"][0]["correct_abstention"])
        self.assertTrue(result["abstention_controls"][0]["evidence_exposed_to_retrieval_or_generation"])

    def test_pipeline_exception_is_preserved_as_failed_question_row(self):
        question = fake_question()

        def fail(_question, _path):
            raise TimeoutError("fixture timeout")

        result = execute_evaluation(
            {"questions": [question]}, {}, fail, FakeCase, [],
            Path(tempfile.gettempdir()) / "deepeval-failure-test.jsonl",
        )
        row = result["results"][0]
        self.assertEqual(row["question_id"], "Q021")
        self.assertEqual(row["pipeline_status"], "failed")
        self.assertIn("fixture timeout", row["error_message"])
        self.assertEqual(result["summary"]["pipeline_failed"], 1)

    def test_snapshot_uses_only_verified_answerable_article_174_questions(self):
        snapshot, manifest = build_dataset_snapshot(
            ROOT / "benchmark" / "questions.json",
            ROOT / "processed" / "canonical" / "article_versions_pilot.json",
        )
        self.assertEqual([q["question_id"] for q in snapshot["questions"]], [f"Q{i:03}" for i in range(21, 32)])
        self.assertEqual(manifest["question_count"], 11)
        self.assertEqual(snapshot["excluded_questions"][0]["question_id"], "Q032")
        for question in snapshot["questions"]:
            self.assertTrue(question["expected_answer"])
            self.assertTrue(question["expected_evidence"])
            self.assertEqual(question["expected_version_record"]["verification_status"], "verified")

    def test_snapshot_hashes_are_reproducible_and_source_files_unchanged(self):
        benchmark = ROOT / "benchmark" / "questions.json"
        canonical = ROOT / "processed" / "canonical" / "article_versions_pilot.json"
        before = (benchmark.read_bytes(), canonical.read_bytes())
        first, first_manifest = build_dataset_snapshot(benchmark, canonical)
        second, second_manifest = build_dataset_snapshot(benchmark, canonical)
        from evaluation.deepeval_harness import canonical_json_bytes, sha256_bytes
        self.assertEqual(sha256_bytes(canonical_json_bytes(first)), sha256_bytes(canonical_json_bytes(second)))
        self.assertEqual(first_manifest["question_snapshot_sha256"], second_manifest["question_snapshot_sha256"])
        self.assertEqual(before, (benchmark.read_bytes(), canonical.read_bytes()))

    def test_snapshot_writer_refuses_overwrite_and_validates_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "dataset.json"
            manifest = Path(tmp) / "manifest.json"
            write_dataset_snapshot(out, manifest, ROOT / "benchmark/questions.json",
                                  ROOT / "processed/canonical/article_versions_pilot.json")
            loaded, loaded_manifest = validate_snapshot(out, manifest)
            self.assertEqual(len(loaded["questions"]), 11)
            self.assertEqual(loaded_manifest["question_ids"][0], "Q021")
            with self.assertRaises(Exception):
                write_dataset_snapshot(out, manifest, ROOT / "benchmark/questions.json",
                                       ROOT / "processed/canonical/article_versions_pilot.json")

    def test_pipeline_result_conversion_preserves_actual_context_and_metadata(self):
        normalized = normalize_pipeline_result(fake_pipeline_result())
        case = build_test_case(fake_question(), fake_pipeline_result(), FakeCase)
        self.assertEqual(case.retrieval_context, ["Actual retrieved legal passage"])
        self.assertEqual(case.context, ["Gold passage"])
        self.assertEqual(normalized["retrieved_chunk_ids"], ["temporal-000000000000000000000001"])
        self.assertEqual(normalized["retrieved_chunks"][0]["version_id"], "v-original")
        self.assertEqual(normalized["source_provenance"][0]["chunk_id"], "temporal-000000000000000000000001")

    def test_citation_test_case_uses_only_resolved_answer_citations(self):
        result = fake_pipeline_result()
        result["raw_answer"] += " [temporal-000000000000000000000001]"
        case = build_citation_test_case(fake_question(), result, FakeCase)
        self.assertEqual(len(case.retrieval_context), 1)
        self.assertIn("source=Constitution source", case.retrieval_context[0])
        result["raw_answer"] = "Claim [temporal-000000000000000000000000]"
        self.assertIsNone(build_citation_test_case(fake_question(), result, FakeCase))

    def test_missing_expected_context_is_marked_for_reference_metrics(self):
        question = fake_question()
        question["expected_evidence"] = []
        applicability = metric_applicability(question, fake_pipeline_result())
        self.assertIsNotNone(applicability["ContextualPrecision"])
        self.assertIsNotNone(applicability["ContextualRecall"])
        self.assertIsNone(applicability["AnswerRelevancy"])

    def test_abstention_and_failure_are_not_converted_to_fake_test_cases(self):
        abstained = {**fake_pipeline_result(), "run_status": "abstained", "abstention_status": True,
                     "abstention_reason": "beyond_evidence_coverage"}
        self.assertIsNone(build_test_case(fake_question(), abstained, FakeCase))
        failed = {**fake_pipeline_result(), "run_status": "failed", "raw_answer": None}
        self.assertIsNone(build_test_case(fake_question(), failed, FakeCase))
        temporal = temporal_assessment(fake_question(), abstained)
        self.assertFalse(temporal["temporal_pass"])
        self.assertEqual(temporal["abstention_reason"], "beyond_evidence_coverage")

    def test_completed_textual_refusal_is_flagged_as_a_nonanswer_candidate(self):
        refusal = {**fake_pipeline_result(), "raw_answer": "The available verified temporal evidence is insufficient to answer."}
        self.assertTrue(normalize_pipeline_result(refusal)["content_refusal_candidate"])
        substantive = fake_pipeline_result()
        self.assertFalse(normalize_pipeline_result(substantive)["content_refusal_candidate"])

    def test_temporal_assessment_checks_version_interval_coverage_and_retrieved_evidence(self):
        result = fake_pipeline_result()
        assessment = temporal_assessment(fake_question(), result)
        self.assertTrue(assessment["temporal_pass"])
        result["retrieved_chunks"][0]["version_id"] = "wrong-version"
        self.assertFalse(temporal_assessment(fake_question(), result)["temporal_pass"])

    def test_pass_fail_scores_and_aggregation_are_explicit(self):
        metrics = [FakeMetric("AnswerRelevancy", 0.9, True), FakeMetric("Correctness", 0.4, False)]
        scored = score_metric_suite(FakeCase(), metrics, {name: None for name in METRIC_NAMES})
        self.assertEqual(scored["AnswerRelevancy"]["status"], "scored")
        self.assertFalse(scored["Correctness"]["success"])
        summary = aggregate_results([{
            "question_id": "Q021", "pipeline_status": "succeeded",
            "temporal": {"temporal_pass": True}, "metrics": scored,
        }])
        self.assertEqual(summary["per_metric"]["AnswerRelevancy"]["pass_rate"], 1.0)
        self.assertEqual(summary["per_metric"]["Correctness"]["fail_count"], 1)

    def test_temporal_invalid_or_nonverified_record_does_not_pass(self):
        result = fake_pipeline_result()
        result["verification_statuses"] = [{"version_id": "v-original", "status": "partially_verified"}]
        self.assertFalse(temporal_assessment(fake_question(), result)["temporal_pass"])


if __name__ == "__main__":
    unittest.main()
