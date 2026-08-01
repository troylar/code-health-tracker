# CLAUDE.md

Prompt kit: a health tracker for a codebase. Public, MIT, consumed by copy-paste
into an AI coding agent. **The prompts are the product** — there is no runtime.
Keep this file under 150 lines.

## Anti-Patterns (Read Before Every Change)

### Prompt changes
- NEVER change a prompt without a GitHub issue (see `.claude/rules/no-change-without-issue.md`)
- NEVER change a prompt's disk contract (paths, file names, CSV columns, ID formats) without checking every prompt that reads it — grep first
- NEVER add a fill-in-the-blank block that PRE-context could answer instead
- NEVER let a prompt claim an integration that the other prompt doesn't implement — cross-file promises must be real in both files
- NEVER weaken an honesty rule (no fabricated numbers · suspected-until-profiled · render-don't-analyze · absence-of-evidence never improves a metric)

### Tone
- NEVER write instructions that produce findings about people. Findings describe code. These artifacts get committed where the authors read them.

### Data model
- NEVER break trend integrity: IDs are immutable, `metrics.csv` is append-only, re-runs must re-measure the identical thing
- NEVER overload the `repo` column in `metrics.csv` — repo is the repo

### Git
- NEVER push to main without a PR for anything beyond docs/typos
- NEVER amend after push · NEVER force-push main
- NEVER skip the commit format: `<type>: <description>` with `Closes #N` or `Refs #N`

## Change Policy

1. Find or create a GitHub issue first — `/new-issue` or `gh issue create`
2. For multi-prompt changes, use a worktree: `git worktree add ../ch-<issue> -b <type>/<issue>-<slug>`
3. Reference the issue in commits and PR
4. **Any prompt behavior change updates its eval expectation** (`.claude/rules/eval-requirements.md`)
5. **Adversarial review before merge** — `/senior-review`, which runs Codex (see rule)

**Commit types**: `feat:` `fix:` `docs:` `test:` `refactor:` `chore:`

## Repository Structure

```
prompts/           the product — PRE-context + 00–13, each self-contained
reference/         vocabulary a prompt links but doesn't inline (smell catalog)
eval/              regression harness: fixtures with planted defects + decoys,
                   expectations per prompt, runs/ for dated raw output
docs/images/       README screenshots (rendered from a real repo, never mocked)
SYSTEM.md          architecture: lifecycles, Debt Index, file layout, multi-repo
ROADMAP.md         phases; `/next` groups the work queue by these
CHANGELOG.md       Keep a Changelog; prompts are versioned because they rot
```

## What the kit writes (the disk contract)

Everything a prompt produces lands under `.codehealth/` **in the user's repo**:
`CONTEXT.md · PROFILE.md · TRACKER.md · REGISTER.md · metrics.csv ·
CHANGE-GUIDE.md · TREND.md · baseline/ · checkups/ · smells/ · remediation/ · html/`

Markdown and CSV are the source of truth. `html/` is derived and disposable.
Changing any of these paths is a breaking change — bump accordingly.

## Quick Commands

```
/next                 prioritized issue queue, grouped by ROADMAP phase
/start-work <issue>   fetch issue, worktree, implementation plan
/senior-review        Codex adversarial review of a plan or a PR (merge gate)
/commit               conventional commit with issue ref
/submit-pr            open the PR with eval + review status
/release <version>    tag: CHANGELOG cut, version bump, annotated tag
/new-issue            create an issue with the right labels
```

## Testing = the eval harness

There is no unit test suite; the equivalent is `eval/`. A prompt is "tested"
by running it against `eval/fixtures/minimal-py` and diffing against
`eval/expectations/<prompt>.md`. Planted defects must be found; planted
decoys must NOT be flagged (false positives weigh heavier than misses).

## Conventions worth not relearning

- Prompt bodies live in a fenced block so users copy-paste cleanly
- Prompts read prior state from disk — never ask the user for something a
  file already knows
- A prompt over ~250 lines is a context-budget risk; see `.claude/rules/prompt-size.md`
- The kit refuses to emit a composite "health score" — this is a feature
