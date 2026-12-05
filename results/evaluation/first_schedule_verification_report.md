# First Schedule historical version — verification report (2026-12-05)

## Verdict

**The First Schedule interval [1956-11-01, 1959-10-01) is fully verified**
under the project's bounded-interval standard (the same standard used for
the verified Article 174/85/134A records): complete enacted text,
express commencement, enacted end boundary, and an exhaustive
consolidated-footnote scan showing no intervening change.

- Verified whole-Schedule versions: **1** (`schedule_first_7th_s2_1956`,
  provision `schedule:first`)
- Verified entry-level versions: **20** (14 Part I States + 6 Part II
  Union territories)
- Verified versions for Schedules 2–12: **0** (audited, unverified — see below)
- Article 334 was not redone; no regression was found (its verified
  intervals still select exactly; see routing reproduction below).

## Evidence chain (task steps 1–9)

### 1–3. Seventh Amendment Act, 1956 — complete text

`raw/sources/official/amendment_acts/007_Constitution_Amendment_Act_official.pdf`,
SHA-256 `301c37b48ef6b42451f524c41aaab36db200a5a18f4e41d380bc39dcba4b627f`, 26 PDF pages,
no printed folios visible. The whole Act was text-extracted and every
"First Schedule" occurrence inspected:

- §1(2) (PDF p. 6): "It shall come into force on the 1st day of November, 1956."
  The only deferred commencement in the Act is §8(2) (Article 168(1)(a),
  Madhya Pradesh Legislative Council) — it does not touch the First Schedule.
- §2(1) substitutes Article 1(2)/(3)(b) to reference the First Schedule.
- §2(2) (PDF pp. 6–8) substitutes the **complete** First Schedule
  ("For the First Schedule … as amended by the States Reorganisation Act,
  1956, and the Bihar and West Bengal (Transfer of Territories) Act, 1956,
  the following Schedule shall be substituted"). Visually inspected page by
  page: Part I entries 1–14 (Andhra Pradesh … Jammu and Kashmir),
  Part II entries 1–6 (Delhi … The Laccadive, Minicoy and Amindivi Islands).
- The Schedule to the Act (§29, PDF pp. 20–26) and §29(2) savings contain
  **no** further First Schedule entry change (they amend other articles'
  references to the First Schedule).

Transcription joins justified line breaks and removes leader dots;
line-break hyphens are joined ("Chief Com-missioner's", "compri-sed").
Entry numbering is independently confirmed by Act 47 of 1959 §4, which
amends entries "6. Madhya Pradesh" and "11. Rajasthan".

### 4–6, 8. End boundary 1959-10-01 and negative proof

- **Enacted boundary:** The Rajasthan and Madhya Pradesh (Transfer of
  Territories) Act, 1959 (47 of 1959), India Code official PDF
  (`raw/sources/official/other_acts/Rajasthan_Madhya_Pradesh_Transfer_of_Territories_Act_1959_47_of_1959_indiacode.pdf`,
  SHA-256 `3028571b014d461a6d36e703ed8a56249d1a2d5c57c03039909dafc33e30c723`),
  printed p. 2 = PDF p. 2: §2(a) "'appointed day' means the 1st day of
  October, 1959"; §3(1) transfer "As from the appointed day"; §4 amends
  First Schedule entries 6 and 11 "As from the appointed day".
  The printed Act date "[18th September, 1959.]" is **not** the effective date.
- **Exhaustive footnote scan:** Official consolidated Constitution as on
  2026-05-01 (SHA-256 `4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b`),
  First Schedule + footnotes PDF pp. 284–292. Every w.e.f. marker was
  extracted: 1-11-1956 (7th Amdt substitution, fn1 p.284) → **next:
  1-10-1959 (47 of 1959, pp.285/287)** → 1-4-1960 (56 of 1959, p.286) →
  1-5-1960 (Bombay Reorganisation) → 17-1-1961 → 11-8-1961 → … No marker
  falls in [1956-11-01, 1959-10-01).
- **Next-change corroboration:** Andhra Pradesh and Madras (Alteration of
  Boundaries) Act, 1959 (56 of 1959), §6 amends First Schedule entries 1
  and 7, but §1(2) footnote (Telangana HC reprint, printed p.736/PDF p.3,
  SHA-256 `df37c3bfef8584e8fcb4d063720b95affc8a46081ad2a03181d58f352ca398d0`)
  records commencement on 1-4-1960 via S.O. 2863 dated 29-12-1959 — after
  the boundary.
- **Amendment Acts scan:** text scan of all 88 local official Amendment
  Act PDFs found operative "First Schedule" references only in the 7th,
  9th (1960; w.e.f. 17-1-1961) and 100th Acts. The 8th Amendment Act, 1959
  (SHA-256 `61057b407610959f0bc909741fe975b02cc458a7688218efc64003a4e4c2cff0`,
  4 PDF pages) amends Article 334 only. The 5th Amendment (1955) merely
  references the First Schedule in the Article 3 proviso.
- **Trap checked:** Naga Hills-Tuensang Area Act, 1957 (42 of 1957,
  in force 1-12-1957) amended the **Sixth** Schedule and the Delimitation
  Order only — not the First Schedule.

### 7. Date distinctions

| Date | Meaning | Source |
|---|---|---|
| 1956-10-19 | Printed Act date `[19th October, 1956.]` under 7th Act title — not used as effective date | 7th Act PDF p. 6 |
| **1956-11-01** | **Effective (commencement)** | 7th Act §1(2), PDF p. 6 |
| 1959-09-18 | Printed Act date under 47 of 1959 title — not effective | 47 of 1959 printed p. 2 |
| **1959-10-01** | **Effective (appointed day)** | 47 of 1959 §§2(a), 4, printed p. 2 |
| 1959-12-29 / 1960-04-01 | Notification / appointed day for next change (56 of 1959) | S.O. 2863 footnote, printed p. 736 |

Evidence coverage is therefore through **1959-09-30 inclusive**; the
record makes no claim on or after 1959-10-01.

### 9–11. Records created; unresolved gaps (exact)

Created `processed/full_corpus/schedule_history_versions.json`
(builder: `build_schedule_history_versions.py`; validator:
`validate_schedule_history_versions.py`):
1 whole-Schedule record + 20 entry records
(`schedule:first/states/1..14`, `schedule:first/union_territories/1..6`),
all `verified`, interval [1956-11-01, 1959-10-01),
`evidence_coverage.verified_through = 1959-09-30`.

Remaining gaps (recorded in every record's `unresolved_evidence_gaps`):
1. Gazette of India facsimiles for the 7th Amendment Act and Act 47 of
   1959 were not inspected; effective dates rest on the enacted
   commencement/appointed-day provisions in the cited Act PDFs plus the
   official consolidated footnotes (consistent with prior verified records).
2. No claim outside the interval: from 1959-10-01 entries 6/11 changed,
   and further changes followed from 1960-04-01 onward. Post-1959
   First Schedule versions are **not** verified.
3. The pre-1956 First Schedule baseline was not reconstructed (not needed:
   §2(2) substitutes the complete text).

The pre-existing audit candidate (`schedule_history_candidates.json`)
remains unverified/text-null by design and now records that this lead was
finished in the verified dataset.

## Audit of the other 11 Schedules (no verified claims)

| Schedule | Consolidated heading (PDF p., text-layer scan) | Verified? | Gap |
|---|---|---|---|
| Second | Not located by heading scan (PDF p.384 "Second Schedule" is Appendix I, 100th Amdt) | No | No bounded historical text + exhaustive negative proof established |
| Third | 300 | No | Same |
| Fourth | 304 | No | Same |
| Fifth | 307 | No | Same |
| Sixth | 311 | No | Same (42 of 1957 amended it — itself unverified here) |
| Seventh | 341 | No | Same |
| Eighth | 356 | No | Same |
| Ninth | 358 | No | Same |
| Tenth | 376 | No | Same |
| Eleventh | 380 | No | Same |
| Twelfth | 381 | No | Same |

The current-text inventory contains 870 schedule-candidate rows and 12
schedule headings, all unverified audit material. No candidate-to-verified
promotion was made for any of them.

## Schema and System C changes

- **New schema** `schedule_history_versions.schema.json`: supports
  `whole_schedule` (`provision_type=schedule`) and `entry`
  (`schedule_entry`, parent-linked) records with the article-version
  fields (commencement/end-boundary evidence, evidence coverage).
  Schedule records must not assert an Article number (validator-enforced).
- **Stage-2 manifest** (`temporal_corpus_stage2`): new optional artifact
  `schedule_history_versions`; new count keys
  `schedule_history_version_records=21`,
  `verified_whole_schedule_versions=1`,
  `verified_schedule_entry_versions=20`;
  `verified_schedule_versions` now **1** (= whole-Schedule count).
  Old manifests without the artifact still load (Article records only).
- **`systems/temporal_corpus.py`**: Stage-2 loader validates and merges
  the Schedule artifact (hash-checked like every artifact); direct loading
  of the schedule dataset is supported. Article records/manifests unchanged
  except counts (see corpus expansion below).
- **Defect fixed — sibling leak in provision matching:**
  `_provision_id_scope` expanded ancestors, so requesting
  `schedule:first/states/5` also selected every sibling entry (and
  analogously article clause siblings). Scope is now the exact requested
  set; matching still allows bare-parent→descendant and
  descendant→containing-whole. Regression-tested for entries and for
  `article:174/(1)` → whole Article 174 record.
- **Citation diagnostics added:** System C previously never validated
  generated citations. `run_experiment` now records
  `cited_chunk_ids` / `invalid_citation_ids` / `citation_validation`
  (`valid` | `missing_citation` | `invalid_citation_present` |
  `abstention_no_generation` | `generation_failed`). Non-blocking by
  design: run status/abstention semantics are unchanged.
- **Inspection findings (no code change):**
  - *Ranking is unreachable on the deployed path:* with an explicit or
    resolver-routed provision, `TemporalArticleIndex.search` returns all
    chunks of the matched provision (no top-k, no ranking). BM25/dense/RRF
    only run if no chunk matches the routed provision. Rankings therefore
    matter only for hypothetical unrouted queries (ablated separately below).
  - *Context truncation:* System C has no token budget (unlike System B).
    Not triggered by the current verified corpus: longest verified record
    is the whole First Schedule (4,260 chars); all Article records ≤828 chars.
  - *Date filtering / coverage:* half-open legal interval + inclusive
    `verified_through` cutoff verified at boundaries for Articles 334/174
    and the First Schedule (day before / on / day after each boundary).

### Corpus expansion (Articles 50 and 51)

Following the existing Article 52/56/57/63 baseline method, two verified
baseline records were added to the canonical v2 dataset
(`article_versions_50_51_records.py`; builder updated, existing 28 records
unchanged): `50_original_1949`, `51_original_1949`
([1950-01-26, null), coverage through 2026-05-01). Wording visually
transcribed from the 1949 scan (PDF pp.40–41, printed pp.23–24) and
reproduced without amendment annotation at consolidated PDF p.55
(the page's sole footnote annotates Article 49). Canonical dataset is now
30 records (23 verified, 7 partially verified; 15 Article identifiers,
13 verified). Article 51A was **not** promoted: the prior review's
"sprit"/"spirit" discrepancy (42nd Act scan vs consolidated text) remains
unresolved.

## Reproduced A/B/C evaluation and failure diagnosis

Offline routing reproduction (`system_c_routing_audit`, no API calls,
lexical path, 25 eligible frozen-benchmark questions) is **identical** to
the saved live run's adjudication classes:

| System C class | Count | IDs |
|---|---:|---|
| `correct_verified_answer` | 11 | Q021–Q031 (Article 174) |
| `coverage_abstention_pass` | 1 | Q032 (beyond evidence coverage) |
| `abstain_no_verified_version_for_requested_provision` | 6 | Q001,Q002,Q003,Q006,Q007,Q020 |
| `abstain_requested_version_partially_verified` | 5 | Q004,Q005,Q008,Q009,Q019 |
| `abstain_amendment_text_outside_article_corpus` | 2 | Q010,Q011 |

No wrong-version selection was reproduced. Every non-pass is a coverage
limitation (no verified version, partially verified 21A/45, or Amendment
Act text outside the corpus), correctly abstained — not a retrieval defect.
Saved adjudicated A/B/C (Article 174 subset Q021–Q031, temporal-validity
pass): **A 7/11, B 5/11, C 11/11** (substantive correct: A 4, B 3, C 11).
Frozen runs/benchmarks were not modified (hashes in `abc_reproduction.json`).

## Retrieval metrics

### Static index ablation (frozen benchmark, 14 scorable of 32)

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 | nDCG@5 |
|---|---:|---:|---:|---:|---:|
| Dense cosine | 0.214 | 0.250 | 0.250 | 0.250 | 0.242 |
| BM25 lexical | 0.357 | 0.714 | 0.714 | 0.506 | 0.558 |
| RRF weighted (w4) | 0.250 | 0.536 | 0.714 | 0.396 | 0.397 |
| RRF equal | 0.214 | 0.393 | 0.500 | 0.302 | 0.305 |
| Deployed RRF + Article priority | 0.821 | 0.929 | 1.000 | 0.938 | 0.929 |

### Temporal corpus ablation (29 gold: 11 frozen + 14 verified-expansion + 4 synthetic First Schedule)

- **Deployed version-selection accuracy: 29/29 = 1.000** (including
  verified-absence and abstention controls); mean evidence coverage
  on text gold: **1.000**.
- Ranking-only diagnostic (provision shortcut bypassed, n=24):

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 | nDCG@5 |
|---|---:|---:|---:|---:|---:|
| BM25 chunk1800 | 0.236 | 0.944 | 0.972 | 0.635 | 0.687 |
| BM25 chunk600 | 0.428 | 0.892 | 0.907 | 0.762 | 0.768 |
| Dense chunk1800 | 0.292 | 0.514 | 0.833 | 0.453 | 0.424 |
| Dense chunk600 | 0.208 | 0.481 | 0.701 | 0.422 | 0.409 |
| RRF w4 chunk1800 | 0.236 | 0.917 | 0.972 | 0.601 | 0.655 |
| RRF w4 chunk600 | 0.345 | 0.847 | 0.932 | 0.705 | 0.703 |
| RRF equal chunk1800 | 0.361 | 0.792 | 0.972 | 0.587 | 0.597 |
| RRF equal chunk600 | 0.341 | 0.763 | 0.928 | 0.610 | 0.611 |

BM25 beats dense; smaller chunks help BM25/RRF rank. No reranker was
added (no locally validated reranker). Full per-question rows:
`temporal_retrieval_ablation.json` in the same output directory.

## Tests and validators

- `tests/test_schedule_history_versions.py` (new, 11 tests): schema/counts,
  whole-text completeness, boundaries 1956-10-31 / 1956-11-01 /
  1959-09-30 / 1959-10-01 / 2020, entry sibling-exclusion regression,
  unsupported-history abstention (Second Schedule; First Schedule outside
  interval) with generator never called, citation diagnostics, audit
  candidate refusal by the index, canonical-load backward compatibility.
- Validators OK: schedule versions, schedule candidates, Stage-2 corpus,
  canonical Article dataset (30 records).
- Targeted suites: **64 passed** (schedule + System C + Stage-2).
- Full relevant run: **253 passed, 21 failed**. All 21 failures are
  `tests/test_system_b.py` (20) and `tests/test_current_text_index.py` (1)
  failing in `TemporaryDirectory` cleanup with Windows
  `PermissionError [WinError 32]` on a locked `index.sqlite3` — the test
  bodies' assertions pass; the error occurs only when deleting the temp
  index. This is a pre-existing Windows/sqlite cleanup issue in code this
  session did not modify; it is reported, not hidden.

## Changed files (this session)

Created: `processed/full_corpus/schedule_history_versions.json`,
`schedule_history_versions.schema.json`,
`build_schedule_history_versions.py`, `validate_schedule_history_versions.py`,
`processed/canonical/article_versions_50_51_records.py`,
`tests/test_schedule_history_versions.py`,
`evaluation/first_schedule_abc_reproduction.py`,
`evaluation/temporal_retrieval_ablation.py`,
`raw/sources/official/other_acts/Rajasthan_Madhya_Pradesh_Transfer_of_Territories_Act_1959_47_of_1959_indiacode.pdf`,
`raw/sources/official/other_acts/Andhra_Pradesh_Madras_Alteration_of_Boundaries_Act_1959_56_of_1959_thc.pdf`,
`results/evaluation/first_schedule_2026-12-05/*` (routing audit, offline
retrieval evaluation, ABC reproduction, temporal ablation),
this report.

Modified: `systems/temporal_corpus.py`, `systems/system_c.py`,
`processed/full_corpus/schedule_history_candidates.json`,
`temporal_corpus_stage2.schema.json`, `temporal_corpus_stage2.json`
(regenerated), `build_stage2_temporal_corpus.py`,
`validate_stage2_temporal_corpus.py`, `test_stage2_temporal_corpus.py`,
`validate_schedule_history_candidates.py` (message),
`processed/canonical/build_verified_dataset_v2.py`,
`processed/canonical/article_versions_verified_v2.json` (regenerated, 30 records).

Nothing was staged, committed, or pushed. Frozen benchmarks and saved
run outputs were not altered (read-only reproduction; hashes recorded).
