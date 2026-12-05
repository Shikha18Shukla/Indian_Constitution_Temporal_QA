#!/usr/bin/env python
"""Build TABLE_II_QUESTION_LEVEL_ANNOTATIONS.csv from the existing evaluation outputs.

Sources (read-only):
  - results/evaluation/held_out_final_evaluation/scored_results.json   (Q033-Q042, primary)
  - results/evaluation/held_out_final_evaluation/table2.csv            (Q033-Q042, error rows)
  - results/evaluation/temporal_rag_stage3_final_2026-12-05/error_analysis.json (E01-E24, supplementary)

No original file is modified. Values: 1 = confirmed, 0 = assessed negative,
NA = not applicable, NR = not determinable from existing evidence.
"""
import csv, json, os

BASE = r'C:\Users\shikh\Desktop\Indian_Constitution_Temporal_QA'
OUT = os.path.join(BASE, 'results', 'final_submission', 'TABLE_II_QUESTION_LEVEL_ANNOTATIONS.csv')

COLUMNS = [
    'benchmark_id', 'question_id', 'system', 'reference_date', 'expected_version_id',
    'retrieved_version_ids', 'retrieved_source_ids', 'required_evidence_exists',
    'required_evidence_verified', 'effective_date_correct', 'retrieval_success',
    'answer_generated', 'abstained', 'answer_correct', 'temporal_valid',
    'citation_present', 'citation_correct', 'unsupported_claim_present',
    'unverified_version_asserted', 'E1_wrong_version', 'E2_missing_amendment',
    'E3_incorrect_effective_date', 'E4_retrieval_failure', 'E5_unsupported_generation',
    'E6_citation_failure', 'E7_overconfident_unverified_version', 'annotation_status',
    'evidence_file', 'evidence_location', 'justification',
]

HELDOUT = 'heldout_article174_Q033-Q042'
STAGE3 = 'stage3_E01-E24'


def load_json(path):
    with open(path, 'r', encoding='utf-8-sig') as f:
        return json.load(f)


def flag(value):
    return 1 if value else 0


def build_heldout_rows():
    eval_dir = os.path.join(BASE, 'results', 'evaluation', 'held_out_final_evaluation')
    scored = load_json(os.path.join(eval_dir, 'scored_results.json'))
    err_map = {(e['question_id'], e['system']): e['error_categories']
               for e in scored['error_rows']}

    rows = []
    for q in scored['per_question']:
        qid = q['question_id']
        for sysname in ['A', 'B', 'C']:
            s = q['systems'][sysname]
            cats = set(err_map.get((qid, sysname), []))

            retrieved = s.get('retrieved_chunk_ids') or []
            gold = s.get('gold_chunk_ids') or []
            overlap = len(set(retrieved) & set(gold))
            cited = s.get('cited_chunk_ids') or []
            cit_eval = s.get('citations_evaluated') or 0
            cit_corr = s.get('citations_correct') or 0
            selected = s.get('selected_version_ids')

            # per-category annotation
            # E1 wrong-version retrieval requires a retrieval pipeline; System A has none -> NA
            if sysname == 'A':
                e1 = 'NA'
            else:
                e1 = 1 if 'wrong_version_retrieval' in cats else 0
            e2 = 1 if 'missing_amendment_in_corpus' in cats else 0
            e3 = 1 if 'incorrect_effective_date' in cats else 0
            e5 = 1 if 'unsupported_generation' in cats else 0
            e7 = 1 if 'overconfident_answer_with_unverified_version' in cats else 0

            # E4 retrieval failure, rebuilt from source records:
            #   A: no retrieval pipeline -> NA
            #   B/C: relevant evidence exists iff a gold chunk exists in the corpus;
            #        failure iff retrieved intersects gold is empty.
            if sysname == 'A':
                e4 = 'NA'
                retrieval_success = 'NA'
                req_exists = 'NR'
            elif gold:
                e4 = 0 if overlap > 0 else 1
                retrieval_success = 1 if overlap > 0 else 0
                req_exists = 1
            else:
                e4 = 'NR'          # nothing in corpus to retrieve (missing amendment covers it)
                retrieval_success = 'NR'
                req_exists = 0

            # E6 citation failure
            if sysname == 'A':
                e6 = 'NA'          # no citation mechanism by design (limitations: A citation metrics unavailable)
                citation_present = 0
                citation_correct = 'NA'
            else:
                citation_present = 1 if cited else 0
                if cit_eval > 0:
                    citation_correct = 1 if cit_corr == cit_eval else 0
                else:
                    citation_correct = 'NR'
                if 'citation_failure' in cats:
                    e6 = 1
                elif cit_eval > 0 and cit_corr == cit_eval:
                    e6 = 0
                elif not cited:
                    e6 = 'NR'     # no citation produced and none evaluated
                else:
                    e6 = 'NR'

            # effective date correctness: only 0 when a date error is documented; never infer 1
            effective_date_correct = 0 if e3 == 1 else 'NR'

            if e6 == 1:
                if cited:
                    citation_detail = 'citation_failure: %d citation(s) produced, %d correct' % (len(cited), cit_corr)
                else:
                    citation_detail = 'citation_failure: answered but no citation produced'
            elif e6 == 0:
                citation_detail = 'citation ok: %d/%d correct' % (cit_corr, cit_eval)
            else:
                citation_detail = 'citation: ' + str(e6)

            missing_categories = [c for c in ['E4', 'E6'] if (e4 if c == 'E4' else e6) == 'NR']
            status = 'annotated' if not missing_categories else 'annotated_partial_NR'

            rows.append({
                'benchmark_id': HELDOUT,
                'question_id': qid,
                'system': sysname,
                'reference_date': q['reference_date'],
                'expected_version_id': ';'.join(q['expected_version_ids']),
                'retrieved_version_ids': ';'.join(selected) if selected else ('NA' if sysname == 'A' else 'NR'),
                'retrieved_source_ids': ';'.join(retrieved) if retrieved else ('NA' if sysname == 'A' else 'NR'),
                'required_evidence_exists': req_exists,
                'required_evidence_verified': 1 if sysname == 'C' else 'NR',
                'effective_date_correct': effective_date_correct,
                'retrieval_success': retrieval_success,
                'answer_generated': flag(s.get('answered')),
                'abstained': 0 if s.get('answered') else 1,
                'answer_correct': flag(s.get('answer_correct')),
                'temporal_valid': flag(s.get('temporal_valid')),
                'citation_present': citation_present,
                'citation_correct': citation_correct,
                'unsupported_claim_present': flag(s.get('unsupported_claim')),
                'unverified_version_asserted': e7,
                'E1_wrong_version': e1,
                'E2_missing_amendment': e2,
                'E3_incorrect_effective_date': e3,
                'E4_retrieval_failure': e4,
                'E5_unsupported_generation': e5,
                'E6_citation_failure': e6,
                'E7_overconfident_unverified_version': e7,
                'annotation_status': status,
                'evidence_file': 'results/evaluation/held_out_final_evaluation/scored_results.json',
                'evidence_location': f'per_question[{qid}].systems[{sysname}]; error_rows[{qid},{sysname}]',
                'justification': 'error category from scored_results error_rows; retrieval from retrieved_chunk_ids vs gold_chunk_ids; ' + citation_detail,
            })
    return rows


def build_stage3_rows():
    ea_path = os.path.join(BASE, 'results', 'evaluation', 'temporal_rag_stage3_final_2026-12-05', 'error_analysis.json')
    ea = load_json(ea_path)
    entries = ea['errors']

    # (question, config) -> set of categories
    by_key = {}
    for e in entries:
        by_key.setdefault((e['question_id'], e['config']), set()).update(e.get('error_categories', []))

    configs = ['A', 'B', 'C-baseline', 'C-structured', 'C-full']
    qids = ['E%02d' % i for i in range(1, 25)]

    rows = []
    for qid in qids:
        for cfg in configs:
            cats = by_key.get((qid, cfg), set())
            e3 = 1 if 'incorrect_effective_date' in cats else 0
            e4 = 1 if 'retrieval_failure' in cats else 0
            rows.append({
                'benchmark_id': STAGE3,
                'question_id': qid,
                'system': cfg,
                'reference_date': 'NR',
                'expected_version_id': 'NR',
                'retrieved_version_ids': 'NR',
                'retrieved_source_ids': 'NR',
                'required_evidence_exists': 'NR',
                'required_evidence_verified': 'NR',
                'effective_date_correct': 0 if e3 == 1 else 'NR',
                'retrieval_success': 'NR',
                'answer_generated': 'NR',
                'abstained': 'NR',
                'answer_correct': 'NR',
                'temporal_valid': 'NR',
                'citation_present': 'NR',
                'citation_correct': 'NR',
                'unsupported_claim_present': 'NR',
                'unverified_version_asserted': 'NR',
                'E1_wrong_version': 'NR',
                'E2_missing_amendment': 'NR',
                'E3_incorrect_effective_date': e3,
                'E4_retrieval_failure': e4,
                'E5_unsupported_generation': 'NR',
                'E6_citation_failure': 'NR',
                'E7_overconfident_unverified_version': 'NR',
                'annotation_status': 'error_analysis_derived',
                'evidence_file': 'results/evaluation/temporal_rag_stage3_final_2026-12-05/error_analysis.json',
                'evidence_location': f'errors[{qid},{cfg}]' if cats else f'no entry for {qid}/{cfg}',
                'justification': ('entry: ' + ';'.join(sorted(cats))) if cats else 'no error entry for this question/config (assessed negative for the two recorded categories)',
            })
    return rows


def main():
    rows = build_heldout_rows() + build_stage3_rows()
    with open(OUT, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print('Wrote %d rows to %s' % (len(rows), OUT))
    print('  held-out rows: %d' % len(build_heldout_rows()))
    print('  stage3 rows:   %d' % len(build_stage3_rows()))


if __name__ == '__main__':
    main()
