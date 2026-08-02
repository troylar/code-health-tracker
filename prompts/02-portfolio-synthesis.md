# 02 — Portfolio Synthesis (multi-repo)

**Use when:** you've run [01-health-scorecard](01-health-scorecard.md) on every repo. Run this from the parent directory containing the repos — it reads each repo's `.codehealth/baseline/scorecard.md` itself. This is where cross-repo debt — the kind no single-repo audit can see — gets found.

---

```
TRACKER_DIRS — one line per repo, plus where this synthesis is written:
  <repo-path> -> <tracker-dir>      e.g.  ./api -> ../assessments/api/
  ...
  OUTPUT -> <dir>                   where the portfolio synthesis is written
A single scalar cannot express this: repos may have trackers in different
places, and the output is not one of them. If a repo's tracker is missing,
say so and exclude it — do not guess a path.

## Input
- Today's date: [date]

Read each repo's .codehealth/CONTEXT.md for how these systems relate, their
shared dependencies, and the roadmap any portfolio-level debt item would
compete against. Where the context files disagree about a shared component,
that disagreement is itself a finding — say so.

Read every repo's scorecard from <repo>/.codehealth/baseline/scorecard.md under
the current directory (list what you found; flag any repo missing one — also
read <repo>/.codehealth/checkups/ latest where it exists, for current state).
Produce a portfolio-level synthesis. Do not re-audit the repos — work
from the scorecards, but connect what individual audits couldn't see. Where
a claim depends on code the scorecards don't quote, label it an inference to
verify, not a finding.

## Portfolio scorecard
One summary table: repo × dimension grades, so weak spots cluster visually.
Flag any dimension that is C or worse across most repos — that's systemic,
not local.

## Cross-repo debt
Debt that only exists at the portfolio level:
- Duplicated business logic across repos (same rules implemented twice —
  which copy is authoritative? do they already disagree?)
- Inconsistent auth, error handling, logging, or config conventions across
  service boundaries
- Integration seams: contracts between these repos that are implicit,
  unversioned, or untested
- Shared infrastructure single points of failure
- Dependency drift: same library at wildly different versions, or one repo
  on an EOL runtime the others left behind
- Metric spread: where the same metric id is tracked in more than one repo
  (from each repo's TRACKER.md / metrics.csv), compare them — a number that's
  fine in three repos and terrible in the fourth localizes the problem faster
  than any prose finding. Only compare identical ids; same-named metrics
  measured by different commands are not comparable, so say so instead.

## The unified top 5
One ranked list across ALL repos. For each: which repo(s), blast radius at
the portfolio level, effort, and verdict (same verdict vocabulary as the
scorecards). A cross-repo item may outrank every single-repo item — or not.
Rank honestly.

## Sequencing
If items depend on each other (can't fix the integration seam before the
contract is written down), state the order and why.

## Overall verdict
If I can fund one debt item this quarter across the whole portfolio, which
one, and what do I tell the people whose features it displaces?

Write the full synthesis to portfolio/<date>-synthesis.md in the current
directory (create it). In chat, reply with only the portfolio scorecard
table and the unified top 5.
```
