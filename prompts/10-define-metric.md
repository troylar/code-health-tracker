# 10 — Define a Tracked Metric

**Use when:** you want the tracker watching a number the defaults don't cover — test coverage, p95 latency, dependency age, bundle size, build time, count of unauthenticated endpoints, whatever this team actually cares about. Run in the target repo. See [SYSTEM](../SYSTEM.md) for how metrics differ from vitals and register items.

**The bucket test before you run this:** a number with a target you reach and then stop caring about is a **register item** ([07-register-debt-item](07-register-debt-item.md)). A number you want to watch forever, with no end state, is a **metric** — that's this prompt.

---

```
## Input (fill in)
- Metric(s) I want tracked: [plain language is fine — "test coverage",
  "how stale our dependencies are", "how long CI takes". You define the
  intent; you work out the rigorous version.]

Read .codehealth/CONTEXT.md first for what tooling is available and what's
blocked in this environment. Every collection command must be runnable here —
prefer tools the context file confirms exist, and if a metric needs something
unavailable, say so rather than writing a command that will fail at the next
checkup. If CI already enforces a threshold (coverage gate, scanner), note it
as the guardrail rather than inventing a different one.
- Config file: .codehealth/TRACKER.md [create if missing]
- Time series: .codehealth/metrics.csv [create with header if missing]
- Vitals note: if I'm asking for a new *graded dimension* rather than a
  number, that's a vital — add it to the `## Vitals` list in TRACKER.md
  instead, with a one-line note on why this system needs it. Say which you
  did.

Define each metric above rigorously enough that a fresh session six months
from now collects the identical number. Where my phrasing is loose, sharpen
it by reading the actual repo — pick the command that fits THIS stack and
verify it runs.

## For each metric

### 1. Pin down what it actually measures
- **id** — snake_case, stable forever (it's the CSV key; renaming breaks the
  series). Short and specific: `line_coverage_pct`, not `coverage`.
- **Measures** — one plain sentence.
- **Why we track it** — one sentence naming the decision this number should
  inform. If you can't name one, say so and recommend NOT tracking it; a
  metric nobody acts on is noise that makes the real signals harder to see.

### 2. Write the collection command
- Must be deterministic, runnable from the tracker's root directory, and
  print ONE number, and nothing else. **Never `<something> | wc -l`** — if
  the left side errors, `wc` still prints a number and the pipeline still
  looks successful, so the metric records a confident value that means
  nothing. Use a shape that separates "no matches" from "the tool failed":
  `{ grep -c 'pat' file || [ $? -eq 1 ]; }` for one file, or
  `{ grep -rc 'pat' dir/ || [ $? -eq 1 ]; } | awk -F: '{s+=$2} END{print s+0}'`
  for a directory — `grep -rc` prints `file:count` per file, so summing is
  required or the output won't parse. Run it once against a nonexistent path
  and confirm it fails instead of printing a number. For a
  per-repo metric, write it so a repo name substitutes cleanly
  (`cd <repo> && ...`) and confirm it runs in EVERY repo — if one repo lacks
  the tooling, say so and record that repo as a permanent gap rather than
  quietly narrowing the metric's scope.
- Prefer tooling already in the repo over something new to install. If it
  needs a tool that isn't present, say so explicitly and give the install
  step as part of the definition.
- RUN IT NOW under the invocation contract in SYSTEM.md (`bash-pipefail-v1`)
  to prove it works and to get the first value. "Works" means all three:
  exits 0 under pipefail · produced no stderr (or only a tolerated pattern
  you record and can show is benign) · printed a single parseable value.
  If any fail, fix the command — **do not record a definition you haven't
  executed cleanly.** Record the contract version with the definition.
- **Cost** — fast (<10s, safe to run every checkup) / slow (needs a build,
  network, or full test run) / manual (a human or external system produces
  it; record the procedure and who).

### 3. Set direction and guardrail
- **Direction** — higher-better / lower-better / in-band (state the band).
- **Guardrail** (optional but encouraged) — the threshold where a checkup
  should raise an alert rather than just log the value. Set it where you'd
  actually want to be interrupted, not at the aspirational target.

### 4. Red-team it
How could this number improve without anything real improving? (Coverage
rises by testing trivial getters; "TODO count" falls by deleting the
comments; latency improves by removing a timeout that was protecting
something.) If the metric is gameable, either tighten the command or pair
it with a second metric that closes the loophole — and say which you did.
Also state what this metric does NOT tell us, so nobody over-reads it later.

### 5. Record the definition
Append to .codehealth/TRACKER.md under `## Metrics` (create the file with
`# Tracker Config` plus `## Vitals` and `## Metrics` sections if missing):

### <id>
- **Measures:** <one sentence>
- **Command:** `<exact command>`
- **Unit:** <percent | ms | count | KB | days | ...>
- **Scope:** <system-wide | per-repo | repo: <name>> — per-repo means the
  command runs once inside each repo and records a row each; system-wide
  means one number for the whole platform (records with repo `*`)
- **Direction:** <higher-better | lower-better | in-band: X–Y>
- **Guardrail:** <alert when ... | none>
- **Why:** <the decision it informs>
- **Cost:** <fast | slow | manual: procedure>
- **Blind spot:** <what it does not tell us>
- **Added:** <date>

(A metric is retired by adding `- **Retired:** <date> — <reason>` to its
entry. Checkups then stop collecting it and its history stays in the CSV.
Never delete a definition or its rows — a retired metric's past is still
part of the trend.)

### 6. Record the first value
Append to .codehealth/metrics.csv, creating it with this exact header if
missing:

timestamp,repo,metric,value,note

One row per metric per repo it covers:
`<ISO 8601 timestamp>,<repo or *>,<id>,<value>,baseline`
Use `*` in the repo column for system-wide metrics. A per-repo metric writes
one row per repo at every collection, which is what lets the trend show one
service improving while another rots.
A full timestamp rather than a date so multiple readings in one day (a
verification run, a re-run after fixing a command) each land as their own row
instead of colliding. Never rewrite existing rows — this file is append-only;
it IS the trend.

## Output
Per metric: the definition, the first measured value, and anything you had
to decide on my behalf. Call out any metric you think we should NOT track
and why — pushing back is more useful than politely adding noise.
```

Every checkup ([08-health-check](08-health-check.md)) collects every metric defined here automatically and appends to the series. [11-trend-report](11-trend-report.md) turns the series into the view you show people.
