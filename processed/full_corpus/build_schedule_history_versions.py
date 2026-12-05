"""Build the verified First and Fourth Schedule historical-version dataset.

The operative entries below are transcribed from the Constitution
(Seventh Amendment) Act, 1956, section 2(2), local official Act PDF
(PDF pp. 6-8; SHA-256 in each record), visually inspected page by page.
Leader dots and justified line breaks are typographic only and are joined;
hyphenated line-break words (Chief Com-missioner's, compri-sed) are joined.
The interval end is the appointed day in section 2(a) of the Rajasthan
and Madhya Pradesh (Transfer of Territories) Act, 1959 (47 of 1959),
read with section 4 of that Act. No text is generated beyond those pages
and the cross-checks recorded in the coverage references.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "processed" / "full_corpus"
OUTPUT = DATA / "schedule_history_versions.json"

SEVENTH_DOC = (
    "The Constitution (Seventh Amendment) Act, 1956, official Act PDF "
    "raw/sources/official/amendment_acts/007_Constitution_Amendment_Act_official.pdf; "
    "SHA-256 301c37b48ef6b42451f524c41aaab36db200a5a18f4e41d380bc39dcba4b627f"
)
CONSOLIDATED_DOC = (
    "The Constitution of India [As on 1st May, 2026], Legislative Department consolidated edition, "
    "raw/sources/official/constitution/phase8/Constitution_of_India_as_on_2026-05-01_OFFICIAL_BROWSER_DOWNLOAD.pdf; "
    "SHA-256 4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b"
)
TRANSFER_1959_DOC = (
    "The Rajasthan and Madhya Pradesh (Transfer of Territories) Act, 1959 (47 of 1959), India Code official PDF "
    "raw/sources/official/other_acts/Rajasthan_Madhya_Pradesh_Transfer_of_Territories_Act_1959_47_of_1959_indiacode.pdf; "
    "SHA-256 3028571b014d461a6d36e703ed8a56249d1a2d5c57c03039909dafc33e30c723"
)
AP_MADRAS_DOC = (
    "The Andhra Pradesh and Madras (Alteration of Boundaries) Act, 1959 (56 of 1959), Telangana High Court-hosted "
    "law-report reprint PDF raw/sources/official/other_acts/Andhra_Pradesh_Madras_Alteration_of_Boundaries_Act_1959_56_of_1959_thc.pdf; "
    "SHA-256 df37c3bfef8584e8fcb4d063720b95affc8a46081ad2a03181d58f352ca398d0"
)
EIGHTH_DOC = (
    "The Constitution (Eighth Amendment) Act, 1959, official Act PDF "
    "raw/sources/official/amendment_acts/008_Constitution_Amendment_Act_official.pdf; "
    "SHA-256 61057b407610959f0bc909741fe975b02cc458a7688218efc64003a4e4c2cff0"
)

COMMENCEMENT = {
    "source_document": SEVENTH_DOC,
    "page_or_locator": (
        "Section 1(2), PDF p. 6: 'It shall come into force on the 1st day of November, 1956.' "
        "No printed folio is visible on this page."
    ),
    "effective_date": "1956-11-01",
}
END_BOUNDARY = {
    "source_document": TRANSFER_1959_DOC,
    "page_or_locator": (
        "Printed p. 2 (PDF p. 2), section 2(a): ''appointed day' means the 1st day of October, 1959'; "
        "section 4: 'As from the appointed day, in the First Schedule to the Constitution' the entries against "
        "'6. Madhya Pradesh' and '11. Rajasthan' are amended. The Act heading prints '[18th September, 1959.]'; "
        "that printed date is not the effective date."
    ),
    "effective_date": "1959-10-01",
}
GAPS = [
    "The Gazette of India facsimile for the Seventh Amendment Act and for Act 47 of 1959 was not inspected; "
    "the effective dates are taken from the enacted commencement/appointed-day provisions in the cited Act PDFs "
    "and corroborated by the official consolidated Constitution footnotes.",
    "No claim is made outside [1956-11-01, 1959-10-01): from 1959-10-01 the Madhya Pradesh and Rajasthan "
    "entries changed under Act 47 of 1959, section 4, and further First Schedule changes followed (next: "
    "Act 56 of 1959 from 1960-04-01).",
]

# (part_key, number, name, territory_text, pdf_locator)
ENTRIES = [
    ("states", 1, "Andhra Pradesh",
     "The territories specified in sub-section (1) of section 3 of the Andhra State Act, 1953 and the territories specified in sub-section (1) of section 3 of the States Reorganisation Act, 1956.",
     "Section 2(2), First Schedule, Part I entry 1, PDF p. 6."),
    ("states", 2, "Assam",
     "The territories which immediately before the commencement of this Constitution were comprised in the Province of Assam, the Khasi States and the Assam Tribal Areas, but excluding the territories specified in the Schedule to the Assam (Alteration of Boundaries) Act, 1951.",
     "Section 2(2), Part I entry 2, PDF p. 6."),
    ("states", 3, "Bihar",
     "The territories which immediately before the commencement of this Constitution were either comprised in the Province of Bihar or were being administered as if they formed part of that Province, but excluding the territories specified in sub-section (1) of section 3 of the Bihar and West Bengal (Transfer of Territories) Act, 1956.",
     "Section 2(2), Part I entry 3, PDF p. 7."),
    ("states", 4, "Bombay",
     "The territories specified in sub-section (1) of section 8 of the States Reorganisation Act, 1956.",
     "Section 2(2), Part I entry 4, PDF p. 7."),
    ("states", 5, "Kerala",
     "The territories specified in sub-section (1) of section 5 of the States Reorganisation Act, 1956.",
     "Section 2(2), Part I entry 5, PDF p. 7."),
    ("states", 6, "Madhya Pradesh",
     "The territories specified in sub-section (1) of section 9 of the States Reorganisation Act, 1956.",
     "Section 2(2), Part I entry 6, PDF p. 7. Entry number/name confirmed by Act 47 of 1959, section 4(a)."),
    ("states", 7, "Madras",
     "The territories which immediately before the commencement of this Constitution were either comprised in the Province of Madras or were being administered as if they formed part of that Province and the territories specified in section 4 of the States Reorganisation Act, 1956, but excluding the territories specified in sub-section (1) of section 3 and sub-section (1) of section 4 of the Andhra State Act, 1953 and the territories specified in clause (b) of sub-section (1) of section 5, section 6 and clause (d) of sub-section (1) of section 7 of the States Reorganisation Act, 1956.",
     "Section 2(2), Part I entry 7, PDF p. 7."),
    ("states", 8, "Mysore",
     "The territories specified in sub-section (1) of section 7 of the States Reorganisation Act, 1956.",
     "Section 2(2), Part I entry 8, PDF p. 7."),
    ("states", 9, "Orissa",
     "The territories which immediately before the commencement of this Constitution were either comprised in the Province of Orissa or were being administered as if they formed part of that Province.",
     "Section 2(2), Part I entry 9, PDF p. 7."),
    ("states", 10, "Punjab",
     "The territories specified in section 11 of the States Reorganisation Act, 1956.",
     "Section 2(2), Part I entry 10, PDF p. 7."),
    ("states", 11, "Rajasthan",
     "The territories specified in section 10 of the States Reorganisation Act, 1956.",
     "Section 2(2), Part I entry 11, PDF p. 7. Entry number/name confirmed by Act 47 of 1959, section 4(b)."),
    ("states", 12, "Uttar Pradesh",
     "The territories which immediately before the commencement of this Constitution were either comprised in the Province known as the United Provinces or were being administered as if they formed part of that Province.",
     "Section 2(2), Part I entry 12, PDF p. 7."),
    ("states", 13, "West Bengal",
     "The territories which immediately before the commencement of this Constitution were either comprised in the Province of West Bengal or were being administered as if they formed part of that Province and the territory of Chandernagore as defined in clause (c) of section 2 of the Chandernagore (Merger) Act, 1954, and also the territories specified in sub-section (1) of section 3 of the Bihar and West Bengal (Transfer of Territories) Act, 1956.",
     "Section 2(2), Part I entry 13, PDF pp. 7-8 (entry begins PDF p. 7, continues PDF p. 8)."),
    ("states", 14, "Jammu and Kashmir",
     "The territory which immediately before the commencement of this Constitution was comprised in the Indian State of Jammu and Kashmir.",
     "Section 2(2), Part I entry 14, PDF p. 8."),
    ("union_territories", 1, "Delhi",
     "The territory which immediately before the commencement of this Constitution was comprised in the Chief Commissioner's Province of Delhi.",
     "Section 2(2), Part II (Extent) entry 1, PDF p. 8."),
    ("union_territories", 2, "Himachal Pradesh",
     "The territories which immediately before the commencement of this Constitution were being administered as if they were Chief Commissioner's Provinces under the names of Himachal Pradesh and Bilaspur.",
     "Section 2(2), Part II entry 2, PDF p. 8."),
    ("union_territories", 3, "Manipur",
     "The territory which immediately before the commencement of this Constitution was being administered as if it were a Chief Commissioner's Province under the name of Manipur.",
     "Section 2(2), Part II entry 3, PDF p. 8."),
    ("union_territories", 4, "Tripura",
     "The territory which immediately before the commencement of this Constitution was being administered as if it were a Chief Commissioner's Province under the name of Tripura.",
     "Section 2(2), Part II entry 4, PDF p. 8."),
    ("union_territories", 5, "The Andaman and Nicobar Islands",
     "The territory which immediately before the commencement of this Constitution was comprised in the Chief Commissioner's Province of the Andaman and Nicobar Islands.",
     "Section 2(2), Part II entry 5, PDF p. 8."),
    ("union_territories", 6, "The Laccadive, Minicoy and Amindivi Islands",
     "The territory specified in section 6 of the States Reorganisation Act, 1956.",
     "Section 2(2), Part II entry 6, PDF p. 8."),
]


def entry_text(number, name, territory):
    return f"{number}. {name}. {territory}"


def whole_text():
    states = "\n\n".join(
        entry_text(n, name, terr) for part, n, name, terr, _loc in ENTRIES if part == "states"
    )
    uts = "\n\n".join(
        entry_text(n, name, terr) for part, n, name, terr, _loc in ENTRIES if part == "union_territories"
    )
    return (
        "FIRST SCHEDULE\n\nI. THE STATES\n\n" + states
        + "\n\nII. THE UNION TERRITORIES\n\n" + uts
    )


def coverage_refs(text_locator, text_claim):
    return {
        "verified_through": "1959-09-30",
        "source_references": [
            {
                "source_document": SEVENTH_DOC,
                "page_or_locator": text_locator,
                "claim": text_claim,
            },
            {
                "source_document": SEVENTH_DOC,
                "page_or_locator": (
                    "Title page bracket '[19th October, 1956.]' and section 1(2), PDF p. 6; "
                    "section 2(2) substitution instruction, PDF pp. 6-8. The Schedule to the Act "
                    "(section 29, PDF pp. 20-26) makes no further change to First Schedule entries."
                ),
                "claim": (
                    "Section 1(2) brings the whole Act into force on 1956-11-01 (the only deferred "
                    "commencement in the Act is section 8(2) for article 168(1)(a), Madhya Pradesh "
                    "Legislative Council, which does not touch the First Schedule), and section 2(2) "
                    "substitutes the complete First Schedule."
                ),
            },
            {
                "source_document": TRANSFER_1959_DOC,
                "page_or_locator": (
                    "Printed p. 2 (PDF p. 2), sections 2(a), 3(1) and 4; printed heading '[18th September, 1959.]'."
                ),
                "claim": (
                    "The first later First Schedule amendment took effect on the appointed day "
                    "1959-10-01 (Act 47 of 1959, section 4, entries 6 and 11 only), so 1959-09-30 is "
                    "the last covered day of the 1956 text. The 18 September 1959 printed Act date is "
                    "not the effective date."
                ),
            },
            {
                "source_document": CONSOLIDATED_DOC,
                "page_or_locator": (
                    "Preface, PDF p. 2; First Schedule and footnotes, PDF pp. 284-292 "
                    "(footnote 1 PDF p. 284: substitution w.e.f. 1-11-1956; Act 47 of 1959 markers "
                    "PDF pp. 285 and 287: w.e.f. 1-10-1959; next marker Act 56 of 1959, PDF p. 286: "
                    "w.e.f. 1-4-1960). No earlier w.e.f. marker appears in PDF pp. 284-292."
                ),
                "claim": (
                    "Exhaustive consolidated-footnote scan: between 1956-11-01 and 1959-10-01 no other "
                    "First Schedule amendment is recorded; the Preface states footnotes identify the "
                    "Acts by which amendments were made. Base entry wording preserved in the consolidated "
                    "text matches the 1956 entries once later insertions are removed."
                ),
            },
            {
                "source_document": AP_MADRAS_DOC,
                "page_or_locator": (
                    "Printed p. 736 (PDF p. 3), section 1(2) footnote '[a] The Act came into force on "
                    "1-4-1960, see S.O. 2863, D/-29-12-1959, published in Gaz. of India, 1959, Pt. II-Sec. 3(ii), Extra, p. 711'; "
                    "section 6, printed p. 738 (PDF p. 5)."
                ),
                "claim": (
                    "Corroboration that the next First Schedule change (Andhra Pradesh/Madras entries, "
                    "Act 56 of 1959, section 6) commenced only on 1960-04-01, after the 1959-10-01 boundary. "
                    "This host is a law-report reprint, used only to corroborate the consolidated footnote."
                ),
            },
            {
                "source_document": EIGHTH_DOC,
                "page_or_locator": "Operative section 2, PDF p. 4 (whole Act, 4 PDF pages).",
                "claim": (
                    "The only intervening Constitution Amendment Act, the Eighth Amendment Act, 1959 "
                    "(printed '[5th January, 1960.]'), amends article 334 only and does not touch the "
                    "First Schedule. A text scan of the repository's official Amendment Act PDFs "
                    "(88 files) found 'First Schedule' operative references only in the Seventh, Ninth "
                    "and One Hundredth Amendment Acts."
                ),
            },
        ],
    }


def base_record():
    return {
        "provision_type": "schedule",
        "parent_provision_id": None,
        "article_number": None,
        "effective_from": "1956-11-01",
        "effective_to": "1959-10-01",
        "source_amendment": {
            "amendment_number": 7,
            "title": "Constitution (Seventh Amendment) Act, 1956",
            "act_date": "1956-10-19",
        },
        "source_section": "Section 2(2) (commencement: Section 1(2))",
        "operation_type": "substituted",
        "verification_status": "verified",
        "provision_status": "in_force",
    }


def build():
    records = []
    whole = base_record()
    whole.update({
        "provision_id": "schedule:first",
        "provision_type": "schedule",
        "record_level": "whole_schedule",
        "version_id": "schedule_first_7th_s2_1956",
        "text": whole_text(),
        "source_reference": {
            "source_document": SEVENTH_DOC,
            "page_or_locator": (
                "Section 2(2) substituted Schedule, PDF pp. 6-8 (Part I entries 1-14, PDF pp. 6-8; "
                "Part II entries 1-6, PDF p. 8). No printed folio is visible on these pages."
            ),
            "commencement_evidence": COMMENCEMENT,
            "end_boundary_evidence": END_BOUNDARY,
            "text_provenance_note": (
                "Complete substituted Schedule transcribed from PDF pp. 6-8 and visually inspected. "
                "The heading 'FIRST SCHEDULE' and the Part I/II headings structure the text; entry "
                "leader dots and justified spacing are removed and line-break hyphens joined "
                "('Chief Com-missioner's' -> 'Chief Commissioner's', 'compri-sed' -> 'comprised'). "
                "Entry wording, numbering (States 1-14, Union territories 1-6) and punctuation are "
                "otherwise as enacted."
            ),
            "date_distinction_note": (
                "The bracketed '[19th October, 1956.]' under the Act title and section 1(2) are distinct: "
                "the legally effective date is 1956-11-01 under section 1(2). The end boundary "
                "1959-10-01 is the appointed day under Act 47 of 1959, section 2(a), not its printed "
                "18 September 1959 date."
            ),
            "unresolved_evidence_gaps": GAPS,
        },
        "verification_notes": (
            "Verified whole-Schedule version for [1956-11-01, 1959-10-01): section 2(2) of the Seventh "
            "Amendment Act substitutes the complete First Schedule (PDF pp. 6-8, visually inspected in "
            "full); section 1(2) (PDF p. 6) fixes commencement on 1956-11-01; the Schedule to the Act "
            "(section 29) contains no further First Schedule entry change. The end boundary is proved by "
            "the enacted appointed-day provision in Act 47 of 1959, section 2(a) read with section 4 "
            "(printed p. 2), which first amends entries 6 (Madhya Pradesh) and 11 (Rajasthan) as from "
            "1959-10-01. An exhaustive scan of the official consolidated First Schedule footnotes "
            "(PDF pp. 284-292) shows no other First Schedule amendment with a w.e.f. date in "
            "[1956-11-01, 1959-10-01); the nearest later markers are Act 47 of 1959 (1-10-1959) and "
            "Act 56 of 1959 (1-4-1960). The Naga Hills-Tuensang Area Act, 1957 (42 of 1957), effective "
            "1957-12-01, amended the Sixth Schedule and the Delimitation Order only, not the First "
            "Schedule. Evidence coverage is through 1959-09-30 inclusive; no claim is made on or after "
            "1959-10-01."
        ),
        "evidence_coverage": coverage_refs(
            "Section 2(2) substituted Schedule, PDF pp. 6-8.",
            "Supplies the complete First Schedule text (14 State entries and 6 Union territory entries) "
            "substituted with effect from 1956-11-01.",
        ),
    })
    records.append(whole)
    for part, number, name, territory, locator in ENTRIES:
        rec = base_record()
        if part == "states":
            pid = f"schedule:first/states/{number}"
            vid = f"schedule_first_7th_s2_1956_state_{number}"
            part_label = "Part I (THE STATES)"
        else:
            pid = f"schedule:first/union_territories/{number}"
            vid = f"schedule_first_7th_s2_1956_ut_{number}"
            part_label = "Part II (THE UNION TERRITORIES)"
        rec.update({
            "provision_id": pid,
            "provision_type": "schedule_entry",
            "record_level": "entry",
            "parent_provision_id": "schedule:first",
            "version_id": vid,
            "text": entry_text(number, name, territory),
            "source_reference": {
                "source_document": SEVENTH_DOC,
                "page_or_locator": locator,
                "commencement_evidence": COMMENCEMENT,
                "end_boundary_evidence": END_BOUNDARY,
                "text_provenance_note": (
                    "Entry transcribed from the section 2(2) substituted Schedule as part of the "
                    "verified whole-Schedule text; leader dots removed, line breaks joined."
                ),
                "date_distinction_note": (
                    "Effective 1956-11-01 under section 1(2) of the Seventh Amendment Act; the "
                    "[19th October, 1956.] title bracket is not the effective date."
                ),
                "unresolved_evidence_gaps": GAPS,
            },
            "verification_notes": (
                f"Verified entry-level version of First Schedule {part_label} entry {number} "
                f"({name}) for [1956-11-01, 1959-10-01): the entry text is part of the complete "
                "section 2(2) substitution visually inspected at the cited PDF page; commencement "
                "1956-11-01 is section 1(2); the 1959-10-01 end boundary is Act 47 of 1959, "
                "section 2(a) read with section 4 (printed p. 2), and the exhaustive consolidated "
                "footnote scan (PDF pp. 284-292) records no intervening change to this entry. "
                "Evidence coverage through 1959-09-30 inclusive only."
            ),
            "evidence_coverage": coverage_refs(
                locator,
                f"Supplies the section 2(2) text of {part_label} entry {number} ({name}).",
            ),
        })
        records.append(rec)

    # --- Fourth Schedule (Seventh Amendment Act s.3(2), PDF pp.9-10) ---
    fourth_entries = [
        (1, "Andhra Pradesh", 18), (2, "Assam", 7), (3, "Bihar", 22),
        (4, "Bombay", 27), (5, "Kerala", 9), (6, "Madhya Pradesh", 16),
        (7, "Madras", 17), (8, "Mysore", 12), (9, "Orissa", 10),
        (10, "Punjab", 11), (11, "Rajasthan", 10), (12, "Uttar Pradesh", 34),
        (13, "West Bengal", 16), (14, "Jammu and Kashmir", 4), (15, "Delhi", 3),
        (16, "Himachal Pradesh", 2), (17, "Manipur", 1), (18, "Tripura", 1),
    ]
    fourth_end = {
        "source_document": CONSOLIDATED_DOC,
        "page_or_locator": (
            "Fourth Schedule footnote 6, PDF p. 305: 'Subs. by the Andhra Pradesh and Madras "
            "(Alteration of Boundaries) Act, 1959 (56 of 1959), s. 8, for \"17\" "
            "(w.e.f. 1-4-1960)' (Madras entry); corroborated by Act 56 of 1959 s.8 "
            "(Telangana HC reprint, printed p.739/PDF p.6) substituting 18 for 17 and "
            "221 for 220, appointed day 1-4-1960 per S.O. 2863 (printed p.736/PDF p.3)."
        ),
        "effective_date": "1960-04-01",
    }
    fourth_gaps = [
        "The Gazette facsimile of the Seventh Amendment Act was not inspected; commencement rests "
        "on enacted s.1(2) in the cited Act PDF plus the consolidated footnote (PDF p.304 fn1).",
        "The India Code PDF of Act 56 of 1959 was unavailable (host timeouts); its s.8 text and "
        "appointed day are taken from the cited High Court-hosted reprint, corroborated by the "
        "official consolidated footnote. No claim is made on or after 1960-04-01.",
    ]

    def fourth_coverage(text_locator, text_claim):
        return {
            "verified_through": "1960-03-31",
            "source_references": [
                {"source_document": SEVENTH_DOC, "page_or_locator": text_locator, "claim": text_claim},
                {"source_document": SEVENTH_DOC,
                 "page_or_locator": "Section 1(2), PDF p.6; section 3(2), PDF pp.9-10.",
                 "claim": "Whole Act in force 1956-11-01; s.3(2) substitutes the complete Fourth Schedule."},
                {"source_document": CONSOLIDATED_DOC,
                 "page_or_locator": "Fourth Schedule footnotes, PDF pp.304-306; Preface, PDF p.2.",
                 "claim": ("Exhaustive footnote scan: earliest later Fourth Schedule marker is "
                           "Act 56 of 1959 s.8 w.e.f. 1-4-1960; none falls in [1956-11-01, 1960-04-01).")},
                {"source_document": AP_MADRAS_DOC,
                 "page_or_locator": "Printed p.736 (PDF p.3) s.1(2) footnote [a] (S.O.2863); printed p.739 (PDF p.6) s.8.",
                 "claim": "Act 56 of 1959 commenced 1-4-1960 and s.8 first changed Madras 17->18 and Total 220->221."},
            ],
        }

    def fourth_base():
        rec = base_record()
        rec.update({
            "effective_to": "1960-04-01",
            "source_section": "Section 3(2) (commencement: Section 1(2))",
        })
        return rec

    fourth_whole_text = (
        "FOURTH SCHEDULE\n[Articles 4(1) and 80(2)]\n"
        "Allocation of seats in the Council of States\n\n"
        "To each State or Union territory specified in the first column of the following table, "
        "there shall be allotted the number of seats specified in the second column thereof "
        "opposite to that State or that Union territory, as the case may be.\n\nTABLE\n\n"
        + "\n".join(f"{n}. {name}: {seats}" for n, name, seats in fourth_entries)
        + "\n\nTotal: 220"
    )
    fourth_whole = fourth_base()
    fourth_whole.update({
        "provision_id": "schedule:fourth",
        "provision_type": "schedule",
        "record_level": "whole_schedule",
        "version_id": "schedule_fourth_7th_s3_1956",
        "text": fourth_whole_text,
        "source_reference": {
            "source_document": SEVENTH_DOC,
            "page_or_locator": (
                "Section 3(2) substituted Fourth Schedule, PDF pp.9-10 (preamble and entries "
                "1-17 PDF p.9; entries 17-18 and Total PDF p.10). No printed folio visible."
            ),
            "commencement_evidence": COMMENCEMENT,
            "end_boundary_evidence": fourth_end,
            "text_provenance_note": (
                "Complete substituted table transcribed from PDF pp.9-10 and visually inspected; "
                "leader dots removed, colon supplied as the table separator. Entries 1-18 and "
                "Total 220 as enacted."
            ),
            "date_distinction_note": (
                "Effective 1956-11-01 under s.1(2) (not the 19-Oct-1956 title bracket); first "
                "later change 1960-04-01 under Act 56 of 1959 s.8 (not its 24-Dec-1959 print date)."
            ),
            "unresolved_evidence_gaps": fourth_gaps,
        },
        "verification_notes": (
            "Verified whole-Schedule version [1956-11-01, 1960-04-01): Seventh Amendment s.3(2) "
            "substitutes the complete Fourth Schedule allocation table (PDF pp.9-10, visually "
            "inspected); s.1(2) fixes commencement 1956-11-01. Exhaustive consolidated Fourth "
            "Schedule footnote scan (PDF pp.304-306) shows the earliest later marker is Act 56 "
            "of 1959 s.8 w.e.f. 1-4-1960 (Madras 17->18, Total 220->221). Coverage through "
            "1960-03-31 inclusive; no claim on or after 1960-04-01."
        ),
        "evidence_coverage": fourth_coverage(
            "Section 3(2) substituted Fourth Schedule, PDF pp.9-10.",
            "Supplies the complete 1956 allocation table (18 entries, Total 220)."),
    })
    records.append(fourth_whole)
    for number, name, seats in fourth_entries:
        entry_rec = fourth_base()
        locator = ("Section 3(2) Fourth Schedule table entry %d, PDF p.%s."
                   % (number, "9" if number <= 16 else "9-10" if number == 17 else "10"))
        entry_rec.update({
            "provision_id": f"schedule:fourth/entry/{number}",
            "provision_type": "schedule_entry",
            "record_level": "entry",
            "parent_provision_id": "schedule:fourth",
            "version_id": f"schedule_fourth_7th_s3_1956_entry_{number}",
            "text": f"{number}. {name}: {seats}",
            "source_reference": {
                "source_document": SEVENTH_DOC,
                "page_or_locator": locator,
                "commencement_evidence": COMMENCEMENT,
                "end_boundary_evidence": fourth_end,
                "text_provenance_note": "Table row transcribed from s.3(2); leader dots removed.",
                "date_distinction_note": "Effective 1956-11-01 under s.1(2); title bracket date is not the effective date.",
                "unresolved_evidence_gaps": fourth_gaps,
            },
            "verification_notes": (
                f"Verified Fourth Schedule entry {number} ({name}: {seats}) for "
                "[1956-11-01, 1960-04-01): part of the complete s.3(2) substitution visually "
                "inspected at the cited page; exhaustive footnote scan (PDF pp.304-306) shows "
                "no intervening change to this allocation. Coverage through 1960-03-31."
            ),
            "evidence_coverage": fourth_coverage(
                locator, f"Supplies s.3(2) table entry {number} ({name}: {seats})."),
        })
        records.append(entry_rec)

    dataset = {
        "dataset_id": "indian-constitution-schedule-history-versions-v1",
        "schema_file": "schedule_history_versions.schema.json",
        "interval_convention": "[effective_from, effective_to)",
        "coverage_note": (
            "Verified whole-Schedule and entry-level versions for two Schedules: (1) First Schedule "
            "as substituted by the Seventh Amendment Act s.2(2), effective [1956-11-01, 1959-10-01) "
            "(1 whole + 20 entries; end boundary Act 47 of 1959 appointed day); (2) Fourth Schedule "
            "as substituted by s.3(2), effective [1956-11-01, 1960-04-01) (1 whole + 18 entries; "
            "earliest later change Act 56 of 1959 s.8 from 1960-04-01). Entry-level records decompose "
            "the same verified whole-Schedule texts within their intervals. Exhaustive "
            "consolidated-footnote scans found no intervening change in either interval. The Second, "
            "Third and Fifth to Twelfth Schedules have no verified records: no bounded historical text "
            "with an exhaustive negative proof has been established for them, and they remain "
            "unverified audit material only. No Article records are included or altered."
        ),
        "records": records,
    }
    OUTPUT.write_text(json.dumps(dataset, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return dataset


if __name__ == "__main__":
    result = build()
    print(f"wrote {OUTPUT} records={len(result['records'])}")
