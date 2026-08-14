# 12 — Render HTML

**Use when:** you want to look at the tracker rather than read it, or show it to someone. Reads the markdown on disk and renders self-contained HTML. Measures nothing, changes no data — safe to run any time, and re-run after every checkup.

Markdown is the reference; HTML is the output. If the two disagree, the markdown is right and the HTML is stale — re-render.

Four targets, different jobs:
- **dashboard** — operational, for you. Everything at a glance: vitals, metrics, register, trend. Scanned, not read.
- **scorecard** — the baseline reading as a full document: every grade with its justification, every finding with its reasoning, suggested metrics, handle-with-care. The most detailed artifact in the system, and the only render several of those sections appear in at all.
- **checkup** — a recurring reading as the same kind of document: what was measured, what moved, what regressed, what's newly surfaced.
- **brief** — one page for leadership. Narrative, the few numbers that matter, and what you need from them.

Scorecard and checkup share one layout and one visual treatment — they're the same kind of document reporting different readings. They're specified together under *Reading layout*, with the sections that differ called out.

**The baseline scorecard never expires.** Once checkups exist it stops being the *latest* reading, but it remains the only document holding the reasoning behind each grade, the suggested metrics, and the handle-with-care constraints — and reasoning is what makes a grade defensible six months later when someone asks why. Every `Output: all` run includes it; a standalone target (`checkup`, `brief`, `dashboard`) renders only what was asked and leaves the existing scorecard render untouched.

All renders land in `.codehealth/html/` — one folder of derived files you can delete and regenerate at will.

---

```
TRACKER_DIR: .codehealth/   [any path — e.g. ../assessments/<repo>/ — when the assessed
repo must not be written into]
ALLOW_REPOSITORY_WRITES: no
If the canonical TRACKER_DIR is equal to or inside the assessed repository, STOP
unless that line above is explicitly changed to `yes` in THIS pasted prompt.
Permission to write into the repository is never inherited from an existing
manifest — a leftover tracker from an earlier in-repo assessment would
otherwise re-grant it silently. Each paste carries its own permission.

Throughout this prompt, `.codehealth/X` means `<TRACKER_DIR>/X` by literal prefix
replacement — NOT `<TRACKER_DIR>/.codehealth/X`. Applies to the whole document, reads
and writes alike. The tracker writes nowhere else.

**Validate the tracker before reading or writing anything.** Read the
`## Tracker manifest` at the top of `.codehealth/CONTEXT.md` and confirm:
- `repo_identity` matches this repository: normalized `origin` remote —
  credentials stripped, trailing `.git` removed, host lowercased, SSH and
  HTTPS forms reduced to the same `host/org/repo`
- `assessed_repo` matches this checkout's canonical path. Identity alone
  cannot tell two clones of one repository apart, so both are required
- `tracker_root` matches the TRACKER_DIR you were given — **canonicalize the
  supplied value first** (resolve symlinks; for a path that doesn't exist yet,
  resolve its nearest existing ancestor), then compare component-for-component
  against the manifest. `../assessments/api/` and `/work/assessments/api` are
  the same directory; a literal string comparison would reject a valid run
- if `external_only: yes`, that root is NOT inside the assessed repository

A mismatch, or a missing manifest, means **stop and ask** — write nothing and
create nothing. Only [PRE-context](PRE-context.md) establishes a tracker; an
empty location here is not a first run, it means the root is wrong or a step
was skipped. Writing anyway puts findings where nobody will look, or into a
repository that was meant to stay clean.

A tracker that already contains files proves nothing by itself — it may
belong to another checkout, fork, client, or an earlier assessment. The
manifest is what proves it is this one.

## Input (fill in)
- Output: all               [or any of "dashboard" | "scorecard" | "checkup" |
                             "brief". Each is a full HTML document — rendering
                             one at a time gives noticeably better results
                             than several in one pass. "all" = dashboard +
                             scorecard + the checkup selected below + brief,
                             and always includes the scorecard even when
                             checkups exist.]
- Which checkup: latest     [or a specific checkup date, or "all", or "none".
                             "latest" means the most recent FULL checkup.
                             "all" renders every full checkup — use it to
                             backfill. If no checkup exists yet, skip that
                             target and say so — do not silently substitute
                             the scorecard for it, since the two answer
                             different questions.]

**Before finishing, check for unrendered readings.** Every render you write
embeds its source provenance in the footer (the source file's path and its
git commit, or a content hash when not committed). List the full checkups in
`.codehealth/checkups/` against the HTML in `.codehealth/html/`, and report
any checkup with no render, or whose render's embedded provenance no longer
matches the markdown — file modification times don't survive checkouts and
copies, so never use them for this. A render with no provenance embedded is
reported as stale by definition. Don't
render them unasked — a long backfill should be a choice — but never leave them
invisible. A reading that exists only as markdown because nobody happened to
render it that month is the same failure as the one the scorecard target was
added to fix, and it recurs every month without this check.
- Today's date: [date]
- For the brief — the ask: [what you want the reader to do or decide, or
  "none, this is an update"]

**Assessment-only runs: use `Output: scorecard`.** `all` includes dashboard,
checkup and brief, which read the register, metrics series and checkup
history. If the tracking prompts were deliberately skipped those inputs do
not exist, and rendering them yields empty shells — never invent contents
for a target whose source data is absent; say the target was skipped and why.

Render the code health tracker as self-contained HTML. Read everything on
disk first:
- .codehealth/CONTEXT.md · PROFILE.md · TRACKER.md · REGISTER.md
- .codehealth/metrics.csv (the full series)
- .codehealth/baseline/scorecard.md
- .codehealth/checkups/ — FULL checkups only; skip `<date>-verify-*.md`
  scoped runs, which have no vitals or index. Read **the checkup you're
  rendering** in full, whichever date that is — and the latest one in full as
  well if another target needs it. From every other checkup you only need
  vitals grades, Debt Index, and candidate pressure for the trend, so pull just
  those. After a couple of years this folder is large — don't read every file
  end to end. Rendering an older checkup from trend fields alone would produce
  a document with its measurement detail, dispositions, and candidates missing.
- .codehealth/TREND.md if it exists
- .codehealth/smells/ if it exists — AREAS.md (the area manifest),
  INVENTORY.md, the latest rollup, and the `smell.*` rows already in
  metrics.csv. Renders only; absent means the smell sections below are
  skipped entirely, not shown empty.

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
   Critically, every `<details>` must print expanded. **CSS cannot do this** —
   `open` is an HTML attribute, not a property, so no rule and no media query
   can set it. Write the attribute into the markup (`<details open>`) so the
   content is in flow by default and printing needs nothing special; a reader
   can still collapse it on screen. Add
   `@media print { details > *:not(summary) { display: block !important } }`
   as a backstop for any details element that ends up closed. Do not reach for
   JS here — it would break the rule that the theme toggle is the only script.
   This matters because a collapsed element prints as a bare summary line, so a
   printed dashboard would silently lose every item's goal criteria — the exact
   content someone printed it to discuss.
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
   **The brief is the exception, and this exception wins.** Raw fallback is for
   the dashboard and the readings, which stay internal. Never dump unparsed
   text into the brief: that file is built to be forwarded, and a malformed
   security section pasted verbatim is exactly the file paths, disabled
   controls, and vulnerability mechanisms the disclosure rule exists to keep
   out of it. In the brief, replace it with "detail omitted — this section
   could not be parsed safely" and flag it in your chat summary so it gets
   fixed in the markdown. Withholding content from the brief is safe;
   over-disclosing in it is not reversible once forwarded.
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
- *Links*: set `a, a:visited { color: var(--accent) }` globally — the plain
  `a` selector alone loses to the UA's `a:visited` rule on specificity, so
  visited links silently revert to purple, which is illegible on the dark
  ground. (Found by rendering, not by reading.)
- *Status chip*: small caps, hairline border, semantic tint.
- Tables get hairline row separators, generous cell padding (10px 14px), and
  live inside `overflow-x: auto` containers so the page never scrolls
  sideways.

**Reading-specific components.** The components above are mostly for the
dashboard; a document needs its own, or a scorecard renders as an
undifferentiated wall of prose:

- *Vitals strip*: above the vitals table, all grades as one dense row of
  pills — dimension label under each. It supplements the table, never replaces
  it: the table carries the justifications and is what a screen reader gets, so
  mark the strip `aria-hidden="true"` rather than making assistive tech read
  every grade twice.
- *Index table* (scorecard findings, or checkup candidates): a compact table —
  rank · title · repo · severity · effort · verdict — where each title anchors
  to its block below. Ten findings is a long scroll; without it, a reader who
  wants finding 7 has to hunt. Every row links. Render it only when there are
  four or more blocks to index.
- *Chip strip* (under each finding or candidate title): repo · severity ·
  effort · verdict, as small chips in one row. The mappings are fixed, because
  a chip that means one thing in March and another in April is worse than no
  chip:
  - severity — `critical` and `high` bad · `medium` caution · `low` neutral
  - effort S/M/L — **neutral, never semantic.** L is not "bad"; a quarter of
    work isn't a worse finding than a day of work, and coloring it red says
    the opposite. Monospace on a hairline-bordered neutral tint.
  - verdict — "fix before building on top of it" bad · "schedule as roadmap
    item" caution · "pay down opportunistically" and "accept and monitor"
    neutral. Keep the full verdict wording; don't abbreviate it to a single
    word, because the distinction between the four is the actual
    recommendation.
  - **Any value not in these lists renders neutral, with its text shown
    verbatim, and gets reported in your chat summary.** Checkups and later
    prompt versions can introduce vocabulary this list doesn't cover; guessing
    a color for an unrecognized verdict is how a "pay down opportunistically"
    candidate ends up looking like an emergency. Never normalize or drop an
    unknown value — show it and flag it.
- *Finding block*: rank number set large in muted ink, hanging to the left of
  the title at document widths and inline above it when narrow. Hairline rule
  above each block. For print, wrap the title and chip strip in a header group
  with `break-inside: avoid` and `break-after: avoid`, and let the body
  paginate normally with `orphans: 2` / `widows: 2`. Do not put
  `break-inside: avoid` on the whole block — a long finding then either
  overflows or forces a mostly-blank page, and CSS has no way to express "keep
  the header together but let the prose flow" from a single rule on the
  container.
- *Attribute list* (blast radius / interest rate / cost of inaction): a real
  `<dl>`, labels in the uppercase micro-label style in muted ink, values at
  body size. Two columns at wide viewports, stacked below ~700px. Not a table
  — there's one of each per finding, and a three-row table reads as data when
  it's actually prose.
- *Evidence paths*: monospace, on the raised surface with a hairline border,
  each path on its own line, `overflow-wrap: anywhere` so long paths wrap
  instead of forcing horizontal scroll. Visually quieter than the prose above
  it, not louder — it's citation, not headline.
- *Constraint block* (handle with care): hairline border on all sides with a
  caution-tinted background at low opacity. **The prose inside stays normal ink
  — not caution-colored.** The semantic-color-as-text pattern is for one-letter
  pills and two-word chips; applied to a paragraph it's both hard to read and
  the place the contrast rule below actually fails. Semantic color belongs in
  the border and the label here, not the body.
  These are the only tinted *blocks* in the document, so nothing else at block
  level gets a tint. Inline elements — grade pills, status chips, severity
  chips — remain tinted as the components above specify; the point is that a
  tinted region the width of the text column should mean exactly one thing.
- *Anchors*: every finding or candidate, and every top-level section, gets a
  lowercase `id`. One scheme, no alternatives: a registered item uses its
  register ID (`#debt-014` — that ID never changes); an unregistered finding
  uses a deterministic slug of its title (lowercase, hyphens, `-2` suffix on
  collision). Rank is display text ONLY — never part of an `id`, because rank
  is derived from order and re-ranks between readings, so an id built from it
  points at a different finding next month. Section ids are fixed slugs
  (`#vitals`, `#handle-with-care`).
  Be honest about the guarantee this buys: a pasted link keeps working as long
  as the item's ID or title is unchanged, and links resolve within one reading —
  each reading is its own file, so a link into the March checkup will always
  point into March. Add a "back to index" link at the end of each block **only
  when the index table was rendered**; below four blocks there's no index to
  return to. Give each section heading a quiet self-link.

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

A document, read top to bottom, at document density — prose measure capped at
~72 characters, generous leading, real hierarchy. This is the full report, and
the dashboard deliberately shows only the vitals from it, so **nothing here is
truncated, summarized, or collapsed for space.**

Full-width elements (the vitals strip, the index table, tables) may exceed the
prose measure; body text may not. Center the text column, let those break out
of it.

**Cover every heading in the source file.** The section lists below are the
shape a reading normally has — they are not permission to render only these.
Before you finish, walk the headings in the source markdown and account for
each one: rendered here, or deliberately not applicable to this target. Any
heading you don't recognise gets appended at the end, in source order, under its
own heading, and reported in your chat summary. This is distinct from absolute
rule 5, which covers sections whose *shape* has drifted; a cleanly written new
heading is neither malformed nor in the list below, and would otherwise be
consumed silently while you believed you had rendered everything.

**Shared spine — both scorecard and checkup:**

1. **Title**: which reading this is and its date. For a checkup, name the
   reading it's compared against and link to it if that render exists.
2. **Vitals strip**, then the **vitals table** — grade pills with each grade's
   one-line justification visible in the row, never behind hover: hover text
   doesn't exist on touch and doesn't survive printing. On a checkup, add a
   column for movement since the previous reading, using the trend-arrow
   convention and its legend.
   Multi-repo: platform-wide vitals as one table, then per-repo splits as a
   repo × dimension matrix, with a line stating which dimensions were split
   and why — that split is a deliberate decision recorded in `.codehealth/TRACKER.md`, and
   a reader who can't see it will assume the missing grades were an oversight.
3. **Overall verdict**, pulled up prominently — the conclusion belongs near the
   top for anyone who reads no further. Larger than body text, hairline rule
   above and below, at prose measure.

**Scorecard sections:**

4. **Findings index** — the index table over the findings, when there are four
   or more. Below that it's overhead.
5. **Findings**, in rank order, as finding blocks. Rank is the report's actual
   recommendation about sequence, so number them and keep the markdown's order
   exactly. Findings are the substance of this page: give them room, and never
   compress them into table rows.
6. **Quick wins** — one list item each, carrying its full source text. Don't
   trim one to fit a line; if the markdown gives a quick win a clause of
   explanation or a condition, that clause is part of it. Mark them visually as
   a distinct class from findings, since the difference (cheap and
   high-leverage, below the roadmap threshold) is why they're listed separately.
7. **Suggested metrics** — table: name · what it measures · the command in
   monospace · direction · the decision it informs. The scorecard prompt asks
   for all five, but render the fifth column only where the markdown actually
   records it — show "not recorded" for gaps and drop the column if no row has
   it. Never infer the decision a metric informs; that's analysis, not
   rendering. Note above the table that these are proposals until registered,
   so nobody reads them as things already being tracked.
8. **Handle with care** — each constraint as a constraint block.
9. **Tracker-design recommendations** — vitals the scorecard says would be
   better tracked as numbers, and dimensions missing from the default list.
   In the source these sit **inside the suggested-metrics section**, not under
   their own heading, so pull them out into their own subsection here rather
   than reporting them missing when you don't find a heading for them. They're
   the scorecard's recommendations about the tracker itself and are easy to
   lose at the tail of a long section.

**Checkup sections replace 4–9:**

4. **Regressions and guardrail breaches first**, if any exist. They're the
   reason someone opens a checkup. If there are none, say so in one line —
   here a clean result is information, unlike the dashboard's alerts section.
5. **Measurement detail per tracked item** — baseline → current → target for
   each criterion, with the criteria met/total. A table per item, or one table
   with items as row groups; don't flatten criteria away, since "2 of 3 met" is
   a status and the three criteria are the evidence.
6. **Metric readings** — current value, movement, sparkline, guardrail state.
7. **Dispositions with their numbers** — what closed, what was accepted, what
   was re-scoped, and the measurement that justified each.
8. **New candidates** and **candidates awaiting decision** with their age in
   checkups. Candidates are finding-shaped: give them full finding blocks, not
   table rows, and an index table over them when there are four or more. Age is
   the point for the awaiting-decision list — surface it as a number, and let
   the reading show plainly when something has been waiting for months.

**Footer, both:** source markdown path, generated timestamp, and a line saying
the markdown is the source of truth and this is a render of it.

## Dashboard layout (.codehealth/html/dashboard.html)

Title it with the system name from CONTEXT.md and the date of the latest
reading. Order matters — summary before detail:

**Render every section that has data; give only the history-dependent widgets
an empty state.** With a baseline and no checkups the trend chart has one point
and the movement columns have nothing to compare against — say so in place,
right where those widgets sit. But the register and the metrics table can
already be full at baseline, and **the dashboard is the only render that shows
goal criteria at all** (the readings don't carry the register; the brief
deliberately strips criteria and commands). Skipping the dashboard because
checkups are thin would therefore leave `REGISTER.md`'s criteria with no HTML
representation anywhere. Skip this target only when every one of its sources is
empty, and say which sources were empty when you do.

The dashboard becomes genuinely useful from the second checkup onward, once
movement and trend have something to show. That's a note about when to *look*
at it, not a condition on rendering it.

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
7. **Maintainability heat map** — only when `.codehealth/smells/` exists.
   **The row set is AREAS.md, status active — every active area appears,
   whether or not it was ever audited.** Per row, from the latest rollup's
   table (or computed from INVENTORY.md + metrics.csv by the same rules if
   no rollup exists yet):
   area (display name, `title`-attr the area_id) · last run_id · open ·
   systemic · trend arrow · dominant dimension · sparkline of
   `smell.open.<area_id>` from metrics.csv.
   Deterministic rules — two renders of the same state must agree:
   - counts: open = rows with state `open` (tracked_as_debt and cleared
     excluded); systemic = open rows with scope `systemic` — validated only,
     `suspected_cross_area` never counts
   - never-audited area → row reads "not audited", counts blank, no tint —
     never a reassuring zero
   - staleness comes from the rollup's cycle manifest: an area absent from
     the latest cycle renders its counts marked "stale (<last run_id>)" in
     muted ink. With NO rollup on disk there is no cycle to be stale
     against — the fallback shows each row's last run_id and applies no
     stale label at all (a label the renderer can't verify is decoration
     pretending to be data)
   - trend: the latest daily value of `smell.open.<area_id>` vs the previous
     calendar day having a value (latest row per day wins, per the kit's CSV
     rule); no prior day → "first", no arrow. Same rule, verbatim, as the
     rollup's trend column — two artifacts computing arrows differently from
     the same CSV is the bug this sentence exists to prevent
   - dominant dimension: most open rows; tie → more severity-high; still
     tied → alphabetical, marked as a tie
   - tint: scales with the SYSTEMIC count — twenty local smells are texture,
     three systemic ones are a problem; tinting on the bigger number inverts
     the signal. Three bins on the caution/bad ramp: 0 = no tint ·
     1–2 = caution tint · 3+ = bad tint, all within the ≤15%-opacity
     contrast rule.
   Each row carries its own run date — areas are audited on different days,
   so the section has no single honest date. Link the heading to the latest
   rollup when one exists; otherwise to INVENTORY.md's path as text, not a
   dead link.
8. **Candidates awaiting decision**, with the date each was first surfaced
   and its age in checkups.
9. **Footer**: generated timestamp, and the plain-text note that markdown in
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
- which files you wrote, and any target you skipped with the reason (no
  checkup exists yet, nothing to show on the dashboard)
- the headline number(s) they show
- anything rendered as "missing" because the markdown didn't have it, and
  anything rendered as raw text because it couldn't be parsed — together
  these tell me where the tracker has gaps or has drifted from its format
- any source heading you appended as unrecognised, and any chip value outside
  the defined mappings — both mean the markdown has moved and this prompt
  hasn't caught up
- any full checkup with no render, or whose render is older than its markdown
- if you wrote the brief: which items you generalized or retitled under the
  disclosure rule, so I can check the judgment before forwarding it
```

Re-run after each checkup to refresh. Nothing here writes to the markdown, so it's always safe.
