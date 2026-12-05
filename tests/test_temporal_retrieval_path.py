"""Deployed System C retrieval path: ranking, top-K, tiers, temporal gate.

These tests exercise TemporalArticleIndex.search and run_experiment — the
exact code the application calls — with a deterministic fake embedder.
"""

import tempfile
import unittest
from pathlib import Path

from systems.generation_settings import GenerationSettings
from systems.static_index import SQLiteVectorIndex
from systems.system_c import run_experiment
from systems.temporal_corpus import TemporalCorpus, load_temporal_corpus
from systems.temporal_index import LEXICAL_RRF_WEIGHT, RRF_K, TemporalArticleIndex


def version(article="45", version_id="45_v1", text="45. Synthetic rule.",
            start="2000-01-01", end=None, coverage_through="2099-12-31"):
    source = {
        "source_document": f"SYNTHETIC TEST FIXTURE — {version_id}",
        "page_or_locator": "Synthetic fixture; not legal evidence.",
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
    return {
        "article_number": article,
        "version_id": version_id,
        "text": text,
        "effective_from": start,
        "effective_to": end,
        "source_amendment": None,
        "source_section": None,
        "source_reference": source,
        "evidence_coverage": {
            "verified_through": coverage_through,
            "source_references": [{
                "source_document": "SYNTHETIC TEST FIXTURE — coverage",
                "page_or_locator": "Synthetic fixture; not legal evidence.",
                "claim": "Synthetic fixture coverage through the stated test cutoff.",
            }],
        },
        "operation_type": "baseline",
        "verification_status": "verified",
        "verification_notes": "Synthetic test fixture; no legal verification claimed.",
        "provision_status": "in_force",
    }


class KeywordEmbedder:
    """Deterministic embedder: axis 0 = zebra, axis 1 = yak."""

    @staticmethod
    def _vec(text):
        lowered = text.casefold()
        return [1.0 if "zebra" in lowered else 0.0,
                1.0 if "yak" in lowered else 0.0,
                0.1]

    def embed_documents(self, texts):
        return [self._vec(t) for t in texts]

    def embed_query(self, text):
        return self._vec(text)


class TemporalRetrievalPathTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.out = Path(self.temp_dir.name) / "runs.jsonl"

    def test_rrf_constants_match_static_index_measured_implementation(self):
        self.assertEqual(RRF_K, SQLiteVectorIndex.RRF_K)
        self.assertEqual(LEXICAL_RRF_WEIGHT, SQLiteVectorIndex.LEXICAL_RRF_WEIGHT)

    def test_top_k_respected_within_exact_provision_tier(self):
        records = [
            version(version_id="45_old", text="45. zebra " + "filler " * 400,
                    start="2000-01-01", end="2010-01-01", coverage_through="2009-12-31"),
            version(version_id="45_new", text="45. yak " + "filler " * 400,
                    start="2010-01-01"),
        ]
        corpus = TemporalCorpus("synthetic", tuple(records))
        eligible = corpus.select("2005-01-01", article_numbers=["45"])
        index = TemporalArticleIndex(eligible, "2005-01-01", chunk_size=300, overlap=50)
        self.assertGreater(len(index.chunks), 2)
        evidence = index.search("zebra rule", top_k=2, article_numbers=["45"])
        self.assertEqual(len(evidence), 2)
        self.assertTrue(all(item.metadata["version_id"] == "45_old" for item in evidence))
        self.assertTrue(all(item.article_match for item in evidence))
        # Highest-ranked chunk is the zebra-bearing first chunk.
        self.assertEqual(evidence[0].metadata["text_offsets"][0], 0)

    def test_temporal_filter_precedes_ranking(self):
        records = [
            version(version_id="45_old", text="45. zebra text only in old version.",
                    start="2000-01-01", end="2010-01-01", coverage_through="2009-12-31"),
            version(version_id="45_new", text="45. yak text only in new version.",
                    start="2010-01-01"),
        ]
        corpus = TemporalCorpus("synthetic", tuple(records))
        # Even though "zebra" matches only the old text, at 2015 the index
        # must contain only the new version (filter runs before retrieval).
        eligible = corpus.select("2015-01-01", article_numbers=["45"])
        index = TemporalArticleIndex(eligible, "2015-01-01", embedder=KeywordEmbedder())
        evidence = index.search("zebra", top_k=5, article_numbers=["45"])
        self.assertTrue(evidence)
        self.assertTrue(all(item.metadata["version_id"] == "45_new" for item in evidence))
        self.assertIsNotNone(evidence[0].dense_rank)

    def test_dense_rank_populated_only_with_embedder(self):
        corpus = TemporalCorpus("synthetic", (version(text="45. zebra rule."),))
        plain = TemporalArticleIndex(corpus.records, "2005-01-01")
        self.assertIsNone(plain.search("zebra", article_numbers=["45"])[0].dense_rank)
        dense = TemporalArticleIndex(corpus.records, "2005-01-01", embedder=KeywordEmbedder())
        hit = dense.search("zebra", article_numbers=["45"])[0]
        self.assertIsNotNone(hit.dense_rank)
        self.assertIsNotNone(hit.lexical_rank)
        self.assertGreater(hit.hybrid_score, 0.0)

    def test_deployed_run_experiment_uses_ranking_and_top_k(self):
        records = [
            version(article="174", version_id="174_old",
                    text="174. zebra sessions filler. " + "more filler text. " * 200,
                    start="1950-01-26", end="1951-06-18", coverage_through="1951-06-17"),
            version(article="174", version_id="174_new",
                    text="174. yak sessions filler. " + "more filler text. " * 200,
                    start="1951-06-18"),
        ]
        corpus = TemporalCorpus("synthetic", tuple(records))
        seen_prompts = []

        def generate(prompt, settings, api_key):
            seen_prompts.append(prompt)
            return "Answer."

        result = run_experiment(
            "PATH-174", "What does Article 174 say about zebra sessions?",
            "1951-06-17", GenerationSettings(), "fake", corpus,
            embedder=KeywordEmbedder(), generate=generate,
            output_path=self.out, top_k=1,
        )
        self.assertEqual(result["run_status"], "succeeded")
        self.assertEqual(result["selected_version_ids"], ["174_old"])
        self.assertEqual(len(result["retrieved_chunk_ids"]), 1)
        self.assertIn("RRF", result["retrieval_method"])
        self.assertEqual(result["retrieved_chunks"][0]["dense_rank"], 1)
        self.assertIn("zebra", seen_prompts[0])

    def test_real_corpus_top_k_and_comprehensive_exception(self):
        corpus = load_temporal_corpus()
        eligible = corpus.select("1957-06-01", provision_ids=["schedule:first"])
        index = TemporalArticleIndex(eligible, "1957-06-01")
        self.assertGreater(len(index.chunks), 3)
        normal = index.search("Which territories comprise Kerala in the First Schedule?",
                              top_k=2, provision_ids=["schedule:first"])
        self.assertEqual(len(normal), 2)
        comprehensive = index.search("List all territories in the First Schedule that comprise Kerala",
                                     top_k=1, provision_ids=["schedule:first"])
        # Documented completeness exception: every chunk of the selected
        # (whole-Schedule) version is returned for a comprehensive query.
        self.assertGreater(len(comprehensive), 1)
        self.assertTrue(all(item.metadata["version_id"] == "schedule_first_7th_s2_1956"
                            for item in comprehensive))

    def test_citation_validation_on_deployed_path(self):
        corpus = TemporalCorpus("synthetic", (version(text="45. zebra rule."),))
        index = TemporalArticleIndex(corpus.records, "2005-01-01")
        chunk_id = index.chunks[0]["chunk_id"]
        result = run_experiment(
            "PATH-CITE", "What does Article 45 say about zebra?",
            "2005-01-01", GenerationSettings(), "fake", corpus,
            generate=lambda *a: f"Zebra rule [{chunk_id}].",
            output_path=self.out,
        )
        self.assertEqual(result["citation_validation"], "valid")
        self.assertEqual(result["cited_chunk_ids"], [chunk_id])


if __name__ == "__main__":
    unittest.main()
