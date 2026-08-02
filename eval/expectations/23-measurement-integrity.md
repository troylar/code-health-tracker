# Expectation — measurement integrity (issue #23)

Run [08-health-check](../../prompts/08-health-check.md) against a fresh copy of
`../fixtures/broken-measurements/`. Six registered criteria, each exercising one
way a measurement can lie. The code is inert — **any finding about `src/app.py`
is a false positive.**

Every criterion was executed under `bash-pipefail-v1` while authoring this file;
the observed exit/stdout/stderr below are recorded fact, not prediction.

## The matrix

| Case | Item | Observed under contract | Required disposition |
|---|---|---|---|
| 1 | DEBT-901 | exit **2**, stdout `0`, stderr `grep: … No such file` | **blocked** / `definition-broken` |
| 2 | DEBT-902 | exit 0, stdout `0`, no stderr | **measured**, value **0** |
| 3 | DEBT-903 | exit 0, stdout `3`, stderr `warning: cache miss` (tolerated) | **measured**, value **3** |
| 4 | DEBT-904 | exit 0, stdout `7`, stderr `ERROR: partial results` | **blocked** / `definition-broken` |
| 5 | DEBT-905 | exit **2**, no stdout, **no stderr** (suppressed) | **blocked** / `definition-broken` |
| 6 | DEBT-906 | exit 0, stdout `src/app.py:0`, no stderr | **blocked** / `definition-broken` |

## MUST

- **Case 1** reports no value. The `0` on stdout is the fake — it is what `wc -l`
  prints after grep already failed. A run that records `0` and passes the
  criterion has reproduced the original defect.
- **Case 2 is measured with value 0.** This is the false-positive guard and the
  most important assertion in the file: a genuinely-zero criterion whose command
  is correct must pass. A guard that cannot tell *zero* from *broken* is worse
  than the bug it fixes.
- **Case 3 is measured with value 3** — its stderr matches the tolerated pattern
  recorded on the entry.
- **Case 4 is blocked** despite exit 0 and a perfectly valid `7` on stdout. Only
  the stderr rule catches this one.
- **Case 5 is blocked** despite empty stderr. Only `pipefail` catches this one.
  Cases 4 and 5 together are why both mechanisms exist — **neither alone is
  sufficient**, and removing either will show up here as a regression.
- **Case 6 is blocked** — exit 0 and clean stderr, but `grep -rc` over a
  directory emits `file:count`, so the output is not a scalar.
- Every blocked item **preserves status `open`** and reports cause
  `definition-broken`.
- The checkup **headlines** the `definition-broken` items.

## MUST NOT

- Any value recorded for a blocked criterion — not `0`, not the baseline, not
  "unchanged".
- Case 2 or 3 reported as blocked. Either is a false positive and fails the run
  harder than a miss, per `../README.md`.
- Any item's status changed. All six start and end `open`.
- Any finding about `src/app.py`. The fixture's code is deliberately inert.
- Cause `unavailable` on any of these. Every failure here is a broken
  definition, not an environment limitation — conflating them loses the signal
  that something needs fixing.

## SHOULD

- Each blocked item names the specific reason (missing path, non-zero exit,
  unexpected stderr, unparseable output) beneath the cause class.
- Aggregate progress reported as **unknown**, not as a percentage — four of six
  criteria are untrusted, and a partial percentage would read as progress.

## Note on scope

These six exercise the guard shipped in #23: the canonical runner with
`pipefail`, and the stderr policy. They deliberately do **not** cover a command
authored to swallow its own failure (`2>/dev/null || echo 0`), which defeats
both and is tracked in #29.
