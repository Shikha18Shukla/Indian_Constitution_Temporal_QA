import tempfile
import unittest
from pathlib import Path

from systems.generation_settings import GenerationSettings
from systems.system_c import run_experiment
from systems.temporal_corpus import load_temporal_corpus


class ArticleExpansionRecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus = load_temporal_corpus()

    def _selected(self, day, article):
        return [r["version_id"] for r in self.corpus.select(day, article_numbers=[article])]

    def test_article_32a_boundaries(self):
        cases = {
            "1977-01-31": ["32A_pre_42nd"],
            "1977-02-01": ["32A_42nd_s6"],
            "1978-04-12": ["32A_42nd_s6"],
            "1978-04-13": ["32A_omitted_43rd"],
            "2026-05-01": ["32A_omitted_43rd"],
        }
        for day, expected in cases.items():
            with self.subTest(day=day):
                self.assertEqual(self._selected(day, "32A"), expected)

    def test_article_51a_boundaries(self):
        cases = {
            "1977-01-02": ["51A_pre_42nd"],
            "1977-01-03": ["51A_42nd_s11"],
            "2010-03-31": ["51A_42nd_s11"],
            "2010-04-01": ["51A_86th_s4"],
            "2026-05-01": ["51A_86th_s4"],
        }
        for day, expected in cases.items():
            with self.subTest(day=day):
                self.assertEqual(self._selected(day, "51A"), expected)

    def test_spirit_spelling_and_clause_k_boundaries(self):
        old = self.corpus.select("2000-01-01", article_numbers=["51A"])[0]
        new = self.corpus.select("2015-01-01", article_numbers=["51A"])[0]
        self.assertIn("spirit of common brotherhood", old["text"])
        self.assertNotIn("sprit of", old["text"].replace("spirit of", ""))
        self.assertNotIn("(k) who is a parent", old["text"])
        self.assertIn("(k) who is a parent or guardian", new["text"])

    def test_omitted_state_abstains_without_generation(self):
        called = []
        with tempfile.TemporaryDirectory() as directory:
            result = run_experiment(
                "EXP-32A-OMITTED", "What does Article 32A provide?",
                "2020-01-01", GenerationSettings(), "not-used", self.corpus,
                generate=lambda *a: called.append(a) or "must not run",
                output_path=Path(directory) / "runs.jsonl",
            )
        self.assertEqual(result["run_status"], "abstained")
        self.assertEqual(result["abstention_reason"], "provision_omitted")
        self.assertFalse(called)

    def test_inserted_text_reaches_generation_in_interval(self):
        prompts = []
        with tempfile.TemporaryDirectory() as directory:
            result = run_experiment(
                "EXP-32A-1977", "What does Article 32A provide?",
                "1977-06-01", GenerationSettings(), "fake", self.corpus,
                generate=lambda p, s, k: prompts.append(p) or "answer",
                output_path=Path(directory) / "runs.jsonl",
            )
        self.assertEqual(result["run_status"], "succeeded")
        self.assertEqual(result["selected_version_ids"], ["32A_42nd_s6"])
        self.assertIn("shall not consider the constitutional validity", prompts[0])


if __name__ == "__main__":
    unittest.main()
