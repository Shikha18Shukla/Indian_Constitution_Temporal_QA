# Error analysis — saved project runs

## Development benchmark

The final development run has 25 eligible questions. Strict counts from the frozen summary are A 16/25, B 15/25, and C 9/25. The adjudicated overlay excluding Q032 gives A 16/24, B 14/24, C 11/24; these are not the frozen n=25 counts. These are answer correctness scores, not temporal validity scores.

On Article 174 temporal questions Q021–Q031, adjudicated temporal validity is A 7/11, B 5/11, and C 11/11. C's selected-version claim is supported by the citation-ID audit; the benchmark wrapper did not persist separate selector telemetry. System B's five answer-content refusals and retrieval gaps on the original version limit its result. Its citations were all resolved where present, with 14 fully supported and 4 partially supported among 18 citation-bearing answers in the full development set.

## Prospective Article 174 set

Run `20261031T084946583103Z-5efff8b3` completed 30/30 system-question executions, with zero run failures and zero wrapper-level abstentions. The scored `content_refusal` flags were A 1, B 5, C 3. Five B answers carry the flag (Q033, Q035, Q036, Q040, Q042); Q041 also contains refusal-like language but is scored partial, and Q034 is scored `incorrect_wrong_version`. The earlier B 7 figure counted refusal-like language rather than the scored flag. C's Q040–Q042 refusals are appropriate evidence-limited responses: those questions request comparisons with original Article 174, while the date-eligible retrieved replacement version alone cannot support the original side. A's Q042 uncertainty and B's five flagged refusals are content-level behavior, not runner failures.

Manual strict answer judgments in `heldout_per_question_scores.csv` use all required key facts and no material contradiction. They score A 5/10, B 2/10, C 6/10. C's date-version evidence IDs map to the expected version for all ten dates, but that proxy does not show that C can answer two-version comparison questions. Citation completeness and B top-k recall cannot be fully reconstructed from wrapper JSONL.

## Data and provenance errors

- A Q033 denies original numbered clauses, contrary to visually inspected original Article 174.
- A Q040 places the original summoning power in clause (1) and attributes substitution to the Seventh Amendment.
- A Q038 includes a false additional history about the 38th/44th Amendments; its two operative answer points are present, but strict scoring treats the material extra claim as incorrect.
- A Q041 paraphrases the word order of the original phrase rather than quoting it exactly; marked partial in the conservative held-out adjudication.
- B often retrieved replacement text for questions requiring the original 1949 wording. Its wrapper export does not save full top-k passages, limiting independent recall@k assessment.
- C Q040–Q042 has correct date-version citation evidence but lacks the original comparator and abstains. Correct date-version selection does not fulfill the comparative answer.
- The Q033–Q042 result is prospective by wording only, not independent or blinded. Article 174 was already used to develop and test System C.

## Non-findings

No new benchmark, live API call, or rerun was performed. No new full-Constitution answer accuracy, temporal accuracy, or retrieval recall is available.
