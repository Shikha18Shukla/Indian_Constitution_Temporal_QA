"""Natural question routing uses headings only and never supplies answer text."""
import unittest

from systems.provision_resolver import ProvisionResolver


class ProvisionResolverTests(unittest.TestCase):
    def test_resolver_indexes_titles_and_does_not_retain_extracted_text(self):
        resolver = ProvisionResolver([{
            "record_type": "provision", "source_document": "raw/constitution/Constitution_of_India_2024.pdf",
            "provision_type": "article", "provision_id": "article:14", "article_number": "14",
            "title_candidate": "Equality before law.", "source_locator": "PDF p. 37",
            "extracted_text": "SECRET SOURCE TEXT MUST NOT BE EXPOSED", "legal_verification_status": "unverified",
        }])
        result = resolver.resolve("Explain equality before law")
        self.assertEqual(result["status"], "resolved")
        self.assertEqual(result["provision_ids"], ["article:14"])
        self.assertNotIn("SECRET SOURCE TEXT MUST NOT BE EXPOSED", repr(result))
        self.assertEqual(result["basis"], "unverified_current_text_headings_used_for_routing_only")

    def test_ambiguous_headings_are_not_reported_as_resolved(self):
        rows = [
            {"record_type": "provision", "source_document": "raw/constitution/Constitution_of_India_2024.pdf",
             "provision_type": "article", "provision_id": "article:14", "article_number": "14",
             "title_candidate": "Equality before law", "source_locator": "PDF p. 37"},
            {"record_type": "provision", "source_document": "raw/constitution/Constitution_of_India_2024.pdf",
             "provision_type": "article", "provision_id": "article:16", "article_number": "16",
             "title_candidate": "Equality of opportunity in matters of public employment", "source_locator": "PDF p. 39"},
        ]
        result = ProvisionResolver(rows).resolve("Explain equality")
        self.assertEqual(result["status"], "ambiguous")
        self.assertEqual(result["provision_ids"], ["article:14", "article:16"])


if __name__ == "__main__":
    unittest.main()
