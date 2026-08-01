# Roadmap

Where the kit stands after v0.1.0, and what to build next — ordered by **what makes it true**, not what makes it bigger.

## Current state, honestly

14 prompts, a defensible data model, a real-repo case study, one eval fixture. What's actually been *exercised against real code* is narrower:

| Exercised | Never run |
|---|---|
| PRE-context, 00-profile, 01-scorecard, 07-register, 12-render, 13-smells | 02-portfolio, 03-observability, 04-performance, 05-security, 06-change-guide, **08-checkup**, 09-remediation, 10-define-metric, 11-trend |

**6 of 14.** And the most important omission is 08.

### The central gap: no trend has ever existed

The kit's whole thesis is *"an audit is a point in time; a tracker shows movement."* Every artifact that expresses movement is unbuilt:

- No checkup has ever run → no second reading anywhere
- `TREND.md` has never been produced
- The dashboard's trend arrows, sparklines, and Debt-Index chart have only ever rendered empty states
- The smell heat map has never rendered with data (1 area audited of 7)
- Regression detection — "a closed item that fails again reopens loudly" — has never fired
- The soak rule has never completed a cycle (devsync's DEBT-001 is mid-soak right now)

Everything in Phase 1 exists to fix that. Until it's done, the kit is a very good *audit* tool making claims about tracking.

---

## Phase 1 — Prove the loop closes

Nothing else matters as much. All of it runs against devsync, which is already seeded.

1. **Run 08-checkup on devsync.** Re-measures DEBT-001 (fix landed, criteria pass → should move `resolved-pending-verify` → `closed`), re-measures DEBT-002 (unchanged), re-grades vitals against baseline anchors, appends metrics, computes Debt Index delta.
2. **Re-render.** First dashboard with real movement: trend arrows with two data points, a Debt Index delta, a closed item.
3. **Run 11-trend-report.** First `TREND.md` in existence.
4. **Deliberately regress something**, then checkup again — the only way to prove the reopen-loudly path works. Do it on the fixture, not devsync.
5. **Audit 2–3 more devsync areas + the rollup** → first heat map with data, first `THEMES.md`, first `suspected_cross_area` → validated transition.

**Done when:** devsync has two full readings, a trend report, a rendered dashboard showing movement, and one item that closed and one that reopened.

## Phase 2 — Exercise the unrun half

Eight prompts have never touched real code. Based on 12 and 13, expect real defects in each.

6. **03/04/05 screening reviews** — devsync graded C on security, so 05 is the natural first run; each writes to `baseline/`.
7. **06-change-guide** — devsync's scorecard already produced three handle-with-care constraints; this is the prompt that expands them.
8. **09-remediation-brief** — turn DEBT-002 (the `.instructionkit` migration, with its careful read-alias requirement) into a sprint plan.
9. **10-define-metric** — register the four metrics devsync's scorecard *suggested* but nobody registered.
10. **02-portfolio-synthesis** — needs a second tracked repo; defer until one exists.

**Done when:** every prompt in the kit has produced output against real code at least once, with defects found and fixed.

## Phase 3 — Make it survivable

11. **Split prompt 12 (533 lines — 22% of the kit).** It must also read every markdown file in `.codehealth/`, which is the worst context-budget profile in the repo. Likely split: shared design system + per-target instructions, or extract the design system to `reference/`.
12. **Validate the eval fixture** — run 01/08/13 against `minimal-py` and diff against the expectation files. Written but never executed, so its assertions are unproven.
13. **Prompt-size audit** — 13 is 262 lines; check the rest for the same drift.

## Phase 4 — Breadth

14. **A second-language fixture** (Node or PHP) — the kit claims language-agnosticism and has only ever been validated on Python.
15. **Multi-repo mode**, actually exercised — the SYSTEM doc describes it; nothing has run it.
16. **Framework-flavored guidance** where the vitals need it (a Rails vital list ≠ a Python CLI's).

## Phase 5 — Distribution

17. **Make it consumable without copy-paste** — a `code-health` skill/plugin, or a repo template.
18. **Scheduled checkups in CI** — a GitHub Action that runs 08 monthly and publishes the dashboard, since the failure mode of every tracker is "nobody ran it in month three."
19. **CONTRIBUTING + issue templates** — currently no path for anyone else to contribute.

---

## Deliberately not doing

- **A composite "health score."** The refusal is a feature; the vitals plus the register are the answer.
- **Per-developer anything.** Findings describe code, never authors.
- **Replacing static analyzers.** The kit registers *their* output as tracked items; it doesn't reimplement them.
- **Autofixing.** Reading, judging, and measuring only — remediation is human work with the brief as its plan.
