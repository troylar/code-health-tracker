# 04 — Performance Review (static pass + confirmation plan)

**Use when:** the scorecard flagged suspected hotspots, or the system has known slowness and you need a triage list. Remember: a static review produces *suspects*, not convictions — the output includes the confirmation plan.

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

Before anything else, read .codehealth/CONTEXT.md for known symptoms
(user-reported slowness, timeouts, cost spikes), the rough scale figures
(which change rankings a lot), and what profiling or database tooling is
actually available in this environment — your "confirm it" steps must be
runnable here. Also read .codehealth/PROFILE.md for the system map and
.codehealth/baseline/scorecard.md if present, for its performance findings as
starting leads.

Do a static performance review of this codebase. You cannot profile or load
test from here, so every finding is SUSPECTED until confirmed — your job is
to find the suspects, explain the mechanism, and give me the cheapest way to
confirm or clear each one. No hand-waving "this could be slow"; every finding
names the mechanism and cites the file.

Focus on the critical paths (identify them first if not obvious: hot
endpoints, high-volume jobs, anything user-facing and synchronous).

## Hunt for these mechanisms
- N+1 queries: loops issuing per-item queries, lazy-loaded relations
  accessed in iteration, per-item API calls
- Unbounded work: queries with no LIMIT, endpoints with no pagination,
  loading full tables/files into memory, unbounded in-memory caches
- Missing indexes: cross-check frequent WHERE/JOIN/ORDER BY columns against
  the schema/migrations — list hot columns with no index
- Synchronous work that belongs in a queue: email/PDF/external-API calls
  inside request handlers, long transactions holding locks
- Chatty I/O: sequential awaits that could be parallel, per-item network
  round trips that could batch, missing connection pooling/reuse
- Payload bloat: over-fetching (SELECT * through layers that use 2 fields),
  serializing entire object graphs
- Algorithmic: accidental O(n²) on collections that grow with usage
- Resource leaks: connections/files/handles not released on error paths

## Output

### Suspects (ranked by expected real-world impact, max 10)
For each:
- **Mechanism** — what's slow and why, with file/path evidence
- **Scale trigger** — at what data size / traffic level this starts hurting
  (rough order of magnitude is fine)
- **Confirm it** — the cheapest test: an EXPLAIN, enabling query logging on
  one endpoint, a one-off timing script, checking APM for one route. One
  step, not a project.
- **Fix shape** — S/M/L effort and whether the fix is local (add index,
  batch the calls) or architectural (move to queue, denormalize)

### Cleared
Anything that pattern-matches to a perf smell but is actually fine on
inspection (bounded data, cold path, already cached). Listing these saves
me from re-investigating them later.

### Load-bearing unknowns
What you'd need from runtime data (traffic distribution, table sizes, cache
hit rates) to rank these properly — phrased as questions I can answer from
the monitoring platform or the people who run this system.

Write the full report to .codehealth/baseline/performance.md. In chat, reply
Then add `baseline/performance.md` to the file list in .codehealth/README.md, so it keeps
describing what actually exists.
with only the ranked suspects (one line each: mechanism + confirm step) and
the load-bearing unknowns.
```
