# No Change Without an Issue

Every prompt change MUST have a GitHub issue. The kit's own philosophy applies to
itself: an untracked change is an audit, a tracked one is a register entry.

## Before changing anything

```bash
gh issue list --search "<keywords>"          # does it already exist?
gh issue create --title "..." --label "..."  # or /new-issue
gh issue view <N>
```

Reference the issue in every commit: `Closes #N` (done) or `Refs #N` (partial).

## Exceptions
- Typos in prose (still fine to open one)
- `.claude/` configuration changes
- CHANGELOG maintenance for an already-issued change
