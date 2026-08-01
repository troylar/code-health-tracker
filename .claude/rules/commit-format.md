---
description: Commit message format for all commits
globs: "**/*"
---

# Commit Message Format

```
<type>: <description>

<body — why, not what>

Closes #N
Co-Authored-By: <agent> <noreply@anthropic.com>
```

## Types
`feat:` new prompt or capability · `fix:` defect in a prompt · `docs:` prose only ·
`test:` eval fixtures/expectations · `refactor:` restructuring without behavior change ·
`chore:` tooling, CI, config

## Rules
1. Imperative mood, lowercase, no trailing period, subject under 72 chars.
2. Issue reference REQUIRED in the body (`Closes #N` / `Refs #N`).
3. **The body explains WHY, and names what would break if reverted.** Prompt diffs are prose; the diff alone rarely conveys the defect being fixed.
4. One coherent change per commit — if two prompts change for unrelated reasons, that's two commits.
5. Co-author trailer when an agent wrote it.

## Examples
```
fix: a:visited must carry the accent color — UA specificity beats plain 'a'
feat: per-area smell audit with trend-safe data model
test: first eval fixture — planted defects and decoys
```
