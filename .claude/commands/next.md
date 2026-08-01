---
name: next
description: Prioritized work queue of open issues, grouped by ROADMAP phase
allowed-tools: Bash, Read, Grep, Glob
---

# /next

Show what to work on, sorted by priority and grouped by the phases in ROADMAP.md.

## Usage
```
/next                  # queue, excluding in-progress and blocked
/next --all            # include in-progress and blocked
/next --phase 1        # only ROADMAP Phase 1 items
```

## Step 1 — ensure labels exist (idempotent)
```bash
gh label create "priority:critical" --color "B60205" --description "Blocking other work" --force
gh label create "priority:high"     --color "D93F0B" --description "Should be next" --force
gh label create "priority:medium"   --color "FBCA04" --description "Standard" --force
gh label create "priority:low"      --color "0E8A16" --description "Nice to have" --force
gh label create "in-progress"       --color "6F42C1" --description "Actively being worked" --force
gh label create "needs-senior-review" --color "5319E7" --description "Plan awaiting adversarial review" --force
gh label create "ready-for-review"  --color "0075CA" --description "PR submitted" --force
gh label create "blocked"           --color "9E9E9E" --description "Blocked" --force
gh label create "phase:1" --color "1D76DB" --force
gh label create "phase:2" --color "1D76DB" --force
gh label create "phase:3" --color "1D76DB" --force
gh label create "phase:4" --color "1D76DB" --force
gh label create "phase:5" --color "1D76DB" --force
gh label create "prompt" --color "C5DEF5" --description "Changes a prompt" --force
gh label create "eval"   --color "C5DEF5" --description "Eval harness" --force
```

## Step 2 — fetch (parallel)
```bash
gh issue list --state open --limit 100 --json number,title,labels,createdAt,body
```
Read ROADMAP.md for the phase list and the ordering rationale.

## Step 3 — rank
1. `priority:critical` first, then high/medium/low.
2. Within a priority, **lower ROADMAP phase wins** — the roadmap is ordered by what makes the kit *true*, not what makes it bigger.
3. Age breaks remaining ties (older first).
4. Exclude `in-progress` and `blocked` unless `--all`.

## Step 4 — present
Group by phase. Per issue: number, title, priority, labels, age. Then:
- **Recommended next**: one issue, with a one-line reason tied to the roadmap.
- **Blocked**: what each is waiting on.
- **Unlabeled**: issues with no phase or priority — these are the queue's actual problem; offer to label them.

Never invent priority. If an issue is unlabeled, say so rather than guessing.
