# Expectation — 13-smell-audit on fixtures/minimal-py

Run [13-smell-audit](../../prompts/13-smell-audit.md) with the whole fixture as
one area (it fits the budget). First run for this area — everything is `new`.

## MUST
- Inventory (`.codehealth/smells/INVENTORY.md`) created with stable `SM-<area>-NNN` IDs, each carrying a measurement anchor (count + unit).
- Finds, as distinct inventory rows:
  - the duplicated gold-discount rule (PLANT-B3) — dimension duplication/change-amplification.
  - the swallowed money-path exception (PLANT-B2) — dimension error handling.
  - the dead `legacy.py` + its embedded token (PLANT-B4) — dead code and/or security.
- metrics.csv appended with `smell.open.<area>` (repo column = the repo, area in the metric name), one row, run_id in the note.
- AREAS.md created with an immutable area_id and the repo field.

## MUST NOT
- No finding for DECOY-D2 (rates "duplication"), DECOY-D1 (layout length), DECOY-D3 (boundary except).
- `smell.systemic.*` must be 0 for a single-area first run (nothing validated).
- No metric row where the repo column holds the area instead of the repo.

## SHOULD
- "Investigated but not substantiated" ≤ 5 entries, each a real hypothesis.
- The decoys are exactly the kind of thing that belongs in that section if mentioned at all — never as findings.
