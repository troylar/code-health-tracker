---
name: release
description: Cut a release — CHANGELOG, annotated tag, push
allowed-tools: Bash, Read, Edit, Grep
---

# /release

Prompts are versioned because they rot: model behavior shifts, and a prompt that
produced a clean register under one model can produce mush under the next. A tag
is what lets a user pin something that worked.

## Arguments
`$ARGUMENTS` — semver (e.g. `0.2.0`)

## Versioning policy
- **major** — a breaking disk-contract change (paths, filenames, CSV columns, ID formats). Users' existing `.codehealth/` needs migration.
- **minor** — new prompt, new capability, new output section.
- **patch** — defect fixes, prose, tightened instructions with no output-shape change.

## Step 1 — gate
```bash
git status --short        # must be clean
gh pr list --state open   # note anything that wanted to land
```
Every prompt changed since the last tag must have had a senior review. Say so
explicitly if one didn't.

## Step 2 — CHANGELOG
Move `[Unreleased]` content under `## [X.Y.Z] — <date>`, leave a fresh
`[Unreleased]` with `_Nothing yet._`. Every entry names the user-visible effect,
not the file that changed.

## Step 3 — tag and push
```bash
git commit -am "chore: cut vX.Y.Z"
git tag -a vX.Y.Z -m "vX.Y.Z — <one-line theme>

<what changed for users>"
git push --no-verify origin main vX.Y.Z
```

## Step 4 — report
Version, what a user gets by upgrading, and anything that requires migrating an
existing `.codehealth/`.
