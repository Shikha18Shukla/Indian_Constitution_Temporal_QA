"""Current-text candidate index tests; all fixture text is synthetic."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from systems.current_text_index import (
    build_current_text_index,
    prepare_current_text_chunks,
)
from processed.full_corpus.generate_retrieval_probes import generate_probes
from systems.static_index import SQLiteVectorIndex
from systems.system_b import DEFAULT_INDEX_PATH


class TinyEmbedder:
    def embed_documents(self, texts):
        return [self._vector(text) for text in texts]

    def embed_query(self, text):
        return self._vector(text)

    @staticmethod
    def _vector(text):
        return np.asarray([1.0 + len(text) % 3, 1.0 + sum(map(ord, text)) % 7], dtype=np.float32)


def row(**overrides):
    value = {
        "record_type": "provision", "source_document": "raw/constitution/Constitution_of_India_2024.pdf",
        "source_sha256": "a" * 64, "provision_id": "article:999", "provision_type": "article",
        "article_number": "999", "title_candidate": "Synthetic heading", "clause_label": None,
        "parent_provision_id": None, "schedule_id": None, "pdf_pages": [101],
        "source_locator": "PDF page 101 (1-based)", "extracted_text": "999. Synthetic heading.—Synthetic legal-like text.",
        "extraction_status": "text_extracted", "legal_verification_status": "unverified",
        "verification_note": "Synthetic test fixture.",
    }
    value.update(overrides)
    return value


class CurrentTextIndexTests(unittest.TestCase):
    def test_candidate_chunk_keeps_text_locator_and_unverified_labels(self):
        chunks, report = prepare_current_text_chunks([row()], "b" * 64)
        self.assertEqual(report["current_provision_candidates"], 1)
        self.assertTrue(chunks[0].chunk_text.startswith("999."))
        metadata = chunks[0].metadata()
        self.assertEqual(metadata["provision_id"], "article:999")
        self.assertEqual(metadata["source_document"], row()["source_document"])
        self.assertEqual(metadata["page_number"], 101)
        self.assertEqual(metadata["legal_verification_status"], "unverified")
        self.assertEqual(metadata["verification_status"], "unverified")

    def test_null_text_candidates_are_counted_but_not_indexed(self):
        chunks, report = prepare_current_text_chunks([row(extracted_text=None)], "b" * 64)
        self.assertEqual(chunks, [])
        self.assertEqual(report["candidate_rows_without_text"], 1)

    def test_duplicate_provision_ids_remain_distinguishable(self):
        chunks, report = prepare_current_text_chunks([
            row(extracted_text="first text"), row(extracted_text="second text"),
        ], "b" * 64)
        self.assertEqual(report["duplicate_provision_ids"], 1)
        self.assertEqual(report["duplicate_provision_id_extra_rows"], 1)
        self.assertNotEqual(chunks[0].chunk_metadata["candidate_record_id"],
                            chunks[1].chunk_metadata["candidate_record_id"])
        self.assertNotEqual(chunks[0].chunk_id, chunks[1].chunk_id)

    def test_replacement_character_is_flagged_not_silently_repaired(self):
        text = "999. Synthetic heading.� Text remains unchanged."
        chunks, report = prepare_current_text_chunks([row(extracted_text=text)], "b" * 64)
        self.assertEqual(chunks[0].chunk_text, text)
        self.assertEqual(chunks[0].chunk_metadata["text_integrity"], "replacement_character_present")
        self.assertEqual(report["candidate_rows_with_replacement_character"], 1)

    def test_separate_index_builds_and_is_searchable_with_provenance(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            inventory = base / "inventory.jsonl"
            inventory.write_text(json.dumps(row(), ensure_ascii=False) + "\n", encoding="utf-8")
            index_path = base / "current.sqlite3"
            manifest_path = base / "manifest.json"
            manifest = build_current_text_index(
                index_path=index_path, inventory_path=inventory, manifest_path=manifest_path,
                embedder=TinyEmbedder(), embedding_model="synthetic-test-model", batch_size=1,
            )
            index = SQLiteVectorIndex(index_path, TinyEmbedder())
            hits = index.search("What does Article 999 provide?", top_k=1)
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0].metadata["provision_id"], "article:999")
            self.assertEqual(hits[0].metadata["legal_verification_status"], "unverified")
            self.assertEqual(manifest["static_index_overwritten"], False)
            self.assertEqual(manifest["current_provision_candidates"], 1)
            self.assertTrue(Path(manifest["inventory_path"]).samefile(inventory))
            self.assertEqual(manifest["inventory_sha256"], hashlib.sha256(inventory.read_bytes()).hexdigest())
            self.assertTrue(manifest_path.is_file())

    def test_refuses_frozen_static_index_target(self):
        with tempfile.TemporaryDirectory() as temporary:
            inventory = Path(temporary) / "inventory.jsonl"
            inventory.write_text(json.dumps(row()) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Refusing to overwrite"):
                build_current_text_index(
                    index_path=DEFAULT_INDEX_PATH, inventory_path=inventory,
                    manifest_path=Path(temporary) / "manifest.json", embedder=TinyEmbedder(),
                )

    def test_retrieval_probe_generation_is_seeded_and_not_gold_scored(self):
        rows = [
            row(provision_id="article:999", provision_type="article", article_number="999"),
            row(provision_id="article:999/(1)", provision_type="clause", article_number="999",
                parent_provision_id="article:999", clause_label="(1)"),
            row(provision_id="schedule:first", provision_type="schedule", article_number=None,
                schedule_id="schedule:first", title_candidate="First Schedule"),
        ]
        first = generate_probes(rows, count=3, seed=42)
        second = generate_probes(rows, count=3, seed=42)
        self.assertEqual(first, second)
        self.assertTrue(all(item["verification_status"] == "unverified" for item in first))
        self.assertTrue(all(item["probe_type"] == "retrieval_only_no_gold_answer" for item in first))
        self.assertTrue(all("gold_answer" not in item and "expected_answer" not in item for item in first))

    def test_probe_set_includes_a_multi_article_comparison_case(self):
        rows = [row(provision_id=f"article:{number}", article_number=str(number),
                    extracted_text=f"{number}. Synthetic provision {number}.")
                for number in range(200, 210)]
        probes = generate_probes(rows, count=10, seed=5)
        comparisons = [probe for probe in probes if probe["probe_category"] == "multi_article_comparison"]
        self.assertEqual(len(comparisons), 1)
        self.assertEqual(len(comparisons[0]["target_candidate_provision_ids"]), 2)
        self.assertEqual(comparisons[0]["verification_status"], "unverified")


if __name__ == "__main__":
    unittest.main()
