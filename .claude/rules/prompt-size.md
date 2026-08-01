# Prompt Size

Prompts run in a context window alongside the code they read. The kit targets
agents with as little as **128K** context, and most prompts also read every file
in `.codehealth/` before producing output.

## Budget
- **Target: under 200 lines.** Over 250 is a flag; over 400 is a defect.
- Current outliers: `12-render-html.md` (533) and `13-smell-audit.md` (262) — both tracked for splitting.

## When a prompt is too big
1. **Extract shared reference** to `reference/` and link it (the smell catalog is the pattern — vocabulary a prompt points at rather than inlines).
2. **Split by target** — one prompt per output rather than one prompt with four modes.
3. **Cut motivational prose.** Explaining *why* helps compliance; explaining it five times is padding. One rationale per rule.

## What NOT to cut
Honesty rules, false-positive controls, edge cases that occur in practice, and
the disk contract. Those are the parts that make output trustworthy.
