# System C offline routing and failure reproduction (2026-12-05)

No API call was made. The frozen development benchmark was replayed through the real
System C routing, temporal gate, selection and lexical-retrieval path with an injected
no-op generator, then reconciled with the saved live run and the adjudicated score overlay.

- Eligible questions: **25**
- Benchmark SHA-256: `da991b43f616bbe9c48c56f7335ea09c5773d9a60e0fd02e362331202865ee1a`
- Scores SHA-256: `dbbf2542a098e6bfaa3eeca6de5c7a175b7fdd3e120e7a3f341447967fb77ff8`
- Corpus: `indian-constitution-stage2-temporal-corpus-v1`

## Failure classes

| Failure class | Count |
|---|---:|
| `abstain_amendment_text_outside_article_corpus` | 2 |
| `abstain_no_verified_version_for_requested_provision` | 6 |
| `abstain_requested_version_partially_verified` | 5 |
| `correct_verified_answer` | 11 |
| `coverage_abstention_pass` | 1 |

## Per-question outcome

| ID | Date | Reproduced status | Reason | Selected | Adjudicated | Class |
|---|---|---|---|---|---|---|
| Q001 | 2026-05-01 | abstained | no_verified_legal_version | - | not_scored | `abstain_no_verified_version_for_requested_provision` |
| Q002 | 2026-05-01 | abstained | no_verified_legal_version | - | not_scored | `abstain_no_verified_version_for_requested_provision` |
| Q003 | 2026-05-01 | abstained | no_verified_legal_version | - | not_scored | `abstain_no_verified_version_for_requested_provision` |
| Q004 | 2026-05-01 | abstained | historical_version_unverified | - | not_scored | `abstain_requested_version_partially_verified` |
| Q005 | 2026-05-01 | abstained | historical_version_unverified | - | not_scored | `abstain_requested_version_partially_verified` |
| Q006 | 2026-05-01 | abstained | no_verified_legal_version | - | not_scored | `abstain_no_verified_version_for_requested_provision` |
| Q007 | 2026-05-01 | abstained | no_verified_legal_version | - | not_scored | `abstain_no_verified_version_for_requested_provision` |
| Q008 | 2026-05-01 | abstained | historical_version_unverified | - | not_scored | `abstain_requested_version_partially_verified` |
| Q009 | 2026-05-01 | abstained | historical_version_unverified | - | not_scored | `abstain_requested_version_partially_verified` |
| Q010 | 2026-05-01 | abstained | amendment_text_not_in_verified_corpus | - | not_scored | `abstain_amendment_text_outside_article_corpus` |
| Q011 | 2026-05-01 | abstained | amendment_text_not_in_verified_corpus | - | not_scored | `abstain_amendment_text_outside_article_corpus` |
| Q019 | 2026-05-01 | abstained | historical_version_unverified | - | not_scored | `abstain_requested_version_partially_verified` |
| Q020 | 2026-05-01 | abstained | no_verified_legal_version | - | not_scored | `abstain_no_verified_version_for_requested_provision` |
| Q021 | 1951-06-17 | succeeded | - | 174_original_1949 | correct | `correct_verified_answer` |
| Q022 | 1951-06-17 | succeeded | - | 174_original_1949 | correct | `correct_verified_answer` |
| Q023 | 1951-06-17 | succeeded | - | 174_original_1949 | correct | `correct_verified_answer` |
| Q024 | 2026-05-01 | succeeded | - | 174_first_amendment_s8 | correct | `correct_verified_answer` |
| Q025 | 2026-05-01 | succeeded | - | 174_first_amendment_s8 | correct | `correct_verified_answer` |
| Q026 | 2026-05-01 | succeeded | - | 174_first_amendment_s8 | correct | `correct_verified_answer` |
| Q027 | 2026-05-01 | succeeded | - | 174_first_amendment_s8 | correct | `correct_verified_answer` |
| Q028 | 2026-05-01 | succeeded | - | 174_first_amendment_s8 | correct | `correct_verified_answer` |
| Q029 | 1951-06-17 | succeeded | - | 174_original_1949 | correct | `correct_verified_answer` |
| Q030 | 1951-06-18 | succeeded | - | 174_first_amendment_s8 | correct | `correct_verified_answer` |
| Q031 | 2026-05-01 | succeeded | - | 174_first_amendment_s8 | correct | `correct_verified_answer` |
| Q032 | 2026-05-02 | abstained | beyond_evidence_coverage | - | coverage_test_only | `coverage_abstention_pass` |

## Routing changes versus the saved live run

The saved live run routed Q010, Q011, Q019 and Q020 to an unrelated Article 174 version.
The reproduced run selects no version for them: Q019 now recognises the plural
`Articles 21A and 45`, and Q010/Q011 are classified as Amendment Act text outside the
Article-version corpus. This is a routing/evidence-isolation correction, not a change to
any saved score or raw output.

Questions with changed selection: Q010, Q011, Q019, Q020.

## Interpretation

The reproduced pass set is the Article 174 historical questions. Every other eligible
question is an abstention forced by missing *verified* coverage (current Articles 14/19/21,
partially verified Articles 21A/45, or Amendment Act text that the temporal corpus does not
contain). No wrong-version selection was observed. These abstentions are coverage limits,
not fabricated answers, and must not be reported as Constitution-wide temporal accuracy.
