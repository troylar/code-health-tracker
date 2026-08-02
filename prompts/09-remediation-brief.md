# 09 — Remediation Brief

**Use when:** a tracked item is about to be scheduled into a sprint. Turns a register entry into a sprint-ready fix plan whose exit condition is the item's own goal measurements. See [SYSTEM](../SYSTEM.md).

---

```
TRACKER_DIR: .codehealth/   [any path — e.g. ../assessments/<repo>/ — when the assessed
repo must not be written into]
Throughout this prompt, `.codehealth/X` means `<TRACKER_DIR>/X` by literal prefix
replacement — NOT `<TRACKER_DIR>/.codehealth/X`. Applies to the whole document, reads
and writes alike. The tracker writes nowhere else.

## Input (fill in)
- Item: DEBT-NNN (read its full entry in .codehealth/REGISTER.md — the DoD
  criteria there define success; do not invent a different target)
- Constraints: [anything not already in the context file — or delete]

Read .codehealth/CONTEXT.md for capacity reality (whether there's a standing
debt allocation or this has to ride alongside feature work), any freeze
windows or untouchable areas, and the compliance gates a change has to clear.
Read .codehealth/CHANGE-GUIDE.md if it exists, for constraints near the code
you're about to change.

Produce a remediation brief for this register item. Read the affected code
first; the plan must reflect what's actually there, not the register
entry's summary.

## The plan
- **Approach** — how to pay this down, in steps. Prefer a sequence of
  independently shippable slices over a big-bang change; for each slice:
  what it changes (paths), rough size (S/M/L), and which DoD criteria it
  moves.
- **Order and dependencies** — what must land first and why.
- **Blast containment** — what could break, which tests protect it now,
  and what test/check to ADD FIRST if the money path is currently
  unprotected (that test is slice 0).
- **Handle with care** — anything near this code that looks wrong but is
  load-bearing; what a fixer must know before changing it (read
  .codehealth/CHANGE-GUIDE.md if it exists).
- **Rollback story** — per slice: revertable? Any one-way doors (data
  migrations, external side effects)? Call them out loudly.

## Exit condition
The item's DoD measurements, verbatim from the register. After the last
slice: run every measurement, paste the numbers. All targets met → status
resolved-pending-verify. Closing takes one more passing measurement after
soak — either the next full health check, or a scoped verification run
("verify DEBT-NNN only") once the fix has been in main long enough to trust.

## Tracking
- Write the full brief to .codehealth/remediation/DEBT-NNN-brief.md (create
  the directory). In chat, reply with only the slice list and any one-way
  doors.
- Register update: status → in-progress, History line with today's date
  and this brief's summary.
- Tracker: sub-tasks (one per slice, titled "[DEBT-NNN] slice N: <what>")
  under the item's issue, and the brief as a comment. Create directly if
  tracker access is available, else paste-ready blocks.

Keep the brief to what a mid-level engineer needs to execute without you
in the room. If, on reading the code, the DoD turns out to be wrong or
incomplete (target unreachable, criterion measuring the wrong thing), STOP
and say so with specifics — proposing a DoD change is my decision, not
yours to make silently.
```
