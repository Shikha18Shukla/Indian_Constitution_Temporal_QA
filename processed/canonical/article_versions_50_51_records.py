"""Verified baseline records for Articles 50 and 51 (original 1949 text).

Both articles are reproduced without any amendment annotation in the
official consolidated Constitution as on 2026-05-01 (PDF p. 55; the sole
footnote on that page belongs to Article 49). Wording below was visually
transcribed from the 1949 scan: Article 50 and Article 51(a)-(b) at
PDF p. 40 (printed p. 23), Article 51(c)-(d) at PDF p. 41 (printed p. 24).
Marginal headings are excluded by project convention.
"""

from __future__ import annotations

_ORIGINAL_DOC = (
    "The Constitution of India (1949), local image-based scan "
    "raw/sources/Constitution_of_India_English_1949.pdf; "
    "SHA-256 9d907654a9f8000c0629000b6011e8b112a2d2b7f599a3130c618235b2b38f007"
)
_CONSOLIDATED_DOC = (
    "The Constitution of India, official consolidated edition as on 2026-05-01, "
    "raw/constitution/Constitution_of_India_2024.pdf; "
    "SHA-256 4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b"
)


def _baseline(article_number: str, version_id: str, text: str, locator: str) -> dict:
    return {
        "article_number": article_number,
        "version_id": version_id,
        "text": text,
        "effective_from": "1950-01-26",
        "effective_to": None,
        "source_amendment": None,
        "source_section": None,
        "source_reference": {
            "source_document": _ORIGINAL_DOC,
            "page_or_locator": locator,
            "commencement_evidence": {
                "source_document": _ORIGINAL_DOC,
                "page_or_locator": (
                    f"Article 394, PDF p. 250; Article {article_number} is not listed among "
                    "provisions commencing at once; remaining provisions commenced 1950-01-26."
                ),
                "effective_date": "1950-01-26",
            },
            "supporting_current_text_evidence": {
                "source_document": _CONSOLIDATED_DOC,
                "page_or_locator": (
                    f"Article {article_number}, official consolidated Constitution PDF p. 55; "
                    f"no Article {article_number}-specific amendment footnote appears on the page "
                    "(the sole footnote on the page annotates Article 49)."
                ),
                "snapshot_date": "2026-05-01",
                "claim": (
                    "The official consolidated Article reproduces the original operative wording. "
                    "The edition Preface says amendments through the 106th Amendment Act, 2023 are "
                    "incorporated and footnotes identify changes. No claim is made after the snapshot."
                ),
            },
            "date_distinction_note": (
                "Article 394 supports the effective date; no Constitution publication or Act assent "
                "date is inferred from it."
            ),
            "unresolved_evidence_gaps": [
                "No separate Gazette publication or explicit assent record for the original "
                "Constitution was inspected; neither is used as the effective-date basis.",
                "The complete no-change history is supported by the official consolidated Article "
                "page and its footnote convention, not an independent exhaustive Act-by-Act "
                "negative search.",
                "Evidence coverage ends 2026-05-01; no legal cessation date or later validity is claimed.",
            ],
        },
        "operation_type": "baseline",
        "verification_status": "verified",
        "verification_notes": (
            f"Verified bounded Article {article_number} baseline: the exact operative wording is "
            f"visually transcribed from the original Constitution scan ({locator}); Article 394 "
            "PDF p. 250 supports effective_from 1950-01-26; and the official consolidated "
            "Constitution PDF p. 55 reproduces the same wording with no Article-specific amendment "
            "annotation. Its Preface, PDF p. 2, says amendments through the 106th Amendment Act, "
            "2023 are incorporated and describes the amendment-footnote convention. Evidence "
            "coverage ends 2026-05-01. This is not an exhaustive Act-by-Act negative search and "
            "makes no claim after the snapshot."
        ),
        "provision_status": "in_force",
        "evidence_coverage": {
            "verified_through": "2026-05-01",
            "source_references": [
                {
                    "source_document": _ORIGINAL_DOC,
                    "page_or_locator": locator,
                    "claim": (
                        f"The original Article {article_number} operative wording, visually "
                        "transcribed; marginal heading excluded."
                    ),
                },
                {
                    "source_document": _ORIGINAL_DOC,
                    "page_or_locator": "Article 394, PDF p. 250.",
                    "claim": (
                        f"Article {article_number} commenced with the remaining constitutional "
                        "provisions on 1950-01-26."
                    ),
                },
                {
                    "source_document": _CONSOLIDATED_DOC,
                    "page_or_locator": "Cover PDF p. 1; Preface PDF p. 2.",
                    "claim": (
                        "The official edition is as of 2026-05-01, incorporates amendments through "
                        "the 106th Amendment Act, 2023, and describes its amendment-footnote convention."
                    ),
                },
                {
                    "source_document": _CONSOLIDATED_DOC,
                    "page_or_locator": f"Article {article_number}, PDF p. 55.",
                    "claim": (
                        "The official consolidated text matches the original operative wording and "
                        f"shows no Article {article_number}-specific amendment annotation through "
                        "the snapshot."
                    ),
                },
            ],
        },
    }


ARTICLE_50_51_RECORDS = [
    _baseline(
        "50",
        "50_original_1949",
        "50. The State shall take steps to separate the judiciary from the executive in the public services of the State.",
        "Article 50, original Constitution PDF p. 40 (1-based), printed p. 23; marginal heading excluded from operative text.",
    ),
    _baseline(
        "51",
        "51_original_1949",
        "51. The State shall endeavour to— (a) promote international peace and security; (b) maintain just and honourable relations between nations; (c) foster respect for international law and treaty obligations in the dealings of organised peoples with one another; and (d) encourage settlement of international disputes by arbitration.",
        "Article 51, original Constitution PDF p. 40 (1-based), printed p. 23 (clauses (a)-(b)) and PDF p. 41, printed p. 24 (clauses (c)-(d)); marginal heading excluded from operative text.",
    ),
]
