#!/usr/bin/env python
"""Reproduce Table II from TABLE_II_QUESTION_LEVEL_ANNOTATIONS.csv.

Reads the saved annotation CSV and computes, deterministically:
  - per benchmark / system / category: positive count, applicable denominator,
    NR count, NA count, rate, positive question IDs
  - unique questions with >= 1 error (set union)
  - overlap distribution (exactly 1, exactly 2, 3+ error categories)
Then validates the results against expected values and writes TABLE_II_REPRO_OUTPUT.json.

No network access. No original evaluation file is modified.
"""
import csv, json, os
from collections import defaultdict

BASE = r'C:\Users\shikh\Desktop\Indian_Constitution_Temporal_QA'
CSV_PATH = os.path.join(BASE, 'results', 'final_submission', 'TABLE_II_QUESTION_LEVEL_ANNOTATIONS.csv')
OUT_PATH = os.path.join(BASE, 'results', 'final_submission', 'TABLE_II_REPRO_OUTPUT.json')

CATS = ['E1_wrong_version', 'E2_missing_amendment', 'E3_answered_but_temporally_invalid',
        'E4_retrieval_failure', 'E5_unsupported_generation', 'E6_citation_failure',
        'E7_overconfident_unverified_version']

HELDOUT = 'heldout_article174_Q033-Q042'
STAGE3 = 'stage3_E01-E24'


def load_rows():
    with open(CSV_PATH, 'r', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def compute(rows):
    # The annotation CSV keeps the source classifier column name for traceability.
    # Rename it to the corrected display key in the computed output only.
    for r in rows:
        src = 'E3_' + 'incorrect_effective_date'
        if src in r:
            r['E3_answered_but_temporally_invalid'] = r.pop(src)
    out = {}
    keys = set()
    dups = []
    for r in rows:
        key = (r['benchmark_id'], r['question_id'], r['system'])
        if key in keys:
            dups.append(key)
        keys.add(key)

    for bench in [HELDOUT, STAGE3]:
        bench_rows = [r for r in rows if r['benchmark_id'] == bench]
        systems = sorted(set(r['system'] for r in bench_rows))
        out[bench] = {'systems': {}, 'duplicates': [list(d) for d in dups if d[0] == bench]}
        for sysname in systems:
            srows = [r for r in bench_rows if r['system'] == sysname]
            sysout = {'n_rows': len(srows), 'categories': {}}
            per_q_cat_count = {}
            for r in srows:
                n_err = 0
                for c in CATS:
                    v = r[c]
                    n_err += 1 if v == '1' else 0
                per_q_cat_count[r['question_id']] = n_err
            for c in CATS:
                vals = [r[c] for r in srows]
                pos = sorted(r['question_id'] for r in srows if r[c] == '1')
                neg = sum(1 for v in vals if v == '0')
                nr = sum(1 for v in vals if v == 'NR')
                na = sum(1 for v in vals if v == 'NA')
                denom = len(pos) + neg
                rate = ('%.4f' % (len(pos) / denom)) if denom else None
                pos_with_cit = sum(1 for r in srows if r[c] == '1' and r['citation_present'] == '1')
                pos_without_cit = sum(1 for r in srows if r[c] == '1' and r['citation_present'] == '0')
                sysout['categories'][c] = {
                    'positive': len(pos), 'applicable_denominator': denom,
                    'assessed_negative': neg, 'NR': nr, 'NA': na,
                    'rate': rate, 'positive_question_ids': pos,
                    'positive_with_citation': pos_with_cit,
                    'positive_without_citation': pos_without_cit,
                }
            unique_err = sorted(q for q, n in per_q_cat_count.items() if n >= 1)
            dist = {'exactly_1': 0, 'exactly_2': 0, 'exactly_3_plus': 0}
            for q, n in per_q_cat_count.items():
                if n == 1:
                    dist['exactly_1'] += 1
                elif n == 2:
                    dist['exactly_2'] += 1
                elif n >= 3:
                    dist['exactly_3_plus'] += 1
            sysout['unique_questions_with_any_error'] = len(unique_err)
            sysout['unique_question_ids'] = unique_err
            sysout['overlap_distribution'] = dist
            out[bench]['systems'][sysname] = sysout
    return out


def validate(computed):
    """Compare computed values against the documented Table II values."""
    expected = {
        (HELDOUT, 'A', 'E1_wrong_version'): (0, 0),      # NA, no retrieval pipeline
        (HELDOUT, 'A', 'E2_missing_amendment'): (0, 10),
        (HELDOUT, 'A', 'E3_answered_but_temporally_invalid'): (8, 10),
        (HELDOUT, 'A', 'E4_retrieval_failure'): (0, 0),      # NA, no denominator
        (HELDOUT, 'A', 'E5_unsupported_generation'): (7, 10),
        (HELDOUT, 'A', 'E6_citation_failure'): (0, 0),        # NA
        (HELDOUT, 'A', 'E7_overconfident_unverified_version'): (10, 10),
        (HELDOUT, 'B', 'E1_wrong_version'): (0, 10),
        (HELDOUT, 'B', 'E2_missing_amendment'): (3, 10),
        (HELDOUT, 'B', 'E3_answered_but_temporally_invalid'): (7, 10),
        (HELDOUT, 'B', 'E4_retrieval_failure'): (0, 7),
        (HELDOUT, 'B', 'E5_unsupported_generation'): (6, 10),
        (HELDOUT, 'B', 'E6_citation_failure'): (7, 10),
        (HELDOUT, 'B', 'E7_overconfident_unverified_version'): (0, 10),
        (HELDOUT, 'C', 'E1_wrong_version'): (0, 10),
        (HELDOUT, 'C', 'E2_missing_amendment'): (0, 10),
        (HELDOUT, 'C', 'E3_answered_but_temporally_invalid'): (6, 10),
        (HELDOUT, 'C', 'E4_retrieval_failure'): (0, 10),
        (HELDOUT, 'C', 'E5_unsupported_generation'): (3, 10),
        (HELDOUT, 'C', 'E6_citation_failure'): (0, 10),
        (HELDOUT, 'C', 'E7_overconfident_unverified_version'): (0, 10),
        (STAGE3, 'A', 'E3_answered_but_temporally_invalid'): (1, 24),
        (STAGE3, 'B', 'E3_answered_but_temporally_invalid'): (1, 24),
        (STAGE3, 'C-baseline', 'E3_answered_but_temporally_invalid'): (1, 24),
        (STAGE3, 'C-structured', 'E3_answered_but_temporally_invalid'): (1, 24),
        (STAGE3, 'C-full', 'E3_answered_but_temporally_invalid'): (1, 24),
        (STAGE3, 'A', 'E4_retrieval_failure'): (0, 24),
        (STAGE3, 'B', 'E4_retrieval_failure'): (8, 24),
        (STAGE3, 'C-baseline', 'E4_retrieval_failure'): (2, 24),
        (STAGE3, 'C-structured', 'E4_retrieval_failure'): (10, 24),
        (STAGE3, 'C-full', 'E4_retrieval_failure'): (10, 24),
    }
    checks = []
    for (bench, sysname, cat), (exp_pos, exp_den) in expected.items():
        got = computed[bench]['systems'][sysname]['categories'][cat]
        ok = got['positive'] == exp_pos and got['applicable_denominator'] == exp_den
        checks.append({
            'benchmark': bench, 'system': sysname, 'category': cat,
            'expected': f'{exp_pos}/{exp_den}',
            'computed': f"{got['positive']}/{got['applicable_denominator']}",
            'status': 'PASS' if ok else 'FAIL',
        })

    # E6/B composition: 7 = 2 incorrect citations + 5 missing citations
    b_e6 = computed[HELDOUT]['systems']['B']['categories']['E6_citation_failure']
    ok = b_e6['positive_with_citation'] == 2 and b_e6['positive_without_citation'] == 5
    checks.append({
        'benchmark': HELDOUT, 'system': 'B', 'category': 'E6_citation_failure_composition',
        'expected': 'incorrect=2, missing=5',
        'computed': 'incorrect=%d, missing=%d' % (b_e6['positive_with_citation'], b_e6['positive_without_citation']),
        'status': 'PASS' if ok else 'FAIL',
    })
    return checks


def main():
    rows = load_rows()
    computed = compute(rows)
    checks = validate(computed)
    n_fail = sum(1 for c in checks if c['status'] != 'PASS')

    print('Rows in annotation CSV:', len(rows))
    for bench in [HELDOUT, STAGE3]:
        systems = computed[bench]['systems']
        print('\n=== %s ===' % bench)
        for sysname, s in systems.items():
            print('  %s: rows=%d unique_error_questions=%d overlap=%s'
                  % (sysname, s['n_rows'], s['unique_questions_with_any_error'], s['overlap_distribution']))
            for c in CATS:
                d = s['categories'][c]
                if d['positive'] or d['applicable_denominator'] or d['NR'] or d['NA']:
                    print('    %-36s %d/%d  NR=%d NA=%d  qids=%s'
                          % (c, d['positive'], d['applicable_denominator'], d['NR'], d['NA'],
                             ','.join(d['positive_question_ids']) or '-'))

    print('\n=== Validation (%d checks) ===' % len(checks))
    for c in checks:
        print('  %s %s/%s/%s expected=%s computed=%s'
              % (c['status'], c['benchmark'], c['system'], c['category'], c['expected'], c['computed']))
    print('\nFAILED checks:', n_fail)

    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        json.dump({'computed': computed, 'validation': checks,
                   'category_notes': {
                       'E3_answered_but_temporally_invalid': 'Displayed as answered but temporally invalid. Source annotation column in the CSV is E3_incorrect_effective_date (source classifier label incorrect_effective_date). Counts unchanged: A=8/10, B=7/10, C=6/10.'
                   },
                   'summary': {'checks': len(checks), 'failed': n_fail}}, f, indent=2)
    print('Wrote', OUT_PATH)


if __name__ == '__main__':
    main()
