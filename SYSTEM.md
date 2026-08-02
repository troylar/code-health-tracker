# The Code Health Tracker (ongoing)

[PRE-context](prompts/PRE-context.md) and prompts 0–6 set up the tracker and take the baseline reading. This is the ongoing part: a curated **register** of tracked items, each with a measurable goal, a tracker issue, and a measurement re-run at every checkup.

The model is a personal health tracker. A profile of what's being tracked. A baseline reading. A short list of things you've actually decided to work on, each with a target you can measure — not a wish. Regular checkups that re-measure the same things the same way. A trend you can look at, and an alert when something you fixed comes back.

## The three things being tracked

A real health tracker doesn't track one kind of thing, and neither does this. Three tracks, and knowing which one something belongs in is most of the discipline:

| Track | What it is | Shape | Prompt |
|---|---|---|---|
| **Vitals** | Graded judgment on each health dimension — the overall read | A–F, re-graded every checkup, anchored to prior grades | [01-health-scorecard](prompts/01-health-scorecard.md) defines · [08-health-check](prompts/08-health-check.md) re-grades |
| **Metrics** | Numbers collected by an exact command, forever, no end state | A time series with a direction and an optional guardrail | [10-define-metric](prompts/10-define-metric.md) defines · [08-health-check](prompts/08-health-check.md) collects |
| **Tracked items** | Specific debt you've committed to fixing | A goal with binary criteria and a done state | [07-register-debt-item](prompts/07-register-debt-item.md) defines · [08-health-check](prompts/08-health-check.md) measures |

**The bucket test:** a number with a target you reach and then stop caring about is a *tracked item*. A number you want to watch forever is a *metric*. A qualitative read that needs judgment rather than a command is a *vital*.

"Get the payments path to 80% coverage" is a tracked item — it closes. "Watch overall coverage" is a metric — it never closes. "Test safety net: C" is a vital — no single command produces it. The same underlying concern can legitimately appear in all three tracks, and that's fine: the vital is the read, the metric is the trend, the item is the commitment.

**Everything is customizable.** The ten default vitals are a starting point, not the system — `.codehealth/TRACKER.md` can add dimensions this system specifically needs, drop ones that don't apply, and define any metric the team cares about. The baseline scorecard proposes repo-appropriate metrics on its way past, since it has just read the whole codebase and knows what's cheaply measurable in this stack.

## The pipeline

```
READ                REGISTER                    MEASURE                REMEDIATE
scorecard and   →   you pick what is      →    monthly checkup    →   fix plan per item;
checkups            worth tracking;             re-measures every       closes when its
produce             each gets ID + goal +       tracked item            own measurements
CANDIDATES          baseline + issue              against its goal        pass, twice
```

- **Candidates ≠ tracked.** Readings over-produce; the register is curated. An unregistered finding carries no obligation and simply resurfaces as a candidate at the next checkup.
- **Goals are measurable or they don't count.** Every tracked item has 1–4 acceptance criteria, each with a concrete measurement procedure (a grep count, a test run, an audit-tool output, an EXPLAIN). "Improve the logging" is not a criterion; "0 `except: pass` blocks under `src/payments/`" is.
- **Same measurement, every time.** A criterion records the exact command, so a checkup six months from now measures the identical thing. That's what makes the trend real rather than a re-litigation.
- **A measurement that errors is not a measurement.** A broken command must never produce a value — see the invocation contract below.
- **Nothing vanishes silently.** Every active item gets an explicit disposition at every checkup: measured (with numbers), resolved-pending-verify, closed, regressed, or blocked. A closed item whose measurement fails again reopens loudly.
- **Vitals don't drift.** Each checkup receives the prior grades and may only change one by citing what changed in the code.

## The invocation contract

Every automated measurement — debt criteria and metrics alike — runs under one recorded contract, **identically at registration and at every checkup**. Without this, a command can fail and still report a number: `grep <missing-path> | wc -l` writes an error to stderr and exits 2, but `wc` prints `0` and exits `0`, and the shell reports the pipeline as success. The criterion then passes for the wrong reason, silently, forever.

**`bash-pipefail-v1`** — the only contract today:

| | |
|---|---|
| Shell | `bash` with `pipefail` enabled, so a failure anywhere in a pipeline fails the whole invocation |
| Invocation | the recorded command is passed as an argument, never interpolated into a quoted string — a command containing quotes must not require anyone to repair the quoting, because it will be repaired differently at each end |
| stderr | must be empty, unless the definition declares an anchored tolerated pattern |
| Result | a measurement that fails either check yields **no value** — not zero, not a default, not "assume unchanged" |

**The version is recorded with every definition, and a version is never mutated.** New behavior means `bash-pipefail-v2`, with the boundary noted in History. A contract that could change in place would silently change the meaning of every historical measurement, which is the same trend-integrity failure the recorded-command rule exists to prevent.

This is what "exactly as written" means: the wrapper is *part of what's written*, fixed at registration — not something added at read time.

### When a measurement is untrusted

Reported as disposition **`blocked`**, carrying a cause:

- **`definition-broken`** — the recorded command errored. The definition needs fixing, and readings it produced before now are suspect. Headline-reported.
- **`unavailable`** — could not run in this environment (missing tool, no network, needs production data). Retry next checkup. Not headlined.

An untrusted criterion never counts as passing · never advances, closes, regresses, or satisfies a soak · leaves the item's status unchanged. Other criteria on the item may still report values, but aggregate progress and direction are **unknown** wherever the untrusted one bears on them.

## Item lifecycle

`candidate → registered (open) → in-progress → resolved-pending-verify → closed`

Side states: `accepted` (deliberately living with it — REQUIRES a `Review by:` date; the checkup resurfaces it when that date passes, so acceptance is a decision with an expiry, not a graveyard) · `regressed` (was closed, measurement failed again — reopens as open with history intact). Items enter `accepted` by your call: tell the register prompt to register-as-accepted, or flip an open item during a checkup.

Closing takes two consecutive passing measurements — the soak. The *status itself* carries the soak (an item sitting in `resolved-pending-verify` whose criteria pass again closes), so no checkup needs to read the previous report to know where an item stands. Either wait for the next monthly checkup or run a scoped verification (`verify DEBT-NNN only`) once the fix has been in main long enough to trust.

## Candidates have a lifecycle too

This is the part that's easy to get wrong. A candidate is not just "a finding we haven't registered" — it's a finding **awaiting a decision**, and the decision has to be recorded somewhere or the tracker slowly drowns in its own output:

- **Registered** → becomes a tracked item ([07-register-debt-item](prompts/07-register-debt-item.md)).
- **Dismissed** → one line in the `## Candidate decisions` section of `REGISTER.md`: date, reason, and a "revisit if" trigger. Checkups must not re-propose a dismissed candidate unless its trigger has actually fired.
- **Awaiting decision** → carried forward by name at every checkup, with the date first surfaced. This is what candidate pressure counts.

Without the dismissal ledger, every finding you ever declined comes back monthly forever and candidate pressure only ever rises. Saying no is a first-class action here, and it has to be written down.

A candidate awaiting a decision for 3+ checkups gets flagged as its own finding: either it matters and belongs in the register, or it doesn't and belongs in the ledger. Indefinite limbo is the failure mode that kills trackers like this one.

## What the Debt Index is (and is not)

Debt Index = items in status open, in-progress, regressed, and resolved-pending-verify, weighted critical=5, high=3, medium=1. (Pending-verify counts — the fix isn't confirmed until it survives the soak, and dropping it early would report success a cycle before it's real.) It measures **tracked debt burden** — the size of what you've committed to. It is NOT a code-health score: it goes UP when you do the right thing and register more, and could be driven to zero by registering nothing. That's why every checkup reports **candidate pressure** (roadmap-level candidates found but not registered) next to it, and why the vitals — not the index — are the health signal. If this number ever lands on a team dashboard, label it "tracked debt," never "code health."

## Single-repo or multi-repo

The tracker runs at one of two scopes, set once by [PRE-context](prompts/PRE-context.md) and recorded as `Scope:` at the top of `CONTEXT.md`:

- **Single repo** — `.codehealth/` lives in that repo and versions with the code. The register shows up in the PR that closes an item. Best when the repo is its own product.
- **Multi-repo (parent directory)** — one `.codehealth/` at the parent covers several repos that make up one system. Repo becomes a dimension: register items carry a `Repo:` field, metrics carry a repo column, and vitals split into system-wide versus per-repo. Best when the repos deploy together and share a team and roadmap, because the alternative — N setups and N monthly checkups — is what quietly doesn't happen by month three.

Two things make multi-repo work rather than sprawl:

**Most vitals are platform properties, not repo properties.** For services that deploy together, observability, deployability, dependency health, and security posture have one honest answer. Only architecture, test safety net, and change velocity usually differ per repo. Grading the system once and splitting only what varies keeps a checkup to a sane size — a 10×N matrix every month is a chore nobody sustains, and blended platform grades are less honest than a single one anyway.

**Every measurement command must run from the parent.** A command that only works inside one repo fails silently at the next checkup, so [07-register-debt-item](prompts/07-register-debt-item.md) and [10-define-metric](prompts/10-define-metric.md) are required to write commands with the repo path included or prefixed with `cd <repo> &&`, and to verify them across every repo.

The tradeoff you accept in multi-repo mode: the parent `.codehealth/` can't be committed inside any one repo. Give it its own small git repo so it's still versioned, shared, and backed up — you lose PR co-location, and the tracker issue becomes the cross-reference instead.

**Migrating up:** a repo already tracked on its own folds in cleanly. Move its `.codehealth/` to the parent, add `Repo:` to each register entry, add the repo column to `metrics.csv` rows, and fold its profile in as one section. History stays valid because the measurements didn't change — only where they're run from.

[02-portfolio-synthesis](prompts/02-portfolio-synthesis.md) still exists for the other case: genuinely separate systems, each with its own tracker, compared quarterly. In multi-repo mode its job is absorbed into the scorecard and the checkup.

## File layout (in the tracked repo, or at the parent for multi-repo)

```
.codehealth/
  README.md              # 00 — what this directory is, for teammates who find it
  CONTEXT.md             # PRE — org context: stakes, roadmap, compliance, tooling limits
  PROFILE.md             # 00 — what's being tracked; refresh when the system changes shape
  TRACKER.md             # 10 — config: vitals list + metric definitions
  metrics.csv            # 08 — append-only: timestamp,repo,metric,value,note
  CHANGE-GUIDE.md        # 06 — handle-with-care constraints + safe-change protocol
  REGISTER.md            # 07 — tracked items + the candidate-decisions ledger
  TREND.md               # 11 — the current trend view (overwritten each run)
  html/                  # 12 — all renders; derived, delete and regenerate freely
    dashboard.html       #   operational view, scanned
    baseline-scorecard.html  #   the baseline reading as a document
    checkup-YYYY-MM-DD.html  #   any checkup as a document
    brief.html           #   one page for leadership
  baseline/              # the first full reading
    scorecard.md         #   01 — vitals + candidates + suggested metrics
    observability.md     #   03 · performance.md — 04 · security.md — 05
  checkups/
    YYYY-MM-DD.md              # 08 — a full recurring reading
    YYYY-MM-DD-verify-DEBT-NNN.md  # 08 scoped — single-item verification
  smells/                # 13 — maintainability deep-dive (optional)
    AREAS.md             #   canonical area manifest: immutable area_ids
    INVENTORY.md         #   living inventory: stable SM- IDs, state, anchors
    <run_id>.md          #   one audit report per run (run_id = date-area_id)
    YYYY-MM-DD-rollup.md #   cross-area synthesis: TH- themes + heat map
  remediation/
    DEBT-NNN-brief.md    # 09 — sprint plan per item
```

Two naming rules the prompts depend on: the plain `<date>.md` checkup name is reserved for full readings (a scoped verification writing there would destroy a reading), and `<date>-verify-*.md` files are excluded from trend calculations because they contain no vitals or index.

**Markdown is the reference; HTML is the output.** Every prompt reads and writes markdown and CSV — that's the tracker's actual state, and it's what you edit when something's wrong. Everything under `html/` is produced by [12-render-html](prompts/12-render-html.md) — derived and disposable: delete the folder and nothing is lost, re-render and it's current. They exist because a grade matrix and a metric series are far easier to *look at* than to read, and because a self-contained file is the only format that reliably survives a restricted environment or an email to someone senior. A render is never a source of truth — if it disagrees with the markdown, it's stale.

`metrics.csv` is deliberately a CSV rather than prose: append-only, greppable, chartable by anything. It's the one file here that must never be rewritten — rewriting it destroys the trend, which is the whole point. Rows carry a full timestamp so same-day re-runs don't collide; the trend view takes the latest row per metric per day.

**Every prompt writes its own output file and reads its predecessors from these paths — no copy-pasting between runs.** Chat replies are just short summaries; the files are the record. This is what makes the tracker automatic: any prompt can run in a fresh session and find everything it needs on disk.

Two files carry everything a prompt needs to know that isn't in the code itself. `PROFILE.md` is what the codebase *is* — read from the code. `CONTEXT.md` is what the situation *is* — business stakes, what debt competes against, compliance scope, and crucially the tooling constraints that determine which measurements can actually run in this environment. Together they're why no prompt in this kit asks you to paste context.

If the repo can't take a `.codehealth/` directory (policy, noise), keep the same layout in a private sibling folder — but in-repo is better: the register travels with branches and shows up in PRs that close items.

## Issue tracking

Each tracked item gets an issue in whatever tracker CONTEXT.md names (Jira, Linear, GitHub Issues — the conventions and required fields come from that file); the issue key is stored on the register entry. Checkups output a **sync block** (comments carrying the measured numbers, transitions for closures and regressions). Prompts create/update issues directly if a CLI or MCP for the tracker is available in the session, otherwise they emit paste-ready blocks — same content either way. The register is the source of truth for goals and measurements; the tracker is the visibility and planning surface.

## Cadence

- **Checkup** ([08-health-check](prompts/08-health-check.md)): monthly, or after any major merge. Cheap: it measures tracked items and collects metrics first, hunts for new candidates second. Can also run scoped to one item as a verification right after a fix lands, or `fast only` to skip slow metrics.
- **Trend view** ([11-trend-report](prompts/11-trend-report.md)): on demand — before a stakeholder conversation or at quarter close. Reads only what's on disk, measures nothing, so it's cheap to run often.
- **New metric** ([10-define-metric](prompts/10-define-metric.md)): whenever there's a number worth watching forever. Prefer few and load-bearing; the prompt is instructed to push back on metrics nobody will act on.
- **Registration** ([07-register-debt-item](prompts/07-register-debt-item.md)): whenever a candidate is worth committing to. Registering less is fine — the register should only hold items someone intends to close or consciously accept.
- **Remediation** ([09-remediation-brief](prompts/09-remediation-brief.md)): when an item is about to be scheduled into a sprint.
- **Profile refresh** ([00-system-profile](prompts/00-system-profile.md)): when the system changes shape — a service extracted, a datastore swapped, a major restructure.
- **Context refresh** ([PRE-context](prompts/PRE-context.md)): when the *situation* changes — new roadmap, new compliance scope, team turnover, different tooling. Not on a schedule.
- **Portfolio rollup** (multi-repo): each repo keeps its own register and Debt Index — don't sum indexes across repos of different sizes. Quarterly, run [02-portfolio-synthesis](prompts/02-portfolio-synthesis.md) for the cross-repo view.

## Prompt files

| # | Prompt | Role |
|---|--------|------|
| 1 | [01-health-scorecard](prompts/01-health-scorecard.md) | Baseline reading: vitals + candidates + suggested metrics |
| 7 | [07-register-debt-item](prompts/07-register-debt-item.md) | Candidate → tracked item: goal, measurements, baseline, tracker issue |
| 8 | [08-health-check](prompts/08-health-check.md) | Checkup: tracked items, metrics, candidates, vitals, Debt Index |
| 9 | [09-remediation-brief](prompts/09-remediation-brief.md) | Tracked item → sprint plan; closes on its own measurements |
| 10 | [10-define-metric](prompts/10-define-metric.md) | Define a custom metric: command, unit, direction, guardrail, first value |
| 11 | [11-trend-report](prompts/11-trend-report.md) | The trend view across all readings — what's actually improving |
| 12 | [12-render-html](prompts/12-render-html.md) | Renders the markdown as self-contained HTML: dashboard, baseline scorecard, checkups, stakeholder brief |
| 13 | [13-smell-audit](prompts/13-smell-audit.md) | Per-area maintainability audit: stable SM- IDs, inventory that trends via metrics.csv, cross-area rollup → dashboard heat map |
