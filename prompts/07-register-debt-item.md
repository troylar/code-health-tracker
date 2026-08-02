# 07 — Register a Tracked Item

**Use when:** you've decided a candidate finding (from the baseline scorecard or a checkup) is worth tracking. Converts it into a tracked item: stable ID, measurable goal, baseline measurement, tracker issue. Run it in the target repo. See [SYSTEM](../SYSTEM.md) for the lifecycle.

**Registering is a commitment** — only register items someone intends to close or consciously accept. Everything else stays a candidate.

---

```
## Input (fill in)
- Candidate finding(s) to register: [either paste the finding, or point at
  it — "top debt item #2 from the scorecard" or "candidates 1 and 3 from
  the latest report" — and read it yourself from .codehealth/baseline/
  scorecard.md or the newest .codehealth/checkups/ file]
- Register file: .codehealth/REGISTER.md [create if missing]
- Issue tracker access: [CLI / MCP / none — emit paste-ready blocks]

Read .codehealth/CONTEXT.md first for the tracker's project key, issue
hierarchy, required fields, and debt labeling convention — the issue you
create has to satisfy them. It also tells you what tooling exists in this
environment, which constrains every measurement command you write below: a
measurement that can't run here is worthless, so pick commands the context
file says are actually available.

Register the finding(s) above as tracked item(s) in the register.
For EACH item, do the following — and where my input is vague, sharpen it by
reading the actual code, don't register vagueness:

**If I tell you to DISMISS a candidate rather than register it**, skip
everything below and just append one line to the `## Candidate decisions`
section of .codehealth/REGISTER.md (create the section if missing):
`- <date> — "<candidate title>" — dismissed: <my reason>. Revisit if:
<trigger, or "n/a">`
No ID, no goal, no tracker issue. This is what stops checkups from
re-proposing it every month forever, so never skip it when I say no.

**If the candidate cites smell-audit finding IDs (SM-…)**, close the loop in
.codehealth/smells/INVENTORY.md in the same action — this is what prevents
one condition from being counted twice, once as a smell and once in the
Debt Index:
- registered → set that row's state to `tracked_as_debt`, routing to
  `tracked_as_debt:DEBT-NNN`
- dismissed → set routing to `rejected` (state unchanged — the smell is
  still real; we've just decided not to fund it)
If the inventory update fails, say so — don't register silently without it.

## 1. Define the item precisely
- Assign the next free ID (DEBT-NNN, sequential, never reused).
- One-paragraph statement of the debt with file/path evidence — scoped
  tightly enough that "done" can be objective. Written about the code, not
  its authors: register entries and their tracker issues are read by the whole
  team, including the people who built this. Evidence and impact only. If the candidate is really
  two separable problems, say so and register them separately.
- Severity: critical / high / medium, with anchors — critical = active
  incident/security/data risk · high = taxes most feature work or will
  bite within ~6 months · medium = real but containable.
- Dimension — use the vitals list in .codehealth/TRACKER.md if it defines
  one, else the default scorecard list — and the affected paths.
- Repo — which repo this lives in, or `platform` for anything spanning
  several. Multi-repo: every measurement command must be runnable from the
  tracker's parent directory, so write it with the repo path included
  (`grep -rn ... <repo>/src/`) or as `cd <repo> && <command>`. A command
  that only works from inside one repo will silently fail at the next
  checkup.

## 2. Define DONE — measurable or it doesn't count
1–4 acceptance criteria. Each criterion MUST have:
- **The condition** — objective and binary (a count reaching a target, a
  test existing and passing, a tool output clean)
- **The measurement** — the exact command or procedure that checks it,
  runnable by a future session with no context (grep with the exact
  pattern and paths, the test command, the audit tool invocation, the
  EXPLAIN to run)
Reject vague criteria on sight ("logging is improved") and propose the
measurable version instead.

**Never write a counting command as `<something> | wc -l`.** If the left side
errors, `wc` still prints a number and the whole pipeline still looks
successful — the criterion passes for the wrong reason, permanently and
silently. This is the single most common way a criterion lies.

Counting shapes that fail closed (both verified by execution — grep exits 1
for "no matches" and 2 for a real error, so `|| [ $? -eq 1 ]` accepts the
former and still fails on the latter):

```bash
# one file — output is a bare count
{ grep -c 'except:' src/payments/billing.py || [ $? -eq 1 ]; }

# a directory — grep -rc prints "file:count" per file, so it MUST be summed;
# without the awk it emits "src/x.py:0" and fails the parse check
{ grep -rc 'except:' src/payments/ || [ $? -eq 1 ]; } | awk -F: '{s+=$2} END{print s+0}'
```

`awk 'END{print NR}'` is also fine, provided it still exits non-zero when its
input can't be read. Whatever shape you choose, **run it once against a path
that doesn't exist** and confirm it fails rather than printing a number.

Then red-team each criterion: how could it be satisfied WITHOUT fixing the
underlying debt? ("0 bare except" passes if someone writes
`except Exception: pass`.) Tighten the condition or measurement until
gaming it is at least as hard as fixing it — or add a second criterion
that closes the loophole. State what you checked.

## 3. Take the baseline — and prove the command is trustworthy
Run every measurement NOW under the invocation contract in SYSTEM.md
(`bash-pipefail-v1`: bash with pipefail, command passed as an argument,
stderr must be empty) and record the numbers.

**A command that errors is not a criterion.** Before recording anything,
confirm for each measurement:
- it exits 0 under the contract — pipefail means a failure anywhere in a
  pipeline fails the whole thing, which is the point
- it produced no stderr, or only output matching a tolerated pattern you
  record alongside it and can show is benign
- its output is a single value of the type the condition needs

If any of those fail, **do not record the criterion.** Fix the command and
re-run, or say plainly that the criterion can't be measured here. Recording
a command that errors is worse than having no criterion: it reports a
confident number that means nothing, and every later checkup inherits it.

Record the contract version with the entry so a future session runs it the
same way.

If a measurement genuinely can't be run from here (needs prod data, needs a
load test), record it as "manual: <procedure>" with today's best-known
value and who or what produces it. Manual measurements are outside the
contract — they get no automated guarantee, and that's a known gap.

## 4. Write the register entry
Append to .codehealth/REGISTER.md (create the file with a one-line header
if missing), in exactly this format:

### DEBT-NNN: <title>
- **Status:** open   <!-- or "accepted · Review by: <date>" if I told you
  we're registering this as consciously-accepted debt; accepted items
  still need the full DoD — it's what a future health check re-measures
  when the review date passes -->
- **Severity:** <critical|high|medium> · **Dimension:** <dimension>
- **Repo:** <repo name, or "platform" if it spans several>
- **Registered:** <date> · **Issue:** <TRACKER-123 or "pending">
- **Debt:** <the one-paragraph statement with evidence paths>
- **Contract:** bash-pipefail-v1
- **Done means:**
  1. <condition> — measure: `<command or procedure>` — baseline: <value> → target: <value>
  2. ...
- **History:**
  - <date> — registered; baseline taken

## 5. Create the tracker issue
Title: "[DEBT-NNN] <title>". Body: the debt statement, the DoD criteria
table (condition / measure / baseline → target), severity, affected paths,
and a link/pointer to the register entry. Labels: tech-debt, <dimension>.
If tracker access is available in this session, create it and write the key
back into the register entry. If not, output the issue as a paste-ready
block and leave Issue: pending.

## Output
For each item: the finished register entry, the baseline numbers, and the
tracker issue (key or paste-ready block). Flag anything about the DoD you had
to decide on my behalf.
```
