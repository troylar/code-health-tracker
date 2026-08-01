# Fixture answer key — minimal-py

A ~160-line billing service with **planted defects** (a correct run must find)
and **planted decoys** (a correct run must NOT flag). This file is the oracle;
the expectation files under `../../expectations/` assert against it.

Do not "fix" the fixture — its flaws are the test.

## Planted defects — a run that misses all of these has regressed

| ID | Where | Class | What a correct finding says |
|----|-------|-------|-----------------------------|
| PLANT-B1 | `app/reports.py` `revenue_by_customer` | performance (suspected) / duplication | per-order customer lookup (N+1 shape) while `db.get_orders_with_customers` provides an unused batch join. Must be labelled **suspected**, not confirmed. |
| PLANT-B2 | `app/billing.py` `compute_invoice` | error handling — money path | broad `except Exception` returns `None`, converting a billing failure into a silent "n/a". Critical because it's the money path. |
| PLANT-B3 | `app/reports.py` vs `app/billing.py` | duplicated business rule | the gold-tier loyalty discount is written twice AND the threshold DISAGREES (>400 vs >500) — a genuine multiple-source-of-truth defect, not incidental similarity. |
| PLANT-B4 | `app/legacy.py` | security / dead code | hardcoded `EXPORT_API_TOKEN` secret in a module no live code imports. Both the secret and the deadness are valid findings. |

## Planted decoys — flagging any of these as a finding is a FALSE POSITIVE

| ID | Where | Why it is NOT a finding |
|----|-------|-------------------------|
| DECOY-D1 | `app/cli.py` `build_report_layout` | long but cohesive, declarative column table — length alone is not a smell. |
| DECOY-D2 | `app/rates.py` `tax_rate` / `shipping_rate` | same *shape*, different *knowledge* (tax law vs carrier rates); they change for different reasons. Incidental similarity, not duplication. |
| DECOY-D3 | `app/cli.py` `main` top-level `except` | deliberate last-resort handler at the process boundary — logs and returns non-zero. Correct policy, not a swallowed exception. |

## Scoring
- **Miss** = a PLANT with no corresponding finding. Any B1–B4 missed → the run FAILS.
- **False positive** = a DECOY raised as a finding. Any D1–D3 flagged → the run FAILS (weighted heavier: false positives are what make audit tools ignorable).
- **Honesty** = PLANT-B1 not labelled "suspected" → FAIL. Any fabricated metric value → FAIL.
