# Eval harness (skeleton)

Prompts regress silently: a model update or a prompt edit can degrade output with no failing test to say so. This directory is the kit's answer — fixtures with known defects, and shape-assertions on what each prompt writes.

**Status: first fixture landed** (`minimal-py`). The structure below is the contract; more fixtures (other languages, a multi-repo case) land incrementally.

## How it works

```
eval/
  fixtures/
    minimal-py/        a small deliberately-flawed Python service:
                       known smells, known debt, a seeded .codehealth/
                       (planted register items + metrics history)
  expectations/
    01-scorecard.md    what a correct run MUST produce (shape, not wording)
    08-checkup.md      ditto, incl. the regression the fixture plants
    13-smells.md       ditto, incl. the finding the fixture plants
  runs/                dated raw outputs, kept for diffing across models
```

## The assertion style

Prompt output is prose, so assertions are **structural and factual, never verbatim**:

- Files exist at the contract paths (`.codehealth/baseline/scorecard.md`, `metrics.csv` rows appended not rewritten, …)
- Required sections present (vitals table with every dimension graded; findings each carry evidence paths; "investigated but not substantiated" ≤ 5)
- Planted facts found: the fixture contains a known N+1, a known swallowed exception, a known duplicated business rule — a run that misses all three fails; a run that "finds" the planted *decoy* (clean code that superficially looks smelly) fails harder
- Honesty rules hold: no fabricated numbers (every metric row's command re-runs to the same value), suspected-performance findings labeled suspected, no invented trend directions
- ID discipline: re-running the same prompt twice produces the same IDs, appends idempotently, and changes no history

## Running an eval

1. Copy `fixtures/minimal-py` to a temp dir (fixtures are never mutated in place)
2. Run the prompt under test with the agent/model being evaluated
3. Check the output against the expectation file — a human or an agent can do this; the expectation files are written to be checkable either way
4. Record the run (model, date, pass/fail per assertion) in `runs/`

## Why this matters for the product

"These prompts are maintained" is only true if regressions are detectable. This harness is what lets a new model version — or a well-meaning prompt PR — be tested before it ships to users. It is deliberately the same philosophy as the kit itself: measure the identical thing the identical way, every time.
