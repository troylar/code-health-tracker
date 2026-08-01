# Eval Requirements

> The kit's own rule: *a goal is measurable or it doesn't count.* Same applies to
> its prompts. `eval/` is the test suite; a prompt change without an eval change
> is an unverified claim.

## Any behavior change to a prompt requires

1. **An expectation update.** `eval/expectations/<prompt>.md` states what a
   correct run MUST produce, MUST NOT produce, and SHOULD produce. If the change
   alters output, the expectation changes in the same PR.
2. **A fixture that can exercise it.** If the change addresses a defect class the
   fixture can't express, plant it — with a **decoy** alongside if the new rule
   could misfire.
3. **A run recorded** in `eval/runs/` when the change is risky: model, date,
   pass/fail per assertion.

## Assertion style
Structural and factual, never verbatim. Assert that a file exists at the contract
path, that a section is present, that a planted defect was found, that a planted
decoy was NOT flagged, that a stated number re-runs to the same value. Never
assert on wording.

## The weighting that matters
**False positives fail harder than misses.** A tool that flags clean code gets
ignored, and being ignored is the only unrecoverable failure mode.
