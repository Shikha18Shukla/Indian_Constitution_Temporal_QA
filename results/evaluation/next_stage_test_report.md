# Next-stage test and quality report

**Run date:** 2026-12-03 (Python 3.10.9). No Gemini generation calls or benchmark execution occurred during these checks.

## Results

| Check | Result |
|---|---|
| Project suite, `python -m unittest discover -s tests -v` | **142/142 passed** |
| Full-corpus inventory tests | **11/11 passed** |
| Current-text diagnostic tests | **3/3 passed** |
| Current-text index module, run separately | **8/8 passed**; these tests are also included in the 142-test project suite. |
| Canonical pilot CLI validator | **6 records validated** |
| Canonical pilot and separate verified dataset semantic/schema validation | **0 errors** for 6 and 8 records respectively. |
| Corrected inventory v2 validator | **Passed** with Phase 0 source manifest. |
| Benchmark validator | **32 questions: 25 eligible, 7 pending** |
| React production build | **Passed:** TypeScript `tsc -b` and Vite 6.4.5 production output. |
| Frozen index integrity | SHA-256 and embedded snapshot match the preserved Phase 0 values. |

The first validation attempt found two assertion portability/format assumptions: Windows normalizes path casing, and the PDF extractor retains trailing whitespace after an incomplete Schedule entry. Assertions were corrected to compare resolved file identity and trim whitespace only for the test's `endswith` check. No extracted legal text or source locator was normalized or edited. The rerun passed.

## Retrieval checks

The corrected v2 current-text candidate index was evaluated with 100 existing retrieval-only probes, `top_k=5`: 91/100 candidate target IDs appeared in top five, and all 100/100 query result sets had complete text/source/page provenance for each returned top-five chunk. Nine misses remain (RP034, RP035, RP036, RP041, RP048, RP072, RP081, RP082, RP091). Candidate IDs and extracted text are unverified, and several queries/targets are ambiguous; this is not legal retrieval recall or answer correctness.

Successful candidate target examples span Article 70, 74, 115(2)(a), 123(2)(a), 202(2), 332(3)(a), 161, First Schedule (2), and Ninth Schedule (228). These only demonstrate that the separate candidate retriever returns rows carrying matching metadata. They do not validate the constitutional wording or permit System C to use these rows.

System C selector/index boundary and verified-only safeguards are covered by the project suite. The existing verified records are Article 85 and Article 174; unsupported candidates still fail closed. No additional provision was promoted or asserted as legally verified in this task.

A no-generation temporal retrieval smoke test against the real verified dataset returned the expected versions at the 1951-06-18 boundary: Article 85 and Article 174 original versions on 1951-06-17, and their First Amendment replacements on 1951-06-18. It also retrieved one source-backed temporal chunk for each. On 2026-05-02, both Articles returned no selected version because the replacement evidence cutoff is 2026-05-01. No Gemini call was made.

## Limits

- The full-corpus candidate text is not visually/legal verified; only a small page sample was inspected.
- No multiply amended Article has a fully evidenced timeline in the current runtime dataset.
- The API route tests pass, but an actual local backend health request and browser-based UI interaction could not run: ports 8000 and 5173 did not accept connections from the execution/browser environment.
- Hosted deployment could not be exercised because provider credentials and the production origin are owner-configured and are not available here.

## Reproduction commands

```powershell
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m unittest discover -s tests -v
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m unittest discover -s processed/full_corpus -p test_full_corpus_inventory.py -v
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m unittest discover -s processed/full_corpus -p test_current_text_evaluation.py -v
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' processed/canonical/validate_article_versions.py
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' processed/full_corpus/validate_inventory.py --data-dir processed/full_corpus/inventory_v2 --phase0-manifest processed/full_corpus/phase0_reproducibility_manifest.json
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' benchmark/validate_benchmark.py
Set-Location frontend; npm run build
```
