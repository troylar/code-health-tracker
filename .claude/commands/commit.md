---
name: commit
description: Conventional commit with issue reference and a why-focused body
allowed-tools: Bash, Read, Grep
---

# /commit

## Step 1 — inspect
```bash
git status --short && git diff --stat && git diff
```
If unrelated changes are staged together, propose splitting them — one coherent
change per commit (CLAUDE.md rule).

## Step 2 — derive the issue
From the branch name (`<type>/<issue>-<slug>`), else ask. Never commit a prompt
change with no issue reference.

## Step 3 — compose
```
<type>: <subject under 72 chars, imperative, lowercase>

<why this change exists, and what breaks if it's reverted>

Closes #N
Co-Authored-By: <agent> <noreply@anthropic.com>
```
For prompt changes the body is doing real work: a markdown diff rarely conveys the
defect. Name the failure mode the change prevents.

## Step 4 — verify before committing
- Prompt changed → is its `eval/expectations/` entry still accurate?
- Disk contract touched → did every reader get updated?
- Size budget → any prompt now over 250 lines?
- CHANGELOG → does `[Unreleased]` need this?

Then commit. Do not push — `/submit-pr` handles that.
