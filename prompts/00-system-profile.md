# 00 — System Profile

**Use when:** setting up the tracker on a repo, or when the profile has gone stale (major restructure, a service extracted). This is the tracker's profile of what it's monitoring — the reference every later reading is interpreted against. Cheap to run, and it makes every other prompt sharper.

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

**Check every command's exit status.** A `git` invocation that fails must be
reported as unknown, never as an empty or zero result — absence of evidence
must never read as a clean finding.

Read .codehealth/CONTEXT.md — it carries the business stakes, the critical
flows in business terms, and the sibling repos. It is **required**, not
optional: it holds the manifest validated above. If it is missing, stop (see
the validation rule) — do not proceed and do not create one here.

Build the system profile for this codebase's health tracker: what this
system is, how it's put together, and where its critical paths run. This is
reference material, not an assessment — record what's there accurately and
do not evaluate quality. Read the code; don't guess from file names.

**If CONTEXT.md says the scope is multi-repo** (or you're running in a parent
directory holding several repos): profile every repo. Produce "The map"
section once per repo, then add a **How the repos connect** section — shared
datastores, APIs one calls on another, common libraries, queues, and any
contract between them that isn't written down anywhere. Run the activity
picture inside each repo separately (`git log` from the parent won't work —
each repo has its own history). Critical paths are traced across repo
boundaries where they cross, naming which repo each hop is in.

Produce:

## What this system is
2-3 sentences: what it does, who its users appear to be, how it's deployed
(service? library? job? monolith? one of several services?).

## The map
- Entry points (main/server startup, HTTP routes, queue consumers, cron/jobs, CLIs)
- Core domain concepts and where each lives (top ~5-8, with paths)
- Data stores and how they're accessed (ORM? raw SQL? migrations present?)
- External integrations (APIs called, auth providers, message buses, third-party SDKs)
- Configuration & secrets: how config flows in, what environments exist
- Build/CI/CD: how this gets tested and shipped, per whatever CI files exist
- Test layout: what kinds of tests exist and roughly what they cover

## Critical paths
Name the 2-4 flows where a bug hurts most (auth, money movement, data writes,
whatever applies HERE), and trace each one end-to-end: entry point → key
modules → data store. These are the paths every later reading focuses on.

## Activity picture

**History preflight — once, before anything in this section.** If
`git rev-parse --is-shallow-repository` returns true, or any history command
exits non-zero, then churn and committer count are **both unknown**: say so
and assert nothing about either. A repository younger than the window is not
incomplete — use all the history there is and state its age. Partial history
must never read as dormancy, because that lets missing evidence quietly
deprioritise code.

- 10 highest-churn files over the last 12 months
- Number of distinct committers in that window — **report the count as an
  observable fact and stop there.** Do not infer knowledge concentration from
  it. Squash merges, release bots, and centralized integration all produce a
  low committer count while knowledge is spread across many people; the
  inverse happens too. Turning commit metadata into a claim about who
  understands the system is a finding about people, which this kit does not
  make. If concentration matters, it needs evidence of its own.
- Anything that looks paused mid-flight (feature-flagged dead ends,
  "v2" directories, dated TODO comments)

## Open questions
The 5 things you couldn't determine from the code that are worth asking the
people who know this system best.

Keep it under ~2 pages. Accuracy over completeness — say "unclear" rather
than guessing.

Write the profile to .codehealth/PROFILE.md (create the directory), dated at
the top. In chat, reply with only a 5-line summary plus the open questions.

Also create .codehealth/README.md if it doesn't exist — a short orientation
for anyone who stumbles on this directory.

**Enumerate the tracker directory and list only the files actually there.**
Do not predict. At this point that is normally CONTEXT.md and the PROFILE.md
you just wrote; the scorecard and change guide do not exist yet and must not
be advertised. Never mention a cadence, TREND.md, or REGISTER.md — an
assessment-only run never creates them, and pointing at absent files is how a
reader learns not to trust the directory.

Cover what the directory is, that findings describe code rather than people,
and where to look first among the files that exist. Under 15 lines.

Each later prompt appends its own artifact to this list after writing it, so
the README stays true instead of going stale the moment the next step runs.
```

Every other prompt reads `.codehealth/PROFILE.md` automatically — no pasting. Re-run it when the system changes shape.
