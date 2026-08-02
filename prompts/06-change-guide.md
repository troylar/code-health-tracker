# 06 — Change Guide

**Use when:** the baseline reading is done and the team is about to start changing this code. Produces `CHANGE-GUIDE.md` — the repo's handle-with-care document, reread before risky changes. Refresh it when a reading turns up new constraints.

---

```
TRACKER_DIR: .codehealth/   [any path — e.g. ../assessments/<repo>/ — when the assessed
repo must not be written into]
ALLOW_REPOSITORY_WRITES: no
If the canonical TRACKER_DIR is equal to or inside the assessed repository, STOP
unless that line above is explicitly changed to `yes` in THIS pasted prompt.
Permission to write into the repository is never inherited from an existing
manifest — a leftover tracker from an earlier in-repo assessment would
otherwise re-grant it silently. Each paste carries its own permission.

Throughout this prompt, `.codehealth/X` means `<TRACKER_DIR>/X` by literal prefix
replacement — NOT `<TRACKER_DIR>/.codehealth/X`. Applies to the whole document, reads
and writes alike. The tracker writes nowhere else.

**Validate the tracker before reading or writing anything.** Read the
`## Tracker manifest` at the top of `.codehealth/CONTEXT.md` and confirm:
- `repo_identity` matches this repository: normalized `origin` remote —
  credentials stripped, trailing `.git` removed, host lowercased, SSH and
  HTTPS forms reduced to the same `host/org/repo`
- `assessed_repo` matches this checkout's canonical path. Identity alone
  cannot tell two clones of one repository apart, so both are required
- `tracker_root` matches the TRACKER_DIR you were given — **canonicalize the
  supplied value first** (resolve symlinks; for a path that doesn't exist yet,
  resolve its nearest existing ancestor), then compare component-for-component
  against the manifest. `../assessments/api/` and `/work/assessments/api` are
  the same directory; a literal string comparison would reject a valid run
- if `external_only: yes`, that root is NOT inside the assessed repository

A mismatch, or a missing manifest, means **stop and ask** — write nothing and
create nothing. Only [PRE-context](PRE-context.md) establishes a tracker; an
empty location here is not a first run, it means the root is wrong or a step
was skipped. Writing anyway puts findings where nobody will look, or into a
repository that was meant to stay clean.

A tracker that already contains files proves nothing by itself — it may
belong to another checkout, fork, client, or an earlier assessment. The
manifest is what proves it is this one.

Before anything else: read .codehealth/CONTEXT.md (compliance gates a change
must clear, environment differences between local and prod, and who to ask
about which area), .codehealth/PROFILE.md, everything in
.codehealth/baseline/, and the latest .codehealth/checkups/ entry if any
exist. Use those findings as leads to verify and fold in — the constraints
they flagged belong in this document too — but don't limit yourself to
them; this pass hunts for constraints the readings weren't looking for.

Write the handle-with-care guide for this codebase: the non-obvious
constraints a careful engineer needs before changing it, so changes respect
what's already working. This is not a quality assessment. Read the code (and
git history if available); cite files for everything. Write it respectfully:
this guide lives in the repo, the people who built the system will read it,
and most constraints exist for reasons that made sense at the time.

## Handle with care
The constraints that will burn someone who changes this code without
knowing them:
- Implicit invariants: things that must stay true but are enforced nowhere
  (ordering assumptions, "this ID is also used as X", fields that must be
  updated together)
- Load-bearing workarounds: code that looks wrong but is compensating for
  something real — removing it breaks prod (look for old workaround
  comments, unusual retries, deliberate sleeps, catch-and-ignore with
  history)
- Drifted names: modules/functions whose name no longer matches behavior
- Hidden coupling: places where changing A silently breaks B (shared tables,
  duck-typed contracts, string constants matched across modules, consumers
  of an API that aren't in this repo)
- Environment differences: things that work locally but differ in prod
  (feature flags, config divergence, seed data assumptions)
- Migration/data constraints: schema assumptions baked into old data,
  migrations that can't be re-run, destructive operations without backups

For each: what it is, where (files), what breaks if it's missed, and the
safe way to work near it.

## Change protocol
Based on what you found, the checklist for changing this code safely:
- Which areas are safe to refactor freely vs "change only with a plan"
- What to run before trusting a change (tests that matter, manual checks
  the test suite won't catch)
- How to verify in prod after deploy (given the observability that exists)
- Rollback: how, and which kinds of changes CAN'T be rolled back (data
  migrations, external side effects)

## Working safely here
- 3 low-risk areas where a change is a cheap way to exercise the pipeline
- The 2-3 areas that need context before anyone changes them, and what
  context specifically
- Questions worth asking the team — context that lives in people's heads
  and couldn't be recovered from code alone

Write it so it's still useful six months from now: concrete, path-specific,
no generic advice a senior engineer already knows.

Write the full guide to .codehealth/CHANGE-GUIDE.md, dated at the top. In
Then add `CHANGE-GUIDE.md` to the file list in .codehealth/README.md, so it keeps
describing what actually exists.
chat, reply with only the handle-with-care titles and the working-safely
list.
```
