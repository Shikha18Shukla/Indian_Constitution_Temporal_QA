"""Article 334 interval records for the bounded corpus expansion.

Eight half-open intervals cover Article 334 from the Constitution's commencement
to the 2026-05-01 consolidated-edition cutoff:

    1950-01-26  original "ten years"                 (reconstructed text)
    1960-01-05  Eighth Amendment s.2 "twenty years"   (partial boundary)
    1970-01-23  Twenty-third Amendment s.5 "thirty"   (partial boundary)
    1980-01-25  Forty-fifth Amendment s.2 "forty"     (verified)
    1989-12-20  Sixty-second Amendment s.2 "fifty"    (verified, deemed date)
    2000-01-25  Seventy-ninth Amendment s.2 "sixty"   (verified)
    2010-01-25  Ninety-fifth Amendment s.2 "seventy"  (verified)
    2020-01-25  One Hundred and Fourth Amendment s.2  (verified)

Legal-text provenance
---------------------
Only the 2020 version's operative wording is read directly from a consolidated
edition that matches its amending Act. The earlier operative versions are
*reconstructed* by reversing the phrase substitutions that the amending Acts
themselves print. No other wording change is asserted, and the marginal heading
(excluded from operative text by project convention) is not reconstructed.

Boundary provenance and why three records are partial
-----------------------------------------------------
The amending Acts for 1980, 1989, 2000, 2010 and 2020 each print an express
commencement rule (or an official consolidated footnote that supplies the
deemed date), so those five records are ``verified``.

The Eighth (1960) and Twenty-third (1970) Acts contain only "Short title"
sections and no commencement clause. Their boundaries therefore depend on the
General Clauses Act 1897 section 5 default rule (a Central Act not expressed to
commence on a particular day comes into operation on assent). No official copy
of that Act was page-inspected in this repository, and the original 1949 scan
has no text layer. Those two records, plus the reconstructed 1949 baseline, are
therefore ``partially_verified`` and are excluded from System C retrieval.
"""

from __future__ import annotations

from typing import Any


CONSOLIDATED_2026 = (
    "The Constitution of India, official consolidated edition as on 2026-05-01, "
    "raw/constitution/Constitution_of_India_2024.pdf; SHA-256 "
    "4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b"
)
ROOT_SCAN_1949 = (
    "The Constitution of India (1949), local image-based scan "
    "raw/sources/Constitution_of_India_English_1949.pdf; SHA-256 "
    "9d907654a9f800c0629000b6011e8b112a2d2b7f599a3130c618235b2b38f007"
)
ACT_8 = (
    "The Constitution (Eighth Amendment) Act, 1959, official Act PDF "
    "raw/sources/official/amendment_acts/008_Constitution_Amendment_Act_official.pdf; "
    "SHA-256 61057b407610959f0bc909741fe975b02cc458a7688218efc64003a4e4c2cff0"
)
ACT_23 = (
    "The Constitution (Twenty-third Amendment) Act, 1969, official Act PDF "
    "raw/sources/official/amendment_acts/023_Constitution_Amendment_Act_official.pdf; "
    "SHA-256 c46c2444ecc9b41a20cfa665ac8f98bda2acaf4caa2ae415d75cf6a80529d79d"
)
ACT_45 = (
    "The Constitution (Forty-fifth Amendment) Act, 1980, official Act PDF "
    "raw/sources/official/amendment_acts/045_Constitution_Amendment_Act_official.pdf; "
    "SHA-256 ac675da542b7e4a8b2405a013a01548c99fe4ad42ab697ab17e4691dfb33471d"
)
ACT_62 = (
    "The Constitution (Sixty-second Amendment) Act, 1989, official Act PDF "
    "raw/sources/official/amendment_acts/062_Constitution_Amendment_Act_official.pdf; "
    "SHA-256 fcb4bf9352868a69ca68d0a9e7c4067032c2021ec0e8c327628b5e5f2b9787ca"
)
ACT_79 = (
    "The Constitution (Seventy-ninth Amendment) Act, 1999, official Gazette PDF "
    "raw/sources/official/amendment_acts/079_Constitution_Amendment_Act_official.pdf; "
    "SHA-256 4fc3b50c96560453c67f755c3d285f54ff4ddfa35e02668ab8e13f7f82e1add2"
)
ACT_95 = (
    "The Constitution (Ninety-fifth Amendment) Act, 2009, official Gazette PDF "
    "raw/sources/official/amendment_acts/095_Constitution_Amendment_Act_official.pdf; "
    "SHA-256 944ca4cc31c5a63f9f2e8b1c28036baa38c9286026cc607fbd52af59dfc05735"
)
ACT_104 = (
    "The Constitution (One Hundred and Fourth Amendment) Act, 2019, official Gazette PDF "
    "raw/amendments/104_Amendment_2019.pdf; SHA-256 "
    "46125bd43eef53d4a5680ad8cc15f2498ca7baeb39749e770132e5da8febbb35"
)

GCA_1897_NOTE = (
    "General Clauses Act 1897, section 5: where a Central Act is not expressed to come "
    "into operation on a particular day, it comes into operation on the day it receives "
    "assent. No official copy of the General Clauses Act was page-inspected in this "
    "repository, so this default rule is cited but not page-verified locally."
)

ARTICLE_334_TEMPLATE = (
    "334. Notwithstanding anything in the foregoing provisions of this Part, the "
    "provisions of this Constitution relating to\u2014 (a) the reservation of seats for "
    "the Scheduled Castes and the Scheduled Tribes in the House of the People and in the "
    "Legislative Assemblies of the States; and (b) the representation of the Anglo-Indian "
    "community in the House of the People and in the Legislative Assemblies of the States "
    "by nomination, shall cease to have effect on the expiration of a period of {period} "
    "from the commencement of this Constitution: Provided that nothing in this article "
    "shall affect any representation in the House of the People or in the Legislative "
    "Assembly of a State until the dissolution of the then existing House or Assembly, as "
    "the case may be."
)


def article_334_text(period: str) -> str:
    """Return the operative Article 334 text with the evidenced period phrase."""
    return ARTICLE_334_TEMPLATE.format(period=period)


def _record(
    *,
    version_id: str,
    period: str,
    effective_from: str,
    effective_to: str | None,
    verification_status: str,
    operation_type: str,
    source_document: str,
    page_or_locator: str,
    commencement_document: str,
    commencement_locator: str,
    commencement_date: str,
    text_provenance: str,
    date_distinction: str,
    gaps: list[str],
    notes: str,
    coverage_through: str,
    coverage_refs: list[dict[str, str]],
    amendment_number: int | None = None,
    amendment_title: str | None = None,
    act_date: str | None = None,
    source_section: str | None = None,
    end_document: str | None = None,
    end_locator: str | None = None,
    end_date: str | None = None,
) -> dict[str, Any]:
    source_amendment = None
    if amendment_number is not None:
        source_amendment = {
            "amendment_number": amendment_number,
            "title": amendment_title,
            "act_date": act_date,
        }
    source_reference: dict[str, Any] = {
        "source_document": source_document,
        "page_or_locator": page_or_locator,
        "commencement_evidence": {
            "source_document": commencement_document,
            "page_or_locator": commencement_locator,
            "effective_date": commencement_date,
        },
        "text_provenance_note": text_provenance,
        "date_distinction_note": date_distinction,
        "unresolved_evidence_gaps": gaps,
    }
    if effective_to is not None:
        source_reference["end_boundary_evidence"] = {
            "source_document": end_document,
            "page_or_locator": end_locator,
            "effective_date": end_date,
        }
    return {
        "article_number": "334",
        "version_id": version_id,
        "text": article_334_text(period),
        "effective_from": effective_from,
        "effective_to": effective_to,
        "source_amendment": source_amendment,
        "source_section": source_section,
        "source_reference": source_reference,
        "operation_type": operation_type,
        "verification_status": verification_status,
        "verification_notes": notes,
        "provision_status": "in_force",
        "evidence_coverage": {
            "verified_through": coverage_through,
            "source_references": coverage_refs,
        },
    }


BASELINE_1949 = _record(
    version_id="334_original_1949",
    period="ten years",
    effective_from="1950-01-26",
    effective_to="1960-01-05",
    verification_status="partially_verified",
    operation_type="baseline",
    source_document=ROOT_SCAN_1949,
    page_or_locator=(
        "Article 334, original Constitution. The 1949 scan is image-only (no text layer) "
        "and the Article page was not OCR/visually re-read for this expansion. The original "
        "operative phrase 'ten years' is independently evidenced by the Eighth Amendment Act "
        "1959 s.2, official Act PDF p. 4, which substitutes 'ten years' with 'twenty years'."
    ),
    commencement_document=CONSOLIDATED_2026,
    commencement_locator=(
        "Article 394 (Commencement), PDF p. 283: 'the remaining provisions of this "
        "Constitution shall come into force on the twenty-sixth day of January, 1950'. "
        "Article 394 is unamended at this point, so the official consolidated edition "
        "transcribes the original commencement rule."
    ),
    commencement_date="1950-01-26",
    text_provenance=(
        "RECONSTRUCTED, not a verbatim scan transcription. The full operative Article 334 "
        "text is the 2026 consolidated wording with only the evidenced period phrase changed: "
        "'eighty years in respect of clause (a) and seventy years in respect of clause (b)' "
        "replaced by 'ten years'. The Eighth Amendment s.2 substitution is the direct evidence "
        "for the pre-1960 phrase. No other wording change is asserted; the marginal heading is "
        "excluded from operative text by project convention."
    ),
    date_distinction=(
        "effective_from 1950-01-26 is the Constitution commencement date under Article 394, "
        "not an Act assent or publication date. effective_to 1960-01-05 is the Eighth Amendment "
        "Act's printed date, used only as the commencement boundary under the General Clauses "
        "Act 1897 s.5 default; that Act contains no commencement clause."
    ),
    gaps=[
        "The 1949 Constitution scan is image-only and Article 334 was not OCR/visually re-read, so the baseline text is reconstructed rather than transcribed.",
        "The Eighth Amendment Act 1959 prints [5th January, 1960.] but has no commencement clause; the General Clauses Act 1897 s.5 rule and a primary assent record were not page-inspected from an official local copy.",
        "Evidence coverage ends 1960-01-04 and no claim is made on or after 1960-01-05 for this version.",
    ],
    notes=(
        "Partially verified bounded baseline for Article 334, [1950-01-26, 1960-01-05). "
        "Article 394 pdf p. 250 supports the initial date; the Eighth Amendment Act 1959 s.2 "
        "proves the operative phrase before that Act was 'ten years'; the official consolidated "
        "Article 334 text and footnote chain show the later phrase substitutions. The text is "
        "reconstructed and the end boundary depends on the un-page-verified General Clauses Act "
        "1897 s.5 default, so this record is excluded from System C retrieval."
    ),
    coverage_through="1960-01-04",
    coverage_refs=[
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 394 (Commencement), PDF p. 283.",
         "claim": "The Constitution's remaining provisions commenced on 1950-01-26."},
        {"source_document": ACT_8, "page_or_locator": "Section 2, PDF p. 4.",
         "claim": "The Eighth Amendment substitutes 'ten years' with 'twenty years', directly evidencing the original period phrase."},
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 334 text and footnotes, PDF pp. 223-224.",
         "claim": "The official consolidated text and its substitution chain bound the later changes through 2026-05-01."},
    ],
    end_document=ACT_8,
    end_locator=(
        "Title page PDF p. 3 prints [5th January, 1960.]; section 2 PDF p. 4 substitutes "
        "'ten years' with 'twenty years'. The boundary depends on the General Clauses Act "
        "1897 s.5 default because the Act has no commencement clause."
    ),
    end_date="1960-01-05",
)


EIGHTH_1960 = _record(
    version_id="334_8th_s2",
    period="twenty years",
    effective_from="1960-01-05",
    effective_to="1970-01-23",
    verification_status="partially_verified",
    operation_type="substituted",
    source_document=ACT_8,
    page_or_locator=(
        "Section 2, PDF p. 4: 'In article 334 of the Constitution, for the words \"ten years\" "
        "the words \"twenty years\" shall be substituted.' Section 1, PDF p. 4, is 'Short "
        "title' only and contains no commencement clause."
    ),
    commencement_document=ACT_8,
    commencement_locator=(
        "Printed Act date [5th January, 1960.], PDF p. 3; section 1 has no commencement clause. "
        "Under the General Clauses Act 1897 s.5 default the Act would come into operation on "
        "assent, taken as the printed date; no primary assent record was page-inspected."
    ),
    commencement_date="1960-01-05",
    text_provenance=(
        "RECONSTRUCTED by reversing the Twenty-third Amendment's page-verified substitution of "
        "'twenty years' with 'thirty years' on the 2026 consolidated Article 334 text. Only the "
        "period phrase is changed; the marginal heading is excluded."
    ),
    date_distinction=(
        "The Act prints [5th January, 1960.]. It does not label that date as assent and contains "
        "no commencement clause. 1960-01-05 is therefore a proposed boundary under the General "
        "Clauses Act 1897 s.5 default, not a page-verified assent or Gazette publication date."
    ),
    gaps=[
        "No commencement clause appears in the Act; the General Clauses Act 1897 s.5 default rule and a primary assent record were not page-inspected from an official local copy.",
        "The Act PDF is a reprint whose first pages carry an unrelated Fourth-Amendment Statement of Objects and Reasons; the operative Act text at PDF pp. 3-4 is nevertheless visually legible.",
        "Evidence coverage ends 1970-01-22 and no claim is made on or after 1970-01-23 for this version.",
    ],
    notes=(
        "Partially verified Article 334 version [1960-01-05, 1970-01-23). The operative "
        "substitution is page-verified from the Eighth Amendment Act 1959 s.2, PDF p. 4, and the "
        "next phrase boundary is page-verified from the Twenty-third Amendment Act 1969 s.5, "
        "PDF p. 2. The start boundary depends on the un-page-verified General Clauses Act 1897 "
        "s.5 default because the Act has no commencement clause, so this record is excluded from "
        "System C retrieval."
    ),
    coverage_through="1970-01-22",
    coverage_refs=[
        {"source_document": ACT_8, "page_or_locator": "Section 2, PDF p. 4.",
         "claim": "The Eighth Amendment substitutes 'ten years' with 'twenty years'."},
        {"source_document": ACT_8, "page_or_locator": "Title page, PDF p. 3; section 1, PDF p. 4.",
         "claim": "The Act prints [5th January, 1960.] and section 1 is 'Short title' only, with no commencement clause."},
        {"source_document": ACT_23, "page_or_locator": "Section 5, PDF p. 2.",
         "claim": "The Twenty-third Amendment substitutes 'twenty years' with 'thirty years', establishing the end boundary."},
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 334 text and footnotes, PDF pp. 223-224.",
         "claim": "The consolidated text and footnote chain corroborate the period-phrase sequence through 2026-05-01."},
    ],
    amendment_number=8,
    amendment_title="Constitution (Eighth Amendment) Act, 1959",
    act_date="1960-01-05",
    source_section="Section 2",
    end_document=ACT_23,
    end_locator="Section 5, PDF p. 2, substituting 'thirty years' for 'twenty years'.",
    end_date="1970-01-23",
)


TWENTY_THIRD_1970 = _record(
    version_id="334_23rd_s5",
    period="thirty years",
    effective_from="1970-01-23",
    effective_to="1980-01-25",
    verification_status="partially_verified",
    operation_type="substituted",
    source_document=ACT_23,
    page_or_locator=(
        "Section 5, PDF p. 2: 'In article 334 of the Constitution, for the words \"twenty years\", "
        "the words \"thirty years\" shall be substituted.' Section 1 is 'Short title' only."
    ),
    commencement_document=ACT_23,
    commencement_locator=(
        "Printed Act date [23rd January, 1970.], PDF p. 2; section 1 has no commencement clause. "
        "The official consolidated edition, PDF p. 223 footnote 3, records section 4 of the same "
        "Act (Article 333) as effective 23-1-1970, corroborating whole-Act commencement. The "
        "General Clauses Act 1897 s.5 rule itself was not page-inspected locally."
    ),
    commencement_date="1970-01-23",
    text_provenance=(
        "RECONSTRUCTED by reversing the Forty-fifth Amendment's page-verified substitution of "
        "'thirty years' with 'forty years' on the 2026 consolidated Article 334 text. Only the "
        "period phrase is changed; the marginal heading is excluded."
    ),
    date_distinction=(
        "The Act prints [23rd January, 1970.] and contains no commencement clause. 1970-01-23 is "
        "supported as the whole-Act commencement date by the official consolidated footnote for "
        "Article 333 s.4 (w.e.f. 23-1-1970) but still relies on the General Clauses Act 1897 s.5 "
        "default to transfer that date to Article 334 s.5; a primary assent record was not "
        "page-inspected."
    ),
    gaps=[
        "The Act has no commencement clause; the General Clauses Act 1897 s.5 default rule and a primary assent record were not page-inspected from an official local copy.",
        "Whole-Act commencement is corroborated by the official consolidated footnote for section 4 (Article 333) at PDF p. 223, but that footnote does not itself name Article 334.",
        "Evidence coverage ends 1980-01-24 and no claim is made on or after 1980-01-25 for this version.",
    ],
    notes=(
        "Partially verified Article 334 version [1970-01-23, 1980-01-25). The operative "
        "substitution is page-verified from the Twenty-third Amendment Act 1969 s.5, PDF p. 2; "
        "the end boundary is page-verified from the Forty-fifth Amendment Act 1980 s.1(2) and "
        "s.2, PDF p. 1. The start boundary is corroborated by the consolidated Article 333 "
        "footnote (w.e.f. 23-1-1970) but still depends on the un-page-verified General Clauses "
        "Act 1897 s.5 default, so this record is excluded from System C retrieval."
    ),
    coverage_through="1980-01-24",
    coverage_refs=[
        {"source_document": ACT_23, "page_or_locator": "Section 5, PDF p. 2.",
         "claim": "The Twenty-third Amendment substitutes 'twenty years' with 'thirty years'."},
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 333 footnote 3, PDF p. 223.",
         "claim": "Section 4 of the same Act (Article 333) is recorded as effective 23-1-1970, corroborating whole-Act commencement."},
        {"source_document": ACT_45, "page_or_locator": "Section 1(2) and section 2, PDF p. 1.",
         "claim": "The Forty-fifth Amendment deems commencement on 1980-01-25 and substitutes 'thirty years' with 'forty years', establishing the end boundary."},
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 334 text and footnotes, PDF pp. 223-224.",
         "claim": "The consolidated text and footnote chain corroborate the period-phrase sequence through 2026-05-01."},
    ],
    amendment_number=23,
    amendment_title="Constitution (Twenty-third Amendment) Act, 1969",
    act_date="1970-01-23",
    source_section="Section 5",
    end_document=ACT_45,
    end_locator="Section 1(2) deemed commencement 25-1-1980; section 2 substitution, PDF p. 1.",
    end_date="1980-01-25",
)


FORTY_FIFTH_1980 = _record(
    version_id="334_45th_s2",
    period="forty years",
    effective_from="1980-01-25",
    effective_to="1989-12-20",
    verification_status="verified",
    operation_type="substituted",
    source_document=ACT_45,
    page_or_locator=(
        "Section 2, PDF p. 1 (single-page Act): 'In article 334 of the Constitution for the "
        "words \"thirty years\"; the words \"forty years\" shall be substituted.'"
    ),
    commencement_document=ACT_45,
    commencement_locator=(
        "Section 1(2), PDF p. 1: 'It shall be deemed to have come into force on the 25th day of "
        "January, 1980.'"
    ),
    commencement_date="1980-01-25",
    text_provenance=(
        "RECONSTRUCTED by reversing the Sixty-second Amendment's page-verified substitution of "
        "'forty years' with 'fifty years' on the 2026 consolidated Article 334 text. Only the "
        "period phrase is changed; the marginal heading is excluded."
    ),
    date_distinction=(
        "The Act prints [14th April, 1980.] under its title, but section 1(2) expressly deems it "
        "to have come into force on 1980-01-25. The printed date is not used as the effective "
        "date. The end boundary 1989-12-20 is the Sixty-second Amendment's deemed date, not its "
        "printed assent date 1990-01-25."
    ),
    gaps=[
        "The Act PDF is an official reprint without a Gazette wrapper, so a primary assent/publication record was not inspected; the commencement date is nevertheless express in section 1(2).",
        "The operative wording is reconstructed from the consolidated text rather than read from a verbatim historical consolidated edition.",
        "Evidence coverage ends 1989-12-19 and no claim is made on or after 1989-12-20 for this version.",
    ],
    notes=(
        "Verified Article 334 version [1980-01-25, 1989-12-20). Section 2 of the Forty-fifth "
        "Amendment Act 1980, PDF p. 1, supplies the operative phrase substitution; section 1(2) "
        "expressly deems commencement on 1980-01-25. The official consolidated footnote 1 at PDF "
        "p. 224 records the same substitution with effect from 25-1-1980 and supplies the chain to "
        "the next change. Text is explicitly reconstructed from the evidenced phrase substitution."
    ),
    coverage_through="1989-12-19",
    coverage_refs=[
        {"source_document": ACT_45, "page_or_locator": "Section 1(2) and section 2, PDF p. 1.",
         "claim": "The Act deems commencement on 1980-01-25 and substitutes 'thirty years' with 'forty years'."},
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 334 footnote 1, PDF p. 224.",
         "claim": "The consolidated footnote records the Forty-fifth Amendment substitution with effect from 25-1-1980."},
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 334 text, PDF pp. 223-224.",
         "claim": "The consolidated wording supports the reconstruction of the operative text with only the period phrase changed."},
        {"source_document": ACT_62, "page_or_locator": "Section 1(2) and section 2, PDF p. 1.",
         "claim": "The Sixty-second Amendment substitutes 'forty years' with 'fifty years' and establishes the end boundary."},
    ],
    amendment_number=45,
    amendment_title="Constitution (Forty-fifth Amendment) Act, 1980",
    act_date="1980-04-14",
    source_section="Section 2",
    end_document=ACT_62,
    end_locator=(
        "Section 1(2) deemed commencement; section 2 substitution. Official consolidated footnote 1, "
        "PDF p. 224, gives the deemed date 20-12-1989."
    ),
    end_date="1989-12-20",
)


SIXTY_SECOND_1989 = _record(
    version_id="334_62nd_s2",
    period="fifty years",
    effective_from="1989-12-20",
    effective_to="2000-01-25",
    verification_status="verified",
    operation_type="substituted",
    source_document=ACT_62,
    page_or_locator=(
        "Section 2, PDF p. 1: 'In article 334 of the Constitution, for the words \"forty years\", "
        "the words \"fifty years\" shall be substituted.'"
    ),
    commencement_document=ACT_62,
    commencement_locator=(
        "Section 1(2), PDF p. 1: 'It shall be deemed to have come into force on the date on "
        "which the Bill for this Act is introduced in the Council of States.' The official "
        "consolidated footnote 1, PDF p. 224, supplies that deemed date as 20-12-1989."
    ),
    commencement_date="1989-12-20",
    text_provenance=(
        "RECONSTRUCTED by reversing the Seventy-ninth Amendment's page-verified substitution of "
        "'fifty years' with 'sixty years' on the 2026 consolidated Article 334 text. Only the "
        "period phrase is changed; the marginal heading is excluded."
    ),
    date_distinction=(
        "Three distinct dates must not be conflated: the Statement of Objects and Reasons is "
        "dated 1989-12-16; the Act prints the assent date [25th January, 1990.] (1990-01-25); "
        "and section 1(2) substitutes a deemed commencement tied to introduction of the Bill in "
        "the Council of States. The official consolidated footnote gives the deemed date "
        "1989-12-20. The effective date used here is 1989-12-20, not the printed assent date."
    ),
    gaps=[
        "The Act PDF does not itself print the Bill-introduction date; 1989-12-20 comes from the official consolidated footnote, not from a page-inspected Council of States journal.",
        "The operative wording is reconstructed from the consolidated text rather than read from a verbatim historical consolidated edition.",
        "Evidence coverage ends 2000-01-24 and no claim is made on or after 2000-01-25 for this version.",
    ],
    notes=(
        "Verified Article 334 version [1989-12-20, 2000-01-25). Section 2 of the Sixty-second "
        "Amendment Act 1989, PDF p. 1, supplies the operative phrase substitution; section 1(2) "
        "provides a deemed commencement and the official consolidated footnote 1 at PDF p. 224 "
        "supplies the deemed date 1989-12-20. Assent (1990-01-25) is explicitly not used as the "
        "effective date. Text is explicitly reconstructed from the evidenced phrase substitution."
    ),
    coverage_through="2000-01-24",
    coverage_refs=[
        {"source_document": ACT_62, "page_or_locator": "Section 1(2) and section 2, PDF p. 1.",
         "claim": "The Act substitutes 'forty years' with 'fifty years' and provides a deemed commencement tied to Bill introduction."},
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 334 footnote 1, PDF p. 224.",
         "claim": "The consolidated footnote records the Sixty-second Amendment substitution with effect from 20-12-1989."},
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 334 text, PDF pp. 223-224.",
         "claim": "The consolidated wording supports the reconstruction of the operative text with only the period phrase changed."},
        {"source_document": ACT_79, "page_or_locator": "Section 1(2) and section 2, PDF p. 1.",
         "claim": "The Seventy-ninth Amendment comes into force on 2000-01-25 and substitutes 'fifty years' with 'sixty years', establishing the end boundary."},
    ],
    amendment_number=62,
    amendment_title="Constitution (Sixty-second Amendment) Act, 1989",
    act_date="1990-01-25",
    source_section="Section 2",
    end_document=ACT_79,
    end_locator="Section 1(2) commencement 25-1-2000; section 2 substitution, PDF p. 1.",
    end_date="2000-01-25",
)


SEVENTY_NINTH_2000 = _record(
    version_id="334_79th_s2",
    period="sixty years",
    effective_from="2000-01-25",
    effective_to="2010-01-25",
    verification_status="verified",
    operation_type="substituted",
    source_document=ACT_79,
    page_or_locator=(
        "Section 2, PDF p. 1: 'In article 334 of the Constitution, for the words \"fifty years\", "
        "the words \"sixty years\" shall be substituted.'"
    ),
    commencement_document=ACT_79,
    commencement_locator=(
        "Section 1(2), PDF p. 1: 'It shall come into force on the 25th day of January, 2000.'"
    ),
    commencement_date="2000-01-25",
    text_provenance=(
        "RECONSTRUCTED by reversing the Ninety-fifth Amendment's page-verified substitution of "
        "'sixty years' with 'seventy years' on the 2026 consolidated Article 334 text. Only the "
        "period phrase is changed; the marginal heading is excluded."
    ),
    date_distinction=(
        "The Gazette states assent on 2000-01-21 and publication on 2000-01-21; the Act prints "
        "[21st January, 2000.]. Section 1(2) separately fixes commencement on 2000-01-25. The "
        "effective date used here is the express commencement date, not the assent or publication "
        "date."
    ),
    gaps=[
        "The Act PDF is a Gazette page whose OCR text is noisy; the operative substitution and section 1(2) are nevertheless legible enough to verify.",
        "The operative wording is reconstructed from the consolidated text rather than read from a verbatim historical consolidated edition.",
        "Evidence coverage ends 2010-01-24 and no claim is made on or after 2010-01-25 for this version.",
    ],
    notes=(
        "Verified Article 334 version [2000-01-25, 2010-01-25). Section 2 of the Seventy-ninth "
        "Amendment Act 1999, PDF p. 1, supplies the operative phrase substitution; section 1(2) "
        "expressly fixes commencement on 2000-01-25. The official consolidated footnote 1 at PDF "
        "p. 224 records the same change with effect from 25-1-2000. Assent/publication dates are "
        "kept distinct from commencement. Text is explicitly reconstructed."
    ),
    coverage_through="2010-01-24",
    coverage_refs=[
        {"source_document": ACT_79, "page_or_locator": "Section 1(2) and section 2, PDF p. 1.",
         "claim": "The Act comes into force on 2000-01-25 and substitutes 'fifty years' with 'sixty years'."},
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 334 footnote 1, PDF p. 224.",
         "claim": "The consolidated footnote records the Seventy-ninth Amendment substitution with effect from 25-1-2000."},
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 334 text, PDF pp. 223-224.",
         "claim": "The consolidated wording supports the reconstruction of the operative text with only the period phrase changed."},
        {"source_document": ACT_95, "page_or_locator": "Section 1(2) and section 2, PDF p. 1.",
         "claim": "The Ninety-fifth Amendment comes into force on 2010-01-25 and substitutes 'sixty years' with 'seventy years', establishing the end boundary."},
    ],
    amendment_number=79,
    amendment_title="Constitution (Seventy-ninth Amendment) Act, 1999",
    act_date="2000-01-21",
    source_section="Section 2",
    end_document=ACT_95,
    end_locator="Section 1(2) commencement 25-1-2010; section 2 substitution, PDF p. 1.",
    end_date="2010-01-25",
)


NINETY_FIFTH_2010 = _record(
    version_id="334_95th_s2",
    period="seventy years",
    effective_from="2010-01-25",
    effective_to="2020-01-25",
    verification_status="verified",
    operation_type="substituted",
    source_document=ACT_95,
    page_or_locator=(
        "Section 2, PDF p. 1: 'In article 334 of the Constitution, for the words \"sixty years\", "
        "the words \"seventy years\" shall be substituted.'"
    ),
    commencement_document=ACT_95,
    commencement_locator=(
        "Section 1(2), PDF p. 1: 'It shall come into force on the 25th day of January, 2010.'"
    ),
    commencement_date="2010-01-25",
    text_provenance=(
        "RECONSTRUCTED by reversing the One Hundred and Fourth Amendment's page-verified "
        "substitution of 'seventy years' with the two-clause period phrase on the 2026 consolidated "
        "Article 334 text. Only the period phrase is changed; the marginal heading is excluded."
    ),
    date_distinction=(
        "The Gazette states assent on 2010-01-18 and publication on 2010-01-19; the Act prints "
        "[18th January, 2010.]. Section 1(2) separately fixes commencement on 2010-01-25. The "
        "effective date used here is the express commencement date, not the assent or publication "
        "date."
    ),
    gaps=[
        "The Act PDF is a Gazette page with noisy OCR; the operative substitution and section 1(2) are nevertheless legible enough to verify.",
        "The operative wording is reconstructed from the consolidated text rather than read from a verbatim historical consolidated edition.",
        "Evidence coverage ends 2020-01-24 and no claim is made on or after 2020-01-25 for this version.",
    ],
    notes=(
        "Verified Article 334 version [2010-01-25, 2020-01-25). Section 2 of the Ninety-fifth "
        "Amendment Act 2009, PDF p. 1, supplies the operative phrase substitution; section 1(2) "
        "expressly fixes commencement on 2010-01-25. The official consolidated footnote 1 at PDF "
        "p. 224 records the same change with effect from 25-1-2010. Assent/publication dates are "
        "kept distinct from commencement. Text is explicitly reconstructed."
    ),
    coverage_through="2020-01-24",
    coverage_refs=[
        {"source_document": ACT_95, "page_or_locator": "Section 1(2) and section 2, PDF p. 1.",
         "claim": "The Act comes into force on 2010-01-25 and substitutes 'sixty years' with 'seventy years'."},
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 334 footnote 1, PDF p. 224.",
         "claim": "The consolidated footnote records the Ninety-fifth Amendment substitution with effect from 25-1-2010."},
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 334 text, PDF pp. 223-224.",
         "claim": "The consolidated wording supports the reconstruction of the operative text with only the period phrase changed."},
        {"source_document": ACT_104, "page_or_locator": "Section 1(2) and section 2(b), PDF pp. 1-2.",
         "claim": "The One Hundred and Fourth Amendment comes into force on 2020-01-25 and substitutes the two-clause period phrase, establishing the end boundary."},
    ],
    amendment_number=95,
    amendment_title="Constitution (Ninety-fifth Amendment) Act, 2009",
    act_date="2010-01-18",
    source_section="Section 2",
    end_document=ACT_104,
    end_locator="Section 1(2) commencement 25-1-2020; section 2(b) substitution, PDF pp. 1-2.",
    end_date="2020-01-25",
)


ONE_HUNDRED_FOURTH_2020 = _record(
    version_id="334_104th_s2",
    period="eighty years in respect of clause (a) and seventy years in respect of clause (b)",
    effective_from="2020-01-25",
    effective_to=None,
    verification_status="verified",
    operation_type="substituted",
    source_document=ACT_104,
    page_or_locator=(
        "Section 2(a), PDF p. 1, substitutes the marginal heading; section 2(b), PDF pp. 1-2: "
        "'for the words \"seventy years\", the words \"eighty years in respect of clause (a) and "
        "seventy years in respect of clause (b)\" shall be substituted.'"
    ),
    commencement_document=ACT_104,
    commencement_locator=(
        "Section 1(2), PDF p. 1: 'It shall come into force on the 25th day of January, 2020.' "
        "The Gazette also states assent on 2020-01-21 and publication on 2020-01-22."
    ),
    commencement_date="2020-01-25",
    text_provenance=(
        "VERBATIM current operative wording from the official consolidated edition as on 2026-05-01, "
        "PDF pp. 223-224, which matches section 2(b) of the 104th Amendment. The marginal heading "
        "substituted by section 2(a) is excluded from operative text by project convention."
    ),
    date_distinction=(
        "Three dates are distinct: assent 2020-01-21, Gazette publication 2020-01-22, and express "
        "commencement 2020-01-25 under section 1(2). The effective date used here is 2020-01-25. "
        "The Act prints [21st January, 2020.], which is the assent date, not the commencement date."
    ),
    gaps=[
        "No later amendment to Article 334 is established; evidence coverage ends at the 2026-05-01 consolidated-edition snapshot and no later legal currency is claimed.",
        "The marginal heading was also substituted by section 2(a), but it is excluded from operative text by project convention.",
    ],
    notes=(
        "Verified Article 334 version [2020-01-25, open-ended with evidence through 2026-05-01). "
        "Section 2(a)-(b) of the One Hundred and Fourth Amendment Act 2019, official Gazette PDF "
        "pp. 1-2, substitutes the marginal heading and the period phrase; section 1(2) fixes "
        "commencement on 2020-01-25. The official consolidated Article 334 text and footnote 1 at "
        "PDF pp. 223-224 match and bound the change. Assent, publication and commencement are "
        "explicitly distinguished."
    ),
    coverage_through="2026-05-01",
    coverage_refs=[
        {"source_document": ACT_104, "page_or_locator": "Section 1(2) and section 2(a)-(b), PDF pp. 1-2.",
         "claim": "The Act comes into force on 2020-01-25 and substitutes the marginal heading and the two-clause period phrase."},
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 334 footnote 1 and marginal-heading footnote 4, PDF pp. 223-224.",
         "claim": "The consolidated footnotes record the 104th Amendment substitution with effect from 25-1-2020."},
        {"source_document": CONSOLIDATED_2026, "page_or_locator": "Article 334 text, PDF pp. 223-224; edition cover PDF p. 1 and Preface PDF p. 2.",
         "claim": "The official edition is as of 2026-05-01, incorporates amendments through the 106th Amendment Act, 2023, and reproduces the 2020 operative wording."},
    ],
    amendment_number=104,
    amendment_title="Constitution (One Hundred and Fourth Amendment) Act, 2019",
    act_date="2020-01-21",
    source_section="Section 2",
)


ARTICLE_334_RECORDS = [
    BASELINE_1949,
    EIGHTH_1960,
    TWENTY_THIRD_1970,
    FORTY_FIFTH_1980,
    SIXTY_SECOND_1989,
    SEVENTY_NINTH_2000,
    NINETY_FIFTH_2010,
    ONE_HUNDRED_FOURTH_2020,
]
