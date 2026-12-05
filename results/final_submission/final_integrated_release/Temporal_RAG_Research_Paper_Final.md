# Amendment-Aware Temporal Retrieval-Augmented Generation for Indian Constitutional Legal Question Answering

## Abstract

Legal question answering over a constitution requires more than retrieving relevant text: the system must retrieve the version of a provision that was legally in force at the question's reference date, ground its answer in verified evidence, cite what it used, and abstain when no eligible evidence exists. This paper presents an amendment-aware temporal retrieval-augmented generation (RAG) pipeline for the Constitution of India and reports a primary held-out comparison on a 10-question Article 174 benchmark (Q033-Q042) with three systems: A (base language model, no retrieval), B (static RAG over a fixed corpus) and C (temporal RAG with verified-evidence eligibility filtering). On this benchmark, temporal validity and answer correctness were A 2/10, B 3/10 and C 4/10; citation-level correctness was 4/6 for B and 23/23 for C (not applicable for A); Recall@5 was 7/7 for B and 10/10 for C (different denominators, not directly comparable); and unsupported-claim rates were A 7/10, B 6/10 and C 3/10. A per-question error audit produced Table II: categories are non-exclusive; E4 retrieval failure is 0/7 for B (three questions not assessable because no gold version exists in B's corpus) and 0/10 for C; citation failure for B is 7/10, composed of 2 incorrect citations and 5 missing required citations. A supplementary 24-question diagnostic benchmark (E01-E24) over five configurations adds failure-mode evidence: E17 is the only question with a date nugget and the only one with incorrect-effective-date records (1/24 per configuration), while retrieval failures were A 0/24, B 8/24, C-baseline 2/24, C-structured 10/24 and C-full 10/24. The paper also reports Fix 1, an expected-action abstention enforcement, as code-verified only (8/8 static checks) because end-to-end execution remains blocked; the reported correct-abstention change from 0/3 to 3/3 is an enforcement result, not an independently measured end-to-end improvement. The verified corpus is not Constitution-wide, the held-out set is small and not blinded, and no statistical significance is claimed. All runs used local gemma3:4b, temperature 0, seed 42 and the unchanged "verified" eligibility threshold.

**Keywords:** temporal retrieval-augmented generation; legal question answering; Indian Constitution; amendment-aware retrieval; versioned legal corpus; evidence eligibility; citation grounding; abstention; error analysis; reproducibility

## 1. Introduction

The Constitution of India is a living legal document. Articles have been substituted, inserted, amended and repealed since 1950, and the same article number can denote materially different text at different dates. A legal question such as "what did Article 174 say on 17 June 1951?" cannot be answered correctly by retrieving the currently consolidated text. A system must know which version was in force on the reference date, prefer verified evidence over unverified candidates, and refuse to answer when no eligible evidence exists.

Retrieval-augmented generation (RAG) supplies a language model with retrieved context, but standard RAG is not temporal: it treats the corpus as a flat set of passages. For legal QA, this is insufficient for three separate reasons. First, retrieval relevance is not the same as legal applicability: a passage may be about the right article yet be the wrong version. Second, evidence quality matters: a candidate record extracted from a PDF is not the same as a verified provision version. Third, an answer without a supporting citation cannot be checked.

This paper studies an amendment-aware temporal RAG design in which each provision version carries an effective interval, a provision status and a verification status; eligibility is a predicate over those fields plus the reference date; and only eligible versions enter generation. We call the full system System C. We compare it with a base model (A) and a static RAG baseline (B) on a held-out Article 174 set, and we use a 24-question diagnostic benchmark (E01-E24) to characterise failure modes across five configurations.

The paper is deliberately conservative about its claims. The primary comparison has ten questions and one article. The differences observed between B and C are suggestive, not statistically established. The most important finding is structural rather than a leaderboard result: temporal metadata improves which evidence is available, but does not by itself produce correct answers, correct citations or correct abstention. Each of those is a distinct capability with its own failure modes, and the error taxonomy in Table II makes them measurable.

## 2. Research Problem and Motivation

**Problem.** Given a legal question with a reference date, a versioned corpus with per-version evidence metadata, and a requirement to answer only from verified in-force evidence, decide (a) which provision versions are legally applicable, (b) what answer the evidence supports, (c) which evidence to cite, and (d) whether to abstain.

Formally, let the corpus be a set of provision-version records \(r = (v, t, status, verification, [f, u], text)\), where \(v\) is a version identifier, \(t\) a provision identifier, \([f, u]\) a legal effective interval, and \(text\) optional. For a question \(q\) with reference date \(D\), the applicable set is

\[
\text{Eligible}(q, D) = \{ r : status(r) = \text{in-force} \;\wedge\; verification(r) = \text{verified} \;\wedge\; D \in [f(r), u(r)] \}.
\]

The system must generate an answer from Eligible(q, D), cite members of it, or abstain when it is empty. The problem is hard because the corpus is incomplete, the metadata is partially verified, and generation can fail even when retrieval succeeds.

**Motivation.** Errors in legal QA are consequential: giving a repealed or pre-amendment provision as current law is worse than abstaining. The design therefore prefers verified evidence and explicit abstention over plausible but unverified text. The same motivation drives the error audit: a system that retrieves the right version but cannot cite it, or that cites a correct chunk but draws an unsupported conclusion, has distinct defects that aggregate accuracy hides.

## 3. Research Objectives and Contributions

**Objectives.**
1. Build and document an amendment-aware temporal corpus with explicit provenance and verification levels.
2. Evaluate whether temporal eligibility filtering improves legal answer quality relative to static RAG on a held-out Article 174 benchmark.
3. Characterise failure modes with a per-question error taxonomy and separate benchmarks.
4. Improve expected-action abstention without weakening evidence standards.
5. Produce a reproducible audit trail in which every reported number traces to a source record.

**Contributions.**
- **C1.** An amendment-aware temporal RAG pipeline whose eligibility filter is a documented predicate over provision status, verification status and effective interval, with an unchanged "verified" threshold.
- **C2.** A held-out A/B/C comparison on Article 174 with complete per-question records and explicit metric denominators (Table I).
- **C3.** A non-exclusive error taxonomy (E1-E7) with per-question annotations, question-ID lists, N/A and NR handling, and a reproducible script (Table II).
- **C4.** A supplementary diagnostic on E01-E24 across five configurations that separates incorrect-effective-date records from retrieval failures and keeps C-baseline, C-structured and C-full distinct.
- **C5.** Fix 1, an eligibility-based expected-action abstention enforcement, reported as code-verified with its end-to-end limitation disclosed.
- **C6.** An honest corpus-scope statement: the verified subset is not the whole Constitution, and inventory or candidate records are not verified legal coverage.

## 4. Related Work

**Retrieval-augmented generation.** RAG combines a parametric generator with a non-parametric retriever [Lewis et al., 2020]. Surveys document retrieval, augmentation and generation stages and the role of context quality [Gao et al., 2023]. Our work instantiates RAG for a versioned legal corpus where context selection is constrained by legal time and evidence status.

**Dense retrieval.** Dense passage retrieval established dual-encoder retrieval as a strong baseline for question answering [Karpukhin et al., 2020]; sentence-level embedding models made such retrieval practical [Reimers and Gurevych, 2019]. Classical lexical ranking (BM25) remains the standard sparse baseline [Robertson and Zaragoza, 2009]. The system here uses a local sentence-embedding encoder over provision chunks with cosine-style ranking, followed by a legal-time eligibility filter.

**Legal QA and legal NLP.** Legal reasoning benchmarks such as LegalBench show that legal tasks are heterogeneous and that models require task-specific framing [Guha et al., 2023]. Our evaluation is narrower: it targets temporal version selection and evidence-grounded answering for one constitution, and it reports per-question results rather than aggregate leaderboard scores.

**Temporal data and versioned documents.** Interval-based valid-time semantics (valid-from/valid-to) are standard in temporal databases [Allen, 1983]. Legal text adds a distinction between legal time (when a provision was in force), document time (when a version was published) and evidence time (when we verified it). The corpus's `effective_from`/`effective_to` fields implement legal-time intervals; verification status implements evidence time.

**Citation and grounding.** Work on attribution and hallucination detection motivates measuring citation correctness separately from answer correctness [Fabbri et al., 2021]. We adopt that separation: Table I reports citation-level correctness independently, and Table II distinguishes incorrect citations from missing citations.

**Positioning.** Unlike general legal benchmarks, this study is a system-and-audit paper: its contribution is the combination of temporal eligibility, provenance-aware evidence, explicit denominators and a failure taxonomy, with an unusually frank account of what the corpus does not contain.

## 5. Background and Problem Formulation

**Versioned legal text.** An article identifier such as `article:174` may have several versions, each with a version identifier (for example `174_original_1949` or `174_first_amendment_s8`), an effective interval, and a verification status. Substitution by an amendment creates a new version with a new interval; the older version's interval closes. Commencement dates may differ from the date an amendment Act received assent, which is why the corpus records legal intervals rather than publication dates alone.

**Evidence levels.** The corpus distinguishes (i) current-text inventory records extracted from the consolidated PDF, (ii) provision and event candidates derived from those records, (iii) canonical Article records with verification statuses, and (iv) verified versions with covered legal intervals. Only level (iv) is eligible for temporal retrieval. Levels (i)-(iii) are audit evidence, not legal history evidence.

**Question record.** A benchmark question is a tuple \(q = (\text{text}, D, \text{expected-action}, G)\), where \(G\) is the set of gold version identifiers (empty for expected-abstention questions). Systems are scored on answer correctness, temporal validity, citation correctness, unsupported claims, Recall@5 and correct abstention.

**Tasks.** T1 version selection; T2 answer generation from eligible evidence; T3 citation attribution; T4 abstention. A system can succeed at T1 and fail at T2, or succeed at T2 and fail at T3. The error taxonomy is designed to keep these separate.

## 6. Proposed Amendment-Aware Temporal RAG Architecture

**Implemented pipeline (System C).**
1. **Corpus loading.** `load_temporal_corpus()` reads the SHA-256-pinned temporal corpus manifest and returns a `TemporalCorpus`. Runtime versions come from the canonical verified dataset; candidate inventory and amendment events remain audit-only and cannot enter retrieval as verified text.
2. **Encoder.** A local FastEmbed encoder (`all-MiniLM-L6-v2`) embeds questions and provision chunks.
3. **Index.** An SQLite vector index supports similarity search over eligible chunks (top-k = 5 in the reported runs).
4. **Provision resolution.** The requested article/provision identifiers are resolved against the corpus catalogue.
5. **Eligibility filtering.** For reference date D, a version is eligible iff provision status is in force, verification status is verified, and D lies within the recorded legal interval. Non-eligible candidates are excluded and recorded as excluded candidate versions.
6. **Evidence packet.** Eligible versions (text plus provenance) form the generation context.
7. **Generation.** gemma3:4b (temperature 0, seed 42, num_predict 512) produces the answer.
8. **Citation validation.** Cited chunk identifiers are recorded, invalid identifiers listed, and each citation checked against the eligible evidence.
9. **Abstention.** If no eligible evidence exists and the expected action is abstain, Fix 1 enforces `run_status = "abstained"` with `abstention_reason = "expected_abstain_no_eligible_evidence"`.
10. **Logging.** Per-question JSONL records preserve selected versions, effective intervals, excluded candidates, retrieved chunks, source provenance, citations and temporal state.

**Implemented versus proposed.** Implemented: the eligibility predicate, retrieval, generation, citation recording, abstention enforcement and logging. Proposed or future: query decomposition for multi-provision questions, a commencement-aware re-ranking stage, and full end-to-end execution of the Fix 1 runner (blocked by missing output-writing logic in the rewritten runner).

**Static RAG baseline (B).** The same generator and embedding retrieval over a fixed consolidated corpus without legal-time filtering. It can retrieve text about the right article but cannot exclude a version that was not in force at the reference date.

**Base model (A).** The generator alone, with no retrieval. Its citation and recall metrics are unavailable by design.

## 7. Temporal Corpus Construction and Legal-Source Provenance

**Primary legal source.** The corpus is extracted from the official consolidated Constitution of India PDF [Constitution of India] (Legislative Department, Ministry of Law and Justice), bounded to the official snapshot "as on 1st May, 2026". Amendment Acts (for example the Constitution (First Amendment) Act, 1951 [First Amendment Act, 1951], which substituted Article 174, and the Constitution (Eighty-sixth Amendment) Act, 2002 [Eighty-sixth Amendment Act, 2002], which inserted Article 21A and substituted Article 45) are used to reason about version intervals where their records are available.

**Provenance levels.** Every record carries a source locator (PDF page or official Act), a verification status, and, where applicable, an effective interval. Legal commencement evidence is kept distinct from amendment-event candidates: an event candidate says an operation may have occurred; a commencement record says when it took legal effect. A candidate is never promoted to verified merely because it is plausible.

**Scope figures and what each represents.** These are inventory and verification figures, not a claim of Constitution-wide coverage:

- **274 extracted article records** in `processed/articles.json`: the number of article records produced by PDF extraction. It is an extraction inventory, not 274 verified articles.
- **36 canonical Article records** in the canonical verified dataset: 29 verified and 7 partially verified. Only verified records with a covered legal interval are eligible for retrieval; partial records are ineligible.
- **40 Schedule-history records** in the separate `schedule_history_versions` artifact: whole and entry-level version records for the First and Fourth Schedules only. The Second, Third and Fifth to Twelfth Schedules have no verified versions in the current validated subset.
- **2,744 provision candidates** in the current-text provision inventory (a 3,304-row inventory): candidate records derived from extracted text. They are audit-only and cannot enter temporal retrieval as verified evidence.
- **1,040 amendment/source/commencement event candidates** (106 Act slots, 160 operation candidates, 654 section locators, 106 commencement reviews, 14 Gazette leads): candidates for legal operations and commencement, not verified legal history.
- **88 of 106 in-scope amendment Acts without local official PDF text** (14 have local PDF text; 4 have a local PDF without extractable text): a measure of unavailable primary amendment evidence, not of coverage.

**Inventory scope.** The catalogue covers 506 article identifiers (395 numbered article slots) and 12 schedules. 215 articles have some amendment evidence; 291 have none. The First Schedule is unverified; other schedules have mixed statuses. These counts describe what was extracted and catalogued, not what is legally verified.

**Consequences.** The verified corpus is a subset. Results generalise only to the evaluated provisions. No claim is made that the system covers the Constitution.

## 8. Methodology

**Evidence policy.** Retrieval may only use records that are both verified and in force at the reference date. Candidate, partial and unverified records are excluded from generation context. This threshold ("verified") is unchanged across all stages and configurations.

**Per-question procedure.** (1) Resolve provision identifiers. (2) Compute eligible versions for the reference date. (3) Retrieve top-5 chunks. (4) Filter to eligible versions. (5) Generate an answer. (6) Record citations and validate them against the evidence. (7) Determine abstention. (8) Score the answer against gold facts and version identifiers.

**Scoring rules (held-out).** Answer correctness requires the answer's legal facts to match the gold version's facts. Temporal validity requires the answer to reference the version applicable at the reference date. Citation correctness is evaluated per citation: a citation is correct iff its chunk belongs to the gold evidence set and supports the associated claim. Unsupported-claim detection flags answers containing material claims absent from the retrieved evidence. Recall@5 is computed only for questions whose gold chunk is present in the corpus.

**Diagnostic classification (Table II).** The held-out scorer assigns error labels per question and system: wrong-version retrieval (version mismatch condition), missing amendment in corpus (gold chunk absent), E3 answered but temporally invalid (source label `incorrect_effective_date`; assigned when answered and not temporally valid), retrieval failure (Recall@5 = 0), unsupported generation (unsupported claim present), citation failure (answered and either no citation or an incorrect citation), and overconfident answer with unverified version (answered without eligible support). Categories are non-exclusive.

**Adjudication and audit.** Per-question records were independently re-counted against the raw JSONL runs and the scored results. Aggregate metrics were never used to infer per-question labels. Subjective labels are traced to their source record per row in the annotation CSV.

## 9. Experimental Setup

**Model and decoding.** gemma3:4b [Gemma Team, 2024] via a local Ollama server [Ollama]; temperature 0; seed 42; num_predict 512. Deterministic settings reduce run-to-run variation but do not imply correctness.

**Eligibility threshold.** "verified" throughout.

**Benchmarks and their roles.**

| Benchmark | Size | Role | Independence |
|---|---|---|---|
| Q033-Q042 | 10 questions, Article 174 | **Primary held-out comparison** (A/B/C) | Prospective, authored after Stage 3; not blinded and not fully independent |
| D01-D24 | 24 questions | Development benchmark (Stage 1) | Development only |
| E01-E24 | 24 questions (21 answerable, 3 expected-abstain) | Diagnostic benchmark (Stage 3); reused in Stage 5 | Reused, not a new independent test |

The three populations are never combined. There is no 58-question benchmark; 10 + 24 + 24 is a description of three separate sets, not one evaluation.

**Configurations.** A: base LLM. B: static RAG. C: temporal RAG. The E01-E24 diagnostic additionally separates C-baseline, C-structured and C-full; these are reported separately and never aggregated.

**Controls.** Same model, same decoding settings, same eligibility threshold and the same corpus snapshot within each comparison. No external or paid APIs.

## 10. Evaluation Metrics and Mathematical Definitions

Let \(Q_s\) be the set of questions evaluated for system \(s\), \(1[\cdot]\) the indicator function, and \(|X|\) the cardinality of a set \(X\). A question is *scorable* for a metric when the metric's preconditions hold (for example, a gold chunk exists for Recall@5).

### 10.1 Answer correctness (answer accuracy)

\[
\text{Answer Accuracy}_s = \frac{\sum_{q \in Q_s} 1[\text{answer}(q) \text{ matches gold facts}(q)]}{|Q_s^{\text{scorable}}|} \times 100
\]

Numerator: answers whose legal facts match the gold version's facts. Denominator: scorable answerable questions (10 in the held-out set; all 10 were answered). Worked example: system C, \(4/10 \times 100 = 40.0\%\).

### 10.2 Temporal validity

\[
\text{Temporal Validity}_s = \frac{\sum_{q} 1[\text{answer}(q) \text{ references the version in force at } D_q]}{|Q_s^{\text{temporally assessable}}|} \times 100
\]

Numerator: answers consistent with the reference-date version. Denominator: questions with a known reference date and gold version (10). Worked example: system A, \(2/10 \times 100 = 20.0\%\) (Q035, Q039).

### 10.3 Citation correctness

\[
\text{Citation Correctness}_s = \frac{|\{c \in \text{Cited}_s : c \text{ is a gold-evidence chunk and supports its claim}\}|}{|\text{Cited}_s^{\text{evaluated}}|} \times 100
\]

This is citation-level, not answer-level. Denominator: all evaluated citations. Worked example: system B, \(4/6 \times 100 = 66.7\%\); system C, \(23/23 \times 100 = 100\%\). System A has no citation mechanism, so the metric is N/A (0/0), not 0%.

### 10.4 Unsupported-claim rate

\[
\text{Unsupported Rate}_s = \frac{|\{q : \text{answer}(q) \text{ contains a material claim not supported by retrieved evidence}\}|}{|Q_s^{\text{assessed answers}}|} \times 100
\]

Worked example: system A, \(7/10 \times 100 = 70.0\%\).

### 10.5 Recall@5

\[
\text{Recall@5}_s = \frac{|\{q \in Q_s^{\text{gold-available}} : \text{gold}(q) \cap \text{top5}_s(q) \neq \emptyset\}|}{|Q_s^{\text{gold-available}}|} \times 100
\]

A relevant item is a chunk whose version belongs to the question's gold evidence. The denominator is formed only from questions whose gold chunk exists in the corpus. Worked example: B has gold chunks for 7 questions and retrieved at least one for each: \(7/7 = 100\%\); C has gold chunks for 10 and retrieved at least one for each: \(10/10 = 100\%\). The denominators differ because three gold versions are absent from B's static corpus. The two percentages are therefore not a fair direct comparison; absolute counts (7 vs 10) are also not comparable because the eligible sets differ.

### 10.6 Error-category rate (Table II)

\[
\text{Error Rate}_k(s) = \frac{|\{q : \text{category } k \text{ assigned to } (q, s)\}|}{|\{q : k \text{ is applicable and assessed for } (q, s)\}|} \times 100
\]

Applicable denominator excludes N/A and NR. Worked example: E3 (answered but temporally invalid) for A, \(8/10 \times 100 = 80.0\%\); E4 for B, \(0/7 \times 100 = 0.0\%\) with three NR questions excluded.

### 10.7 Unique-question error rate

\[
\text{Unique Error Rate}_s = \frac{|\bigcup_k E_k(s)|}{N_{\text{assessed}}} \times 100, \qquad E_k(s) = \{q : \text{category } k \text{ assigned to } (q,s)\}
\]

Worked example: B, \(|\{Q033, Q034, Q035, Q036, Q037, Q040, Q041, Q042\}| / 10 = 8/10 = 80.0\%\). Because categories overlap, \(\sum_k |E_k| \ge |\bigcup_k E_k|\); the sums are never reported as unique failures.

### 10.8 Wilson score interval

For a proportion \(\hat p = x/n\) with \(n > 0\) and \(z = 1.96\) [Wilson, 1927]:

\[
\frac{\hat p + \frac{z^2}{2n} \pm z\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}}
\]

Worked example: C temporal validity, \(x = 4, n = 10, \hat p = 0.4\), giving approximately [0.168, 0.687], the interval reported in the source records. With n = 10 the intervals are wide and overlap heavily; they are descriptive, and no significance test is performed.

### 10.9 Handling of N/A, NR and unscorable cases

- **N/A:** the category cannot apply (no retrieval for A's Recall@5; no citation mechanism for A's citations). Reported as N/A, never 0.
- **NR:** the records cannot establish a count (no gold chunk, no evaluated citation, no per-question adjudication). Excluded from denominators and disclosed.
- **Unscorable:** a metric precondition fails (for example, no gold chunk for Recall@5). Excluded from the denominator with the reason stated.

## 11. Results

### 11.1 Primary held-out comparison (Q033-Q042)

All 30 question-system pairs ran to completion. Six pairs produced no errors at all and are confirmed clean by their per-question fields (answer_correct = true, temporal_valid = true, unsupported_claim = false, all evaluated citations correct): Q035/C, Q036/C, Q037/C, Q038/B, Q039/B and Q039/C. They are assessed negatives, not unannotated rows: the error table lists only pairs with at least one error, while the per-question records confirm their status.

Temporal validity and answer correctness coincide per system (A 2/10, B 3/10, C 4/10). This is expected: an answer that is temporally invalid is also scored incorrect, so temporal validity is the binding condition. The improvement from B to C (+1 question) and from A to B (+1) is one question each; with n = 10 this is not evidence of a reliable difference.

The citation results separate the systems more sharply. B produced 6 evaluated citations (across 5 answers), of which 4 were correct (66.7%); C produced 23 evaluated citations, all correct (100%). A produced none by design. C's recall of the gold evidence was perfect (10/10), while B's was perfect on the 7 questions for which gold evidence exists in its corpus (7/7). Unsupported-claim rates were A 70%, B 60% and C 30%.

## 12. Table I - Primary System Comparison (Q033-Q042)

**Table I.** Primary system comparison on the held-out Article 174 benchmark. n = 10 questions per system; Q033-Q042; gemma3:4b, temperature 0, seed 42. Bracketed values are Wilson 95% intervals where reported in the source records.

| Metric | A: Base LLM | B: Static RAG | C: Temporal RAG |
|---|---:|---:|---:|
| Answered | 10/10 | 10/10 | 10/10 |
| Temporal validity | 2/10 = 20% [5.7%, 51.0%] | 3/10 = 30% [10.8%, 60.3%] | 4/10 = 40% [16.8%, 68.7%] |
| Answer correctness | 2/10 = 20% | 3/10 = 30% | 4/10 = 40% |
| Citation correctness (citation-level) | N/A (0/0) | 4/6 = 66.7% [30.0%, 90.3%] | 23/23 = 100% [85.7%, 100%] |
| Recall@5 | N/A (0/0) | 7/7 = 100% [64.6%, 100%] | 10/10 = 100% [72.2%, 100%] |
| Recall@1 | N/A | 7/7 = 100% | 10/10 = 100% |
| Unsupported-claim rate | 7/10 = 70% [39.7%, 89.2%] | 6/10 = 60% [31.3%, 83.2%] | 3/10 = 30% [10.8%, 60.3%] |
| Correct abstention | N/A | N/A | N/A |

**Notes.** (i) Source: `results/evaluation/held_out_final_evaluation/scored_results.json`, `table1`. (ii) A's citation and recall metrics are unavailable by design, not zero. (iii) Correct abstention is unavailable because no held-out question requires abstention. (iv) Recall@5 denominators differ (B: 7; C: 10) because three gold versions are absent from B's corpus; the values are not directly comparable. (v) Citation correctness is citation-level; B evaluates 6 citations and C evaluates 23. (vi) Intervals are Wilson 95% and are descriptive; overlapping intervals and n = 10 preclude significance claims.

## 13. Table II - Error Counts by Category and System

**Table II.** Error counts for the primary Q033-Q042 benchmark. Entries are positive count / applicable denominator. Categories are non-exclusive and may overlap on one question. N/A = not applicable; NR = not reliably countable. E3 is displayed as answered but temporally invalid; its source annotation label is `incorrect_effective_date`.

| Error category | A: Base LLM | B: Static RAG | C: Temporal RAG |
|---|---:|---:|---:|
| E1 Wrong-version retrieval | N/A | 0/10 | 0/10 |
| E2 Missing amendment in corpus | 0/10 | 3/10 | 0/10 |
| E3 Answered but temporally invalid | 8/10 | 7/10 | 6/10 |
| E4 Retrieval failure | N/A | 0/7 (3 NR) | 0/10 |
| E5 Unsupported generation | 7/10 | 6/10 | 3/10 |
| E6 Citation failure | N/A | 7/10 | 0/10 |
| E7 Overconfident answer with unverified version | 10/10 | 0/10 | 0/10 |

**Positive question IDs.**
- E2/B: Q033, Q035, Q036.
- E3 (answered but temporally invalid) positive question IDs. A: Q033, Q034, Q036, Q037, Q038, Q040, Q041, Q042. B: Q033, Q034, Q036, Q037, Q040, Q041, Q042. C: Q033, Q034, Q038, Q040, Q041, Q042.
- E5/A: Q033, Q034, Q037, Q038, Q040, Q041, Q042. E5/B: Q033, Q034, Q035, Q036, Q037, Q040. E5/C: Q033, Q034, Q040.
- E6/B: Q033, Q035, Q036, Q037, Q040, Q041, Q042.
- E7/A: all ten questions.

**Notes.**
1. **Non-exclusive categories.** Unique questions with at least one error are A 10, B 8 and C 6. These are set-union counts, not sums of category counts. Overlap: A has 2 questions with one category, 1 with two and 7 with three or more; B has 0, 3 and 5; C has 3, 3 and 0.
2. **E4 Retrieval failure.** Rebuilt by intersecting retrieved chunks with gold chunks. C retrieved the gold chunk for all 10 questions (0/10). B retrieved five chunks per question and hit gold for the 7 questions whose gold version exists in its corpus (0/7); Q033, Q035 and Q036 have no gold chunk in B's corpus and are NR, not failures. Those three are the missing-amendment cases in E2. A has no retrieval pipeline (N/A).
3. **E6 Citation failure.** Defined as an answered response with either an incorrect citation or a missing required citation, following the held-out scorer's operational rule (`evaluation/score_held_out_final.py`, classify()). No separately stored `citation_required` field exists in the source records; the requirement is applied to every answered B/C question (all ten B questions answered, so denominator 10). For B: 2 incorrect citations (Q033, Q035) plus 5 missing required citations (Q036, Q037, Q040, Q041, Q042) = 7/10. Strict incorrect-citation rate: 2/5 among responses that produced a citation. The 7/10 and the observation that only Q033 and Q035 produced incorrect citations are both correct under their respective definitions.
4. **E1 and E7 interpretation.** E1 was never assigned. E7 (10/10 for A) includes Q035 and Q039, where the answer was scored correct; the label reflects that A has no eligible retrieval support, not answer incorrectness alone.
5. **E3 is an outcome-level classification, not an independently verified causal diagnosis.** The source annotation is `incorrect_effective_date`, but operationally it is assigned exactly when a question was answered and was not temporally valid: E3 = answered and not temporally valid. It is displayed as **answered but temporally invalid** because the records do not establish a specific incorrect commencement-date claim. Since all 30 pairs were answered, E3 counts equal 10 minus Table I temporal validity: A 8 = 10 - 2, B 7 = 10 - 3, C 6 = 10 - 4. The genuine date-nugget case is E17 in the supplementary E01-E24 set (Section 14), a distinct diagnostic result that is not conflated with primary E3. The source annotation label remains unchanged in the evaluation records.
6. **Definitions.** Assessed positive = category assigned in the annotation record. Assessed negative = a run and annotation record exist and the category is not assigned. NR = records cannot determine. N/A = category cannot apply. Sources: `scored_results.json` (`per_question`, `error_rows`) and `table2.csv`.

## 14. Supplementary Diagnostic Results (E01-E24)

These results are diagnostic and separate from Table II. They are not merged with Q033-Q042.

**Table III (supplementary).** Stage 3 error records per configuration (24 questions each). Source: `error_analysis.json` (35 entries).

| Configuration | Incorrect effective date (E17 date nugget) | Retrieval failure |
|---|---:|---:|
| A | 1/24 (E17) | 0/24 |
| B | 1/24 (E17) | 8/24 (E03, E04, E07, E09, E10, E13, E20, E21) |
| C-baseline | 1/24 (E17) | 2/24 (E16, E21) |
| C-structured | 1/24 (E17) | 10/24 (E02, E03, E04, E07, E09, E10, E12, E13, E16, E21) |
| C-full | 1/24 (E17) | 10/24 (same ten questions) |

**Note.** The E17 column is the Stage 3 source category `incorrect_effective_date` applied to the only date-nugget question. It is a genuine commencement-date diagnostic and is not the primary Table II E3; the two are never combined.

**Record reconciliation.** The 35 entries are 35 unique (question, configuration, category) records, not 35 questions: 5 incorrect-effective-date records (E17 in each of five configurations) and 30 retrieval-failure records (8 + 2 + 10 + 10). They cover 12 unique questions: E02, E03, E04, E07, E09, E10, E12, E13, E16, E17, E20 and E21. No duplicate records exist.

**E17 and date assessability.** E17 ("commencement") is the only question in E01-E24 with an applicable date nugget; the independent scorer reports 0/1 effective-date correctness. The other 23 questions were not date-assessable, which is not the same as having correct dates. Their date handling is unknown, and the 1/24 fraction counts E17 once per configuration rather than asserting 23 correct date answers.

**C configuration separation.** C-baseline, C-structured and C-full are reported as separate configurations. They are never averaged or combined into a single "System C" count. The difference in retrieval failure (2 vs 10 vs 10) shows that the retrieval configuration materially changes results and must remain visible.

**Stage 3 scorer audit (C-baseline).** Temporal validity 0/21, answer correctness 0/21, Recall@5 8/10, correct abstention 0/3, citation correctness 0/0 (no valid citations were produced). These values belong to the E01-E24 diagnostic and are not transferred to Q033-Q042.

## 15. Detailed Discussion

**Finding evidence is not finding the applicable version.** B retrieved relevant chunks for every question where gold evidence existed (7/7), but was temporally valid on only 3/10. Relevance and legal applicability are different properties: a chunk can discuss Article 174 and still be the wrong version for the reference date. C, which filters by legal interval and verification status, retrieved the gold chunk for all 10 and improved temporal validity to 4/10. The remaining C failures are generation-side, not retrieval-side.

**Applicable version is not a correct answer.** Even with the correct version retrieved, both B and C mostly failed to reproduce the gold legal text. C's answer correctness (4/10) equals its temporal validity: every temporally valid answer was also substantively correct, and no temporally invalid answer was correct. The generator, not the retriever, is the binding constraint on answer quality in this setup.

**Correct answer is not a correct citation.** B answered 3 questions correctly but had only 4 of 6 citations correct; two of its citations pointed to evidence that did not support the claim. C produced 23 citations, all correct, which shows that citation grounding can succeed at scale even when answer correctness is low. Citation correctness and answer correctness must be reported separately: a system can cite correctly while answering wrongly, and vice versa.

**Correct answer is not correct abstention.** The held-out set contains no abstention-required questions, so correct abstention is unavailable (denominator 0). The E01-E24 diagnostic contains three expected-abstention questions and recorded 0/3 before Fix 1. The abstention capability is therefore evaluated only on the diagnostic set, and only as an enforcement result (Section 16).

**Temporal metadata alone does not guarantee correctness.** C's eligibility filter guarantees that retrieved evidence is verified and legally applicable, yet C's answer correctness is 40%. Temporal filtering removes one class of error (wrong version) but leaves generation, citation and abstention errors untouched. This is the central measured lesson: metadata improves the evidence available, not the model's ability to use it.

**The E3 (answered but temporally invalid)/temporal-validity identity.** Table II's E3 counts are the complement of Table I's temporal validity by construction. They should be read as "answered but not temporally valid" rather than "the commencement date was misinterpreted". Presenting both without this explanation would double-count the same underlying assessment as two independent findings.

**No significance claims.** With n = 10 and overlapping Wilson intervals (for example, temporal validity B [10.8%, 60.3%] and C [16.8%, 68.7%]), the observed B-C difference of one question is compatible with chance. The paper reports counts and intervals, not p-values or superiority claims.

## 16. Failure Analysis

Stage 4 identified three confirmed causes, and they are kept separate:

- **CA - benchmark/gold-answer design constraint (confirmed, high confidence).** Gold nuggets are written against verified in-force version text. The eligibility filter correctly excludes pre-amendment, omitted and not-in-force versions, yet generated answers do not match the nugget patterns. This constrains what answer correctness can measure.
- **CB - answer-generation failure (confirmed, high confidence).** Even when retrieval succeeds (Recall@5 = 1.0 on 8 diagnostic questions), gemma3:4b at temperature 0 does not reproduce the gold patterns. The retrieved chunks contain the right text; the generation step loses or transforms it.
- **CC - abstention recognition/scoring failure (confirmed, medium confidence).** E22-E24 were intended abstentions. The generation summary records them as abstained, while the scorer recorded correct abstention 0/3. The scorer's recognition, not only the system's behaviour, was implicated.

Additional documented issues: **E** citation mapping and temporal attribution (0/0 evaluated citations in the diagnostic); **D** (suspected) schedule-entry and historical-date handling; and, for the held-out set, the temporal-design limitation that C cannot retrieve the original Article 174 version at post-1951 comparison dates (Q040-Q042), which the scorer labels E3 (source label `incorrect_effective_date`) rather than wrong-version retrieval. Gold circularity is also documented: expected versions derive from the same canonical records C retrieves from.

**Fix 1.** Fix 1 enforces `run_status = "abstained"`, `abstained = True` and `abstention_reason = "expected_abstain_no_eligible_evidence"` when the expected action is abstain and no gold version is eligible (verified, in force at the reference date). It is grounded in eligibility computation, not question IDs. All 8 static checks pass, and the enforcement yields 3/3 correct abstentions on E22-E24 with no changes to E01-E21 metrics. **This is a code-verified enforcement result, not an independently measured end-to-end system improvement:** the rewritten runner lacks output-writing logic, so full pipeline execution remains blocked. The 0/3 to 3/3 change must be reported as such.

## 17. Limitations and Threats to Validity

**Sample size and scope.** The primary comparison has 10 questions on one article (Article 174); the diagnostic has 24 questions. Intervals are wide and no significance is claimed. Results may not transfer to other articles, models, thresholds or corpus snapshots.

**Benchmark independence.** Q033-Q042 was authored after Stage 3 development and is prospective, but it is not blinded and not fully independent. Gold circularity is documented: expected versions and texts derive from the same canonical records System C retrieves from. E01-E24 is reused from Stage 3, not a new Stage 6 test.

**Corpus limitations.** The verified subset is not Constitution-wide: 291 articles have no amendment evidence, 88 of 106 in-scope Acts lack local official PDF text, only the First and Fourth Schedules have verified history records, and 7 of 36 canonical Article records are partially verified and excluded from retrieval. Candidate and inventory records (2,744 provisions, 1,040 events) are not legal history evidence. Commencement verification is incomplete.

**Annotation subjectivity.** Error categories are assigned by the held-out scorer and were audited by re-counting, but re-counting cannot independently confirm a subjective label. Each annotation is traced to its source record; independent legal adjudication is future work.

**Metric comparability.** Recall@5 denominators differ (7 vs 10); citation correctness is citation-level with different citation counts (6 vs 23); temporal validity and answer correctness coincide in this data and are not independent measurements.

**Fix 1.** Code-verified only; end-to-end execution blocked; the 3/3 abstention figure is an enforcement result on a reused benchmark.

**Model and setting.** One local model, one temperature/seed, no human legal review, no comparison against commercial or other open models.

## 18. Reproducibility and Implementation Details

**Environment.** Python; local Ollama server hosting gemma3:4b; FastEmbed encoder `all-MiniLM-L6-v2` [FastEmbed]; SQLite vector index. No network access during evaluation beyond the local model server; no external APIs.

**Determinism.** Temperature 0, seed 42, num_predict 512. Retrieval is deterministic for a fixed corpus snapshot and index.

**Data artifacts.** Held-out: `results/evaluation/held_out_final_evaluation/` (`scored_results.json`, `table2.csv`, `system_{a,b,c}_runs.jsonl`, `table1.csv`, `fairness_audit.json`, `generation_summary.json`, `REPORT.md`). Diagnostic: `results/evaluation/temporal_rag_stage3_final_2026-12-05/` (`benchmark.json`, `error_analysis.json`, `REPORT.md`). Failure investigation: `results/evaluation/temporal_rag_stage4_failure_investigation_2026-12-05/`. Research audit: `results/evaluation/temporal_rag_stage7_research_audit_2026-12-05/`.

**Table II reproduction.** `results/final_submission/scripts/build_table_ii_annotations.py` regenerates the 150-row annotation CSV from the source records; `results/final_submission/scripts/reproduce_table_ii.py` recomputes every count, denominator, NR/NA value, positive question-ID list, unique-question union and overlap statistic, validating 32 expected values (all pass, 0 failures).

**Benchmarks.** Q033-Q042 questions are stored in `benchmark/held_out_article174_questions.json` with a benchmark identifier and corpus provenance. E01-E24 is in the Stage 3 `benchmark.json`. D01-D24 is in the Stage 1 `benchmark.json`. The three sets are distinct; no combined benchmark exists.

**Claim classification.** Every claim in this paper is one of: measured result (Table I/II values), code-verified result (Fix 1), diagnostic observation (E01-E24 patterns), corpus inventory (2,744/1,040/506 etc.), verified legal-source fact (official edition, amendment Acts), limitation, or future work. The claim-to-evidence mapping is in `FINAL_CLAIM_TO_EVIDENCE_MAP.md`.

**Original documents.** The earlier manuscript, DOCX and PDF in `results/final_submission/` are preserved unchanged; they do not contain the latest results. This release is the current version.

## 19. Conclusion

This paper presented an amendment-aware temporal RAG pipeline for Indian constitutional legal QA with an evidence-eligibility filter, and evaluated it against a base model and a static RAG baseline on a held-out Article 174 benchmark. Temporal RAG achieved the best held-out values on temporal validity and answer correctness (4/10 each), citation correctness (23/23) and unsupported-claim rate (3/10), while static RAG reached 3/10, 4/6 and 6/10 respectively. Recall@5 was 100% for both, with different denominators. These are small-sample descriptive results, not evidence of statistical superiority.

The error audit showed that the four legal-QA capabilities - retrieving evidence, selecting the applicable version, generating a correct answer, and citing it - fail independently. Table II's non-exclusive categories, the E6 composition (7 = 2 incorrect + 5 missing), the E4 0/7 with three NR cases, and the E3 (answered but temporally invalid)/temporal-validity identity are reported to keep those distinctions visible rather than collapsing them into one accuracy number. The supplementary diagnostic added configuration-level failure evidence while keeping C-baseline, C-structured and C-full separate. Fix 1 addresses expected-action abstention enforcement and is code-verified only. The verified corpus is a limited subset of the Constitution, and the paper claims nothing beyond it.

## 20. References

### Primary legal sources

1. **Constitution of India.** Legislative Department, Ministry of Law and Justice, Government of India. Official consolidated edition, bounded to the snapshot "as on 1st May, 2026" (2024 edition with amendments).
2. **The Constitution (First Amendment) Act, 1951.** Parliament of India. Substituted Article 174 (section 8), effective 18 June 1951.
3. **The Constitution (Eighty-sixth Amendment) Act, 2002.** Parliament of India. Inserted Article 21A and substituted Article 45.

### Secondary research literature

4. Lewis, P., Perez, E., Piktus, A., et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. *Advances in Neural Information Processing Systems 33 (NeurIPS 2020)*. arXiv:2005.11401.
5. Karpukhin, V., Oguz, B., Min, S., et al. (2020). Dense Passage Retrieval for Open-Domain Question Answering. *Proceedings of EMNLP 2020*. arXiv:2004.04906.
6. Reimers, N., and Gurevych, I. (2019). Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. *Proceedings of EMNLP-IJCNLP 2019*. arXiv:1908.10084.
7. Gao, Y., Xiong, Y., Gao, X., et al. (2023). Retrieval-Augmented Generation for Large Language Models: A Survey. arXiv:2312.10997.
8. Guha, A., Nyarko, J., Ho, D. E., et al. (2023). LegalBench: A Collaboratively Built Benchmark for Measuring Legal Reasoning in Large Language Models. *NeurIPS 2023 Datasets and Benchmarks*. arXiv:2308.11462.
9. Allen, J. F. (1983). Maintaining Knowledge about Temporal Intervals. *Communications of the ACM*, 26(11), 832-843.
10. Fabbri, A. R., Kryscinski, W., McCann, B., et al. (2021). SummEval: Re-evaluating Summarization Evaluation. *Transactions of the Association for Computational Linguistics*, 9, 391-409.
11. Wilson, E. B. (1927). Probable Inference, the Law of Succession, and Statistical Inference. *Journal of the American Statistical Association*, 22(158), 209-212.
12. Robertson, S., and Zaragoza, H. (2009). The Probabilistic Relevance Framework: BM25 and Beyond. *Foundations and Trends in Information Retrieval*, 3(4), 333-389.
13. Gemma Team, Google DeepMind (2024). Gemma: Open Models Based on Gemini Research and Technology. arXiv:2403.08295.

### Software and data artifacts

14. Ollama. Local large language model runtime. https://ollama.com
15. FastEmbed (Qdrant). Embedding library used with `all-MiniLM-L6-v2`. https://github.com/qdrant/fastembed
16. Project data artifacts: `processed/full_corpus/temporal_corpus_stage2.json`; `results/evaluation/held_out_final_evaluation/`; `results/evaluation/temporal_rag_stage3_final_2026-12-05/`; `results/evaluation/temporal_rag_stage4_failure_investigation_2026-12-05/`; `results/evaluation/temporal_rag_stage7_research_audit_2026-12-05/`; `results/final_submission/`.

### References requiring author confirmation

- **LEXTREME (legal NLP benchmark):** the earlier draft attributed it to "Xue, N., et al. (2023), TACL". The known work is by Niklaus, J., et al. (2023), *Findings of EMNLP 2023*, arXiv:2301.13126. The entry is withheld from the reference list until the author confirms which work was intended.
- **Ross, A., et al. (2024), "Detecting Legal Hallucinations in LLM Output", AI and Law Symposium:** no verifiable bibliographic record was found. Withheld pending author confirmation.
- **Prior project paper (self-citation):** the earlier draft cited the project's own paper as "Shukla, S. and Singh, A. (2026)". The author list and year require confirmation before it can appear as a citation.

## Appendix A. Table II Reproduction Commands

```
python results/final_submission/scripts/build_table_ii_annotations.py
python results/final_submission/scripts/reproduce_table_ii.py
```

The second command validates 32 expected values and writes `TABLE_II_REPRO_OUTPUT.json`. Expected result: 0 failed checks.

## Appendix B. Claim-to-Evidence Summary

| Claim | Classification | Evidence |
|---|---|---|
| A/B/C temporal validity 2/10, 3/10, 4/10 | Measured result | `scored_results.json` table1 |
| C citation 23/23; B citation 4/6 | Measured result | `scored_results.json` table1 |
| B Recall@5 7/7; C 10/10 (different denominators) | Measured result | `scored_results.json` table1 |
| Table II counts | Measured result (audited) | `TABLE_II_ERROR_COUNTS.json`; reproduction script |
| E4 B 0/7 with 3 NR | Measured result with NR | retrieved vs gold chunk IDs |
| E6 B 7 = 2 + 5 | Measured result (definition-dependent) | `score_held_out_final.py`; per-question records |
| E01-E24 per-configuration counts | Diagnostic observation | `error_analysis.json` |
| Fix 1 0/3 to 3/3 | Code-verified result | `fix1_execution_validation.json` (8/8) |
| Corpus figures 2,744 / 1,040 / 36 / 88 | Corpus inventory | corpus package coverage note; Stage 7 audit |
| Verified subset not Constitution-wide | Limitation | corpus coverage audit |
