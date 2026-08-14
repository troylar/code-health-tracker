# 03 — Observability Review (logging / metrics / alerting)

**Use when:** the scorecard graded an observability vital D or worse, or before the team takes on-call responsibility for this system.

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

Before anything else, read .codehealth/CONTEXT.md for the critical paths, the
monitoring platforms that are supposed to exist (so gaps between intent and
code are legible), and any known incident symptoms; .codehealth/PROFILE.md
for the system map; and .codehealth/baseline/scorecard.md if present, for its
observability findings as starting leads. Ask me only for what's genuinely
missing from those.

Assess the observability of this codebase. Frame everything around one
question: "It's 2am, prod is broken, and whoever is on call didn't write
this code — can they figure out what's wrong?"

Read the actual code — logging calls, metrics instrumentation, middleware,
error handlers, and any alerting/dashboard config checked into the repo
(or IaC). Cite files for every claim.

## Logging
- Structured (JSON/key-value) or printf-style? Consistent across the codebase
  or per-author?
- Are log levels used meaningfully, or is everything info/print?
- Correlation: can I follow one request/job across log lines (request IDs,
  trace IDs)? Across services?
- Do error paths actually log? Find catch/except blocks that swallow errors
  silently — list the worst offenders on critical paths.
- Leakage: passwords, tokens, API keys, or PII being logged? (This is a
  security finding too — flag loudly.)
- Noise: anything logging in a hot loop that would drown a real incident?

## Metrics
- What's instrumented (counters, histograms, timings) and what library/agent?
- Coverage of the critical paths: for each money path, is there a metric
  that would show it breaking (error rate, latency, queue depth, job lag)?
  List the critical flows with NO metric — that's the headline.
- Business-level signals (signups, payments, messages processed) vs only
  infrastructure-level (CPU, memory)?

## Alerting & dashboards (whatever is visible from the repo/IaC)
- Does anything page a human? On what conditions?
- Would the alerts that exist fire BEFORE customers notice, or after?
- If no alerting config is visible in the repo, say so and list what you'd
  need to check in the monitoring platform.

## Verdict
- Grade logging, metrics, alerting separately (A–F, same anchors: A = asset,
  C = felt drag, F = dangerous).
- "2am readiness": could someone who didn't write this code debug a prod
  incident from current telemetry alone? What's the FIRST gap they'd hit?
- Top 5 fixes ranked by incident-pain-avoided per day of effort. Most
  observability fixes are cheap — call out anything that's an afternoon of
  work with outsized payoff.

Write the full report to .codehealth/baseline/observability.md. In chat, reply
Then add `baseline/observability.md` to the file list in .codehealth/README.md, so it keeps
describing what actually exists.
with only the three grades, the 2am-readiness verdict, and the top 5 fixes.
```
