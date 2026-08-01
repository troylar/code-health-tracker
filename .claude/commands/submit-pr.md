---
name: submit-pr
description: Open the PR with eval and review status in the body
allowed-tools: Bash, Read, Grep
---

# /submit-pr

## Step 1 — preflight (report failures, don't silently continue)
- Issue reference present in every commit on the branch
- Eval expectations updated for any behavior change
- No prompt over the 250-line flag without a note explaining why
- CHANGELOG `[Unreleased]` reflects the change
- `/senior-review` has run — a PR without one is fine to *open*, not to merge

## Step 2 — push and open
```bash
git push -u origin HEAD
gh pr create --fill --body "$(cat <<'BODY'
## What
<one paragraph>

## Why
<the defect or capability; what breaks if reverted>

## Disk contract
<paths/columns/IDs touched, and every prompt that reads them — or "none">

## Eval
<expectation changes; fixture plants/decoys added; run result if recorded>

## Senior review
<Codex verdict + link to the findings, or "pending">

Closes #N
BODY
)"
```

## Step 3 — label
`ready-for-review` on the PR; keep `in-progress` on the issue until merge.
