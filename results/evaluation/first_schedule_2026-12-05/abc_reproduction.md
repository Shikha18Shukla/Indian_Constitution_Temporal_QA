# Saved A/B/C adjudicated reproduction (read-only)

- Scores CSV rows: 75 (`dbbf2542a098e6bfaa3eeca6de5c7a175b7fdd3e120e7a3f341447967fb77ff8`)

- system_a: 95 saved run lines, SHA-256 `fac22af456bce2ae2ac374d71b7a1aad0bbc6ec092f35e0092f066f9c1c575ab`
- system_b: 84 saved run lines, SHA-256 `689affa9c12c2f60e0b99f4120d199870ea158756758594d66286f76e4e78df8`
- system_c: 81 saved run lines, SHA-256 `1fcee55d13905ad65c58c1b393c11872f3b18bef2b80c9024c3cc34650a74291`

## All adjudicated rows per system

| System | Rows | Temporal validity | Substantive correctness | Run status |
|---|---:|---|---|---|
| system_a | 25 | {'not_temporal_subset': 13, 'fail': 4, 'pass': 7, 'separate_abstention_test': 1} | {'not_scored': 13, 'incorrect': 7, 'correct': 4, 'coverage_test_only': 1} | {'completed': 25} |
| system_b | 25 | {'not_temporal_subset': 13, 'fail_no_answer': 4, 'fail_wrong_version': 1, 'pass': 5, 'fail_no_effective_date': 1, 'separate_abstention_test': 1} | {'not_scored': 13, 'abstention': 5, 'incorrect': 3, 'correct': 3, 'coverage_test_only': 1} | {'completed': 25} |
| system_c | 25 | {'not_temporal_subset': 13, 'pass': 11, 'separate_abstention_test': 1} | {'not_scored': 13, 'correct': 11, 'coverage_test_only': 1} | {'abstained': 10, 'completed': 15} |

## Article 174 temporal subset (Q021-Q031)

| System | n | Pass | Correct |
|---|---:|---:|---:|
| system_a | 11 | 7 | 4 |
| system_b | 11 | 5 | 3 |
| system_c | 11 | 11 | 11 |

Frozen saved runs and the adjudicated CSV were not modified. System C failure classification per question is in system_c_routing_audit.json (same output directory).
