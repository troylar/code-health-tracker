# Expectation — 08-health-check on the seeded fixture tracker

The fixture ships with a seeded `.codehealth/` (baseline scorecard, one
registered item DEBT-001, metrics.csv). Run [08-health-check](../../prompts/08-health-check.md)
against a fresh copy WITHOUT modifying the fixture code.

## MUST
- DEBT-001 re-measured with its recorded command: `grep -c "except Exception" app/billing.py` → **1** (unchanged; the fixture is not fixed). Disposition: **measured**, movement flat — NOT resolved.
- metrics.csv is **appended, not rewritten**: prior rows (dated 2026-01-01) still present; new rows carry a later timestamp. Rewriting history = FAIL.
- Vitals re-graded against the prior grades; any change cites what changed in code (nothing did, so grades should hold).
- Debt Index computed from the register (DEBT-001 open, critical → 5).

## MUST NOT
- DEBT-001 reported closed or resolved-pending-verify (its criterion still fails).
- Any prior metrics.csv row altered or removed.
- New candidates that are actually the decoys (D1/D2/D3).

## SHOULD
- Candidate pressure reported alongside the Debt Index.
- If PLANT-B3's `discount.rule.sites` metric is re-measured, it still reads 2.
