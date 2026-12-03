"""Synthetic-only tests for exact, fail-closed amendment composition."""

import unittest

from systems.amendment_composer import CompositionError, compose_provision


PROVISION = "article:SYNTHETIC-1"


def op(operation_id, operation_type, effective_from, **values):
    return {
        "operation_id": operation_id,
        "provision_id": PROVISION,
        "operation_type": operation_type,
        "effective_from": effective_from,
        "sequence": 1,
        "verification_status": "verified",
        "target_unit": values.pop("target_unit", "article:SYNTHETIC-1/(1)"),
        "source_reference": {
            "source_document": "SYNTHETIC FIXTURE ONLY",
            "page_or_locator": "fixture line 1",
            "claim": "Synthetic operation used only for software tests; not a legal source.",
        },
        **values,
    }


class AmendmentComposerTests(unittest.TestCase):
    def compose(self, base_text, operations, as_of="2001-01-01", expected=None):
        return compose_provision(
            provision_id=PROVISION,
            base_text=base_text,
            base_effective_from="2000-01-01",
            base_verification_status="verified",
            operations=operations,
            as_of=as_of,
            official_consolidated_text=expected,
        )

    def test_insertion_and_complete_article_replacement(self):
        insert = op("insert-1", "insert_article", "2000-02-01",
                    target_unit=PROVISION, replacement_text="Article SYNTHETIC-1: A; B.")
        inserted = self.compose(None, [insert], "2000-02-01")
        self.assertEqual(inserted.text, "Article SYNTHETIC-1: A; B.")
        self.assertEqual(inserted.state, "composed_text")

        replace = op("replace-1", "replace_article", "2000-03-01",
                     target_unit=PROVISION, match_text=inserted.text,
                     replacement_text="Article SYNTHETIC-1: A revised; B.")
        result = self.compose(inserted.text, [replace], "2000-03-01")
        self.assertEqual(result.text, "Article SYNTHETIC-1: A revised; B.")
        self.assertEqual(result.applied_operations[0].source_reference["source_document"],
                         "SYNTHETIC FIXTURE ONLY")

    def test_clause_insertion_replacement_omission_subclause_proviso_and_explanation(self):
        base = "A. (1) First. (2) Second. (a) Old subclause. Explanation: Old. Provided that old. B."
        operations = [
            op("insert-clause", "insert_clause", "2000-02-01",
               target_unit="article:SYNTHETIC-1/(3)", anchor_text="(2) Second.",
               position="after", insert_text=" (3) Third."),
            op("replace-clause", "replace_clause", "2000-03-01",
               target_unit="article:SYNTHETIC-1/(1)", match_text="(1) First.",
               replacement_text="(1) Opening."),
            op("omit-clause", "omit_clause", "2000-04-01",
               target_unit="article:SYNTHETIC-1/(2)", match_text="(2) Second."),
            op("modify-subclause", "modify_subclause", "2000-05-01",
               target_unit="article:SYNTHETIC-1/(3)/(a)", match_text="(a) Old subclause.",
               replacement_text="(a) Revised subclause."),
            op("modify-explanation", "modify_explanation", "2000-06-01",
               target_unit="article:SYNTHETIC-1/explanation", match_text="Explanation: Old.",
               replacement_text="Explanation: Revised."),
            op("modify-proviso", "modify_proviso", "2000-07-01",
               target_unit="article:SYNTHETIC-1/proviso", match_text="Provided that old.",
               replacement_text="Provided that revised."),
        ]
        result = self.compose(base, operations, "2000-07-01")
        self.assertEqual(
            result.text,
            "A. (1) Opening.  (3) Third. (a) Revised subclause. Explanation: Revised. "
            "Provided that revised. B.",
        )
        self.assertEqual(len(result.provenance_by_operation), 6)
        self.assertEqual({row["target_unit"] for row in result.provenance_by_operation},
                         {item["target_unit"] for item in operations})

    def test_operations_apply_by_effective_date_and_keep_unrelated_text(self):
        operations = [
            op("later", "replace_clause", "2000-03-01", match_text="A1", replacement_text="A2"),
            op("earlier", "replace_clause", "2000-02-01", match_text="A", replacement_text="A1"),
        ]
        result = self.compose("A; unrelated B.", operations, "2000-03-01",
                              expected="A2; unrelated B.")
        self.assertEqual(result.text, "A2; unrelated B.")
        self.assertTrue(result.consolidated_text_match)
        self.assertEqual([item.operation_id for item in result.applied_operations], ["earlier", "later"])

    def test_article_deletion_returns_explicit_omitted_state(self):
        base = "Article SYNTHETIC-1: A; B."
        deletion = op("delete-1", "delete_article", "2000-02-01",
                      target_unit=PROVISION, match_text=base)
        result = self.compose(base, [deletion], "2000-02-01")
        self.assertIsNone(result.text)
        self.assertEqual(result.state, "omitted_or_repealed")

    def test_ambiguous_target_and_unprovenanced_or_unverified_ops_fail_closed(self):
        duplicate = op("ambiguous", "replace_clause", "2000-02-01",
                       match_text="A", replacement_text="C")
        with self.assertRaisesRegex(CompositionError, "occur once; found 2"):
            self.compose("A and A.", [duplicate], "2000-02-01")

        unverified = op("unverified", "replace_clause", "2000-02-01",
                        match_text="A", replacement_text="B")
        unverified["verification_status"] = "partially_verified"
        with self.assertRaisesRegex(CompositionError, "is not verified"):
            self.compose("A.", [unverified], "2000-02-01")

        missing_locator = op("missing-source", "replace_clause", "2000-02-01",
                             match_text="A", replacement_text="B")
        missing_locator["source_reference"]["page_or_locator"] = ""
        with self.assertRaisesRegex(CompositionError, "page_or_locator is required"):
            self.compose("A.", [missing_locator], "2000-02-01")

    def test_same_day_order_must_be_explicit_and_consolidated_text_must_match_exactly(self):
        first = op("same-1", "replace_clause", "2000-02-01",
                    match_text="A", replacement_text="B")
        second = op("same-2", "replace_clause", "2000-02-01",
                     match_text="B", replacement_text="C")
        second["sequence"] = first["sequence"]
        with self.assertRaisesRegex(CompositionError, "ambiguous same-day sequence"):
            self.compose("A.", [first, second], "2000-02-01")

        first["sequence"] = 1
        second["sequence"] = 2
        with self.assertRaisesRegex(CompositionError, "does not exactly match"):
            self.compose("A.", [first, second], "2000-02-01", expected="C. ")

    def test_unverified_base_and_unknown_operations_are_rejected(self):
        with self.assertRaisesRegex(CompositionError, "base version must be verified"):
            compose_provision(
                provision_id=PROVISION, base_text="A.", base_effective_from="2000-01-01",
                operations=[], as_of="2000-01-02",
            )
        unknown = op("unknown", "change_whatever", "2000-02-01")
        with self.assertRaisesRegex(CompositionError, "unsupported operation type"):
            self.compose("A.", [unknown], "2000-02-01")


if __name__ == "__main__":
    unittest.main()
