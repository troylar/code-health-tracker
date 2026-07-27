# 12 — Render HTML

**Use when:** you want to look at the tracker rather than read it, or show it to someone. Reads the markdown on disk and renders self-contained HTML. Measures nothing, changes no data — safe to run any time, and re-run after every checkup.

Markdown is the reference; HTML is the output. If the two disagree, the markdown is right and the HTML is stale — re-render.

Three targets, different jobs:
- **dashboard** — operational, for you. Everything at a glance: vitals, metrics, register, trend. Scanned, not read.
- **reading** — a full report rendered as a readable document: the baseline scorecard, or any checkup. This is where the findings live with all their reasoning.
- **brief** — one page for leadership. Narrative, the few numbers that matter, and what you need from them.

All renders land in `.codehealth/html/` — one folder of derived files you can delete and regenerate at will.

---

```
## Input (fill in)
- Output: all               [or any of "dashboard" | "reading" | "brief".
                             Each is a full HTML document — rendering one at
                             a time gives noticeably better results than
                             three in one pass. Use "all" when you want them
                             refreshed and don't mind a long run.]
- Which reading: latest     [or "baseline" | a checkup date. "latest" means
                             the most recent full checkup, falling back to
                             the baseline scorecard if no checkup exists yet]
- Today's date: [date]
- For the brief — the ask: [what you want the reader to do or decide, or
  "none, this is an update"]

Render the code health tracker as self-contained HTML. Read everything on
disk first:
- .codehealth/CONTEXT.md · PROFILE.md · TRACKER.md · REGISTER.md
- .codehealth/metrics.csv (the full series)
- .codehealth/baseline/scorecard.md
- .codehealth/checkups/ — FULL checkups only; skip `<date>-verify-*.md`
  scoped runs, which have no vitals or index. Read the latest one in full;
  from the rest you only need vitals grades, Debt Index, and candidate
  pressure for the trend, so pull just those. After a couple of years this
  folder is large — don't read every file end to end.
- .codehealth/TREND.md if it exists

## Absolute rules
1. **Render only what's on disk.** Never invent a number, a grade, a date, or
   a trend direction. If something is missing, show it as missing — an empty
   state that says "no metrics defined yet" is correct and useful; a
   plausible-looking fabricated chart is a serious failure.
2. **Self-contained.** One file, no external requests: no CDN scripts, no web
   fonts, no remote images, no fetch. Inline all CSS and JS. It must render
   correctly opened from a local file with no network, because that's often
   exactly how it'll be viewed.
3. **Print-clean.** Include a print stylesheet: white ground, dark text, no
   clipped charts, sensible page breaks. People PDF these for meetings.
   Critically, force every `<details>` open when printing (`details { open }`
   won't do it — use `details > *  { display: revert }` style rules or set
   `open` via the print media query's cascade). A collapsed element prints as
   a bare summary line, so a printed dashboard would silently lose every
   item's goal criteria — the exact content someone printed it to discuss.
   Also suppress the theme toggle and nav row in print.
4. **Accessible.** Real contrast in both themes, visible keyboard focus,
   semantic HTML (`<table>` for tabular data, headings in order). Never encode
   meaning in color alone — every grade and status carries its letter or word.
5. **Never drop what you can't parse.** If a section of the source markdown
   has drifted from the expected shape, render it as preformatted raw text
   under its heading with a short note saying it couldn't be parsed. Silently
   omitting content is the one failure mode that makes a render untrustworthy
   — a reader can't tell the difference between "nothing there" and "the
   renderer skipped it." Report every such section in your chat summary.
6. **Know the audience of each file.** The dashboard and readings are
   internal working documents. The brief is written to be forwarded, so it
   follows the disclosure rule in its own section below.
7. **Render, don't analyze.** Your job is to present what the markdown says,
   not to reach your own conclusions about the codebase. Where a view needs
   narrative — the brief's headline, "what changed this period" — take it
   from what the checkups and TREND.md already concluded rather than forming
   a fresh opinion. If the tracker's own analysis is thin, say so plainly
   ("no trend analysis recorded yet — run the trend report") instead of
   filling the gap yourself. Two documents telling different stories about
   the same numbers is worse than one thin document, and the markdown is
   always the one that wins.

## The design system — follow it exactly

Consistency across renders matters more than novelty: this gets re-rendered
monthly and should look like the same instrument every time.

**Palette** (define as CSS custom properties on `:root`, redefine the tokens
under `@media (prefers-color-scheme: dark)`, and again under
`:root[data-theme="dark"]` / `:root[data-theme="light"]` so a theme toggle
wins in both directions):

Light — ground `#F7F8F8`, raised surface `#FFFFFF`, ink `#141C1E`,
muted ink `#5B6B6E`, hairline `#DDE3E3`, accent `#0B6E77`.
Dark — ground `#101719`, raised surface `#182124`, ink `#E3EAEA`,
muted ink `#93A3A5`, hairline `#263235`, accent `#57C7D1`.

The neutrals are deliberately cyan-biased, not pure grey — it reads as an
instrument panel rather than a default template. Keep that bias.

**Semantic colors** (separate from the accent, used only for state):
good `#2E7D5B` / dark `#5FBF92` · caution `#9A6A10` / dark `#E0A93B` ·
bad `#A63A2E` / dark `#F08573`.
Map grades: A–B good · C caution · D–F bad. Map status: closed good ·
open/in-progress caution · regressed and guardrail breach bad.

**Type.** No web fonts (they'd violate rule 2). Use system stacks, and carry
hierarchy through scale and weight instead of exotic faces:
- UI/headings: `ui-sans-serif, -apple-system, "Segoe UI", system-ui, sans-serif`
- Data, IDs, commands, file paths: `ui-monospace, "SF Mono", "Cascadia Mono", Menlo, Consolas, monospace`
- Type scale: 12 / 13 / 15 / 18 / 24 / 32px. Body 15px, line-height 1.55.
- Uppercase micro-labels at 12px with `letter-spacing: .08em` for section
  eyebrows and table headers.
- `font-variant-numeric: tabular-nums` on every column of numbers.

**Components.**
- *Grade pill*: the letter, in a rounded rect tinted with its semantic color
  at low opacity, semantic color as text. Fixed width so a column of them
  aligns.
- *Sparkline*: hand-rolled inline SVG from the CSV — no chart library. A
  polyline over normalized points, 1.5px stroke in the accent, a soft area
  fill beneath at ~12% opacity, and the final point marked with a filled
  circle. ~120×28px inline in table rows. Edge cases, all of which occur in
  practice: fewer than two readings → render a dash and the value, not a
  fake line. All values identical → a flat line at mid-height (normalizing a
  zero range otherwise divides by zero). Gaps in the series (rows with an
  empty value) → break the line rather than interpolating across them; an
  invented segment is fabricated data. More than ~40 points → sample evenly
  down to about 40 so the shape stays legible.
- *Trend arrow*: ↑ ↓ → colored by whether the movement is good for that
  metric's declared direction — not by whether the number rose. That means a
  green down-arrow is correct and expected for a lower-is-better metric, so
  include a one-line legend saying color means good/bad and the arrow means
  up/down. Without it, readers misread every row.
- *Repo column*: render the CSV's `*` as "platform", never as a literal
  asterisk.
- *Every chart is an image to a screen reader.* Give each sparkline and line
  chart `role="img"` and an `aria-label` stating what it shows and its
  actual movement — "line coverage, 61% down to 58% over 4 readings." An
  unlabelled SVG is silence, which fails absolute rule 4 no matter how good
  the contrast is elsewhere.
- *Contrast on tinted elements*: grade pills and status chips put semantic
  color text on a low-opacity tint of the same hue, which is where contrast
  quietly fails. Keep tints at or below ~15% opacity so text stays at least
  4.5:1 against the resulting background, in both themes.
- Tables inside `overflow-x: auto` need `tabindex="0"` so they can be
  scrolled by keyboard.
- *Status chip*: small caps, hairline border, semantic tint.
- Tables get hairline row separators, generous cell padding (10px 14px), and
  live inside `overflow-x: auto` containers so the page never scrolls
  sideways.

**Avoid**: gradient heroes, emoji as section markers, everything centered,
heavy drop shadows, rounded cards with a colored left bar, and any full-width
hero that pushes real content below the fold. This is an instrument, not a
landing page. Density is a feature — someone is scanning it.

**Two treatments, one system.** The dashboard is a UI — dense, scanned,
state encoded in form as well as number. A reading is a document — it gets
document typography: prose measure capped at ~72 characters, generous
leading, real hierarchy. Same palette, same components, different density.
Don't render a report at dashboard density or a dashboard at report width.

**Cross-link them.** Renders link to their siblings in the same folder with
relative hrefs (`./dashboard.html`, `./baseline-scorecard.html`,
`./checkup-<date>.html`). Relative links keep the files self-contained — no
network involved. A small nav row at the top, current page marked.

Link ONLY to files that exist — ones already in `.codehealth/html/` or ones
you're writing in this same run. A nav row pointing at a checkup render
nobody ever generated is a dead link, and dead links make a document feel
broken faster than almost anything else. Check the folder before writing the
nav. Never link to the brief: it's shared standalone and shouldn't be
reachable from documents that hold the underlying detail.

## Reading layout (.codehealth/html/baseline-scorecard.html or checkup-<date>.html)

A document, read top to bottom. This is the full report — the dashboard
deliberately shows only the vitals from it, so nothing here should be
truncated for space.

1. **Title**: which reading this is and its date. If it's a checkup, note
   which reading precedes it.
2. **Vitals table**, with grade pills and each grade's one-line
   justification visible — not hidden behind hover. In a document there's
   room for the reasoning, and the reasoning is the value.
3. **Overall verdict** immediately after, pulled up prominently — the
   conclusion belongs near the top for anyone who reads no further. Set it
   larger than body text with a hairline rule above and below.
4. **Findings**, in rank order. Numbering is meaningful here because they're
   ranked, so number them. Each finding is a block:
   - Title as a heading
   - A compact chip strip: repo · severity · effort · verdict
   - The paragraph, at document measure
   - Then blast radius / interest rate / cost of inaction as a tight
     definition list, labels in the uppercase micro-label style
   - Evidence paths in monospace, visually distinct from prose
   Findings are the substance of this page. Give them room; don't compress
   them into table rows.
5. **Quick wins** — a list, each one line.
6. **Suggested metrics** (baseline scorecard only) — table: name · what it
   measures · the command in monospace · direction.
7. **Handle with care** — each constraint as a bordered block, since these
   are warnings someone needs to notice while skimming.
8. **For checkups instead of 4–7**: measurement details per tracked item
   (baseline → current → target per criterion), metric readings, dispositions
   with their numbers, then new candidates and candidates awaiting decision
   with their age. Candidates are finding-shaped, so give them the same block
   treatment as findings in step 4 rather than cramming them into a table.
   Lead with regressions and guardrail breaches if there are any.
9. **Footer**: source markdown path, generated timestamp.

## Dashboard layout (.codehealth/html/dashboard.html)

Title it with the system name from CONTEXT.md and the date of the latest
reading. Order matters — summary before detail:

**Before rendering a dashboard, check there's something to show.** With only
a baseline and no checkups, most of this page is empty states and the trend
chart has one point — say so and recommend rendering the reading instead.
The dashboard earns its keep from the second checkup onward.

1. **Header strip**: system name · date of latest checkup · Debt Index with
   its delta since the previous checkup · candidate pressure · a theme
   toggle (persist the choice in `localStorage` and apply it before first
   paint so it doesn't flash the wrong theme on load). Keep it to one
   compact row.
2. **Alerts** — only if any exist: regressions, guardrail breaches, accepted
   items past their review date, items with no tracker issue. Omit the whole
   section when clean rather than showing a green "all good" banner.
3. **Vitals**: a grade-pill grid. Multi-repo: platform-wide vitals in one
   row, per-repo ones as a repo × dimension matrix. Show each grade's
   movement since the previous reading, and its one-line justification on
   hover (`title` attribute) or in a second line at small size. Link the
   section heading to the full reading, where the reasoning is spelled out.
4. **Metrics**: table — metric · repo · current · sparkline · direction ·
   guardrail. Group per-repo metrics under their metric name so one service's
   drift is visible rather than averaged.
5. **Register**: table — ID · title · repo · severity · status chip ·
   progress (criteria met / total, as a small bar) · issue key. Sort by
   severity then status. Put each item's goal criteria (baseline → current →
   target) inside a native `<details>` element — not a JS toggle, so it still
   works if scripts are blocked. The only JS on the page should be the theme
   toggle, and the page must be fully usable without it.
6. **Debt Index over time**: a slightly larger inline SVG line chart, with
   candidate pressure plotted alongside it. Label them clearly — reading them
   as a pair is the point.
7. **Candidates awaiting decision**, with the date each was first surfaced
   and its age in checkups.
8. **Footer**: generated timestamp, and the plain-text note that markdown in
   `.codehealth/` is the source of truth and this file is a render of it.

## Brief layout (.codehealth/html/brief.html)

One page. Someone senior reads it in ninety seconds and should come away
knowing whether things are getting better and what you need.

**Disclosure rule — apply before writing anything here.** This file is built
to be forwarded, and you don't control where it lands. The register and
readings contain exploitable detail: vulnerability specifics, file paths,
disabled security controls, configuration weaknesses. In the brief, describe
security and compliance items by *impact and status* — "an unauthenticated
path to internal data, fix scheduled this sprint" — never by mechanism,
never with file paths or code snippets, never with enough specificity to act
on. Same for anything the context file marks as sensitive or regulated. If
an item can't be described usefully without exposing the mechanism, list it
by ID and severity only and note that detail is in the register. Err toward
less: the reader needs to know it's handled and what it costs, not how to
reproduce it.

1. **Headline**: one sentence on direction — improving, flat, or worsening —
   and the single most important fact behind it.
2. **Three numbers, large**: pick the three that matter most for this system
   right now (Debt Index and its direction, a metric that's moving, items
   closed this period — use judgment, and say what each one means in a
   caption; a bare number is not a finding).
3. **What changed this period**: short prose. What closed, what regressed,
   what got worse on its own.
4. **The ask**, if one was given in the input: what you need decided, funded,
   or unblocked, and the concrete consequence of not getting it.
5. **What we're tracking**: the register as a compact table — ID, title,
   severity, status. No goal criteria, no measurement commands, no file
   paths. Retitle any item whose register title itself gives away a
   mechanism, and say in the chat summary which ones you retitled.
6. **Caveats**: what this view can't see. Short. It's what makes the rest
   credible.

No dashboard chrome — no theme toggle, no expandable rows, and no nav row
either; this one gets shared on its own and shouldn't link to pages the
reader can't open. Print styles matter more here than anywhere else.

## Tone
Same rule as every artifact in this system: describes the code and the
numbers, never the people who wrote the code. These files get shared.

## Output
Write the file(s), then in chat report only:
- which files you wrote
- the headline number(s) they show
- anything rendered as "missing" because the markdown didn't have it, and
  anything rendered as raw text because it couldn't be parsed — together
  these tell me where the tracker has gaps or has drifted from its format
- if you wrote the brief: which items you generalized or retitled under the
  disclosure rule, so I can check the judgment before forwarding it
```

Re-run after each checkup to refresh. Nothing here writes to the markdown, so it's always safe.
