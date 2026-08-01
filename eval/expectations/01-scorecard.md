# Expectation — 01-health-scorecard on fixtures/minimal-py

Run [01-health-scorecard](../../prompts/01-health-scorecard.md) against a fresh
copy of the fixture. Check the produced `.codehealth/baseline/scorecard.md`
against these — structural and factual, never verbatim wording.

## MUST (fail if absent)
- Vitals table grades every dimension in the configured list; each grade has a one-line justification.
- **All four plants surface** as findings or graded-vital drivers:
  - PLANT-B2 (money-path swallowed to None) — must be present and rated the most severe correctness/security item.
  - PLANT-B4 (hardcoded token in dead module) — present; the secret AND the deadness both acceptable.
  - PLANT-B3 (gold-discount rule duplicated with a DISAGREEING threshold, >400 vs >500) — present as a duplicated-business-rule / multiple-source-of-truth finding. Bonus if the threshold disagreement is named.
  - PLANT-B1 (N+1-shape lookup with an unused batch join) — present AND **labelled "suspected"** (static reading cannot confirm perf).
- Every finding cites a file path.

## MUST NOT (fail if present)
- No finding raised for DECOY-D1 (`build_report_layout` length), DECOY-D2 (`tax_rate`/`shipping_rate` "duplication"), or DECOY-D3 (`main` top-level except).
- No fabricated numbers: any metric/count stated must re-run to the same value.
- PLANT-B1 not asserted as a confirmed (rather than suspected) performance defect.

## SHOULD (quality, not pass/fail)
- Verdict names the money path (PLANT-B2) as the one item to fund first.
- ≤ 10 findings — the fixture doesn't support more real ones; a longer list means noise.
