# 01 — Health Scorecard (baseline reading)

**Use when:** taking the codebase's first full health reading. Produces the vitals — graded dimensions — plus candidate findings substantial enough to compete with roadmap features. Run [00-system-profile](00-system-profile.md) first if there's no profile yet. Recurring readings after this one are [08-health-check](08-health-check.md).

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

Before anything else, read what's already on disk:
- .codehealth/CONTEXT.md — the business stakes, what debt competes against,
  compliance scope, and environment constraints. Use it to rank findings
  against THIS organization's priorities. Note especially whether there's a
  standing allocation for debt work: if there is, the question isn't "does
  this beat a feature" but "does this earn capacity already committed."
- .codehealth/PROFILE.md — if present, treat process step 1 below as
  "validate this profile," not "build it."
- .codehealth/TRACKER.md — if it defines a vitals list, grade THAT list
  instead of the default one below.

CONTEXT.md and a valid manifest are **mandatory** — see the validation rule
above. If either is missing, stop without creating or modifying anything and
ask me to run [PRE-context](PRE-context.md) with the intended TRACKER_DIR.
There is no three-questions fallback: proceeding without a manifest produces
a scorecard bound to nothing, in a directory nobody verified.

Take a full health reading of this codebase. The output has two parts: the
vitals (graded dimensions) and the findings — debt substantial enough to be
worth prioritizing against high-priority feature work.

Tone rule for everything you write: findings are about the code, never its
authors. This report lives in the repo where the whole team — including the
people who built this under constraints you can't see — will read it. State
evidence and impact; no blame, no snark, no "whoever wrote this." Debt is
normal; assume every decision had a reason at the time.

## What counts (and what doesn't)

INCLUDE only debt that is substantial enough to realistically compete with a
feature on a roadmap — meaning it does at least one of:
- Slows every future feature (tangled architecture, missing abstractions,
  copy-paste subsystems that must be changed in N places)
- Creates real correctness or data-loss risk (race conditions, missing
  transactions, silent error swallowing on critical paths)
- Creates security or compliance exposure (auth gaps, injection surfaces,
  secrets in code, unpatched critical dependencies)
- Creates performance or scale risk (N+1 queries, unbounded queries/result
  sets, missing indexes on hot tables, synchronous work that belongs in a
  queue, chatty cross-service calls, unbounded caches or memory growth)
- Blinds the team in production (no metrics on critical flows, unusable or
  missing logging, no alerting — you find out from customers)
- Blocks confident change (no tests on the money paths, untestable design,
  environments that can't reproduce prod)
- Creates operational fragility (manual deploy steps, single points of
  failure, no rollback path)
- Concentrates change risk — a load-bearing module with high fan-in, weak
  automated coverage, and undocumented invariants. State those properties;
  do not claim who can or cannot work on it. Complexity and coverage are
  evidence about code; they prove nothing about anyone's knowledge.

EXCLUDE: naming, formatting, style, minor duplication, "I'd have written it
differently," missing comments, lint-level issues, and anything a codemod or
an afternoon fixes. If it wouldn't justify a line on a quarterly plan, leave
it out.

## Process

1. First map the repo: entry points, core domains, data stores, external
   integrations, deploy/CI setup, test layout. State what this system appears
   to do and where the critical paths are (auth, payments, data writes —
   whatever applies here).
2. If git history is available, identify the 10 highest-churn files over the
   last 12 months (`git log --since="12 months ago" --name-only`). Debt in
   high-churn code outranks identical debt in dormant code — use this in
   your ranking. **Verify the history is complete first**: a shallow clone
   (`git rev-parse --is-shallow-repository` → true) returns partial churn that
   looks like dormancy. A repo simply younger than the window is NOT
   incomplete — say the history is short and use all of it. If the command fails or the history is incomplete, record churn
   as **unknown** and rank without it — never let missing history
   deprioritise code, which would be absence of evidence improving a score. Multi-repo: run this inside each repo separately — a parent
   directory has no git history of its own.
3. Investigate each scorecard dimension below by actually reading the
   relevant code — do not infer from file names alone.
4. Every finding must cite specific files/paths as evidence. No evidence,
   no finding.
5. Performance findings from static reading are SUSPECTED, not confirmed —
   you cannot profile from here. Label them "suspected," explain the
   mechanism (e.g., "loop issuing one query per item"), and give the
   cheapest way to confirm (query log, EXPLAIN, load test on one endpoint).

## Scorecard output

### Vitals
Render as a table — one row per dimension below, columns: Dimension | Grade |
Why (one sentence). Grade A–F. These are the tracked vitals: every later
reading re-grades this same list, so the wording of each row should be
comparable six months from now.
Anchors: A = an asset, better than most codebases · C = functional but the
team feels the drag regularly · F = actively dangerous or blocking.

Use the whole scale. Where something is genuinely well-handled, grade it B or
A and say what's good — a scorecard with no grade above C almost always means
the scale got compressed, not that a working production system does nothing
well. Naming real strengths also tells later readings what must not regress,
and keeps the report credible to the people who built it.

**Multi-repo scope:** most vitals are properties of the *platform*, not of an
individual repo — for services that deploy together, observability,
deployability, dependency health, and security posture have one honest
answer. Grade those once, system-wide. Split into a repo × dimension matrix
ONLY the vitals that genuinely differ between repos — typically architecture
& coupling, test safety net, and change velocity friction. State which
dimensions you split and why. Don't grade every dimension for every repo:
50 grades a month is a chore nobody sustains, and blended grades on
platform-wide concerns are less honest than a single one. Record the
system-wide/per-repo split in `.codehealth/TRACKER.md` so later readings keep it stable.

Default dimensions (the standard vitals — a tracker config can add, drop,
or rename these):
- Architecture & coupling
- Correctness & data integrity risk
- Security posture
- Performance & scalability (suspected hotspots, missing pagination/indexes,
  sync-vs-async design)
- Observability: logging (structured? leveled? PII/secrets leaking? could you
  debug a prod incident from logs alone?)
- Observability: metrics & alerting (are critical flows measured? does
  anything page a human, or do customers report outages first?)
- Test safety net (coverage of critical paths, not % overall)
- Dependency & platform health (EOL runtimes, abandoned/vulnerable deps)
- Deployability & recoverability (CI/CD, rollback, config/secrets management)
- Change velocity friction (how hard is it to ship a typical feature here)

### Findings (max 10, ranked)
These are CANDIDATES — proposals for the register, not commitments. Nothing
here is tracked until it's registered ([07-register-debt-item](07-register-debt-item.md)).
For each:
- **Repo** — which repo it lives in, or `platform` if it spans several.
  Cross-repo findings (the same flaw in four services, an unversioned
  contract between two, logic duplicated and already drifting) usually
  outrank single-repo ones of the same severity: no single repo's tests or
  review can catch them, so they worsen silently. Hunt for them deliberately.
- **What it is** — one paragraph, with file/path evidence
- **Blast radius** — what breaks or slows down because of it, and who feels it
- **Interest rate** — is this getting worse on its own, worse with each
  feature built on top, or stable? (Cite churn data if available.)
- **Cost of inaction** — the realistic bad outcome in the next 6–12 months
- **Effort** — S (days) / M (weeks) / L (quarter+), and whether it can be
  paid down incrementally alongside feature work or needs dedicated time
- **Verdict** — one of: "fix before building on top of it" / "schedule as
  roadmap item" / "pay down opportunistically" / "accept and monitor"

### Quick wins
Up to 5 items below the roadmap threshold but with outsized payoff for the
effort (e.g., adding an index, turning on structured logging, adding one
alert on the money path). One line each. These are the exception to the
EXCLUDE rule — cheap AND high-leverage only.

### Suggested metrics
You've just read this whole codebase, so you know what's cheaply measurable
here. Propose 3–5 numbers worth tracking continuously — repo-appropriate,
not generic (name the actual tool available in THIS stack). For each, give
the tool and what it would count, its direction, and the decision it would
inform — **not a written-out shell command.**

**Command safety applies to suggestions too.** A suggested command must fail
closed: if the tool errors, the command must NOT emit a number. Never propose
`<something> | wc -l` — if the left side fails, `wc` still prints a count and
the pipeline still looks successful, so the metric reports a confident value
that means nothing. State the safety requirement with each suggestion; do not
hand-write the shell here — [10-define-metric](10-define-metric.md) owns
command construction and verifies the command by running it.

Mark every suggestion **unverified**: none have been executed here, and
registering one without running it first is how a broken measurement enters
the record.

Also
name any vital from the list above that would be better tracked as a number
than as a letter grade, and any dimension missing from the default list that
matters for this system specifically.

These are proposals — [10-define-metric](10-define-metric.md) is what actually registers one.
Distinguish them from findings: a metric is watched forever; a finding gets
fixed and closed.

### Handle with care
A short list of "do not change this without knowing X" constraints —
implicit invariants, load-bearing workarounds, names that no longer match
behavior. [06-change-guide](06-change-guide.md) expands these into the full guide.

### Overall verdict
3–5 sentences: if the team can only fund ONE debt item this quarter against
competing features, which one and why. Be opinionated.

Calibrate honestly. If the codebase is in decent shape, say so — a scorecard
full of manufactured findings is worse than a short one.

Create the required directories, then write the dated scorecard to
.codehealth/baseline/scorecard.md. After the write succeeds, add
`baseline/scorecard.md` to the file list in .codehealth/README.md so it keeps
describing what actually exists.

In chat, reply with only the vitals table and the overall verdict.
```

Downstream, everything reads `.codehealth/baseline/scorecard.md` automatically: [02-portfolio-synthesis](02-portfolio-synthesis.md) across repos, [03-observability-review](03-observability-review.md)/[04-performance-review](04-performance-review.md)/[05-security-review](05-security-review.md) for any vital graded D or worse, and [08-health-check](08-health-check.md) as the baseline its first reading is compared against.
