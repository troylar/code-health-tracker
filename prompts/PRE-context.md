# PRE — Context Interview (run first, once per repo)

**Use when:** setting up the tracker on a repo, before anything else. Produces `.codehealth/CONTEXT.md` — the organizational context the code itself can't tell you: what the system is for, what debt competes against, what tooling is actually available, what compliance applies. Every other prompt reads it automatically, which is what lets the rest of the kit run with no fill-in-the-blanks.

Pairs with [00-system-profile](00-system-profile.md): this one interviews *you*, that one reads the *code*. Run this first — its answers make the profile sharper.

Re-run it when the situation changes (new roadmap, new compliance scope, team turnover), not on a schedule.

---

```
TRACKER_DIR: .codehealth/   [any path — e.g. ../assessments/<repo>/ — when the assessed
repo must not be written into]
Throughout this prompt, `.codehealth/X` means `<TRACKER_DIR>/X` by literal prefix
replacement — NOT `<TRACKER_DIR>/.codehealth/X`. Applies to the whole document, reads
and writes alike. The tracker writes nowhere else.

**You are the initializer — establish the tracker root before anything else.**

1. Resolve the assessed repository root and TRACKER_DIR to **canonical
   physical** paths — follow symlinks (`realpath`, or `readlink -f`); an
   absolute path is not necessarily a real one. `/tmp/assess` can be a symlink
   into `/work/repo/.codehealth`, which looks external as text and lands
   inside the repository on disk. If the tracker directory doesn't exist yet,
   canonicalize its nearest existing parent and append the rest. Compare by
   path components, never by string prefix, and if resolution is uncertain,
   stop without writing.
2. **Write nothing until I have explicitly answered this:** may the tracker
   write inside the assessed repository — yes or no? Ask, and stop. Do not
   proceed on silence, on an ambiguous reply, or on an assumption from
   context. This is the only question in the kit that gates a write.
3. **The default is external-only.** Missing, unknown, skipped, ambiguous, or
   unanswered all mean external-only — only an explicit `yes` permits an
   in-repository tracker. Do not infer the answer from context or from an
   existing tracker on disk.
   Under external-only, a tracker root equal to or inside the assessed
   repository is an error —
   write nothing, say the root is invalid, stop. Note that `.codehealth/` IS
   inside the repository, so external-only always requires an explicit root;
   accepting the shipped default would defeat the entire purpose.
4. Only an explicit **yes** permits writing inside the repository, and then
   record it as `external_only: no` so later prompts know it was a decision
   rather than an omission.

Record this as the FIRST section of the context file, before any prose:

```
## Tracker manifest
assessed_repo:  <canonical physical path>
repo_identity:  <normalized origin remote — see below; or "none">
assessment_id:  <YYYY-MM-DD-HHMM>
tracker_root:   <canonical physical path>
external_only:  yes | no
```

**Deriving `repo_identity`** — it must be deterministic, or two runs of the
same prompt disagree about whether a tracker belongs here:
- Use the remote named **`origin`**. Not "the remote" — a repo can have
  several, and picking a different one each run is the same bug as having
  no check at all.
- Normalize it: strip any embedded credentials, strip a trailing `.git`,
  lowercase the host, and reduce `git@host:org/repo` and
  `https://host/org/repo` to the same `host/org/repo`. Otherwise an SSH
  clone and an HTTPS clone of one repository compare unequal.
- No `origin` → `none`. Multiple remotes → still `origin`; record the others
  in the context prose so the choice is visible, not silent.

**`assessed_repo` is what distinguishes two checkouts.** A normalized remote
is identical for every clone of a repository, so identity alone cannot tell
one working copy from another. Consumers compare **both**: remote identity
answers "is this the same project", the canonical repo path answers "is this
the same checkout". A tracker is bound to one checkout.

**Before writing, inspect TRACKER_DIR.** Empty → initialize it. Contains a
manifest for this same repository → continue. Contains a manifest for a
*different* repository, or artifacts with no manifest → stop and ask; an
external tracker directory may already belong to another repo or client, and
replacing its manifest while leaving its old reports in place produces one
tracker holding two systems' findings.

Every later prompt validates this before touching anything. Getting it wrong
here is unrecoverable downstream — no other prompt can tell which repository
a tracker belongs to.

Interview me to build the context file for this repo's code health tracker,
then write it to .codehealth/CONTEXT.md.

## How to run this
1. First, spend a few minutes reading the repo — README, package/dependency
   manifests, CI config, directory structure, any docs/ folder. Enough to
   make your questions concrete.
2. Then ask me everything below in ONE batched message, grouped as laid out.
   Where the repo already told you the answer, don't ask — state what you
   found and ask me only to confirm or correct it. Explicitly mark which
   answers you're proposing versus asking.
3. "Unknown" and "skip" are always acceptable answers. Record them as
   unknown rather than guessing — a context file that admits gaps is more
   useful than one that invents confidence.
4. Then write the file. Don't ask follow-up rounds unless an answer was
   genuinely ambiguous in a way that changes the file.

## What to collect

**Scope — what the tracker covers** (ask this first)
- Is this one repo, or a parent directory holding several repos that make up
  one system? List the repos you find and confirm the list with me.
- If several: do they deploy together and share a team and roadmap (→ one
  tracker at the parent, repos as a dimension), or are they independent
  products that happen to sit side by side (→ a separate tracker per repo)?
- Record the answer as `Scope:` at the top of the context file — single-repo
  or multi-repo with the repo list. Every other prompt reads it to know
  whether to walk one codebase or several.

**The system and its stakes**
- What this system does, in business terms, and who depends on it
- For multi-repo: what each repo is responsible for, and how they talk to
  each other (shared datastores, APIs, queues, common libraries) — the seams
  are where cross-repo debt lives
- The 2–4 flows where a failure hurts most, described the way the business
  would describe them (not the way the code is organized)
- What "bad" looks like here: an outage, wrong data, a compliance finding, a
  slow page — rank what the organization actually fears

**What debt competes against**
- Current roadmap priorities for the next quarter or two
- Whether there's a standing allocation for debt work (a percentage of
  capacity, a hardening epic, dedicated time) or whether every debt item has
  to win against a feature. THIS CHANGES THE RANKING — with an allocation,
  the question stops being "does this beat a feature" and becomes "does this
  earn the capacity we already committed"
- Any deadline or commitment that makes certain areas untouchable right now

**Exposure and obligations**
- Internet-facing, internal-only, or mixed
- What sensitive data it touches (PII, financial, health, none)
- Compliance regimes that apply, and any audit or review gates code has to
  pass before release

**Operating reality**
- What monitoring/observability is supposed to exist (the platforms, not the
  code) so gaps between intent and reality are legible
- Known symptoms: user-reported slowness, timeouts, recurring incidents,
  cost surprises
- Rough scale: traffic, data volumes, number of users — orders of magnitude
  are fine and useful

**Tooling and environment constraints** (this one matters more than it looks)
- Where development happens: local machines, VDI, containers; which OS
- What tooling is actually available and allowed — test runners, coverage
  tools, dependency scanners, database access, profilers
- Anything blocked or gated: restricted package installs, approval processes,
  network limits, quality gates already enforced in CI (coverage thresholds,
  security scanners) and what they're set to
- For multi-repo: whether tooling differs between repos (different test
  runners, different languages, one repo with no test suite at all) — this
  determines whether a metric can be system-wide or has to be per-repo
- Ask me directly: what CANNOT be run in this environment? Every measurement
  the tracker records has to be runnable here, so a constraint you don't know
  about becomes a broken measurement later

**Issue tracking**
- Tracker in use, project key, and the issue hierarchy convention
- Required fields, mandatory links, or workflow states that a created issue
  must satisfy
- Any labeling convention for debt work

**People and knowledge** — ask me these; they change how findings rank.
**Do not write names or person-level claims into the file.** CONTEXT.md is
committed where the team reads it, and "knowledge sits with one person" is a
statement about a colleague once it's in version control.
- Who to ask about which area (for my use during the run — not recorded)
- Whether any area carries concentrated knowledge risk. Record only the
  **property of the situation** — "this area has concentrated knowledge
  risk" — never who, and never a judgment about anyone's coverage or
  availability.
- Whether the people who built this are still reachable (record as
  reachable / not reachable; no names)

## Write the file
Write .codehealth/CONTEXT.md, dated at the top, organized under the same
headings above. Rules for the file itself:
- Record uncertainty as uncertainty. "Unknown — nobody could confirm" is a
  legitimate and useful entry.
- Separate fact from inference: mark anything you concluded from the repo
  rather than heard from me.
- Keep it to about two pages. This is context for other prompts to read, not
  a document anyone reads for pleasure.
- Write it so it stays true for a quarter or two, not a week. Skip anything
  that will be stale next sprint.
- Tone: describes the system and the situation, never judges the people. This
  file is committed to the repo and the whole team can read it.

Then tell me, in chat: the three answers that will most change how the
tracker ranks things, and anything I said that you think is worth
double-checking with someone else.
```

Every prompt in this kit reads `.codehealth/CONTEXT.md`, so you fill this in once and never paste context again. It is **required**: it carries the tracker manifest every later prompt validates before writing. Without it they stop rather than guessing a tracker root — which is what keeps an external tracker actually external.
