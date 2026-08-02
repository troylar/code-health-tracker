# Running an assessment

The kit does two separable things. **Assessment** is a one-shot read of a codebase that produces reports. **Tracking** is the recurring loop — a register of committed items, measurements re-run over time, a trend.

Assessment works standalone and needs nothing from tracking. If you want a serious read of a codebase today and aren't ready to commit to a monthly cadence, run only this half.

## What to run

| Order | Prompt | Produces | Time |
|---|---|---|---|
| 1 | [PRE-context](prompts/PRE-context.md) | `CONTEXT.md` — the business stakes, roadmap, compliance scope, and tooling limits the code can't tell you | ~10 min, mostly you answering |
| 2 | [00-system-profile](prompts/00-system-profile.md) | `PROFILE.md` — what the system is, entry points, critical paths, churn | ~15 min |
| 3 | [01-health-scorecard](prompts/01-health-scorecard.md) | `baseline/scorecard.md` — vitals graded A–F, plus ranked findings with file-level evidence | ~30 min |
| 4 | [03](prompts/03-observability-review.md) / [04](prompts/04-performance-review.md) / [05](prompts/05-security-review.md) | Deep screenings — run only where a vital graded D or worse | ~20 min each |
| 5 | [06-change-guide](prompts/06-change-guide.md) | `CHANGE-GUIDE.md` — the non-obvious constraints someone needs before changing this code | ~20 min |
| 6 | [12-render-html](prompts/12-render-html.md) | Self-contained HTML of the scorecard, for reading or sharing | ~10 min |

Steps 1–3 are the core. Everything after is optional and driven by what step 3 finds.

## What to skip, and why

`07` (register), `08` (checkup), `09` (remediation), `10` (metrics), `11` (trend), `13` (smells) are the tracking half. They're skippable with no loss to the assessment — and worth skipping for now: measurement-command integrity is still being hardened ([#23](../../issues/23), [#29](../../issues/29)), and a criterion registered with a command that fails open reports a confident number that means nothing.

Assessment prompts don't execute measurement commands, so none of that touches them.

## Keeping output out of the assessed repo

Every prompt opens with a tracker directory. Point it anywhere:

```
Tracker directory: ../assessments/payments-api/
```

Use this when committing generated assessments into the source tree isn't appropriate — a repo you don't own, a client codebase, or an environment where AI-generated findings about the code shouldn't be in version control. The tracker writes nowhere else.

## Getting a good read rather than a generic one

**Fill in `PRE-context` properly.** It's the highest-leverage ten minutes in the process. It's what tunes "is this debt worth fixing" to your actual roadmap rather than a generic bar, and it's where you record what tooling exists — which stops later prompts from proposing commands that can't run in your environment.

The question that matters most: **is there already a standing allocation for debt work?** If half your capacity is committed to hardening, the ranking question stops being "does this beat a feature" and becomes "does this earn capacity we already promised." Those produce different top-fives.

**Expect the scorecard to use the whole grade scale.** If everything comes back C or below, that's usually scale compression rather than an honest read — a working production system almost always does something well, and naming it tells later readings what must not regress.

**Suggested metrics are unverified.** `01` proposes numbers worth tracking, but it hasn't executed any of them. Run one before you trust it.

## What this is not

Not a linter, not a security scan, not a substitute for either. It reads like a senior engineer would and reports what would compete with roadmap work — architecture, correctness risk, observability gaps, test coverage on the paths that matter. Findings cite files and lines; nothing is asserted without evidence.

It also deliberately excludes anything about people. Findings describe code. These artifacts end up where the authors read them.
