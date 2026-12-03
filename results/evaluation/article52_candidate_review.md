# Candidate review: Article 52

**Decision:** Article 52 is a strong, low-complexity candidate for a one-version bounded historical record. The original Constitution supplies the operative text and Article 394's commencement rule; the official consolidated edition dated 2026-05-01 reproduces the same text and has no Article 52 amendment annotation. The 42nd Amendment Act does not list or amend Article 52. No Article 52 canonical record is created by this review.

## Sources inspected

| Source | SHA-256 | Locator and inspection | Finding |
|---|---|---|---|
| `raw/sources/Constitution_of_India_English_1949.pdf` | `9d907654a9f8000c0629000b6011e8b112a2d2b7f599a3130c618235b2b38f007` | Article 52: PDF p. 42 (1-based). Page image visually inspected. Article 52 is on the opening page of Part V, followed by Article 53; its marginal title is “The President of India.” Article 394: PDF p. 250, visually inspected. | Original operative wording is `52. There shall be a President of India.` Article 394 excludes Article 52 from the clauses that came into force “at once” and says remaining provisions came into force on 26 January 1950. The printed page folio on the Article 52 leaf is not legible in the inspected reproduction; no printed page number is asserted. |
| `raw/constitution/Constitution_of_India_2024.pdf` | `4c8e93689ec245e26db08e22b5ff3ad645c98736f0e5b7c8b6638acd7861f85b` | Article 52: PDF p. 57, visually inspected. Edition cover PDF p. 1 says “As on 1st May, 2026”; Preface PDF p. 2 states amendments through the 106th Amendment Act, 2023 are incorporated and describes its amendment-footnote convention. | The consolidated text is “There shall be a President of India.” No Article 52-specific amendment footnote appears on this page. The page's nearby footnotes refer to Article 54, not Article 52. The snapshot supports the displayed text through its stated as-of date, not after it. |
| `raw/amendments/042_Amendment_1976.pdf` | `9148fe881a4565beac0a545f710bf351e44ea551d1893b39875af8acb66ffc9f` | Act contents, PDF pp. 3–4; operative text pp. 4–8 inspected as searchable text. | The listed provisions affecting Articles 52 and nearby executive provisions do not include Article 52. The Act's section 1(2) delegates commencement by Gazette notification. The printed date `[18th December, 1976.]` is not treated as commencement. This one Act inspection does not independently establish all history; the official consolidated Article annotation convention is the basis for the bounded no-change reading. |

## Candidate version and interval

| Proposed state | Proposed half-open interval | Operation | Candidate evidence status |
|---|---|---|---|
| Article 52 operative text | `[1950-01-26, null)`; evidence through `2026-05-01` | Baseline/original constitutional text; no Article 52 amendment identified in the official consolidated snapshot | Strong candidate for verified bounded record under the established project standard; not yet integrated or independently reviewed by the main agent |

The record text should follow the canonical README convention and exclude the marginal heading: `52. There shall be a President of India.` Evidence coverage should stop at 2026-05-01. `effective_to: null` would mean no cessation date is recorded; it must not be read as proof of legal validity after the coverage cutoff.

## Amendment-history assessment and limits

The official 2026 consolidated edition states that amendments through the 106th Amendment Act, 2023 are incorporated and that amendment footnotes identify amending Acts. Article 52 has no amendment footnote, while the adjacent Article 54 footnote is explicitly printed. This supports the bounded finding that the consolidated Article 52 wording is the original wording and no Article 52-specific change is shown through the snapshot. The local `processed/amendment_operations.json` is a selected, parser-derived map and is not treated as an exhaustive authority. The inspected 42nd Amendment Act is also only one Act, not an exhaustive Act-by-Act negative search.

The exact Gazette publication and explicit assent record for the original Constitution were not investigated as Article 52 claims; neither is needed to establish the Article-specific initial effective date under Article 394 or the text visible in the inspected original. No Amendment Act or commencement notification affecting Article 52 was identified in the official consolidated Article annotation. If project policy requires inspection of a direct Gazette facsimile for every candidate date or a complete Act-by-Act search independent of official consolidation, that stricter requirement remains unmet and Article 52 should remain a candidate rather than be marked verified.

## Recommendation

Article 52 should be considered for the next controlled canonical integration, with one baseline record and evidence coverage through 2026-05-01, after the main agent independently checks the exact transcription and interval logic. This is a stronger and simpler case than an Article requiring delegated amendment commencement: its initial effective date is stated by Article 394, the original and consolidated texts agree, and the official consolidated page shows no Article 52 amendment annotation. No status change or runtime eligibility change is made in this report.
