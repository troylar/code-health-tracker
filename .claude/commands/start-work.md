---
name: start-work
description: Fetch an issue, create a worktree, and produce an implementation plan
allowed-tools: Bash, Read, Edit, Grep, Glob
---

# /start-work

Bootstrap work on an issue: fetch it, isolate it, plan it. Produces a plan the
issue can carry — and that `/senior-review` can then attack before any editing.

## Arguments
`$ARGUMENTS` — issue number (e.g. `12`)

## Step 1 — fetch
```bash
gh issue view $N --json number,title,body,labels,comments
```
Stop and report if it doesn't exist. Note its `phase:` label — the plan must serve
that phase's goal in ROADMAP.md.

## Step 2 — check for existing work
```bash
git branch -a | grep -i "$N"
git worktree list
gh pr list --search "$N"
```
If work exists, offer to resume it rather than starting a second copy.

## Step 3 — worktree
```bash
git worktree add ../ch-$N -b <type>/$N-<slug>
```
Worktrees land beside the repo (`../ch-12`). Use them whenever a change touches
more than one prompt, so an experiment can be abandoned cleanly.

## Step 4 — read before planning
- The prompt(s) in scope, in full
- Every prompt that reads the same disk artifacts (grep the paths — the disk
  contract is the kit's real API and cross-prompt breakage is the top defect class)
- `eval/expectations/` for the prompt(s), if any
- CLAUDE.md anti-patterns and the relevant `.claude/rules/`

## Step 5 — plan, posted as an issue comment
1. **What changes and why** — the defect or capability in one paragraph
2. **Disk-contract impact** — paths, filenames, CSV columns, ID formats touched; every prompt that reads them
3. **Cross-prompt promises** — anything one prompt will claim another does
4. **Eval impact** — which expectation changes, whether the fixture needs a new plant/decoy
5. **Size check** — resulting line count vs the 200/250 budget
6. **Smallest safe first step**
7. **What would make this wrong** — the assumption most likely to be false

Then label the issue `needs-senior-review` and `in-progress`, and stop. Plans get
reviewed before code, same as Daybreak.
