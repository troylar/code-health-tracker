# 04 — Performance Review (static pass + confirmation plan)

**Use when:** the scorecard flagged suspected hotspots, or the system has known slowness and you need a triage list. Remember: a static review produces *suspects*, not convictions — the output includes the confirmation plan.

---

```
Tracker directory: .codehealth/   [any path — e.g. ../assessments/<repo>/ — when the
assessed repo must not be written into]. Every `.codehealth/…` path below, for reading
and writing alike, resolves relative to it.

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
with only the ranked suspects (one line each: mechanism + confirm step) and
the load-bearing unknowns.
```
