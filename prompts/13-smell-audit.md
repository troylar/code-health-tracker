# 13 — Smell Audit (maintainability deep-dive)

**Use when:** *Architecture & coupling* or *Change velocity friction* grades C or worse, or you want the maintainability picture beneath the vitals. Same family as [03](03-observability-review.md)/[04](04-performance-review.md)/[05](05-security-review.md) — a specialist consult, not a recurring reading.

**Smells are not debt.** The register holds diagnosed conditions under treatment — few, curated, each with a measurable goal. A smell audit is the bloodwork panel: broad, mostly informational, and most results are within normal range for this codebase. Findings flow three ways, and **never raw into the register**: systemic findings become register *candidates* ([07](07-register-debt-item.md) decides), the inventory trends as numbers, and cheap+high-leverage items surface as quick-win suggestions.

**What makes this a tracker instead of an essay is the data model.** Re-runs must re-measure the same findings the same way, which requires stable identity for areas, findings, and runs. That's the first section of the prompt, and it is not optional.

---

```
## Input (fill in)
- Area: [ONE area_id from .codehealth/smells/AREAS.md — see Data model below.
  If AREAS.md doesn't exist yet, this run's first job is to create it.]
- Today's date: [ISO 8601: YYYY-MM-DD]
- Read first, all of these:
  - .codehealth/smells/AREAS.md — the area manifest
  - .codehealth/smells/INVENTORY.md — the living inventory
  - the PREVIOUS report for this area (last .codehealth/smells/*-<area_id>.md)
    — required for re-measurement; the inventory row alone is not enough
    context to re-find a finding
  - .codehealth/REGISTER.md — including the candidate-decisions ledger, so
    you never re-propose something already accepted or rejected
  - .codehealth/CONTEXT.md · PROFILE.md · the latest reading's vitals

## Data model — read before auditing

**Areas.** .codehealth/smells/AREAS.md is the canonical registry:
one row per area — immutable `area_id` (short slug, never renamed) · display
name · current paths · aliases · status (active/retired) · notes on any
split/merge. Every ID, metric, and report name uses the area_id, never a
path or display name — paths move, area_ids don't. If the code under an
area moves or the area splits: findings KEEP their IDs and area_id
(provenance), the new arrangement is recorded in AREAS.md notes, and the
affected metric series gets a `discontinuity` note on its next row. Never
rewrite historical CSV rows to match new boundaries.
Creating AREAS.md (first run only): derive areas from PROFILE.md's map —
services, major packages, domain boundaries. Aim for areas an LLM can read
end-to-end; record anything you excluded (generated/vendored/migrations).

**Runs.** Every audit gets a run_id: `<YYYY-MM-DD>-<area_id>` (append `-b`,
`-c` for same-day re-runs). The report file is named by run_id. Metric rows
carry `run_id=<id>` in the note column. A completed run's metrics are never
appended twice — if a run is redone, the new run's report states which
run_id it supersedes, and the trend uses latest-per-day as the kit already
defines.

**Findings.** ID: `SM-<area_id>-NNN` — assigned once, never renumbered,
never reused; cleared findings keep their row forever. Every finding
carries a **measurement anchor**: what is counted, its unit, and the
current value (copies of the duplicated logic; call sites of the god
module; files touched by the last three instances of the shotgun change).
If a finding is genuinely qualitative, the anchor is a stated
**verification condition** ("cleared when X no longer requires Y") — do not
invent numeric precision that isn't there.
**State** (exactly one): open · cleared · tracked_as_debt (promoted; the
DEBT-NNN lives in the routing column).
**Movement** (observed this run): new · unchanged · shrunk · grown ·
reopened · cleared.

**INVENTORY.md** — one row per finding, updated every run, rows never
deleted: ID · area_id · title · dimension · severity · scope · state ·
movement (last run) · measure (anchor + unit) · current · previous ·
first seen · last run_id · routing (none / candidate / rejected /
tracked_as_debt:DEBT-NNN) · ever_cleared (yes/no — sticky once set, so
cumulative-cleared survives a reopen).

**Classification rubrics** — dashboards count these, so they cannot drift
with wording:
- dimension: exactly one of the 14 hunt dimensions below (the catalog's
  smell names are free-text detail, not the dimension)
- severity: high = makes likely changes dangerous or is actively causing
  defects · medium = makes likely changes slow or risky · low = friction
- confidence: high = measured/reproduced · medium = strong reading evidence
  · low = suspected (performance smells stay low until profiled)
- scope: local (one module) · subsystem (one area) · suspected_cross_area
  (an area audit may NOT assign `systemic` — only the validation step after
  a roll-up can, because systemic is a claim about other areas this run
  didn't read)
- effort: S (days) / M (weeks) / L (quarter+)

## The audit

Do not modify code. Tone rule, non-negotiable: findings describe code,
never authors — this file is committed where the people who wrote the code
will read it. Debt and smells are normal; assume every decision had a
reason at the time.

**Scope preflight.** Estimate the area's size (file count, rough token
size of the code you intend to read). If it exceeds what you can read
end-to-end with room to think, STOP: split it into child areas in
AREAS.md (parent noted) and audit one child per run. Record in the report
what you read, what you sampled, and what you excluded — coverage claims
you can't back are worse than admitted gaps.

**Order of operations — trend before novelty:**
1. Re-measure EVERY inventory row for this area_id, using the previous
   report to relocate each finding. Record movement + current value per
   its anchor. Half-fixed = state open, movement shrunk, value updated.
   A finding you cannot relocate after honest effort: movement cleared,
   with a note saying why you believe it's gone.
2. Map the area: entry points, boundaries, persistence, external calls,
   test layout. Read representative end-to-end paths — not filenames,
   line counts, or grep alone.
3. If git history is available: high-churn files, files changing together,
   recurring fixes. Supporting evidence, not proof.
4. Hunt for NEW findings across the 14 dimensions — duplication & change
   amplification · functions & control flow · data & domain modeling ·
   classes/modules/abstractions · dependencies & coupling · state & side
   effects · error handling · APIs & contracts · configuration · naming &
   readability · tests & testability · concurrency · performance-shaped
   (suspected until profiled) · dead code & residue.
   The [smell-catalog](../reference/smell-catalog.md) is vocabulary for
   naming what you find — NOT a checklist to demonstrate coverage against.

**False-positive controls — apply to every new finding:**
- A long function is a problem for cognitive load, mixed responsibilities,
  or untestability — never line count alone.
- Duplication is material when copies encode the same KNOWLEDGE and will
  change together; incidental textual similarity is not a finding.
- A magic value matters when it encodes a rule, state, protocol, or policy.
- An abstraction is a problem only when it obscures ownership, leaks, or
  makes likely changes harder; no patterns for their own sake.
- Cluster manifestations under one root cause: one finding, many examples.
- Evidence: exact paths and symbols; ≥2 examples for any "recurring" claim.
- Prefer the localized fix; recommend a rewrite only when the localized fix
  demonstrably cannot address the cause.
- **Admit 10–20 strong NEW findings at most** — this cap applies to new
  admissions only; re-measured existing findings are always all reported.

## Write to disk
1. Report: .codehealth/smells/<run_id>.md — re-measurement table (every
   existing finding: ID, movement, previous → current), new findings in
   full (evidence, why harmful HERE, root cause, remediation, smallest safe
   first step, characterization tests needed, effort), a short "appears
   healthy" note, and — optional, max 5 — "investigated but not
   substantiated": high-impact hypotheses you actually chased and couldn't
   evidence.
2. INVENTORY.md — update every touched row, append new rows, delete
   nothing.
3. Append to .codehealth/metrics.csv — repo column stays THE REPO exactly
   as the rest of the kit uses it; the metric name carries the area;
   note carries run_id. One row per metric per run:
   - smell.open.<area_id> — count of rows with state=open for this area
   - smell.systemic.<area_id> — state=open AND scope=systemic (validated
     only; suspected_cross_area does not count)
   - smell.cleared.<area_id> — count of rows with ever_cleared=yes
   (No other smell metrics. A "hotspot" is prose in the report, not a
   number — it has no stable definition to trend.)

## Route the results
- Read REGISTER.md's candidate ledger first. Findings with routing
  candidate/rejected/tracked_as_debt are NOT re-proposed.
- Systemic (validated) or subsystem findings worth roadmap time → list as
  REGISTER CANDIDATES, each citing its SM ID(s), one-line case. 07 decides;
  this prompt never writes to REGISTER.md. When 07 later accepts one, it
  sets the SM row to tracked_as_debt:DEBT-NNN — those rows drop out of
  smell.open (no double-counting against the Debt Index).
- Quick wins: up to 5, advisory only, each tied to an SM ID — they live in
  the inventory like any finding, so they're re-measured, not forgotten.

In chat report only: movement summary (new/shrunk/grown/cleared counts),
register candidates, quick wins, and anything you couldn't audit.
```

## Roll-up pass (after an audit cycle)

Reads reports, not code — so it **synthesizes; it does not classify.** A pattern seen in two reports is a *hypothesis* about the system, not a fact about it.

```
## Input (fill in)
- Cycle manifest: the EXACT report files in this cycle, listed by run_id
  [never a glob — a glob picks up prior roll-ups and stray re-runs]
- Read: those reports + INVENTORY.md + AREAS.md

Write .codehealth/smells/<date>-rollup.md:
1. Suspected cross-area patterns — same smell in 2+ areas. Each gets a
   stable theme ID (TH-NNN, never renumbered), its member SM IDs, the
   evidence already recorded, and the flag needs_code_validation. Do NOT
   mark anything systemic here, do NOT edit INVENTORY.md — similar symptoms
   in two reports can have independent causes, and this pass hasn't read
   the code.
2. Change-amplification hypotheses — concepts whose one-change footprint
   appears to span areas, citing only evidence present in the reports.
3. Heat map table, one row per ACTIVE area in AREAS.md (this is why the
   manifest exists — the row set is the manifest, not "areas we happened
   to audit"):
   | area_id | last run_id | open | systemic | trend vs prior run | dominant dimension |
   - not yet audited → the row says "not audited", counts blank
   - audited in a previous cycle but not this one → counts shown, marked
     "stale (<last run_id>)"
   - trend = smell.open.<area_id> latest vs previous run (no prior → "first")
   - dominant dimension = most rows among state=open; tie → the one with
     more severity=high; still tied → alphabetical, noted as a tie
4. Ranked cross-area themes — ranked ONLY by fields the reports actually
   carry (severity, scope, movement). Do not rank by change frequency
   unless every member finding recorded churn evidence.
Append smell.open.total / smell.systemic.total / smell.cleared.total to
metrics.csv (sums across areas; repo column = the repo, note = cycle date).

## Validation step (separate, code-aware — the only path to "systemic")
For each TH-NNN worth pursuing: open the actual code of the member
findings, confirm or refute the shared root cause, then (a) update the
member SM rows' scope to systemic with a note citing the theme and this
validation run, and (b) only then propose the theme as a register
candidate. Refuted themes stay in the roll-up marked refuted — that
record is what stops the next roll-up from re-raising them.
```

Downstream: [12-render-html](12-render-html.md) renders the heat map from the latest rollup + AREAS.md and trends the `smell.*` metrics; [08-health-check](08-health-check.md) cites inventory movement as evidence when re-grading the two vitals this audit serves.
