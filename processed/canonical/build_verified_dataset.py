"""Create the bounded verified dataset from the frozen pilot and reviewed Articles.

The original pilot file is never modified. The output contains the six pilot
records plus bounded, source-reviewed records for Articles 85, 134A, 39A, 43A,
48A and 52. Evidence cutoffs and unresolved provenance gaps remain explicit.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from processed.canonical.article_versions_expansion_records import ALL_EXPANSION_RECORDS
PILOT = ROOT / "processed" / "canonical" / "article_versions_pilot.json"
OUTPUT = ROOT / "processed" / "canonical" / "article_versions_verified.json"
PROPOSAL_OUTPUT = ROOT / "processed" / "canonical" / "article_versions_expansion_proposed.json"

SCAN_1949 = (
    "The Constitution of India (1949), local image-based scan "
    "raw/sources/Constitution_of_India_English_1949.pdf; SHA-256 "
    "9d907654a9f8000c0629000b6011e8b112a2d2b7f599a3130c618235b2b38f007"
)
CONSOLIDATED = (
    "The Constitution of India, official consolidated edition as on 2026-05-01, "
    "raw/constitution/Constitution_of_India_2024.pdf; SHA-256 "
    "4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b"
)
FIRST_AMENDMENT = (
    "The Constitution (First Amendment) Act, 1951, local image-based scan "
    "raw/amendments/001_Amendment_1951.pdf; SHA-256 "
    "316dae4a42e11ccab825e47b495a8bf2ff0bebbb8877cfe61ba0756c19d1e9c9"
)
FORTY_FOURTH_AMENDMENT = (
    "The Constitution (Forty-fourth Amendment) Act, 1978, local image-based scan "
    "raw/amendments/044_Amendment_1978.pdf; SHA-256 "
    "428d3b207e4b62ab1568de542b45efe72e3ba75c69ebc60807e1567fabe2098d"
)

ORIGINAL_TEXT = (
    "85. (1) The Houses of Parliament shall be summoned to meet twice at least in every year, "
    "and six months shall not intervene between their last sitting in one session and the date "
    "appointed for their first sitting in the next session. (2) Subject to the provisions of "
    "clause (1), the President may from time to time— (a) summon the Houses or either House to "
    "meet at such time and place as he thinks fit; (b) prorogue the Houses; (c) dissolve the "
    "House of the People."
)
FIRST_AMENDMENT_TEXT = (
    "85. Sessions of Parliament, prorogation and dissolution.-(1) The President shall from time "
    "to time summon each House of Parliament to meet at such time and place as he thinks fit, "
    "but six months shall not intervene between its last sitting in one session and the date "
    "appointed for its first sitting in the next session. (2) The President may from time to "
    "time- (a) prorogue the Houses or either House; (b) dissolve the House of the People."
)

ORIGINAL = {
    "article_number": "85",
    "version_id": "85_original_1949",
    "text": ORIGINAL_TEXT,
    "effective_from": "1950-01-26",
    "effective_to": "1951-06-18",
    "source_amendment": None,
    "source_section": None,
    "source_reference": {
        "source_document": SCAN_1949,
        "page_or_locator": (
            "Article 85, PDF p. 58 (1-based), printed p. 41. Complete wording visually "
            "verified and transcribed; heading is marginal and excluded from operative text."
        ),
        "commencement_evidence": {
            "source_document": SCAN_1949,
            "page_or_locator": (
                "Article 394, PDF p. 250. Article 85 is not in the listed provisions coming "
                "into force at once; remaining provisions commence 26 January 1950."
            ),
            "effective_date": "1950-01-26",
        },
        "end_boundary_evidence": {
            "source_document": CONSOLIDATED,
            "page_or_locator": (
                "Article 85 footnote 1, PDF p. 71: “Subs. by the Constitution (First Amendment) "
                "Act, 1951, s. 6, for art. 85 (w.e.f. 18-6-1951).” This supports the exclusive "
                "transition boundary, not a Gazette publication page."
            ),
            "effective_date": "1951-06-18",
        },
        "text_provenance_note": (
            "Exact visually verified transcription of the 1949 scan. Line breaks/layout spacing "
            "are joined only; original spelling, clause numbering, punctuation and em dash are "
            "preserved."
        ),
        "date_distinction_note": (
            "1950-01-26 is the constitutional effective date under Article 394. It is not the "
            "Constitution adoption date."
        ),
        "unresolved_evidence_gaps": [
            "The First Amendment Gazette facsimile has not been inspected; Gazette publication provenance remains outstanding.",
            "An explicit primary record of the First Amendment President’s assent has not been inspected; the Act title date is not itself labelled assent.",
            "This coverage ends 1951-06-17 and makes no claim about dates after the legal interval ends on 1951-06-18.",
        ],
    },
    "operation_type": "baseline",
    "verification_status": "verified",
    "verification_notes": (
        "Verified for the bounded record [1950-01-26, 1951-06-18): the exact wording is visually "
        "verified from the 1949 Constitution scan at PDF p. 58, printed p. 41; Article 394 at "
        "PDF p. 250 establishes the initial effective date 1950-01-26; and the official "
        "consolidated Constitution Article 85 footnote on PDF p. 71 establishes the 1951-06-18 "
        "exclusive transition boundary. Evidence coverage is through 1951-06-17 inclusive. The "
        "First Amendment Gazette facsimile and an explicit primary assent record have not been "
        "inspected; these are Gazette-publication/assent provenance limitations, not unsupported "
        "Article-specific interval claims. No claim is made after this record’s end boundary."
    ),
    "provision_status": "in_force",
    "evidence_coverage": {
        "verified_through": "1951-06-17",
        "source_references": [
            {
                "source_document": SCAN_1949,
                "page_or_locator": "Article 85, PDF p. 58 (1-based), printed p. 41.",
                "claim": "The exact original Article 85 wording for this version, visually transcribed from the scan.",
            },
            {
                "source_document": SCAN_1949,
                "page_or_locator": "Article 394, PDF p. 250.",
                "claim": "Article 85 is not among provisions commencing at once; remaining provisions commenced on 1950-01-26.",
            },
            {
                "source_document": CONSOLIDATED,
                "page_or_locator": "Article 85 footnote 1, PDF p. 71.",
                "claim": "Section 6 substitution took effect 1951-06-18, establishing the exclusive end boundary; coverage cutoff remains the preceding day, 1951-06-17.",
            },
        ],
    },
}

FIRST_AMENDMENT_RECORD = {
    "article_number": "85",
    "version_id": "85_first_amendment_s6",
    "text": FIRST_AMENDMENT_TEXT,
    "effective_from": "1951-06-18",
    "effective_to": None,
    "source_amendment": {
        "amendment_number": 1,
        "title": "Constitution (First Amendment) Act, 1951",
        "act_date": "1951-06-18",
    },
    "source_section": "Section 6",
    "source_reference": {
        "source_document": FIRST_AMENDMENT,
        "page_or_locator": (
            "Section 6, PDF p. 4 (1-based); the Act directs that the following Article 85 "
            "“shall be substituted”. Full operative text visually inspected. No printed folio "
            "is visible."
        ),
        "commencement_evidence": {
            "source_document": CONSOLIDATED,
            "page_or_locator": (
                "Article 85 footnote 1, PDF p. 71: “Subs. by the Constitution (First Amendment) "
                "Act, 1951, s. 6, for art. 85 (w.e.f. 18-6-1951).”"
            ),
            "effective_date": "1951-06-18",
        },
        "supporting_current_text_evidence": {
            "source_document": CONSOLIDATED,
            "page_or_locator": (
                "Article 85 and footnote 1, PDF p. 71; page image inspected. Cover states edition "
                "as on 2026-05-01. Current operative wording matches Section 6 words; typography "
                "uses em dashes where the 1951 Act scan uses hyphen-minus separators."
            ),
            "snapshot_date": "2026-05-01",
            "claim": (
                "Supports current consolidated wording and the 1951 substitution annotation as "
                "of 2026-05-01. The Preface states that all constitutional amendments through the "
                "106th Amendment Act, 2023 are incorporated and that footnotes identify the Acts "
                "making amendments. This bounded coverage does not establish legal validity after "
                "the snapshot date."
            ),
        },
        "date_distinction_note": (
            "The First Amendment Act prints “[18th June, 1951.]” below its title; that date is not "
            "labelled assent on the page. The official consolidated footnote supports the legal "
            "effective date 1951-06-18. The First Amendment Gazette facsimile and primary assent "
            "record have not been inspected."
        ),
        "unresolved_evidence_gaps": [
            "The First Amendment Gazette facsimile has not been inspected; Gazette publication provenance remains outstanding.",
            "An explicit primary record of the First Amendment President’s assent has not been inspected; the Act title date is not itself labelled assent.",
            "The evidence_coverage cutoff is 2026-05-01. No legal cessation date is established and no validity after that date is claimed.",
        ],
    },
    "operation_type": "substituted",
    "verification_status": "verified",
    "verification_notes": (
        "Verified for the bounded evidence period beginning 1951-06-18 and ending at the "
        "2026-05-01 evidence cutoff: the exact replacement wording and Section 6 substitution "
        "instruction are visually verified in the First Amendment Act scan at PDF p. 4; the "
        "official consolidated Constitution Article 85 footnote on PDF p. 71 establishes "
        "effective_from 1951-06-18 and the consolidated wording; its Preface at PDF p. 2 states "
        "that all amendments through the 106th Amendment Act, 2023 are incorporated and that "
        "footnotes identify the Acts making amendments. Evidence coverage is through 2026-05-01 "
        "inclusive. effective_to remains null because no cessation date is established; no "
        "validity after the evidence cutoff is claimed."
    ),
    "provision_status": "in_force",
    "evidence_coverage": {
        "verified_through": "2026-05-01",
        "source_references": [
            {
                "source_document": FIRST_AMENDMENT,
                "page_or_locator": "Section 6, PDF p. 4 (1-based).",
                "claim": "Section 6 directs substitution and supplies the replacement Article 85 wording, preserving the Act scan’s hyphen-minus typography.",
            },
            {
                "source_document": CONSOLIDATED,
                "page_or_locator": "Preface, PDF p. 2.",
                "claim": "The official edition states it incorporates all constitutional amendments through the 106th Amendment Act, 2023, and that footnotes identify the Amendment Acts by which changes were made; the stated edition date is 2026-05-01.",
            },
            {
                "source_document": CONSOLIDATED,
                "page_or_locator": "Article 85 text and footnote 1, PDF p. 71.",
                "claim": "The Article text matches the Section 6 replacement in operative wording; its note identifies the Section 6 substitution with effect from 1951-06-18.",
            },
        ],
    },
}

ARTICLE_134A_TEXT = (
    "134A. Certificate for appeal to the Supreme Court.- Every High Court, passing or making "
    "a judgment, decree, final order, or sentence, referred to in clause (1) of article 132 or "
    "clause (1) of article 133, or clause (1) of article 134,- (a) may, if it deems fit so to "
    "do, on its own motion; and (b) shall, if an oral application is made, by or on behalf of "
    "the party aggrieved, immediately after the passing or making of such judgment, decree, "
    "final order or sentence, determine, as soon as may be after such passing or making, the "
    "question whether a certificate of the nature referred to in clause (1) of article 132, or "
    "clause (1) of article 133 or, as the case may be, sub-clause (c) of clause (1) of article "
    "134, may be given in respect of that case."
)

ARTICLE_134A_PRE_INSERTION = {
    "article_number": "134A",
    "version_id": "134A_pre_44th",
    "text": None,
    "effective_from": "1950-01-26",
    "effective_to": "1979-08-01",
    "source_amendment": None,
    "source_section": None,
    "source_reference": {
        "source_document": SCAN_1949,
        "page_or_locator": (
            "Original Constitution, PDF p. 87 (1-based), printed p. 70: Article 134 is followed by Article 135; "
            "no Article 134A appears in this original sequence."
        ),
        "commencement_evidence": {
            "source_document": SCAN_1949,
            "page_or_locator": "Article 394, PDF p. 250; remaining provisions commenced on 1950-01-26.",
            "effective_date": "1950-01-26",
        },
        "end_boundary_evidence": {
            "source_document": CONSOLIDATED,
            "page_or_locator": (
                "Article 134A footnote, PDF p. 94: inserted by the Constitution (Forty-fourth Amendment) Act, 1978, "
                "section 20, with effect from 1-8-1979."
            ),
            "effective_date": "1979-08-01",
        },
    },
    "operation_type": "not_in_force",
    "verification_status": "verified",
    "verification_notes": (
        "Verified as the not-in-force state [1950-01-26, 1979-08-01): the visually inspected original Constitution scan "
        "shows Article 134 followed by Article 135 (PDF p. 87, printed p. 70); Article 394 (PDF p. 250) establishes the "
        "initial effective date; section 20 of the 44th Amendment Act inserts a new Article 134A; and the official "
        "consolidated Constitution footnote at PDF p. 94 gives the effective boundary 1979-08-01. Evidence is supported "
        "through 1979-07-31 inclusive. The Article-specific date is taken from the official consolidated annotation; "
        "the underlying Gazette commencement facsimile and explicit assent/publication records were not inspected."
    ),
    "provision_status": "not_in_force",
    "evidence_coverage": {
        "verified_through": "1979-07-31",
        "source_references": [
            {
                "source_document": SCAN_1949,
                "page_or_locator": "Article 134 and Article 135 sequence, PDF p. 87 (1-based), printed p. 70.",
                "claim": "The original Constitution page contains Article 134 followed by Article 135, with no Article 134A in the original sequence.",
            },
            {
                "source_document": SCAN_1949,
                "page_or_locator": "Article 394, PDF p. 250.",
                "claim": "The Constitution's remaining provisions commenced on 1950-01-26.",
            },
            {
                "source_document": CONSOLIDATED,
                "page_or_locator": "Article 134A footnote, PDF p. 94.",
                "claim": "The official consolidated edition identifies 1979-08-01 as the insertion's effective date, making 1979-07-31 the final covered day for the not-in-force state.",
            },
        ],
    },
}

ARTICLE_134A_INSERTION = {
    "article_number": "134A",
    "version_id": "134A_44th_s20",
    "text": ARTICLE_134A_TEXT,
    "effective_from": "1979-08-01",
    "effective_to": None,
    "source_amendment": {
        "amendment_number": 44,
        "title": "Constitution (Forty-fourth Amendment) Act, 1978",
        "act_date": "1979-04-30",
    },
    "source_section": "Section 20",
    "source_reference": {
        "source_document": FORTY_FOURTH_AMENDMENT,
        "page_or_locator": (
            "Section 20, PDF p. 9 (1-based), 'Insertion of new article 134A'; the complete operative text was visually inspected. "
            "Line wraps joined; enclosing Act quotation marks omitted; punctuation, spelling and clause numbering preserved."
        ),
        "commencement_evidence": {
            "source_document": CONSOLIDATED,
            "page_or_locator": (
                "Article 134A footnote, PDF p. 94: 'Ins. by the Constitution (Forty-fourth Amendment) Act, 1978, s. 20 (w.e.f. 1-8-1979).'") ,
            "effective_date": "1979-08-01",
        },
        "supporting_current_text_evidence": {
            "source_document": CONSOLIDATED,
            "page_or_locator": "Article 134A and footnote, PDF p. 94; page image inspected. Cover dated as on 2026-05-01.",
            "snapshot_date": "2026-05-01",
            "claim": (
                "The official consolidated edition reproduces the operative Article 134A text and its sole insertion annotation. "
                "Its Preface (PDF p. 2) states that amendments through the 106th Amendment Act, 2023 are incorporated and that "
                "amendment footnotes identify the Acts making changes. No claim is made after the snapshot date."
            ),
        },
        "date_distinction_note": (
            "1979-04-30 is the date printed under the Act title in the local 44th Amendment scan; it is not asserted here as an "
            "assent date, Gazette publication date, or commencement date. The supported Article effective date is 1979-08-01 from "
            "the official consolidated footnote."
        ),
        "unresolved_evidence_gaps": [
            "The underlying Gazette commencement notification facsimile was not located or inspected; the effective date is supported by the official consolidated Article annotation.",
            "An explicit primary assent record and Gazette publication locator for the 44th Amendment Act were not inspected.",
            "No legal cessation date is established; evidence coverage ends 2026-05-01 and no validity after that date is claimed.",
        ],
    },
    "operation_type": "inserted",
    "verification_status": "verified",
    "verification_notes": (
        "Verified for the bounded interval beginning 1979-08-01 with evidence through 2026-05-01: the insertion instruction and "
        "complete operative wording are visually supported by 44th Amendment Act section 20, PDF p. 9; the official consolidated "
        "Constitution Article 134A footnote, PDF p. 94, supports the effective-from date and identifies the only Article-specific "
        "operation; the same page supplies the consolidated text. The official edition Preface, PDF p. 2, states that it incorporates "
        "amendments through the 106th Amendment Act, 2023 and that footnotes identify amendment sources. Evidence coverage is through "
        "2026-05-01 inclusive. The legal end remains null because no cessation date is established; no validity after the snapshot is "
        "claimed. The underlying Gazette notification, explicit assent record, and Gazette publication locator remain provenance gaps; "
        "the Article-specific effective date is sourced from the official consolidated annotation."
    ),
    "provision_status": "in_force",
    "evidence_coverage": {
        "verified_through": "2026-05-01",
        "source_references": [
            {
                "source_document": FORTY_FOURTH_AMENDMENT,
                "page_or_locator": "Section 20, PDF p. 9.",
                "claim": "The Act inserts the complete Article 134A operative text; source punctuation is preserved in this record.",
            },
            {
                "source_document": CONSOLIDATED,
                "page_or_locator": "Preface, PDF p. 2; edition cover, PDF p. 1.",
                "claim": "The official edition is as of 2026-05-01 and states that amendments through the 106th Amendment Act, 2023 are incorporated and amendment footnotes identify the Acts making changes.",
            },
            {
                "source_document": CONSOLIDATED,
                "page_or_locator": "Article 134A and its insertion footnote, PDF p. 94.",
                "claim": "The consolidated Article text supports the operative wording through the 2026-05-01 snapshot and records its insertion under section 20 with effect from 1979-08-01.",
            },
        ],
    },
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--proposal-only", action="store_true",
        help="Write expanded candidate records to a separate file without changing runtime data.",
    )
    args = parser.parse_args()
    pilot = json.loads(PILOT.read_text(encoding="utf-8"))
    records = list(pilot["records"]) + [ORIGINAL, FIRST_AMENDMENT_RECORD,
                                        ARTICLE_134A_PRE_INSERTION, ARTICLE_134A_INSERTION,
                                        *ALL_EXPANSION_RECORDS]
    dataset = {
        "dataset_id": "indian-constitution-article-version-verified-v1",
        "schema_file": "article_version.schema.json",
        "interval_convention": (
            "Half-open [effective_from, effective_to); a null effective_to means no known end."
        ),
        "coverage_note": (
            "This bounded dataset contains the frozen six-record 86th-Amendment pilot unchanged, "
            "two Article 85 records, two Article 134A records, paired insertion-state and inserted "
            "records for Articles 39A, 43A and 48A, and baseline records for Articles 52, 56, 57 and 63. Article 85 original "
            "text is covered through 1951-06-17 and its First Amendment s.6 version through 2026-05-01. "
            "Article 134A absence is covered through 1979-07-31 and its insertion through 2026-05-01. "
            "Articles 39A, 43A and 48A absence states are covered through 1977-01-02, with inserted "
            "text through 2026-05-01. Article 52/56/57/63 baseline text is covered through 2026-05-01. Article "
            "21A and Article 45 remain partially verified and excluded from retrieval. Article 51A is "
            "not included because the 42nd Amendment scan and official consolidated text differ in "
            "spelling (sprit/spirit) for clauses (e) and (h). Underlying delegated commencement Gazette "
            "facsimiles and explicit assent/publication provenance for the new insertions were not "
            "inspected. No validity after any evidence cutoff is claimed; this is not a complete "
            "Constitution-wide verified corpus."
        ),
        "records": records,
    }
    from processed.canonical.validate_article_versions import validate_dataset
    errors = validate_dataset(dataset)
    if errors:
        raise SystemExit("Dataset validation failed:\n" + "\n".join(errors[:20]))
    output_path = PROPOSAL_OUTPUT if args.proposal_only else OUTPUT
    output_path.write_text(json.dumps(dataset, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    label = "proposal" if args.proposal_only else "runtime dataset"
    print(f"Wrote {label} {output_path} with {len(records)} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
