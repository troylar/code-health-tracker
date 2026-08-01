---
name: new-issue
description: Create a well-formed issue with phase and priority labels
allowed-tools: Bash, Read, Grep
---

# /new-issue

## Step 1 — check for duplicates
```bash
gh issue list --search "<keywords>" --state all
```

## Step 2 — classify
- **Phase** — which ROADMAP.md phase does this serve? Unphased work is how a roadmap becomes decoration.
- **Priority** — critical only if it blocks other work.
- **Type labels** — `prompt`, `eval`, `documentation`, `bug`, `enhancement`.

## Step 3 — body template
```
## What
<the change, one paragraph>

## Why now
<what it unblocks, or what's wrong today>

## Prompts affected
<files, or "none — docs only">

## Disk contract
<paths/columns/IDs touched, or "none">

## Eval impact
<which expectation changes; does the fixture need a new plant or decoy?>

## Done when
<observable, checkable — the kit's own standard applies to itself>
```

## Step 4 — create
```bash
gh issue create --title "<type>: <description>" --label "phase:N" --label "priority:X" --label "<type>" --body "..."
```
Report the number and URL.
