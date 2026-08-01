---
name: senior-review
description: Codex adversarial review of a plan (issue) or a PR — the merge gate
allowed-tools: Bash, Read, Edit, Grep, Glob
---

# /senior-review

Adversarial review by **Codex**, not by the agent that wrote the change. This is
the kit's highest-value practice: every Codex pass so far has found real defects,
including in fixes for earlier Codex findings.

## Usage
```
/senior-review 12        # review the plan on issue #12
/senior-review PR 14     # review PR #14 (merge gate)
/senior-review           # auto-detect from branch
```

## Step 0 — detect target
Argument starting `PR` → PR mode. Plain number → issue if it carries
`needs-senior-review`, else PR. No argument → derive from the current branch.

## Step 1 — assemble the brief
Write to a scratch file, never inline. The brief MUST include:
- **The kit's invariants**, quoted: register is curated · `metrics.csv` append-only ·
  IDs immutable · re-runs re-measure the identical thing · findings describe code
  not authors · markdown is source of truth, HTML derived · target context as low as 128K
- **The change**: the plan text, or the full PR diff
- **The full text of every prompt the change touches** — a diff alone hides
  contradictions with untouched sections, which is how the last three reviews
  found their worst findings
- **Prior findings this change was meant to address**, if it's a fix-of-a-fix
- **The review lenses**, in priority order:
  1. Internal contradictions with untouched parts of the same file
  2. Instructions an LLM cannot reliably follow (quote the line)
  3. Trend-integrity holes — any path by which re-runs produce incomparable results
  4. Workflow gaps — undefined states or transitions
  5. Cross-file promises that the other file doesn't implement
  6. Over-specification that will make output worse
- **The output contract**: per finding, quote the line + concrete failure + fix;
  rank by severity; end with `SHIP AS-IS / SHIP WITH FIXES / REWORK`

## Step 2 — run it
```bash
cd <scratch> && codex exec --skip-git-repo-check - < brief.md > out.txt 2>&1
```
Run it in the background; it takes minutes. Never summarize the brief instead of
sending the files — the review is only as good as what it can see.

## Step 3 — triage, don't just relay
For every finding, take a position: agree (and fix), partly agree (and say which
part), or reject (and say why). A review relayed without judgment is noise.
**Say plainly when a finding shows an earlier fix only partially landed** — that
has happened every round so far.

## Step 4 — record
- Issue mode: post the verdict as a comment; remove `needs-senior-review` when addressed
- PR mode: post the verdict; `REWORK` blocks merge
- Either mode: fixes go in the same PR, and the commit body names the finding

## Merge gate
No prompt change merges without a Codex pass at `SHIP AS-IS` or
`SHIP WITH FIXES` (with the fixes applied). Docs-only changes are exempt.
