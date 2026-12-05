"""Verified complete timelines for Articles 32A and 51A.

Article 32A: absent in 1949 (Article 32 at PDF p.35/printed p.18 followed
by Article 33 at PDF p.36/printed p.19), inserted by the 42nd Amendment
Act s.6 with effect from 1977-02-01 (Gazette facsimile printed p.1485;
consolidated footnote PDF p.50), omitted by the 43rd Amendment Act s.3
with effect from 1978-04-13 (consolidated PDF p.50; Act PDF p.2). The
43rd Act s.3(2) deeming for pending proceedings (treated as omitted from
1977-02-01) does not change the historical text interval and is recorded
in the omitted record's notes.

Article 51A: absent in 1949 (Article 51 at PDF pp.40-41 followed by
Part V/Article 52 at PDF p.42), inserted by 42nd Amendment Act s.11 with
effect from 1977-01-03, clause (k) added by 86th Amendment Act s.4 with
effect from 2010-04-01 (consolidated PDF p.56 footnotes). The enacted
"spirit" spelling is taken from the Gazette facsimile printed p.1486
(PDF p.4), which reads "spirit" in clauses (e) and (h); the Legislative
Department retyped compilation of the 42nd Act (identical hash to the
local scan) misprints "sprit" and is not used for operative wording.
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
_GAZETTE42_DOC = (
    "The Gazette of India, Extraordinary, 18 December 1976 (Constitution (Forty-second "
    "Amendment) Act, 1976 as published), Bombay High Court-hosted facsimile "
    "raw/sources/official/gazette/C042_42nd_Amendment_Gazette_1976-12-18_bombayhc.pdf; "
    "SHA-256 15782bcf1a55fd5f18392f73831f0e0e3242484c5019253a107115dbe8a09f8a"
)
_ACT43_DOC = (
    "The Constitution (Forty-third Amendment) Act, 1977, official Act PDF "
    "raw/sources/official/amendment_acts/043_Constitution_Amendment_Act_official.pdf; "
    "SHA-256 6827cab7c33b35f1f9671543295ab95862b6ad526931000ffcb3685a9134cc7b"
)
_ACT86_DOC = (
    "The Constitution (Eighty-sixth Amendment) Act, 2002, local Act PDF "
    "raw/amendments/086_Amendment_2002.pdf; "
    "SHA-256 588aa67f5dc92dba88553ab0348aad7f9eed36b71305997cd21fe5837525f854"
)


def _evidence(document, locator, effective_date):
    return {"source_document": document, "page_or_locator": locator,
            "effective_date": effective_date}


def _coverage(through, refs):
    return {"verified_through": through, "source_references": refs}


def _ref(document, locator, claim):
    return {"source_document": document, "page_or_locator": locator, "claim": claim}


_ART394 = _evidence(
    _ORIGINAL_DOC,
    "Article 394, PDF p. 250; remaining provisions commenced 1950-01-26.",
    "1950-01-26",
)
_PREFACE_REF = _ref(
    _CONSOLIDATED_DOC, "Cover PDF p. 1; Preface PDF p. 2.",
    "The official edition is as of 2026-05-01, incorporates amendments through the "
    "106th Amendment Act, 2023, and describes its amendment-footnote convention.",
)

ARTICLE_32A_PRE = {
    "article_number": "32A",
    "version_id": "32A_pre_42nd",
    "text": None,
    "effective_from": "1950-01-26",
    "effective_to": "1977-02-01",
    "source_amendment": None,
    "source_section": None,
    "source_reference": {
        "source_document": _ORIGINAL_DOC,
        "page_or_locator": (
            "Article 32 ends and Article 33 begins in sequence, original Constitution "
            "PDF pp. 35-36 (1-based), printed pp. 18-19; no Article 32A appears between them."
        ),
        "commencement_evidence": _ART394,
        "end_boundary_evidence": _evidence(
            _CONSOLIDATED_DOC,
            "Article 32A insertion footnote 1, PDF p. 50: inserted by the Constitution "
            "(Forty-second Amendment) Act, 1976, s. 6 (w.e.f. 1-2-1977).",
            "1977-02-01"),
        "date_distinction_note": (
            "1950-01-26 is the constitutional effective date under Article 394, not a "
            "publication or adoption date."
        ),
        "unresolved_evidence_gaps": [
            "The 42nd Amendment commencement Gazette notification facsimile was not inspected; "
            "the effective date is supported by the official consolidated Article annotation.",
            "Evidence coverage ends 1977-01-31; no claim is made after the insertion boundary.",
        ],
    },
    "operation_type": "not_in_force",
    "verification_status": "verified",
    "verification_notes": (
        "Verified not-in-force state [1950-01-26, 1977-02-01): the visually inspected 1949 "
        "scan shows Article 32 (PDF p.35, printed p.18) followed directly by Article 33 "
        "(PDF p.36, printed p.19) with no Article 32A; Article 394 (PDF p.250) supports the "
        "initial effective date; the consolidated insertion footnote (PDF p.50) gives the "
        "1977-02-01 boundary. Coverage through 1977-01-31 inclusive."
    ),
    "provision_status": "not_in_force",
    "evidence_coverage": _coverage("1977-01-31", [
        _ref(_ORIGINAL_DOC, "Article 32/Article 33 sequence, PDF pp. 35-36 (1-based), printed pp. 18-19.",
             "The original sequence contains Article 32 followed by Article 33, with no Article 32A."),
        _ref(_ORIGINAL_DOC, "Article 394, PDF p. 250.",
             "The Constitution's remaining provisions commenced on 1950-01-26."),
        _ref(_CONSOLIDATED_DOC, "Article 32A footnote 1, PDF p. 50.",
             "Insertion took effect 1977-02-01, so 1977-01-31 is the final covered day."),
    ]),
}

ARTICLE_32A_INSERTED = {
    "article_number": "32A",
    "version_id": "32A_42nd_s6",
    "text": (
        "32A. Notwithstanding anything in article 32, the Supreme Court shall not consider "
        "the constitutional validity of any State law in any proceedings under that article "
        "unless the constitutional validity of any Central law is also in issue in such proceedings."
    ),
    "effective_from": "1977-02-01",
    "effective_to": "1978-04-13",
    "source_amendment": {
        "amendment_number": 42,
        "title": "Constitution (Forty-second Amendment) Act, 1976",
        "act_date": "1976-12-18",
    },
    "source_section": "Section 6",
    "source_reference": {
        "source_document": _GAZETTE42_DOC,
        "page_or_locator": (
            "Printed p. 1485 (PDF p. 3), section 6: 'After article 32 of the Constitution, "
            "the following article shall be inserted' — Article 32A text visually inspected."
        ),
        "commencement_evidence": _evidence(
            _CONSOLIDATED_DOC,
            "Article 32A footnote 1, PDF p. 50: Ins. by the Constitution (Forty-second "
            "Amendment) Act, 1976, s. 6 (w.e.f. 1-2-1977).",
            "1977-02-01"),
        "end_boundary_evidence": _evidence(
            _CONSOLIDATED_DOC,
            "Article 32A omission entry, PDF p. 50: omitted by the Constitution "
            "(Forty-third Amendment) Act, 1977, s. 3 (w.e.f. 13-4-1978).",
            "1978-04-13"),
        "text_provenance_note": (
            "Operative wording transcribed from the Gazette facsimile (printed p.1485), "
            "not from the retyped Legislative Department compilation."
        ),
        "date_distinction_note": (
            "The Gazette prints assent/publication on 18 December 1976; the legally effective "
            "date for section 6 is 1977-02-01 per the consolidated annotation. The 43rd Act "
            "s.3(2) deeming for pending proceedings does not alter this text interval."
        ),
        "unresolved_evidence_gaps": [
            "The commencement notification instrument for section 6 was not separately inspected; "
            "the date rests on the official consolidated Article annotation.",
            "Evidence coverage ends 1978-04-12; no claim is made on or after the omission date.",
        ],
    },
    "operation_type": "inserted",
    "verification_status": "verified",
    "verification_notes": (
        "Verified inserted text [1977-02-01, 1978-04-13): section 6 of the Gazette-published "
        "42nd Amendment Act (printed p.1485, PDF p.3) inserts Article 32A with the exact wording "
        "above, visually inspected; the consolidated footnote (PDF p.50) gives both the "
        "1977-02-01 commencement and the 1978-04-13 omission boundary. Coverage through "
        "1978-04-12 inclusive."
    ),
    "provision_status": "in_force",
    "evidence_coverage": _coverage("1978-04-12", [
        _ref(_GAZETTE42_DOC, "Printed p. 1485 (PDF p. 3), section 6.",
             "Section 6 inserts Article 32A and supplies its exact operative text."),
        _ref(_CONSOLIDATED_DOC, "Article 32A footnote 1 and omission entry, PDF p. 50.",
             "Insertion w.e.f. 1-2-1977 and omission w.e.f. 13-4-1978 bound this version."),
        _PREFACE_REF,
    ]),
}

ARTICLE_32A_OMITTED = {
    "article_number": "32A",
    "version_id": "32A_omitted_43rd",
    "text": None,
    "effective_from": "1978-04-13",
    "effective_to": None,
    "source_amendment": {
        "amendment_number": 43,
        "title": "Constitution (Forty-third Amendment) Act, 1977",
        "act_date": "1978-04-13",
    },
    "source_section": "Section 3",
    "source_reference": {
        "source_document": _ACT43_DOC,
        "page_or_locator": (
            "Section 3(1), PDF p. 2: 'Article 32A of the Constitution shall be omitted'; "
            "section 3(2) deems pending Article 32 proceedings treatable as if Article 32A "
            "had been omitted from 1977-02-01 (pending-proceedings rule only). Visually inspected."
        ),
        "commencement_evidence": _evidence(
            _CONSOLIDATED_DOC,
            "Article 32A omission entry, PDF p. 50: omitted by the Constitution "
            "(Forty-third Amendment) Act, 1977, s. 3 (w.e.f. 13-4-1978).",
            "1978-04-13"),
        "text_provenance_note": (
            "Null text records the verified omitted state, not missing wording. Section 3(2)'s "
            "pending-proceedings deeming (from 1977-02-01) is a transitional rule for pending "
            "cases; the omission itself took effect 1978-04-13."
        ),
        "date_distinction_note": (
            "The bracketed '[13th April, 1978.]' is the Act's printed date; the omission's "
            "effective date is 1978-04-13 per the consolidated annotation."
        ),
        "unresolved_evidence_gaps": [
            "Evidence coverage ends 2026-05-01 (consolidated snapshot); no validity claim after it.",
        ],
    },
    "operation_type": "omitted",
    "verification_status": "verified",
    "verification_notes": (
        "Verified omitted state from 1978-04-13: section 3(1) of the 43rd Amendment Act "
        "(PDF p.2, visually inspected) omits Article 32A; the consolidated omission entry "
        "(PDF p.50) gives the 1978-04-13 effective date and shows the article omitted through "
        "the 2026-05-01 snapshot. Coverage through 2026-05-01 inclusive."
    ),
    "provision_status": "omitted",
    "evidence_coverage": _coverage("2026-05-01", [
        _ref(_ACT43_DOC, "Section 3, PDF p. 2.",
             "Section 3(1) omits Article 32A; section 3(2) states the pending-proceedings rule."),
        _ref(_CONSOLIDATED_DOC, "Article 32A omission entry, PDF p. 50.",
             "The consolidated text records Article 32A as omitted w.e.f. 13-4-1978."),
        _PREFACE_REF,
    ]),
}

_51A_CLAUSES_AJ = (
    "51A. It shall be the duty of every citizen of India— "
    "(a) to abide by the Constitution and respect its ideals and institutions, the National Flag and the National Anthem; "
    "(b) to cherish and follow the noble ideals which inspired our national struggle for freedom; "
    "(c) to uphold and protect the sovereignty, unity and integrity of India; "
    "(d) to defend the country and render national service when called upon to do so; "
    "(e) to promote harmony and the spirit of common brotherhood amongst all the people of India transcending religious, linguistic and regional or sectional diversities; to renounce practices derogatory to the dignity of women; "
    "(f) to value and preserve the rich heritage of our composite culture; "
    "(g) to protect and improve the natural environment including forests, lakes, rivers and wild life, and to have compassion for living creatures; "
    "(h) to develop the scientific temper, humanism and the spirit of inquiry and reform; "
    "(i) to safeguard public property and to abjure violence; "
    "(j) to strive towards excellence in all spheres of individual and collective activity so that the nation constantly rises to higher levels of endeavour and achievement."
)

ARTICLE_51A_PRE = {
    "article_number": "51A",
    "version_id": "51A_pre_42nd",
    "text": None,
    "effective_from": "1950-01-26",
    "effective_to": "1977-01-03",
    "source_amendment": None,
    "source_section": None,
    "source_reference": {
        "source_document": _ORIGINAL_DOC,
        "page_or_locator": (
            "Article 51 (PDF p. 40, printed p. 23, continuing PDF p. 41, printed p. 24) is "
            "followed by Part V and Article 52 (PDF p. 42); no Part IVA or Article 51A appears."
        ),
        "commencement_evidence": _evidence(
            _ORIGINAL_DOC,
            "Article 394, PDF p. 250; remaining provisions commenced 1950-01-26.",
            "1950-01-26"),
        "end_boundary_evidence": _evidence(
            _CONSOLIDATED_DOC,
            "Article 51A footnote 1, PDF p. 56: Ins. by the Constitution (Forty-second "
            "Amendment) Act, 1976, s. 11 (w.e.f. 3-1-1977).",
            "1977-01-03"),
        "date_distinction_note": (
            "1950-01-26 is the constitutional effective date under Article 394."
        ),
        "unresolved_evidence_gaps": [
            "The commencement notification instrument was not separately inspected; the date rests "
            "on the official consolidated Article annotation.",
            "Evidence coverage ends 1977-01-02.",
        ],
    },
    "operation_type": "not_in_force",
    "verification_status": "verified",
    "verification_notes": (
        "Verified not-in-force state [1950-01-26, 1977-01-03): the visually inspected 1949 scan "
        "shows Article 51 followed by Part V/Article 52 with no Part IVA or Article 51A; "
        "Article 394 supports 1950-01-26; the consolidated footnote (PDF p.56) gives the "
        "1977-01-03 insertion boundary. Coverage through 1977-01-02 inclusive."
    ),
    "provision_status": "not_in_force",
    "evidence_coverage": _coverage("1977-01-02", [
        _ref(_ORIGINAL_DOC, "Article 51/Part V sequence, PDF pp. 40-42 (1-based), printed pp. 23-25.",
             "The original sequence contains no Part IVA or Article 51A."),
        _ref(_ORIGINAL_DOC, "Article 394, PDF p. 250.",
             "The Constitution's remaining provisions commenced on 1950-01-26."),
        _ref(_CONSOLIDATED_DOC, "Article 51A footnote 1, PDF p. 56.",
             "Insertion took effect 1977-01-03, so 1977-01-02 is the final covered day."),
    ]),
}

ARTICLE_51A_42ND = {
    "article_number": "51A",
    "version_id": "51A_42nd_s11",
    "text": _51A_CLAUSES_AJ,
    "effective_from": "1977-01-03",
    "effective_to": "2010-04-01",
    "source_amendment": {
        "amendment_number": 42,
        "title": "Constitution (Forty-second Amendment) Act, 1976",
        "act_date": "1976-12-18",
    },
    "source_section": "Section 11",
    "source_reference": {
        "source_document": _GAZETTE42_DOC,
        "page_or_locator": (
            "Printed p. 1486 (PDF p. 4), section 11 inserting Part IVA and Article 51A "
            "clauses (a)-(j); clauses (e) and (h) read 'spirit', visually inspected."
        ),
        "commencement_evidence": _evidence(
            _CONSOLIDATED_DOC,
            "Article 51A footnote 1, PDF p. 56: Ins. by the Constitution (Forty-second "
            "Amendment) Act, 1976, s. 11 (w.e.f. 3-1-1977).",
            "1977-01-03"),
        "end_boundary_evidence": _evidence(
            _CONSOLIDATED_DOC,
            "Article 51A footnote 2, PDF p. 56: clause (k) Ins. by the Constitution "
            "(Eighty-sixth Amendment) Act, 2002, s. 4 (w.e.f. 1-4-2010).",
            "2010-04-01"),
        "text_provenance_note": (
            "Operative wording is transcribed from the Gazette facsimile (printed p.1486), "
            "which reads 'spirit' in clauses (e) and (h). The Legislative Department retyped "
            "compilation of the 42nd Act (PDF p.7) misprints 'sprit' in both places; that "
            "compilation was not used for operative wording. Marginal heading excluded."
        ),
        "date_distinction_note": (
            "Gazette assent/publication was 18 December 1976; section 11's effective date is "
            "1977-01-03 per the consolidated annotation."
        ),
        "unresolved_evidence_gaps": [
            "The commencement notification instrument was not separately inspected; the date rests "
            "on the official consolidated Article annotation.",
            "Evidence coverage ends 2010-03-31.",
        ],
    },
    "operation_type": "inserted",
    "verification_status": "verified",
    "verification_notes": (
        "Verified Article 51A clauses (a)-(j) [1977-01-03, 2010-04-01): Gazette section 11 "
        "(printed p.1486, PDF p.4) inserts Part IVA/Article 51A with 'spirit' in clauses (e) and "
        "(h), visually inspected — resolving the prior 'sprit' compilation discrepancy against "
        "the authoritative Gazette text; consolidated footnotes (PDF p.56) bound both ends. "
        "Coverage through 2010-03-31 inclusive."
    ),
    "provision_status": "in_force",
    "evidence_coverage": _coverage("2010-03-31", [
        _ref(_GAZETTE42_DOC, "Printed p. 1486 (PDF p. 4), section 11.",
             "Section 11 inserts Article 51A clauses (a)-(j) with 'spirit' in clauses (e) and (h)."),
        _ref(_CONSOLIDATED_DOC, "Article 51A footnotes 1-2, PDF p. 56.",
             "Insertion w.e.f. 3-1-1977 and clause (k) insertion w.e.f. 1-4-2010 bound this version."),
        _PREFACE_REF,
    ]),
}

ARTICLE_51A_86TH = {
    "article_number": "51A",
    "version_id": "51A_86th_s4",
    "text": (
        _51A_CLAUSES_AJ
        + " (k) who is a parent or guardian to provide opportunities for education to his child or, as the case may be, ward between the age of six and fourteen years."
    ),
    "effective_from": "2010-04-01",
    "effective_to": None,
    "source_amendment": {
        "amendment_number": 86,
        "title": "Constitution (Eighty-sixth Amendment) Act, 2002",
        "act_date": "2002-12-12",
    },
    "source_section": "Section 4",
    "source_reference": {
        "source_document": _ACT86_DOC,
        "page_or_locator": (
            "Section 4, PDF p. 1: clause (k) added after clause (j), visually inspected. "
            "Section 1(2) delegates commencement to Gazette notification."
        ),
        "commencement_evidence": _evidence(
            _CONSOLIDATED_DOC,
            "Article 51A footnote 2, PDF p. 56: Ins. by the Constitution (Eighty-sixth "
            "Amendment) Act, 2002, s. 4 (w.e.f. 1-4-2010).",
            "2010-04-01"),
        "supporting_current_text_evidence": _evidence(
            _CONSOLIDATED_DOC,
            "Article 51A text and footnotes, PDF p. 56 (visually inspected); clauses (a)-(k) "
            "with 'spirit' in clauses (e) and (h).",
            "2026-05-01"),
        "text_provenance_note": (
            "Clauses (a)-(j) carried forward from the Gazette-verified 42nd Amendment text; "
            "clause (k) from the 86th Amendment Act s.4 (PDF p.1), matching the consolidated "
            "Article 51A text (PDF p.56)."
        ),
        "date_distinction_note": (
            "The printed '[12th December, 2002.]' and the delegated commencement are distinct; "
            "the effective date is 2010-04-01 per the consolidated annotation. The underlying "
            "S.O. 427(E) notification facsimile was not inspected locally."
        ),
        "unresolved_evidence_gaps": [
            "The S.O. 427(E) commencement notification facsimile was not inspected; the date rests "
            "on the official consolidated Article annotation (same basis as prior verified records).",
            "Evidence coverage ends 2026-05-01; no validity after the snapshot is claimed.",
        ],
    },
    "operation_type": "amended",
    "verification_status": "verified",
    "verification_notes": (
        "Verified Article 51A clauses (a)-(k) from 2010-04-01 with coverage through 2026-05-01: "
        "86th Amendment Act s.4 (PDF p.1, visually inspected) adds clause (k); the consolidated "
        "Article (PDF p.56, visually inspected) reproduces the full (a)-(k) text with 'spirit' "
        "and its two footnotes bound the history with no further amendment annotation. "
        "effective_to remains null (no cessation established); no claim after the snapshot."
    ),
    "provision_status": "in_force",
    "evidence_coverage": _coverage("2026-05-01", [
        _ref(_ACT86_DOC, "Section 4, PDF p. 1.",
             "Section 4 adds clause (k) after clause (j) of Article 51A."),
        _ref(_CONSOLIDATED_DOC, "Article 51A text and footnotes 1-2, PDF p. 56 (visually inspected).",
             "Full (a)-(k) text with 'spirit'; footnotes give both effective dates and no later change."),
        _PREFACE_REF,
    ]),
}

ARTICLE_EXPANSION_RECORDS = [
    ARTICLE_32A_PRE,
    ARTICLE_32A_INSERTED,
    ARTICLE_32A_OMITTED,
    ARTICLE_51A_PRE,
    ARTICLE_51A_42ND,
    ARTICLE_51A_86TH,
]
