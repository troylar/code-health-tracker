# 08 — Checkup (recurring reading)

**Use when:** the recurring run — monthly, or after any major merge. Measures every tracked item against its goal, collects every defined metric, catches regressions and guardrail breaches, hunts for new candidates, and keeps vitals and the Debt Index comparable across readings. Run it in the target repo. See [SYSTEM](../SYSTEM.md).

---

```
## Input (fill in)
- Register: .codehealth/REGISTER.md (read it first — it is the source of truth)
- Tracker config: .codehealth/TRACKER.md (if present — defines which vitals
  to grade and which metrics to collect; its lists override the defaults)
- Previous checkup: .codehealth/checkups/<most recent>.md — if this is the
  FIRST health check, there is none: use the grades from
  .codehealth/baseline/scorecard.md as prior grades, compute the first Debt
  Index from the register, and skip "since last time" comparisons
- Today's date: [date] · Issue tracker access: [CLI / MCP / none]
- Context: .codehealth/CONTEXT.md — for the tracker's conventions when
  syncing issues, and the environment constraints that determine which
  measurements can run here
- Scope: full  [or "verify DEBT-NNN only" — a verification run right after a
  fix lands: do Part 1 for that item alone, skip Parts 2–4, and write to
  .codehealth/checkups/<today>-verify-DEBT-NNN.md (NOT the plain <today>.md
  filename — that name belongs to full checkups only, and overwriting one
  would destroy a reading). Or "fast only" — skip metrics marked cost: slow.]

Run a checkup. Order of operations matters: measure what we're already
tracking BEFORE hunting for anything new.

## Part 1 — Measure every active register item
For EVERY item not in status closed or accepted, run its recorded
measurements exactly as written in "Done means", under the invocation
contract recorded on the item (see SYSTEM.md; `bash-pipefail-v1` unless the
entry says otherwise).

**Before trusting any measurement, confirm it is trustworthy.** A command
that errors must never produce a value:
- it exited 0 under the contract — pipefail means a failure anywhere in a
  pipeline fails the whole invocation
- it produced no stderr, or only the tolerated pattern recorded with it
- its output parses to a single value of the expected type

If any of those fail, the measurement yields **no value** — not zero, not
the previous value, not "assume unchanged." Report the item as **blocked**
with a cause:
- **`definition-broken`** — the command errored. Surface it in the headline:
  the definition needs fixing, and values it reported before now are
  suspect.
- **`unavailable`** — couldn't run here (missing tool, no network, needs
  prod). Not headlined; retry next checkup.

An untrusted criterion **never counts as passing** · never advances,
closes, regresses, or satisfies a soak · leaves the item's status
unchanged. Other criteria on the item may still report their values, but
aggregate progress and direction are **unknown** wherever the untrusted one
bears on them — say "unknown," never a partial percentage that reads as
progress.

For measurements that pass those checks, report:
- Current value vs baseline vs target for each criterion
- Progress: criteria met / total, and direction since the last checkup
  (improving / flat / worsening)
- Disposition (every item gets exactly one — nothing is skipped):
  - **measured** — still open, numbers reported
  - **resolved-pending-verify** — all criteria pass, and the item was NOT
    already in this status; it soaks for one more measurement before closing
  - **closed** — the item was already resolved-pending-verify and all criteria
    pass again; record the closure date. (Read the status from the register —
    that's what carries the soak, so you don't need last month's report.)
  - **blocked** — a measurement could not be trusted, for either cause
    above (`definition-broken` or `unavailable`). Say which, and what's
    needed. Never report a value for a blocked criterion.
Also for each measured item: does the evidence still support its recorded
severity? If the debt has clearly grown or shrunk (more call sites, hotter
churn, half of it already refactored away), PROPOSE a severity change with
the citation — don't apply it; severity moves the Debt Index, so changing
it is my call.

If a measurement no longer makes sense (paths moved, tool changed), fix the
measurement procedure in the register and note it in the item's History —
do not silently drop the criterion.

**Accepted items:** don't re-measure them monthly, but check every accepted
item's "Review by" date. Date passed → run its measurements once and
resurface it in the checkup as **accepted-review-due** with a recommendation:
re-accept (new review date), register as open, or close if it healed. An
accepted item with no review date is a register bug — flag it.

Also re-measure CLOSED items' criteria (cheap — just the commands). Any
closed item whose criteria fail again → status **regressed**, reopen as
open, add History line, flag it at the top of the checkup. Regressions are
the headline, always.

## Part 2 — Collect tracked metrics
For every metric defined in .codehealth/TRACKER.md that is not marked
`Retired:`, run its recorded command exactly as written and append rows to
.codehealth/metrics.csv (`timestamp,repo,metric,value,note`, ISO 8601
timestamp) — append only, never rewrite prior rows. A metric scoped
`per-repo` runs once inside each repo and writes one row per repo; a
`system-wide` metric writes a single row with `*` in the repo column.
Retired metrics are skipped silently; their history stays in the CSV.
- Report each: value, previous value, direction relative to its declared
  direction (improving / flat / worsening), and guardrail status.
- **Guardrail breaches are alerts** — surface them in the headline alongside
  regressions, not buried in a table.
- Apply the same trust checks as Part 1: exited 0 under the contract, no
  unexpected stderr, output parses. A command that fails either check, or
  can't run here at all, gets a row with an **empty value** and a note
  carrying the cause (`definition-broken` or `unavailable`). Never
  silently omit a metric — a gap in the series must be visible as a gap —
  and never write a value you don't trust, since an empty field reads as a
  gap while a wrong number reads as data.
- If a command is broken because the repo moved on (renamed paths, replaced
  tooling), fix the command in TRACKER.md, note the fix in that metric's
  definition, and say so in the checkup. Do not change what the metric
  measures — that would break the series; if the measurement genuinely has
  to change meaning, retire the old id and recommend a new one.
- Skip nothing else. Metrics are cheap and the series only has value if it's
  unbroken.
- If a metric looks worth retiring (flat for 3+ readings and no guardrail
  breach, or nobody has referenced it), RECOMMEND it — don't retire it
  yourself. Retiring is my call: it's marking `Retired: <date>` in
  TRACKER.md, which stops collection and keeps the history.

## Part 3 — Hunt for new candidates
Focus where change happened: `git log --since=<last checkup date> --name-only`
(multi-repo: run this inside each repo — the parent has no history of its own)
— assess churned areas against the scorecard's INCLUDE bar (roadmap-level
debt only; the EXCLUDE list from the scorecard applies). Also do one
fresh-eyes pass over the critical paths.
- Before proposing a candidate, check it against ALL register entries
  including closed/accepted AND the `## Candidate decisions` section (the
  dismissal ledger). Same underlying debt as a register entry = update that
  item's History, not a new candidate. Already dismissed = do NOT re-propose
  it; the only exception is when its recorded "Revisit if" trigger has
  actually fired, in which case say which trigger and why.
  Match on the debt itself (mechanism + location), not the wording.
- Carry forward any candidate from a prior checkup that has neither been
  registered nor dismissed, under a clear **Awaiting decision** heading with
  the date it was first surfaced. These need my call — a candidate that has
  been awaiting decision for 3+ checkups should be called out as its own
  finding: either it matters and should be registered, or it doesn't and
  should be dismissed.
- Candidates are proposals for ME to register or dismiss — do NOT add them
  to the register yourself.

## Part 4 — Vitals and Debt Index
- Grade the vitals list from TRACKER.md if it defines one; otherwise the
  default ten from the baseline scorecard.
- If .codehealth/smells/INVENTORY.md exists, cite its movement (shrunk /
  grown / cleared counts since the last reading) as EVIDENCE when grading
  *Architecture & coupling* and *Change velocity friction*. Evidence, not
  arithmetic: smell counts never mechanically set a grade — the vital
  remains your judgment, anchored to the prior grade, moved only by citing
  what changed. Multi-repo: honor the
  system-wide/per-repo split TRACKER.md records — grade platform-wide
  dimensions once, and only the split ones per repo. Don't expand the matrix
  on your own; if a dimension has clearly diverged between repos and should
  now be split, propose it rather than doing it.
- If the list has changed since the last reading: a NEW vital has no prior
  grade, so grade it fresh and label it "first reading — no anchor." A
  REMOVED vital keeps its history; note it as retired rather than dropping it
  silently, so the trend view doesn't look like the grade vanished.
- Prior grades are your anchor. Carry each grade forward UNLESS you can cite
  the specific change in the code (or a register-item closure/regression, or
  a metric crossing a guardrail) that justifies moving it. List every grade
  change with its citation.
- Debt Index = sum over items in status open, in-progress, regressed, AND
  resolved-pending-verify of (critical=5, high=3, medium=1). Pending-verify
  items still count — the fix isn't confirmed yet, and dropping them early
  would report success a cycle before it's real. Report: previous → current,
  and what moved it.
- Candidate pressure: the count of candidates awaiting my decision (new this
  run + carried forward, minus anything registered or dismissed). Report it
  right next to the Debt Index — a falling index with rising candidate
  pressure is debt moving off the books, not improving.
- Flag any register item whose **Issue** field is still `pending` — the issue
  was never created, so that item is invisible to everyone working from the tracker.

## Part 5 — Write the checkup and sync
1. Write .codehealth/checkups/<today>.md (full checkups only — see Scope):
   - **Headline:** regressions (if any), guardrail breaches, closures, Debt
     Index delta + candidate pressure, accepted items due for review
   - Register status table: ID · title · repo · severity · status ·
     progress · direction
   - Measurement details per item (the numbers)
   - Metrics table: metric · repo · value · previous · direction · guardrail
     status. Multi-repo: group per-repo metrics so one service's drift is
     visible rather than averaged away.
   - Vitals table with changes cited
   - New candidates (each in scorecard finding format, ready for the
     register prompt)
   - Trend line: Debt Index across all checkups to date
2. Update REGISTER.md: statuses, History lines ("<date> — measured 3/5
   criteria, improving"), closure dates.
3. Tracker sync: for each item with an issue key — progress comment (the
   numbers) on measured items; transition or closing comment on closures;
   reopen comment on regressions, prefixed "REGRESSED:". Create/update
   directly if tracker access is available, else output one paste-ready block
   per issue.

Calibrate honestly: a quiet run ("all tracked items measured, all metrics
collected, no movement, no new candidates") is a valid and useful result. Do
not manufacture candidates to look thorough.

Tone: checkups, register updates, and issue comments describe the code and
the numbers, never the people who wrote the code. These artifacts live
where the whole team reads them.

Finally, remind me to run the HTML render so dashboard.html and brief.html
aren't stale — don't render them yourself, that's a separate prompt.
```
