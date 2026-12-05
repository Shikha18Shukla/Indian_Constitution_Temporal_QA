"""Build the separately-versioned temporal expansion benchmark (v1).

Every question's expected evidence is pulled programmatically from a
verified runtime record (exact stored text / state, source reference,
commencement and end-boundary evidence), so no legal text or date is
authored here. Question *wording* is labelled by origin:

- ``manual_legal_question``: hand-authored legal question over verified
  records (current/historical/operation/commencement/inserted/omitted/
  schedule/cross-article/abstention types).
- ``synthetic_diagnostic``: mechanically generated boundary probes
  (day before / day of each verified boundary). These test selection
  plumbing and do NOT establish legal benchmark accuracy.

The frozen 32-question, Phase 8 and held-out benchmarks are untouched.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from systems.temporal_corpus import load_temporal_corpus  # noqa: E402

OUTPUT = ROOT / "benchmark" / "questions_temporal_expansion_v1.json"
MANIFEST = ROOT / "benchmark" / "questions_temporal_expansion_v1_manifest.json"


def _evidence_for(corpus, version_id):
    record = next(r for r in corpus.records if r["version_id"] == version_id)
    return {
        "version_id": version_id,
        "provision_id": record.get("provision_id") or f"article:{record.get('article_number')}",
        "provision_status": record.get("provision_status"),
        "expected_text": record.get("text"),
        "effective_from": record.get("effective_from"),
        "effective_to": record.get("effective_to"),
        "source_reference": record.get("source_reference"),
        "evidence_coverage": record.get("evidence_coverage"),
    }


def _q(corpus, qid, question, day, qtype, origin, version_ids, expected_action="answer",
       expected_facts=None):
    evidence = [_evidence_for(corpus, v) for v in version_ids]
    return {
        "question_id": qid,
        "question": question,
        "reference_date": day,
        "question_type": qtype,
        "question_origin": origin,
        "expected_action": expected_action,
        "expected_version_ids": list(version_ids),
        "gold_evidence": evidence,
        "expected_facts": expected_facts or [],
        "verification_status": "verified" if expected_action == "answer" else "verified_abstention",
        "evaluation_status": "suitable_for_evaluation",
    }


MANUAL = [
    ("N001", "What does Article 50 provide?", "2026-05-01", "current_article",
     ["50_original_1949"], "answer", None),
    ("N002", "What does Article 51 provide?", "2026-05-01", "current_article",
     ["51_original_1949"], "answer", None),
    ("N003", "What exact text of Article 174 was in force on 18 June 1951?", "1951-06-18",
     "historical_article", ["174_first_amendment_s8"], "answer", None),
    ("N004", "What exact text of Article 85 was in force on 17 June 1951?", "1951-06-17",
     "historical_article", ["85_original_1949"], "answer", None),
    ("N005", "Which Amendment Act and section inserted Article 39A, and from what date?",
     "1980-01-01", "amendment_operation", ["39A_42nd_s8"], "answer",
     ["42nd Amendment Act, section 8", "effective 1977-01-03"]),
    ("N006", "From what date was clause (k) of Article 51A effective?", "2015-01-01",
     "commencement", ["51A_86th_s4"], "answer",
     ["86th Amendment Act, 2002, section 4", "effective 2010-04-01"]),
    ("N007", "Did Article 32A form part of the Constitution on 31 January 1977?", "1977-01-31",
     "inserted_provision", ["32A_pre_42nd"], "answer",
     ["verified not-in-force state before 1977-02-01"]),
    ("N008", "Did Article 32A form part of the Constitution on 13 April 1978?", "1978-04-13",
     "omitted_provision", ["32A_omitted_43rd"], "answer",
     ["omitted by the 43rd Amendment Act, section 3, with effect from 1978-04-13"]),
    ("N009", "How many Council of States seats were allotted to Madras under the Fourth Schedule in 1959?",
     "1959-01-01", "schedule_entry", ["schedule_fourth_7th_s3_1956"], "answer",
     ["Madras: 17 seats", "Total: 220"]),
    ("N010", "Which territories comprised Kerala under the First Schedule in 1958?", "1958-01-01",
     "schedule_entry", ["schedule_first_7th_s2_1956"], "answer", None),
    ("N011", "Compare the current texts of Articles 50 and 51.", "2026-05-01",
     "cross_article", ["50_original_1949", "51_original_1949"], "answer", None),
    ("N012", "Compare Articles 174 and 85 as in force on 17 June 1951.", "1951-06-17",
     "cross_article", ["174_original_1949", "85_original_1949"], "answer", None),
    ("N013", "What did the First Schedule provide on 1 October 1959?", "1959-10-01",
     "unsupported_date_abstention", [], "abstain",
     ["1956 text ended 1959-10-01 under Act 47 of 1959"]),
    ("N014", "What does the Second Schedule provide?", "1957-06-01",
     "unsupported_schedule_abstention", [], "abstain",
     ["no verified Second Schedule version in the corpus"]),
    ("N015", "What does Article 19 provide?", "2020-01-01",
     "unsupported_article_abstention", [], "abstain",
     ["no verified Article 19 version in the corpus"]),
    ("N016", "What period did Article 334 prescribe on 4 January 1960?", "1960-01-04",
     "unverified_interval_abstention", [], "abstain",
     ["Eighth Amendment interval is only partially verified"]),
    ("N017", "What was the text of Article 51A on 1 January 2000?", "2000-01-01",
     "historical_article", ["51A_42nd_s11"], "answer",
     ["clauses (a)-(j) only; no clause (k)"]),
    ("N018", "When did Article 32A cease to be part of the Constitution?", "1979-01-01",
     "commencement", ["32A_omitted_43rd"], "answer",
     ["omitted with effect from 1978-04-13"]),
    ("N019", "What does Article 39A provide?", "2024-06-01",
     "current_article", ["39A_42nd_s8"], "answer", None),
    ("N020", "Which Act omitted Article 32A and from what date?", "1980-01-01",
     "amendment_operation", ["32A_omitted_43rd"], "answer",
     ["43rd Amendment Act, 1977, section 3", "effective 1978-04-13"]),
]

# (question_id, natural question wording, version_id or None, day, expected_action)
SYNTHETIC_PROBES = [
    ("S001", "Did Article 32A form part of the Constitution on 1 February 1977?",
     "32A_42nd_s6", "1977-02-01", "answer"),
    ("S002", "Did Article 32A form part of the Constitution on 12 April 1978?",
     "32A_42nd_s6", "1978-04-12", "answer"),
    ("S003", "What did Article 51A provide on 3 January 1977?",
     "51A_42nd_s11", "1977-01-03", "answer"),
    ("S004", "What did Article 51A provide on 31 March 2010?",
     "51A_42nd_s11", "2010-03-31", "answer"),
    ("S005", "What did Article 51A provide on 1 April 2010?",
     "51A_86th_s4", "2010-04-01", "answer"),
    ("S006", "What did the Fourth Schedule provide on 31 March 1960?",
     "schedule_fourth_7th_s3_1956", "1960-03-31", "answer"),
    ("S007", "What did the Fourth Schedule provide on 1 April 1960?",
     None, "1960-04-01", "abstain"),
    ("S008", "What did the First Schedule provide on 1 November 1956?",
     "schedule_first_7th_s2_1956", "1956-11-01", "answer"),
]


def build() -> dict:
    corpus = load_temporal_corpus()
    questions = []
    for qid, question, day, qtype, versions, action, facts in MANUAL:
        questions.append(_q(corpus, qid, question, day, qtype,
                            "manual_legal_question", versions, action, facts))
    for qid, question, version_id, day, action in SYNTHETIC_PROBES:
        versions = [version_id] if version_id else []
        questions.append(_q(corpus, qid, question, day, "synthetic_boundary_probe",
                            "synthetic_diagnostic", versions, action,
                            ["mechanically generated boundary probe; not a legal benchmark item"]))
    dataset = {
        "benchmark_id": "indian-constitution-temporal-expansion-v1",
        "schema_note": (
            "Separately versioned; does not replace or alter the frozen 32-question, "
            "Phase 8 or held-out benchmarks. synthetic_diagnostic questions test "
            "selection plumbing only and must not be reported as legal accuracy."
        ),
        "questions": questions,
    }
    OUTPUT.write_text(json.dumps(dataset, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    digest = hashlib.sha256(OUTPUT.read_bytes()).hexdigest()
    manifest = {
        "benchmark_id": dataset["benchmark_id"],
        "path": "benchmark/questions_temporal_expansion_v1.json",
        "sha256": digest,
        "question_count": len(questions),
        "counts_by_type": {},
        "counts_by_origin": {},
        "counts_by_action": {},
    }
    for key, field in (("counts_by_type", "question_type"),
                       ("counts_by_origin", "question_origin"),
                       ("counts_by_action", "expected_action")):
        counts: dict[str, int] = {}
        for q in questions:
            counts[q[field]] = counts.get(q[field], 0) + 1
        manifest[key] = dict(sorted(counts.items()))
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
