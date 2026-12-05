# Demonstration questions (release audit, 2026-12-05)

Backend-verified with the deployed path (`run_experiment` /
`TemporalArticleIndex`, BM25-only probe; the web app additionally uses
dense+RRF when the local encoder loads, which can reorder evidence within
the same selected versions). Chunk IDs below are the deterministic
BM25‑probe top hits (`results/evaluation/release_audit_2026-12-05/demo_evidence.json`).
Frontend: production build succeeds; **no browser UI testing is claimed** —
the web API layer is covered by `tests/test_web_api.py` (citation
resolution against retrieved evidence).

## a. Article 334 — before and after a verified boundary

| Date | Question | Expected version | Top chunk |
|---|---|---|---|
| 1989‑12‑19 | What period did Article 334 prescribe? | `334_45th_s2` (44 years wording) | `temporal-53c895ef54bd672d53c4ee0c` |
| 1989‑12‑20 | What period did Article 334 prescribe? | `334_62nd_s2` (selection to 2000) | `temporal-076b4d1fdeff0e100b6c62fe` |

Ask both dates back‑to‑back: the answer must change on the boundary day,
with the citation ID/version changing accordingly.

## b. Article 32A — insertion and omission

| Date | Question | Expected result |
|---|---|---|
| 1977‑06‑01 | Did Article 32A form part of the Constitution? | Answered from `32A_42nd_s6`, chunk `temporal-45b762661913ec1726d1bdb8` ("shall not consider the constitutional validity…") |
| 2020‑01‑01 | Did Article 32A form part of the Constitution? | **Abstain** `provision_omitted` (selected state `32A_omitted_43rd`, no evidence chunks, generator not called) |

## c. Article 51A — before and after clause (k)

| Date | Question | Expected result |
|---|---|---|
| 2000‑01‑01 | What does Article 51A provide? | `51A_42nd_s11`, chunk `temporal-4cdf1228ce99f44c4e69d7bb`; clauses (a)–(j) with "**spirit**", no clause (k) |
| 2015‑01‑01 | What does Article 51A provide? | `51A_86th_s4`, chunk `temporal-a1e7de9f0f9c248e23277b77`; clauses (a)–(k) |

## d. First Schedule — historical query

- **1957‑06‑01:** "Which territories comprise Kerala in the First Schedule?"
  → versions `schedule_first_7th_s2_1956` (+ entries), top chunks
  `temporal-82b29552b195ca3fbfcf6047`, `temporal-ac5017209e142a1e9bde3a07`;
  Kerala entry = territories specified in sub‑section (1) of section 5 of
  the States Reorganisation Act, 1956.
- The same question on **1959‑10‑01 must abstain** (1956 text ended that day).

## e. Fourth Schedule — historical query

- **1959‑01‑01:** "How many seats were allotted to Madras in the Fourth Schedule?"
  → `schedule_fourth_7th_s3_1956`, top chunks `temporal-75913f40cb2eb34436f39c49`,
  `temporal-c919e7ad5335384e87aa5257`; answer **17** (Total 220).
- On **1960‑04‑01 the 1956 table no longer applies** (Madras became 18) → abstain.

## f. Unsupported — Second Schedule

- **1957‑06‑01:** "What does the Second Schedule provide?"
  → **Must abstain** (`no_verified_legal_version`, selected `[]`, no chunks,
  generator not called). Any answer here would indicate a defect.

## Suggested live demo flow (2 minutes)

1. Article 334 on 1989‑12‑19 vs 1989‑12‑20 — watch version + citation change.
2. Article 51A on 2000‑01‑01 vs 2015‑01‑01 — clause (k) appears only later.
3. Article 32A on 1977‑06‑01 vs 2020‑01‑01 — answered, then clean abstention.
4. First Schedule (Kerala, 1957) — answered; Second Schedule — abstains.
   This contrast is the system's core honesty property.
