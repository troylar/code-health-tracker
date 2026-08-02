# Running an assessment

The kit does two separable things. **Assessment** is a one-shot read of a codebase that produces reports. **Tracking** is the recurring loop — a register of committed items, measurements re-run over time, a trend.

Assessment works standalone and needs nothing from tracking. If you want a serious read of a codebase today and aren't ready to commit to a monthly cadence, run only this half.

## What to run

| Order | Prompt | Produces | Rough time* |
|---|---|---|---|
| 1 | [PRE-context](prompts/PRE-context.md) | `CONTEXT.md` — the business stakes, roadmap, compliance scope, and tooling limits the code can't tell you | ~10 min, mostly you answering |
| 2 | [00-system-profile](prompts/00-system-profile.md) | `PROFILE.md` — what the system is, entry points, critical paths, churn | ~15 min |
| 3 | [01-health-scorecard](prompts/01-health-scorecard.md) | `baseline/scorecard.md` — vitals graded A–F, plus ranked findings with file-level evidence | ~30 min |
| 4 | [03](prompts/03-observability-review.md) / [04](prompts/04-performance-review.md) / [05](prompts/05-security-review.md) | Deep screenings — run only where a vital graded D or worse | ~20 min each |
| 5 | [06-change-guide](prompts/06-change-guide.md) | `CHANGE-GUIDE.md` — the non-obvious constraints someone needs before changing this code | ~20 min |
| 6 | [12-render-html](prompts/12-render-html.md) — use **`Output: scorecard`** | Self-contained HTML of the scorecard. `Output: all` also renders dashboard/checkup/brief, whose inputs the tracking prompts create — skip those here | ~10 min |

\* Single repo of moderate size. A large or multi-repo system takes materially longer and may
not fit one context window — the prompts are instructed to report scope and context limits
rather than claim a complete read they didn't do. Treat these as floors, not targets: a
scorecard produced in half the time has read half the code.

Steps 1–3 are the core. Everything after is optional and driven by what step 3 finds.

## What to skip, and why

`07` (register), `08` (checkup), `09` (remediation), `10` (metrics), `11` (trend), `13` (smells) are the tracking half. They're skippable with no loss to the assessment — and worth skipping for now: measurement-command integrity is still being hardened ([#23](../../issues/23), [#29](../../issues/29)), and a criterion registered with a command that fails open reports a confident number that means nothing.

Assessment prompts don't **register or re-run recurring criteria**, so the trend-integrity
defect doesn't reach them. They are not command-free: `00` and `01` run `git log` to read churn
and committer counts. Both now verify the history is complete first — a shallow clone reports
one committer and partial churn, which would otherwise produce a false knowledge-concentration
finding and let missing history quietly deprioritise code.

## Keeping output out of the assessed repo

Every prompt opens with `TRACKER_DIR`. Point it anywhere:

```
TRACKER_DIR: ../assessments/payments-api/
```

Use this when committing generated assessments into the source tree isn't appropriate — a repo you don't own, a client codebase, or an environment where AI-generated findings about the code shouldn't be in version control. The tracker writes nowhere else.

**Set it on every prompt in the run.** Each prompt is pasted standalone and defaults to `.codehealth/` inside the assessed repo, so omitting it once writes there — silently, which is exactly what an external root exists to prevent. Downstream prompts now stop and ask when they find no profile or context where they expect one, but that guard only catches the case where you set it earlier and dropped it later.

## What the external-tracker guard does and doesn't cover

`PRE-context` will not write anything until you explicitly answer whether the tracker may write
inside the assessed repository. Silence or ambiguity is treated as **no**. It resolves both roots
to canonical physical paths before comparing, so a symlink that looks external but points into
the repository is rejected. Downstream prompts validate the manifest and stop rather than
creating a tracker of their own.

Not yet hardened, and worth knowing before a first run:

- **Repository identity uses the git remote**, which is ambiguous when a repo has several
  remotes, and identical for two different checkouts of the same remote. If you assess two
  clones of one repository, use distinct tracker directories and check you passed the right one.
- **Sharing one tracker directory across repositories** is detected only via the manifest. Keep
  one tracker per assessed repo.

Both matter for multi-client or multi-checkout use. For a single operator assessing one repo at
a time with a dedicated tracker directory, the guard holds.

## Getting a good read rather than a generic one

**Fill in `PRE-context` properly.** It's the highest-leverage ten minutes in the process. It's what tunes "is this debt worth fixing" to your actual roadmap rather than a generic bar, and it's where you record what tooling exists — which stops later prompts from proposing commands that can't run in your environment.

The question that matters most: **is there already a standing allocation for debt work?** If half your capacity is committed to hardening, the ranking question stops being "does this beat a feature" and becomes "does this earn capacity we already promised." Those produce different top-fives.

**Expect the scorecard to use the whole grade scale.** If everything comes back C or below, that's usually scale compression rather than an honest read — a working production system almost always does something well, and naming it tells later readings what must not regress.

**Suggested metrics are unverified.** `01` proposes numbers worth tracking, but it hasn't executed any of them. Run one before you trust it.

## What this is not

Not a linter, not a security scan, not a substitute for either. It reads like a senior engineer would and reports what would compete with roadmap work — architecture, correctness risk, observability gaps, test coverage on the paths that matter. Every finding cites specific files or paths as evidence — no evidence, no finding. Vitals are graded judgments and carry a one-line justification rather than a citation.

It also deliberately excludes anything about people. Findings describe code. These artifacts end up where the authors read them.
