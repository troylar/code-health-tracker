# 00 — System Profile

**Use when:** setting up the tracker on a repo, or when the profile has gone stale (major restructure, a service extracted). This is the tracker's profile of what it's monitoring — the reference every later reading is interpreted against. Cheap to run, and it makes every other prompt sharper.

---

```
TRACKER_DIR: .codehealth/   [any path — e.g. ../assessments/<repo>/ — when the assessed
repo must not be written into]
Throughout this prompt, `.codehealth/X` means `<TRACKER_DIR>/X` by literal prefix
replacement — NOT `<TRACKER_DIR>/.codehealth/X`. Applies to the whole document, reads
and writes alike. The tracker writes nowhere else.

**Stop if the tracker root looks wrong.** If `.codehealth/CONTEXT.md` is absent
where you expected it, ask whether TRACKER_DIR was omitted before writing
anything. A prompt pasted without it defaults to the assessed repo — which is
exactly what an external root exists to prevent, and the failure is silent.

**Check every command's exit status.** A `git` invocation that fails must be
reported as unknown, never as an empty or zero result — absence of evidence
must never read as a clean finding.

Before anything else, read .codehealth/CONTEXT.md if it exists — it carries
the business stakes, the critical flows in business terms, and the sibling
repos, which make this map far more useful. If it's missing, proceed anyway
and note in your open questions that running [PRE-context](PRE-context.md) would sharpen
everything downstream.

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

## Activity picture (if git history is available)
- 10 highest-churn files over the last 12 months
- Number of distinct committers in that window; note if it's effectively 1-2
  people (knowledge concentration). **Only if the history is complete** —
  check `git rev-parse --is-shallow-repository`; a shallow clone reports one
  committer and would produce a false knowledge-concentration finding.
  Incomplete history → record as unknown, assert nothing.
- Anything that looks paused mid-flight (feature-flagged dead ends,
  "v2" directories, dated TODO comments)

## Open questions
The 5 things you couldn't determine from the code that are worth asking the
people who know this system best.

Keep it under ~2 pages. Accuracy over completeness — say "unclear" rather
than guessing.

Write the profile to .codehealth/PROFILE.md (create the directory), dated at
the top. In chat, reply with only a 5-line summary plus the open questions.

Also create .codehealth/README.md if it doesn't exist. **Describe only what
exists.** On an assessment-only run there is no register, no checkups and no
trend — point to PROFILE.md, baseline/scorecard.md and CHANGE-GUIDE.md, and
mention tracking as an optional later mode rather than an active cadence — a short orientation
for any teammate who stumbles on this directory. Cover only what this run actually produced: what the directory is, that
findings describe code rather than people, and where to look first — listing
ONLY files that exist. On an assessment-only run that is PROFILE.md,
baseline/scorecard.md and CHANGE-GUIDE.md; do not mention a cadence,
TREND.md or REGISTER.md, which that workflow never creates. Mention tracking
only as an optional later mode. Keep it under 15 lines and
welcoming — a mystery folder full of assessments reads badly to whoever
didn't set it up.
```

Every other prompt reads `.codehealth/PROFILE.md` automatically — no pasting. Re-run it when the system changes shape.
