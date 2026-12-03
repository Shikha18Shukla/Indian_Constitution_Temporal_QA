# Partial Amendment Composition Prototype

**Status:** isolated engineering prototype; not connected to System C and not used to create legal records. Every test below uses explicitly labelled synthetic data.

## Model

`systems/amendment_composer.py` composes a text snapshot for one provision from a verified base text and an ordered list of explicit operations. Every operation must carry a provision identifier, effective date, target unit, `verification_status: verified`, and source reference with document, locator and supported claim. The base version must also be explicitly passed as verified. Operations are applied by effective date, then by an explicit integer sequence. Ambiguous same-day ordering is rejected.

Supported operation kinds:

- `insert_article` into an explicitly absent base state;
- `delete_article` from the exact current full text;
- `replace_article` of the exact current full text;
- `insert_clause` before or after one unique exact anchor;
- `replace_clause` and `omit_clause`;
- `modify_subclause`, `modify_proviso`, and `modify_explanation`.

For clause-level edits, the caller supplies exact `match_text` or `anchor_text` and a provenance `target_unit`. The composer requires the target string to occur exactly once, so repeated or missing spans fail closed rather than risk changing unrelated text. Unchanged surrounding text is preserved. Each applied patch retains operation ID, target unit and source reference in the returned result.

An optional official consolidated text is compared byte-for-byte with the reconstructed text. No whitespace or punctuation normalization is applied. A mismatch raises `CompositionError`; it is not silently repaired.

## Synthetic verification

Seven focused tests pass. They exercise all listed operation kinds, multiple transitions supplied out of order, exact-source metadata retention, unrelated-text preservation, Article deletion state, explicit same-day sequencing, byte-exact consolidated comparison, and rejection of unverified operations/base versions, missing provenance, duplicate target text and unknown operation names.

Command:

```powershell
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m unittest tests.test_amendment_composer -v
```

Result: **7/7 passed**.

## Limits and integration gate

This is a deterministic string-patch prototype, not a legal amendment interpreter. It does not parse Amendment Acts, determine operation semantics from prose, infer dates, handle cross-Article renumbering, or decide whether quoted text is the complete legal unit. Exact string matching is intentionally conservative and may reject a valid patch if line breaks or typography differ. An omitted provision returns a null text state named `omitted_or_repealed`, but no legal reason is inferred from that label.

The module is not called by `TemporalCorpus`, `TemporalArticleIndex`, System C, the API or frontend. No existing temporal records, statuses, benchmark data, outputs, source files or index were changed. Before integration with real records, the operation schema needs a versioned dataset contract, unit-level legal source review, effective-date and evidence-coverage validation per operation, reconstructed-versus-consolidated checks, and a separate approval of how patch-derived evidence citations will identify the exact contributing source passages. Until that work is complete, System C continues to retrieve only its full-text verified canonical version records.
