# Changelog

Prompts are versioned like software because they rot like software: model behavior shifts, and a prompt that produced a clean register in one model version can produce mush in the next. Pin a tag, read this file before updating, and treat a major bump as "re-read the prompts you use."

Format: [Keep a Changelog](https://keepachangelog.com). Versions are tags on this repo.

## [Unreleased]

### Added
- **First eval fixture** (`eval/fixtures/minimal-py`): a ~160-line billing
  service with four planted defects and three planted decoys, a MANIFEST
  answer key, a seeded `.codehealth/` for checkup evals, and expectation
  files for prompts 01/08/13. Makes "these prompts are maintained" a
  checkable claim — a run that misses a plant or flags a decoy fails.

### Added
- **Development workflow** ported from the Daybreak process: `CLAUDE.md`,
  `.claude/rules/` (no-change-without-issue · commit-format · eval-requirements ·
  prompt-size · tone), `.claude/commands/` (`/next` `/start-work` `/senior-review`
  `/commit` `/submit-pr` `/release` `/new-issue`), and `ROADMAP.md` phases that
  `/next` groups the queue by. Codex adversarial review is now a documented merge
  gate rather than an informal habit.

### Fixed
- Render spec: `a:visited` must carry the accent color (UA specificity beats
  a plain `a` selector) — found by rendering the devsync dashboard.

## [0.1.0] — 2026-08-01

### Added
- **Prompt 13 — smell audit**: per-area maintainability deep-dive with a trend-safe data model — AREAS.md manifest (immutable area ids), run ids with an idempotency procedure, measurement anchors, state vs. movement, THEMES.md registry for cross-area patterns, and a validation step that is the only path to `systemic`. New `reference/smell-catalog.md` (vocabulary, explicitly not a checklist).
- **Dashboard maintainability heat map**: rendered from the AREAS manifest so unaudited areas are visible as "not audited," tint scales with validated systemic count.
- Prompt 07 closes the loop on smell-cited candidates (`tracked_as_debt` / `rejected`); prompt 08 cites inventory movement as vitals evidence — counts never set grades.

### Changed
- **Prompt 12 rework**: `reading` split into `scorecard` and `checkup` targets; `Output: all` always includes the scorecard (previously it silently stopped rendering once any checkup existed). Reading layout gets a shared spine, per-type sections, reading-specific components (vitals strip, findings index, chip strips with fixed mappings, constraint blocks), one anchor scheme, and render provenance (commit/hash in the footer) instead of file mtimes for staleness.
- Raw-parse fallback is banned from the forwardable brief (disclosure hardening).
- README repositioned for product clarity; every claim rewritten to be verifiable (data flow, costs, time-to-value, competitor comparisons).

### Fixed
- `<details>` print expansion now uses `<details open>` in markup — the previous instruction asked CSS to set an HTML attribute, which is impossible.
- Two dozen data-model and consistency defects found by adversarial review of prompts 12/13 (see commit messages for the full list).

## [0.0.1] — 2026-07-24

Initial public release: PRE-context + prompts 00–12, SYSTEM.md architecture, multi-repo mode.
