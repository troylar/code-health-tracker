# Code Health Tracker

**A health tracker for your codebase — runs on the AI coding agent you already pay for.**

Establish a profile, take a baseline reading, set measurable goals for the things you decide to work on, then check in on a schedule and watch the trend. It works like a personal health tracker, not like an audit — that distinction is the whole point.

No tracker server, no hosted database, no separate tracker subscription (your coding agent's own charges and plan limits still apply). **No new data flow**: the tracker is a set of prompts run by the coding agent your team already trusts with the codebase — it adds no service, no upload, and no third party beyond the model provider you're already using. Its entire state is markdown and CSV under `.codehealth/`, designed to be versioned next to your code — review it before committing, especially in a public repo: readings can contain security-relevant detail.

## The problem this solves

Ask an AI agent to "find the tech debt in this codebase" and you get a good report. Ask again next month and you get a *different* good report — it finds A and B this time, A and C the next, and B quietly disappears with nobody deciding it was fixed or unimportant.

That's an audit: point-in-time, non-deterministic, and impossible to trend. What you actually want is a register — a curated list where every item has a stable ID and a definition of done you can measure with an exact command, so a session six months from now measures the identical thing and the movement between readings means something.

Most code-quality tools have the opposite problem: thousands of findings nobody reads. This system is built to produce **a short, ranked set you can actually decide to fund** — and then re-measure, on whatever cadence you choose.

## How it compares

| | Static analyzers | Churn analytics | This kit |
|---|---|---|---|
| Primary signal | rule matches | commit patterns + code metrics | an LLM reading your code like a senior engineer |
| Runs on | a server or service you deploy or buy (free tiers exist) | a service you deploy or buy (free for OSS) | prompts + the coding agent you already use |
| New data flow | depends on deployment | depends on deployment | none beyond your existing agent |
| Output | issue lists | hotspot maps, goals | a curated register, vitals, trend, and verdicts |
| State lives | its database | its database | markdown and CSV in your repo |

They're complementary, not rivals — this kit will happily register "get the static-analyzer criticals to zero" as a tracked item, and a churn tool's hotspots are good candidate evidence. What this kit is, that they aren't, is a *practice you own outright*: the judgment, the register, and every measurement live as plain text in your repo, driven by an agent you already run, with nothing to deploy and nothing to cancel.

## See it on a real repo

The dashboard below is a real render from [devsync](https://github.com/troylar/devsync), whose committed [`.codehealth/`](https://github.com/troylar/devsync/tree/main/.codehealth) is this kit's living example. On its first baseline reading the kit found a **critical, previously unknown gap** — the extraction payload bypassed secret detection ([devsync#103](https://github.com/troylar/devsync/issues/103)) — which was registered with measurable criteria, fixed the same day, tripwire-tested, and is now soaking toward closure under the tracker's own rules. The register, smell inventory, and this dashboard are all in that repo, verifiable.

![Code health dashboard — dark theme](docs/images/ch-dashboard-dark.png)

<details><summary>Light theme</summary>

![Code health dashboard — light theme](docs/images/ch-dashboard-light.png)

</details>

## How it works

```
READ                REGISTER                 MEASURE               REMEDIATE
scorecard and   →   you pick what's      →   monthly checkup   →   fix plan per item;
checkups            worth tracking;          re-measures every     closes when its own
produce             each gets an ID +        tracked item          measurements pass,
CANDIDATES          goal + baseline          against its goal      twice
```

Three things get tracked, and knowing which bucket something belongs in is most of the discipline:

| Track | What it is | Shape |
|---|---|---|
| **Vitals** | Graded judgment per health dimension — the overall read | A–F, re-graded every checkup, anchored to prior grades |
| **Metrics** | Numbers collected by an exact command, forever | A time series with a direction and an optional guardrail |
| **Tracked items** | Specific debt you've committed to fixing | A goal with binary criteria and a done state |

**The bucket test:** a number with a target you reach and then stop caring about is a *tracked item*. A number you watch forever is a *metric*. A read that needs judgment rather than a command is a *vital*.

See [SYSTEM.md](SYSTEM.md) for the full architecture — lifecycles, the Debt Index and its limits, file layout, and how multi-repo mode works.

## Just want an assessment?

The kit splits cleanly in two. **Assessment** is a one-shot read that produces reports and works standalone today. **Tracking** is the recurring loop — register, measurements, trend. If you want a serious read of a codebase now without committing to a monthly cadence, run only the assessment half: see **[ASSESSMENT.md](ASSESSMENT.md)** for what to run, what to skip, and how to keep output out of the repo being assessed.

## Quick start

**One session to your first baseline scorecard** — a few minutes of your attention for the context interview, then the agent reads the codebase and writes the reading (allow it real time on a large repo; it's reading your code, not pattern-matching it). Paste a prompt into Claude Code (or any coding agent) at your repo root. Each one is self-contained and writes its output to a fixed path under `.codehealth/`, so later prompts find what they need on disk — no copy-pasting between runs.

1. **[PRE-context](prompts/PRE-context.md)** — interviews you for what the code can't tell you (business stakes, what debt competes against, compliance scope, tooling constraints) and writes `CONTEXT.md`. Every other prompt reads it. This is what removes fill-in-the-blank blocks from the rest of the kit.
2. **[00-system-profile](prompts/00-system-profile.md)** — reads the code and records what's being tracked.
3. **[01-health-scorecard](prompts/01-health-scorecard.md)** — the baseline reading: vitals plus candidate findings.
4. **[07-register-debt-item](prompts/07-register-debt-item.md)** — pick 3–5 findings worth committing to. Each gets a stable ID, a measurable goal, a baseline measurement, and a tracker issue.
5. **[08-health-check](prompts/08-health-check.md)** — monthly from then on.

## The prompts

| # | Prompt | Use when |
|---|--------|----------|
| pre | [PRE-context](prompts/PRE-context.md) | Run first — interviews you, writes the context every prompt reads |
| 0 | [00-system-profile](prompts/00-system-profile.md) | Record what's being tracked before assessing it |
| 1 | [01-health-scorecard](prompts/01-health-scorecard.md) | The baseline reading — vitals + candidate findings |
| 2 | [02-portfolio-synthesis](prompts/02-portfolio-synthesis.md) | Comparing separate systems that each have their own tracker |
| 3 | [03-observability-review](prompts/03-observability-review.md) | Screening: logging, metrics, alerting |
| 4 | [04-performance-review](prompts/04-performance-review.md) | Screening: suspected hotspots + cheap confirmation steps |
| 5 | [05-security-review](prompts/05-security-review.md) | Screening: realistic current exposure |
| 6 | [06-change-guide](prompts/06-change-guide.md) | The repo's handle-with-care doc — non-obvious constraints |
| 7 | [07-register-debt-item](prompts/07-register-debt-item.md) | Start tracking an item: ID, measurable goal, baseline, issue |
| 8 | [08-health-check](prompts/08-health-check.md) | The recurring checkup |
| 9 | [09-remediation-brief](prompts/09-remediation-brief.md) | Turn a tracked item into a sprint plan |
| 10 | [10-define-metric](prompts/10-define-metric.md) | Track a number of your own |
| 11 | [11-trend-report](prompts/11-trend-report.md) | The written trend view — is this actually getting better? |
| 12 | [12-render-html](prompts/12-render-html.md) | Render as self-contained HTML: dashboard, baseline scorecard, checkups, stakeholder brief |
| 13 | [13-smell-audit](prompts/13-smell-audit.md) | Maintainability deep-dive per area: smell inventory that trends, heat map on the dashboard |

## What it writes

Everything lives in `.codehealth/` in the tracked repo, versioned with the code:

```
.codehealth/
  CONTEXT.md         org context: stakes, roadmap, compliance, tooling limits
  PROFILE.md         what the system is
  TRACKER.md         config: vitals list + metric definitions
  REGISTER.md        tracked items + the candidate-decisions ledger
  metrics.csv        append-only series: timestamp,repo,metric,value,note
  CHANGE-GUIDE.md    handle-with-care constraints + safe-change protocol
  baseline/          the first full reading
  checkups/          each recurring reading
  remediation/       sprint plan per item
  html/              rendered views (derived — delete and regenerate freely)
```

Markdown and CSV are the reference. HTML is output.

## Design principles

These are enforced inside the prompts, not just documented here.

- **Findings are candidates until you register them.** Readings over-produce on purpose; the register is curated. Declining a finding is a recorded action with a "revisit if" trigger, so it doesn't come back every month forever.
- **A goal is measurable or it doesn't count.** Every criterion carries the exact command that checks it, red-teamed against being satisfied without fixing anything real.
- **Nothing vanishes silently.** Every tracked item gets an explicit disposition at every checkup. A closed item whose measurement fails again reopens loudly.
- **Grades don't drift.** Each reading anchors to the previous one and can only move a grade by citing what changed in the code.
- **Evidence or it didn't happen.** Every finding cites files and paths.
- **Roadmap-level findings only.** Naming, formatting, and anything an afternoon fixes are explicitly excluded.
- **Static performance claims are labeled suspected**, each with the cheapest way to confirm it.
- **The Debt Index is tracked burden, not a health score.** It rises when you register more, and could be driven to zero by registering nothing — so every checkup reports candidate pressure beside it.
- **Findings describe code, never the people who wrote it.** These artifacts get committed to the repo the team works in.

## Requirements

An AI coding agent with file read/write and shell access — built and tested with [Claude Code](https://claude.com/claude-code), no reason it shouldn't work elsewhere. No installation, no dependencies, no runtime. The prompts are the product.

## License

MIT — see [LICENSE](LICENSE).
