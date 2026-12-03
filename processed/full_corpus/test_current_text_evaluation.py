"""Integrity tests for the separate extracted-text diagnostic set."""
import hashlib
import unittest

from build_current_text_evaluation import build_evaluation_set
from run_current_text_evaluation import CHUNK_CITATION
from reconcile_citation_diagnostics import classify_citations


def candidate(provision_id, text, page, **extra):
    return {
        "record_type": "provision",
        "provision_id": provision_id,
        "provision_type": extra.get("provision_type", "article"),
        "extracted_text": text,
        "source_document": "raw/constitution/Constitution_of_India_2024.pdf",
        "source_sha256": "a" * 64,
        "pdf_pages": [page],
        "source_locator": f"PDF p. {page}",
        "extraction_status": "text_extracted_unreviewed",
        "legal_verification_status": "unverified",
    }


class CurrentTextEvaluationTests(unittest.TestCase):
    def test_citation_pattern_counts_only_real_retrieval_chunk_ids(self):
        answer = "Claim [fulltext-0123456789abcdef01234567], clause (a), list [1], fake [not-a-chunk]."
        self.assertEqual(CHUNK_CITATION.findall(answer), ["fulltext-0123456789abcdef01234567"])
        self.assertEqual(
            classify_citations(answer, {"fulltext-0123456789abcdef01234567"}),
            "all_resolve_to_retrieved_chunks",
        )
        self.assertEqual(
            classify_citations("Claim [chunk-0123456789abcdef01234567].", set()),
            "one_or_more_unresolved",
        )

    def test_builds_exact_evidence_links_and_does_not_create_gold_answer(self):
        text = "Article 999. Example text."
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        probes = [{
            "probe_id": "RP001", "probe_category": "direct_article",
            "question": "What does Article 999 say?", "reference_date": "2026-05-01",
            "target_candidate_provision_ids": ["article:999"],
            "candidate_text_sha256s": [digest],
        }]
        result = build_evaluation_set(probes, [candidate("article:999", text, 44)])
        question = result["questions"][0]
        self.assertEqual(question["question_id"], "CT001")
        self.assertEqual(question["expected_evidence"][0]["evidence_text"], text)
        self.assertEqual(question["expected_evidence"][0]["source_pdf_pages"], [44])
        self.assertEqual(question["expected_evidence"][0]["verification_status"], "unverified")
        self.assertIsNone(question["expected_answer"])
        self.assertEqual(question["answer_correctness_status"], "not_adjudicated_source_text_unverified")

    def test_refuses_missing_or_ambiguous_evidence_links(self):
        digest = hashlib.sha256(b"source").hexdigest()
        probe = {"probe_id":"RP1","question":"Q","reference_date":"2026-05-01",
                 "target_candidate_provision_ids":["article:1"],"candidate_text_sha256s":[digest]}
        with self.assertRaisesRegex(ValueError, "source passage not found"):
            build_evaluation_set([probe], [])
        rows = [candidate("article:1", "source", 1), candidate("article:1", "source", 2)]
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            build_evaluation_set([probe], rows)


if __name__ == "__main__":
    unittest.main()
