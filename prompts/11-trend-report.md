# 11 — Trend Report

**Use when:** you want the tracker's trend view rather than a single reading — before a stakeholder conversation, at quarter close, or any time you're asking "is this actually getting better?" Reads what's already on disk; measures nothing new, so it's cheap and safe to run often.

---

```
TRACKER_DIR: .codehealth/   [any path — e.g. ../assessments/<repo>/ — when the assessed
repo must not be written into]
Throughout this prompt, `.codehealth/X` means `<TRACKER_DIR>/X` by literal prefix
replacement — NOT `<TRACKER_DIR>/.codehealth/X`. Applies to the whole document, reads
and writes alike. The tracker writes nowhere else.

## Input (fill in)
- Today's date: [date]
- Audience: [me | the team | leadership — changes emphasis, not the numbers]
- Window: [all history | last N checkups | since <date>]

Build the trend view from what's on disk. Read:
- .codehealth/metrics.csv (the metric series) — and .codehealth/TRACKER.md
  for each metric's direction, guardrail, and whether it's retired
- .codehealth/checkups/*.md — FULL checkups only. Files named
  `<date>-verify-DEBT-NNN.md` are scoped single-item runs with no vitals or
  index; including them would put holes in the trend. Use them only as
  evidence of when an item was verified.
- .codehealth/baseline/scorecard.md (the starting point)
- .codehealth/REGISTER.md (tracked items, their history, and the
  `## Candidate decisions` dismissal ledger)
- .codehealth/CONTEXT.md (the priorities this trend should be read against —
  it's what makes "the one thing worth attention next quarter" a real
  recommendation rather than a guess)

Where the CSV has multiple rows for one metric on the same day, use the
latest timestamp as that day's value and ignore the earlier ones (they're
re-runs, not separate readings).

Measure nothing new. If the data doesn't support a claim, say the data
doesn't support it — this report's whole value is being trustworthy about
direction.

## Vitals over time
Table: dimension × each reading in the window, so grade movement is visible
at a glance. Then call out only the dimensions that actually moved, with the
citation the checkup recorded for the change. Flag any dimension that has
been C or worse for the entire window — a persistent mediocre grade nobody
has moved is a decision the team is making by default. Vitals added or
retired mid-window will have partial rows; label them rather than leaving a
blank that reads as a missed measurement.

## Metrics over time
Per metric (and per repo, for per-repo metrics — never average across repos,
since one service improving while another rots is exactly the signal worth
seeing): first value → latest value, direction (improving / flat / worsening
relative to its declared direction), and whether it's inside its guardrail. Show the series compactly — a small table or an inline sparkline
of values is fine; do not fabricate precision the data doesn't have.
- Flag any metric that breached its guardrail during the window, even if it
  has since recovered.
- Flag any metric that has been flat for 3+ checkups AND has no guardrail
  breach: candidate for retirement. A metric nobody acts on is noise.
- Flag any metric with collection gaps and why (skipped, tool broke, manual
  never supplied).

## Tracked-item throughput
- Opened, closed, regressed per checkup across the window
- Multi-repo: throughput by repo, and how much of the register is
  `platform`-scoped. Cross-repo items that stay open while single-repo items
  close is a pattern worth naming — cross-cutting work has no single repo's
  review or test suite to catch it, so it accumulates quietly. Describe the
  pattern in the work, not in who did or didn't pick it up.
- Median time from registered → closed for items that closed
- Items open the entire window with no measurable progress — name them; a
  registered item that never moves is either mis-scoped or not actually a
  priority, and either is worth saying out loud
- Debt Index and candidate pressure, plotted together. Read them as a pair:
  a falling index with rising pressure means debt is moving off the books
  rather than getting fixed.
- Decision latency on candidates: how many are awaiting a call, and the
  oldest one's age. A growing "awaiting decision" pile means the tracker is
  producing findings faster than anyone is triaging them — worth saying
  plainly, since it's the failure mode that quietly kills this kind of
  system.

## What this says
5–8 sentences, plain language, no metaphor stacking: what is genuinely
improving, what is genuinely getting worse, what has been ignored, and the
one thing that would most change the trend if it got attention next quarter.
Be willing to conclude "flat" — a tracker that reports progress every period
regardless of reality is worse than no tracker.

## Caveats
What this view can't see (metrics not tracked, gaps in the series, vitals
that are judgment calls rather than measurements). Keep it short and honest;
it's what makes the rest credible.

Write the report to .codehealth/TREND.md (overwrite — this file is always
"current"). In chat, reply with the "What this says" section only.

Tone: describes the code and the numbers, never the people who wrote the
code. This file is committed and read by the whole team.
```

For a multi-repo view, use [02-portfolio-synthesis](02-portfolio-synthesis.md) instead — this prompt is single-repo.
