"""Source-reviewed bounded records for the current temporal expansion.

This module keeps candidate records separate from the preserved Article pilot.
Its records use the project's already accepted official-consolidation evidence
standard: Article-specific footnotes establish effective boundaries and the
edition preface bounds amendment-history support to 2026-05-01. Underlying
delegated commencement Gazette facsimiles and assent/publication provenance
remain explicit limitations where they were not inspected.
"""

from __future__ import annotations


ROOT_SCAN = (
    "The Constitution of India (1949), local image-based scan "
    "raw/sources/Constitution_of_India_English_1949.pdf; SHA-256 "
    "9d907654a9f8000c0629000b6011e8b112a2d2b7f599a3130c618235b2b38f007"
)
CONSOLIDATED_2026 = (
    "The Constitution of India, official consolidated edition as on 2026-05-01, "
    "raw/constitution/Constitution_of_India_2024.pdf; SHA-256 "
    "4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b"
)
AMENDMENT_42 = (
    "The Constitution (Forty-second Amendment) Act, 1976, local scanned Act "
    "raw/amendments/042_Amendment_1976.pdf; SHA-256 "
    "9148fe881a4565beac0a545f710bf351e44ea551d1893b39875af8acb66ffc9f"
)


def _absence_record(
    article: str, version_id: str, original_locator: str,
    insertion_locator: str,
) -> dict:
    return {
        "article_number": article,
        "version_id": version_id,
        "text": None,
        "effective_from": "1950-01-26",
        "effective_to": "1977-01-03",
        "source_amendment": None,
        "source_section": None,
        "source_reference": {
            "source_document": ROOT_SCAN,
            "page_or_locator": original_locator,
            "commencement_evidence": {
                "source_document": ROOT_SCAN,
                "page_or_locator": "Article 394, PDF p. 250; remaining provisions commenced on 1950-01-26.",
                "effective_date": "1950-01-26",
            },
            "end_boundary_evidence": {
                "source_document": CONSOLIDATED_2026,
                "page_or_locator": insertion_locator,
                "effective_date": "1977-01-03",
            },
        },
        "operation_type": "not_in_force",
        "verification_status": "verified",
        "verification_notes": (
            f"Verified bounded not-in-force state for Article {article}, [1950-01-26, 1977-01-03): "
            f"the original Constitution sequence at {original_locator} shows the neighboring Article "
            "numbers with no inserted Article in between; Article 394, PDF p. 250, supports the initial "
            "effective date; the official consolidated Article-specific insertion annotation supports "
            "the exclusive boundary. Evidence is supported through 1977-01-02 inclusive. The null text "
            "is an explicit not-in-force state, not a missing extraction. The delegated commencement "
            "Gazette facsimile and Act assent/publication provenance were not inspected."
        ),
        "provision_status": "not_in_force",
        "evidence_coverage": {
            "verified_through": "1977-01-02",
            "source_references": [
                {
                    "source_document": ROOT_SCAN,
                    "page_or_locator": original_locator,
                    "claim": f"The original Constitution page sequence shows no Article {article} at this position.",
                },
                {
                    "source_document": ROOT_SCAN,
                    "page_or_locator": "Article 394, PDF p. 250.",
                    "claim": "The Constitution's remaining provisions commenced on 1950-01-26.",
                },
                {
                    "source_document": CONSOLIDATED_2026,
                    "page_or_locator": insertion_locator,
                    "claim": f"The official consolidated annotation identifies Article {article}'s first insertion as effective 1977-01-03, so 1977-01-02 is the preceding state's final covered day.",
                },
            ],
        },
    }


def _inserted_record(
    article: str, version_id: str, section: int, text: str,
    act_locator: str, consolidated_locator: str,
) -> dict:
    return {
        "article_number": article,
        "version_id": version_id,
        "text": text,
        "effective_from": "1977-01-03",
        "effective_to": None,
        "source_amendment": {
            "amendment_number": 42,
            "title": "Constitution (Forty-second Amendment) Act, 1976",
            "act_date": "1976-12-18",
        },
        "source_section": f"Section {section}",
        "source_reference": {
            "source_document": AMENDMENT_42,
            "page_or_locator": act_locator,
            "commencement_evidence": {
                "source_document": CONSOLIDATED_2026,
                "page_or_locator": consolidated_locator,
                "effective_date": "1977-01-03",
            },
            "supporting_current_text_evidence": {
                "source_document": CONSOLIDATED_2026,
                "page_or_locator": consolidated_locator,
                "snapshot_date": "2026-05-01",
                "claim": (
                    "The official consolidated edition reproduces this Article and its insertion annotation. "
                    "Its Preface, PDF p. 2, states amendments through the 106th Amendment Act, 2023 are "
                    "incorporated and describes amendment footnotes as identifying changes. This is bounded "
                    "evidence through 2026-05-01 only."
                ),
            },
            "date_distinction_note": (
                "The local Act prints [18th December, 1976.] beneath its title. It is recorded only as the "
                "printed Act date, not as assent, Gazette publication, or commencement. The supported "
                "Article effective date is 1977-01-03 from the official consolidated footnote."
            ),
            "unresolved_evidence_gaps": [
                "The underlying Gazette commencement notification for this provision was not inspected; the effective date is supported by the official consolidated Article annotation.",
                "An explicit primary assent record and Gazette publication locator for the Act were not inspected.",
                "No legal cessation date is established; evidence coverage ends 2026-05-01 and no validity after the snapshot is claimed.",
            ],
        },
        "operation_type": "inserted",
        "verification_status": "verified",
        "verification_notes": (
            f"Verified bounded insertion record for Article {article}: section {section} of the visually inspected "
            f"42nd Amendment Act at {act_locator} directs insertion and supplies the operative text; the official "
            f"consolidated Article annotation at {consolidated_locator} gives the effective date 1977-01-03 and "
            "the Article page reproduces the provision. The official edition Preface, PDF p. 2, describes its "
            "amendment-history scope through the 106th Amendment Act, 2023. Evidence coverage is through "
            "2026-05-01 inclusive. effective_to remains null because no cessation date is established; no legal "
            "validity after the snapshot is claimed. The delegated commencement Gazette facsimile and explicit "
            "assent/publication records remain provenance limitations."
        ),
        "provision_status": "in_force",
        "evidence_coverage": {
            "verified_through": "2026-05-01",
            "source_references": [
                {
                    "source_document": AMENDMENT_42,
                    "page_or_locator": act_locator,
                    "claim": f"Section {section} inserts Article {article} and supplies the exact operative text transcribed from the visually inspected Act page.",
                },
                {
                    "source_document": CONSOLIDATED_2026,
                    "page_or_locator": "Edition cover, PDF p. 1; Preface, PDF p. 2.",
                    "claim": "The official edition is as of 2026-05-01 and states that amendments through the 106th Amendment Act, 2023 are incorporated with amendment footnotes identifying changes.",
                },
                {
                    "source_document": CONSOLIDATED_2026,
                    "page_or_locator": consolidated_locator,
                    "claim": f"The consolidated Article text supports Article {article} through the 2026-05-01 snapshot and records its insertion effective 1977-01-03.",
                },
            ],
        },
    }


def _baseline_record(
    article: str, text: str, original_locator: str, consolidated_locator: str,
) -> dict:
    """Build a bounded unchanged baseline with source-specific locators."""
    return {
        "article_number": article,
        "version_id": f"{article}_original_1949",
        "text": text,
        "effective_from": "1950-01-26",
        "effective_to": None,
        "source_amendment": None,
        "source_section": None,
        "source_reference": {
            "source_document": ROOT_SCAN,
            "page_or_locator": original_locator,
            "commencement_evidence": {
                "source_document": ROOT_SCAN,
                "page_or_locator": "Article 394, PDF p. 250; remaining provisions commenced on 1950-01-26.",
                "effective_date": "1950-01-26",
            },
            "supporting_current_text_evidence": {
                "source_document": CONSOLIDATED_2026,
                "page_or_locator": consolidated_locator,
                "snapshot_date": "2026-05-01",
                "claim": (
                    "The official consolidated Article text matches the original operative text and has no "
                    "Article-specific amendment annotation on its page. The edition Preface, PDF p. 2, says "
                    "amendments through the 106th Amendment Act, 2023 are incorporated and describes the "
                    "amendment footnote convention. This support is bounded to the 2026-05-01 snapshot."
                ),
            },
            "unresolved_evidence_gaps": [
                "The no-change history relies on the official consolidated Article page and its amendment-footnote convention, not a separate exhaustive Act-by-Act negative search.",
                "Evidence coverage ends 2026-05-01; no validity after the snapshot is claimed.",
            ],
        },
        "operation_type": "baseline",
        "verification_status": "verified",
        "verification_notes": (
            f"Verified bounded baseline for Article {article}: the operative wording is visually transcribed from "
            f"the 1949 Constitution scan at {original_locator}; Article 394, PDF p. 250, supports initial effect "
            "on 1950-01-26; and the official consolidated Article at " + consolidated_locator + " reproduces the "
            "wording without an Article-specific amendment annotation. The official edition Preface, PDF p. 2, "
            "states that amendments through the 106th Amendment Act, 2023 are incorporated and describes its "
            "amendment-footnote convention. Evidence coverage ends 2026-05-01. This is not an independent "
            "exhaustive Act-by-Act negative search and makes no claim after the snapshot."
        ),
        "provision_status": "in_force",
        "evidence_coverage": {
            "verified_through": "2026-05-01",
            "source_references": [
                {"source_document": ROOT_SCAN, "page_or_locator": original_locator,
                 "claim": f"The complete original Article {article} operative text was visually inspected; marginal heading excluded."},
                {"source_document": ROOT_SCAN, "page_or_locator": "Article 394, PDF p. 250.",
                 "claim": f"Article {article} commenced with the remaining constitutional provisions on 1950-01-26."},
                {"source_document": CONSOLIDATED_2026,
                 "page_or_locator": "Cover PDF p. 1; Preface PDF p. 2.",
                 "claim": "The official edition is dated 2026-05-01, incorporates amendments through the 106th Amendment Act, 2023, and describes the amendment-footnote convention."},
                {"source_document": CONSOLIDATED_2026, "page_or_locator": consolidated_locator,
                 "claim": f"The official consolidated Article {article} wording matches the original text, with no Article-specific change annotation on the Article page."},
            ],
        },
    }


ARTICLE_39A = (
    _absence_record(
        "39A", "39A_pre_42nd",
        "Original Constitution, Article 39/40 sequence, PDF p. 38 and beginning of Article 40 PDF p. 39 (1-based); no Article 39A appears between them.",
        "Article 39A insertion footnote, official consolidated Constitution PDF p. 53: inserted by 42nd Amendment Act, s. 8 (w.e.f. 3-1-1977).",
    ),
    _inserted_record(
        "39A", "39A_42nd_s8", 8,
        "39A. Equal justice and free legal aid.-The State shall secure that the operation of the legal system promotes justice, on a basis of equal opportunity, and shall, in particular, provide free legal aid, by suitable legislation or schemes or in any other way, to ensure that opportunities for securing justice are not denied to any citizen by reason of economic or other disabilities.",
        "Section 8, PDF p. 6, insertion of new Article 39A; complete operative wording visually inspected.",
        "Article 39A and its insertion footnote, official consolidated Constitution PDF p. 53.",
    ),
)

ARTICLE_43A = (
    _absence_record(
        "43A", "43A_pre_42nd",
        "Original Constitution, Article 43 followed by Article 44/45, PDF p. 39 (1-based), printed p. 22; no Article 43A appears in the sequence.",
        "Article 43A insertion footnote, official consolidated Constitution PDF p. 53: inserted by 42nd Amendment Act, s. 9 (w.e.f. 3-1-1977).",
    ),
    _inserted_record(
        "43A", "43A_42nd_s9", 9,
        "43A. Participation of workers in management of industries.-The State shall take steps, by suitable legislation or in any other way, to secure the participation of workers in the management of undertakings, establishments or other organisations engaged in any industry.",
        "Section 9, PDF p. 6, insertion of new Article 43A; complete operative wording visually inspected.",
        "Article 43A and its insertion footnote, official consolidated Constitution PDF p. 53.",
    ),
)

ARTICLE_48A = (
    _absence_record(
        "48A", "48A_pre_42nd",
        "Original Constitution, Article 48 followed by Article 49, PDF p. 40 (1-based), printed p. 23; no Article 48A appears in the sequence.",
        "Article 48A insertion footnote, official consolidated Constitution PDF p. 54: inserted by 42nd Amendment Act, s. 10 (w.e.f. 3-1-1977).",
    ),
    _inserted_record(
        "48A", "48A_42nd_s10", 10,
        "48A. Protection and improvement of environment and safeguarding of forests and wild life.-The State shall endeavour to protect and improve the environment and to safeguard the forests and wild life of the country.",
        "Section 10, PDF pp. 6-7, insertion of new Article 48A; complete operative wording visually inspected.",
        "Article 48A and its insertion footnote, official consolidated Constitution PDF p. 54.",
    ),
)

ARTICLE_52 = {
    "article_number": "52",
    "version_id": "52_original_1949",
    "text": "52. There shall be a President of India.",
    "effective_from": "1950-01-26",
    "effective_to": None,
    "source_amendment": None,
    "source_section": None,
    "source_reference": {
        "source_document": ROOT_SCAN,
        "page_or_locator": "Article 52, original Constitution PDF p. 42 (1-based); marginal heading excluded from operative text; printed folio not legible.",
        "commencement_evidence": {
            "source_document": ROOT_SCAN,
            "page_or_locator": "Article 394, PDF p. 250; Article 52 is not listed among provisions commencing at once; remaining provisions commenced 1950-01-26.",
            "effective_date": "1950-01-26",
        },
        "supporting_current_text_evidence": {
            "source_document": CONSOLIDATED_2026,
            "page_or_locator": "Article 52, official consolidated Constitution PDF p. 57; no Article 52-specific amendment footnote appears on the page.",
            "snapshot_date": "2026-05-01",
            "claim": "The official consolidated Article reproduces the original operative sentence. The edition Preface says amendments through the 106th Amendment Act, 2023 are incorporated and footnotes identify changes. No claim is made after the snapshot.",
        },
        "date_distinction_note": "Article 394 supports the effective date; no Constitution publication or Act assent date is inferred from it.",
        "unresolved_evidence_gaps": [
            "No separate Gazette publication or explicit assent record for the original Constitution was inspected; neither is used as the Article 52 effective-date basis.",
            "The complete no-change history is supported by the official consolidated Article page and its footnote convention, not an independent exhaustive Act-by-Act negative search.",
            "Evidence coverage ends 2026-05-01; no legal cessation date or later validity is claimed.",
        ],
    },
    "operation_type": "baseline",
    "verification_status": "verified",
    "verification_notes": "Verified bounded Article 52 baseline: the exact operative sentence is visually transcribed from original Constitution PDF p. 42; Article 394 PDF p. 250 supports effective_from 1950-01-26; and the official consolidated Constitution PDF p. 57 reproduces the same sentence with no Article 52 amendment annotation. Its Preface, PDF p. 2, says amendments through the 106th Amendment Act, 2023 are incorporated and describes the amendment-footnote convention. Evidence coverage ends 2026-05-01. This is not an exhaustive Act-by-Act negative search and makes no claim after the snapshot.",
    "provision_status": "in_force",
    "evidence_coverage": {
        "verified_through": "2026-05-01",
        "source_references": [
            {"source_document": ROOT_SCAN, "page_or_locator": "Article 52, PDF p. 42 (1-based).", "claim": "The original Article 52 operative sentence, visually transcribed; marginal heading excluded."},
            {"source_document": ROOT_SCAN, "page_or_locator": "Article 394, PDF p. 250.", "claim": "Article 52 commenced with the remaining constitutional provisions on 1950-01-26."},
            {"source_document": CONSOLIDATED_2026, "page_or_locator": "Cover PDF p. 1; Preface PDF p. 2.", "claim": "The official edition is as of 2026-05-01, incorporates amendments through the 106th Amendment Act, 2023, and describes its amendment-footnote convention."},
            {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 52, PDF p. 57.", "claim": "The official consolidated text matches the original operative sentence and shows no Article 52-specific amendment annotation through the snapshot."},
        ],
    },
}


ARTICLE_56 = _baseline_record(
    "56",
    "56. (1) The President shall hold office for a term of five years from the date on which he enters upon his office: Provided that— (a) the President may, by writing under his hand addressed to the Vice-President, resign his office; (b) the President may, for violation of the Constitution, be removed from office by impeachment in the manner provided in article 61; (c) the President shall, notwithstanding the expiration of his term, continue to hold office until his successor enters upon his office. (2) Any resignation addressed to the Vice-President under clause (a) of the proviso to clause (1) shall forthwith be communicated by him to the Speaker of the House of the People.",
    "Article 56, PDF p. 44 (1-based), printed p. 27; full Article visually inspected.",
    "Article 56, official consolidated Constitution PDF p. 58; full Article visually inspected.",
)

ARTICLE_57 = _baseline_record(
    "57",
    "57. A person who holds, or who has held, office as President shall, subject to the other provisions of this Constitution, be eligible for re-election to that office.",
    "Article 57, PDF p. 44 (1-based), printed p. 27; full Article visually inspected.",
    "Article 57, official consolidated Constitution PDF p. 59; Article text and nearby footnote scope visually inspected.",
)

ARTICLE_63 = _baseline_record(
    "63",
    "63. There shall be a Vice-President of India.",
    "Article 63, PDF p. 47 (1-based), printed p. 30; full Article visually inspected.",
    "Article 63, official consolidated Constitution PDF p. 60; Article text and page annotations visually inspected.",
)


ALL_EXPANSION_RECORDS = [
    *ARTICLE_39A,
    *ARTICLE_43A,
    *ARTICLE_48A,
    ARTICLE_52,
    ARTICLE_56,
    ARTICLE_57,
    ARTICLE_63,
]
