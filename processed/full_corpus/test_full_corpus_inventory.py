"""Regression tests for the extraction-only full Constitution inventory."""
from __future__ import annotations

import json
from pathlib import Path
import unittest

import build_inventory
import validate_inventory

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "processed" / "full_corpus"


class HeadingParserTests(unittest.TestCase):
    def test_inserted_article_identifiers_are_recognized(self):
        text = "21. Protection of life and personal liberty.—Body.\n21A. Right to education.—Education body.\n22. Protection against arrest.—Next."
        matches = build_inventory._article_matches(text)
        self.assertEqual([m.group("number") for m in matches], ["21", "21A", "22"])
        self.assertIn("21A. Right to education.—Education body.", text[matches[1].start():matches[2].start()])

    def test_heading_must_look_like_article_title(self):
        text = "1. Subs. by a later Act\n21A. Right to education.—Body."
        matches = build_inventory._article_matches(text)
        self.assertEqual([m.group("number") for m in matches], ["21A"])

    def test_schedule_reference_inside_body_is_not_a_schedule_heading(self):
        text = "Seventh Schedule; applies here.\n\nSEVENTH SCHEDULE\n(Article 246)\n"
        matches = list(build_inventory.SCHEDULE_HEADING.finditer(text))
        self.assertEqual([match.group("ordinal") for match in matches], ["SEVENTH"])


class GeneratedInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [json.loads(line) for line in (DATA / "provision_inventory.jsonl").read_text(encoding="utf-8").splitlines() if line]
        cls.sources = json.loads((DATA / "source_document_inventory.json").read_text(encoding="utf-8"))
        cls.coverage = json.loads((DATA / "coverage_report.json").read_text(encoding="utf-8"))

    def test_inventory_is_traceable_and_unverified(self):
        self.assertEqual(validate_inventory.validate(), [])
        source_by_path = {r["source_document"]: r for r in self.sources}
        for row in self.rows:
            self.assertEqual(row["legal_verification_status"], "unverified")
            source = source_by_path[row["source_document"]]
            self.assertEqual(row["source_sha256"], source["sha256"])
            page_numbers = [row["page_number"]] if row["record_type"] == "source_page" else row["pdf_pages"]
            self.assertTrue(page_numbers)
            self.assertTrue(all(1 <= page <= source["pdf_page_count"] for page in page_numbers))

    def test_articles_and_schedules_are_included_once(self):
        articles = [r for r in self.rows if r.get("provision_type") == "article"]
        schedules = [r for r in self.rows if r.get("provision_type") == "schedule"]
        self.assertEqual(len(articles), 506)
        self.assertEqual(len({r["article_number"] for r in articles}), 506)
        placeholders = [r for r in articles if r.get("extraction_status") == "contents_listed_body_text_unresolved"]
        self.assertEqual(len(placeholders), 13)
        self.assertTrue(all(r["extracted_text"] is None for r in placeholders))
        self.assertEqual({r["article_number"] for r in placeholders}, {
            "238", "239A", "243Z-I", "259", "268A", "272", "31D", "329A",
            "32A", "330A", "359A", "370", "371-I",
        })
        self.assertEqual({r["article_number"] for r in articles
                          if r.get("extraction_status") == "article_heading_candidate_needs_review"
                          or r.get("extraction_status") == "article_heading_candidate_title_matched_to_legacy_locator"},
                         {r["article_number"] for r in articles} - {r["article_number"] for r in placeholders})
        self.assertEqual(len(schedules), 12)
        self.assertEqual(len({r["schedule_id"] for r in schedules}), 12)
        self.assertIn("article:21A", {r["provision_id"] for r in articles})
        self.assertIn("article:239AB", {r["provision_id"] for r in articles})
        self.assertIn("schedule:second", {r["provision_id"] for r in schedules})

    def test_schedule_heading_boundaries_match_the_consolidated_pdf(self):
        import hashlib
        import pymupdf

        pdf_path = ROOT / "raw" / "constitution" / "Constitution_of_India_2024.pdf"
        digest = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
        with pymupdf.open(pdf_path) as document:
            pages = [page.get_text("text") or None for page in document]
        provisions, _ = build_inventory.extract_current_provisions(
            pages, "raw/constitution/Constitution_of_India_2024.pdf", digest,
        )
        schedules = {
            row["provision_id"]: row for row in provisions
            if row.get("provision_type") == "schedule"
        }
        sixth_pages = schedules["schedule:sixth"]["pdf_pages"]
        seventh_pages = schedules["schedule:seventh"]["pdf_pages"]
        self.assertIn(323, sixth_pages)
        self.assertNotIn(323, seventh_pages)
        self.assertEqual(seventh_pages[0], 341)
        ninth_entries = {
            row["provision_id"]: row for row in provisions
            if row.get("provision_type") == "schedule_entry"
            and row.get("schedule_id") == "schedule:ninth"
        }
        entry_229 = ninth_entries["schedule:ninth/(229)"]
        self.assertEqual(entry_229["pdf_pages"], [371])
        # Keep exact PDF text, including trailing page whitespace. The legal
        # wording itself ends at this incomplete phrase on PDF page 371.
        self.assertTrue(entry_229["extracted_text"].rstrip().endswith("(Amendment)"))
        self.assertEqual(entry_229["legal_verification_status"], "unverified")

    def test_clauses_are_explicitly_heuristic_candidates(self):
        child_types = {"clause", "subclause", "sub_subclause", "schedule_entry", "schedule_subentry", "schedule_sub_subentry"}
        children = [r for r in self.rows if r.get("provision_type") in child_types]
        self.assertEqual(len(children), 2_226)
        self.assertTrue(all(r["extraction_status"] == "heuristic_line_boundary_candidate" for r in children))

    def test_amendment_operations_remain_unverified_and_non_inferential(self):
        rows = [json.loads(line) for line in (DATA / "amendment_operation_map.jsonl").read_text(encoding="utf-8").splitlines() if line]
        self.assertEqual(len(rows), 160)
        self.assertEqual(len({r["target_article_number"] for r in rows}), 123)
        self.assertTrue(all(r["legal_verification_status"] == "unverified" for r in rows))
        self.assertTrue(all(r["text_or_effective_date_inferred"] is False for r in rows))
        coverage = self.coverage["amendment_mapping_coverage"]
        self.assertEqual(coverage["numbered_act_files_missing_count_1_to_106"], 88)

    def test_exported_current_snapshots_do_not_claim_legal_dates(self):
        data = json.loads((DATA / "provision_versions.json").read_text(encoding="utf-8"))
        counts = data["record_counts"]
        self.assertEqual(counts["existing_canonical_records_copied_without_changes"], 6)
        self.assertEqual(counts["current_text_snapshot_candidates"], 2744)
        self.assertEqual(counts["amendment_version_candidates"], 160)
        self.assertEqual(counts["total_records"], 2910)
        current = [r for r in data["records"] if r.get("record_type") == "current_text_snapshot"]
        events = [r for r in data["records"] if r.get("record_type") == "amendment_version_candidate"]
        self.assertTrue(all(r["effective_from"] is None and r["effective_to"] is None for r in current))
        self.assertTrue(all(r["snapshot_as_of"] == "2026-05-01" for r in current))
        self.assertTrue(all(r["verification_status"] == "unverified" and r["evidence_coverage"] is None for r in current))
        self.assertTrue(all(r["text"] is None and r["effective_from"] is None and r["effective_to"] is None for r in events))
        unresolved = json.loads((DATA / "unresolved_evidence.json").read_text(encoding="utf-8"))
        self.assertEqual(unresolved["missing_numbered_amendment_act_count"], 88)

    def test_toc_reconciliation_and_source_coverage_remain_unverified(self):
        toc = json.loads((DATA / "article_toc_reconciliation.json").read_text(encoding="utf-8"))
        self.assertEqual(toc["contents_article_identifier_candidates"], 504)
        self.assertEqual(toc["body_article_heading_candidates"], 493)
        self.assertEqual(toc["contents_only_unresolved_count"], 13)
        self.assertEqual(toc["body_only_count"], 2)
        self.assertEqual({row["article_number"] for row in toc["body_only_not_listed_in_contents"]}, {"132A", "371B"})

        source_register = json.loads((DATA / "amendment_source_coverage.json").read_text(encoding="utf-8"))
        self.assertEqual(len(source_register["records"]), 106)
        self.assertEqual(source_register["count_by_availability_status"].get("not_available_locally"), 88)
        self.assertEqual(source_register["count_by_availability_status"].get("local_pdf_without_extractable_text"), 4)
        self.assertTrue(all(row["date_and_title_verification_status"] == "unverified_metadata_candidate"
                            for row in source_register["records"]))
        self.assertEqual(source_register["register_version"], "1.1")
        self.assertEqual(source_register["official_catalog_discovery"]["displayed_item_count_as_indexed"], 114)
        self.assertIn("does not establish", source_register["official_catalog_discovery"]["scope_limit"])
        official_leads = {row["amendment_number"]: row for row in source_register["records"]
                          if row["official_act_url"]}
        self.assertEqual(set(official_leads), {1, 2, 106})
        self.assertTrue(all("not_downloaded_or_compared" in row["official_act_url_status"]
                            for row in official_leads.values()))
        self.assertTrue(all(row["date_and_title_verification_status"] == "unverified_metadata_candidate"
                            for row in official_leads.values()))
        missing_report = json.loads((DATA / "missing_amendment_sources.json").read_text(encoding="utf-8"))
        self.assertEqual(missing_report["missing_count"], 88)
        self.assertEqual(len(missing_report["missing_acts"]), 88)
        self.assertEqual(missing_report["local_acquisition_result"]["downloaded_documents_this_run"], 0)
        self.assertFalse(missing_report["ocr_availability"]["ocr_performed"])

        queue = json.loads((DATA / "human_review_queue.json").read_text(encoding="utf-8"))
        self.assertEqual(queue["task_count"], len(queue["tasks"]))
        self.assertIn("obtain_primary_amendment_source", queue["tasks_by_type"])

    def test_frozen_index_and_article174_pilot_are_in_phase0_manifest(self):
        manifest = json.loads((DATA / "phase0_reproducibility_manifest.json").read_text(encoding="utf-8"))
        by_path = {r["path"]: r for r in manifest["files"]}
        self.assertIn("processed/static_rag/index.sqlite3", by_path)
        self.assertEqual(manifest["frozen_static_index"]["corpus_snapshot"], "6bb6c11f1d96dba6041ed6657a0306bc0c67c7b0095b7fa80407b3cf2add1424")
        self.assertEqual(manifest["frozen_static_index"]["chunk_count"], 1123)
        import hashlib
        index_hash = hashlib.sha256((ROOT / "processed/static_rag/index.sqlite3").read_bytes()).hexdigest()
        self.assertEqual(by_path["processed/static_rag/index.sqlite3"]["sha256"], index_hash)
        pilot_hash = by_path["processed/canonical/article_versions_pilot.json"]["sha256"]
        current = hashlib.sha256((ROOT / "processed/canonical/article_versions_pilot.json").read_bytes()).hexdigest()
        self.assertEqual(pilot_hash, current)
        self.assertNotIn(".env", [r["path"] for r in manifest["files"]])


if __name__ == "__main__":
    unittest.main(verbosity=2)
