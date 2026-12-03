"""Checks for the non-destructive, versioned current-text inventory identity layer."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
V2 = ROOT / "processed/full_corpus/inventory_v2/provision_inventory.jsonl"
V3 = ROOT / "processed/full_corpus/inventory_v3/provision_inventory.jsonl"
MANIFEST = ROOT / "processed/full_corpus/inventory_v3/candidate_identity_manifest.json"


def _rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


class InventoryV3IdentityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v2 = _rows(V2)
        cls.v3 = _rows(V3)
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_all_rows_and_text_are_preserved_and_each_provision_has_unique_row_id(self):
        self.assertEqual(len(self.v3), len(self.v2))
        self.assertEqual(self.manifest["input_row_count"], 3601)
        self.assertEqual(self.manifest["output_row_count"], 3601)
        provision_rows = [row for row in self.v3 if row.get("record_type") == "provision"]
        self.assertEqual(len(provision_rows), 2744)
        ids = [row["candidate_record_id"] for row in provision_rows]
        self.assertEqual(len(ids), len(set(ids)))
        for row in provision_rows:
            encoded = json.dumps({k: v for k, v in row.items() if k not in {
                "source_row_sha256", "candidate_record_id", "candidate_identity_method",
                "duplicate_provision_id_candidate", "duplicate_provision_id_group_size",
                "part_assignment_status", "parent_assignment_status",
                "schedule_assignment_status", "contents_omitted_marker_present", "contents_status_note",
            }}, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
            self.assertEqual(row["source_row_sha256"], hashlib.sha256(encoded).hexdigest())

    def test_duplicate_article_and_clause_ids_are_preserved_not_deduplicated(self):
        articles = [row for row in self.v3 if row.get("record_type") == "provision" and row.get("provision_type") == "article"]
        self.assertEqual(len({row["article_number"] for row in articles}), len(articles))
        clauses = [row for row in self.v3 if row.get("provision_id") == "article:3/(a)"]
        self.assertEqual(len(clauses), 2)
        self.assertEqual({tuple(row["pdf_pages"]) for row in clauses}, {(33,), (34,)})
        self.assertTrue(all(row["duplicate_provision_id_candidate"] for row in clauses))
        self.assertEqual(self.manifest["duplicate_provision_id_groups_preserved"], 139)
        self.assertEqual(self.manifest["duplicate_provision_id_extra_rows_preserved"], 360)
        self.assertFalse(self.manifest["deduplication_performed"])

    def test_contents_only_article_placeholders_remain_null_and_legal_status_unverified(self):
        placeholders = [row for row in self.v3 if row.get("extraction_status") == "contents_listed_body_text_unresolved"]
        self.assertEqual(len(placeholders), 13)
        self.assertTrue(all(row.get("extracted_text") is None for row in placeholders))
        self.assertTrue(all(row.get("legal_verification_status") == "unverified" for row in placeholders))
        marked = [row for row in placeholders if row["contents_omitted_marker_present"]]
        self.assertEqual(len(marked), 7)
        self.assertTrue(all("only a source-text hint" in row["contents_status_note"] for row in marked))
        self.assertEqual(self.manifest["contents_only_placeholders_with_printed_omitted_hint"], 7)

    def test_visually_reviewed_schedule_boundaries_match_inventory_assignment(self):
        headings = {
            row["schedule_id"]: row for row in self.v3
            if row.get("record_type") == "provision" and row.get("provision_type") == "schedule"
        }
        self.assertEqual(headings["schedule:sixth"]["pdf_pages"][0], 311)
        self.assertEqual(headings["schedule:sixth"]["pdf_pages"][-1], 340)
        self.assertEqual(headings["schedule:seventh"]["pdf_pages"][0], 341)
        self.assertEqual(headings["schedule:seventh"]["pdf_pages"][-1], 355)
        self.assertEqual(headings["schedule:eighth"]["pdf_pages"][0], 356)
        for page, expected in ((318, "schedule:sixth"), (340, "schedule:sixth"),
                               (341, "schedule:seventh"), (355, "schedule:seventh"),
                               (356, "schedule:eighth")):
            descendants = [row for row in self.v3
                           if row.get("provision_type", "").startswith("schedule_")
                           and page in row.get("pdf_pages", [])]
            self.assertTrue(descendants, f"no schedule descendant at PDF p. {page}")
            self.assertEqual({row["schedule_id"] for row in descendants}, {expected})
        second = headings["schedule:second"]
        self.assertEqual(second["extraction_status"], "schedule_sequence_gap_candidate")
        self.assertEqual(second["pdf_pages"][0], 294)

    def test_every_candidate_remains_legally_unverified_and_page_traceable(self):
        candidates = [row for row in self.v3 if row.get("record_type") == "provision"]
        self.assertTrue(all(row["legal_verification_status"] == "unverified" for row in candidates))
        self.assertTrue(all(row.get("source_sha256") and row.get("source_locator") for row in candidates))
        self.assertTrue(all(row.get("pdf_pages") for row in candidates))
        self.assertEqual(self.manifest["legal_status_promotions"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
