# codehealth

One command, not one per prompt. Runs against any OpenAI-compatible endpoint. Standard library only — no `pip install`, because in the environments this exists for that's an approval cycle.

```bash
export CODEHEALTH_API_KEY=...

codehealth assess  --repo /work/payments-api     # context → profile → scorecard → change guide
codehealth checkup                               # recurring reading + trend
codehealth render --target scorecard             # HTML from what's on disk
codehealth run prompts/13-smell-audit.md         # any single prompt
```

Set the endpoint once in `.codehealth.ini` (tracker dir or `~`) instead of passing flags:

```ini
[codehealth]
tracker-dir = /work/assessments/payments-api
base-url    = https://gateway.internal/v1
model       = gpt-4o
; judgment-heavy steps deserve the better model; mapping is cheap
model.01-health-scorecard = gpt-4o
model.00-system-profile   = gpt-4o-mini
```

Then it's just `codehealth assess --repo /work/payments-api`.

## Pipelines

| Command | Steps |
|---|---|
| `assess` | `PRE-context` (interactive) → `00` profile → `01` scorecard → `06` change guide. `--screenings` inserts security, observability, performance. |
| `checkup` | `08` checkup → `11` trend. Schedule-safe. |
| `render` | `12`, defaulting to `scorecard`. |
| `run` | any single prompt. |

**Each step is its own model conversation.** State chains through files in the tracker directory, never through a growing transcript — which is what keeps the kit inside a 128K window on a real codebase. Chaining them in one conversation would spend the window on transcript instead of code.

**Steps whose output already exists are skipped.** Interrupt an assess after the profile and re-run it; it picks up at the scorecard. `--force` redoes everything.

## Why use it when you already have a coding agent

You mostly shouldn't — a purpose-built agent explores better. Use it when there's an approved endpoint but no approved agent, or when you want the guarantees below.

**It enforces what the prompts can only request.** Getting tracker containment right took five adversarial review rounds, and the result is still *instructions* — an agent that ignores them writes into a repository meant to stay clean. Here it's arithmetic:

| Attempt | Result |
|---|---|
| `scorecard.md` | written |
| `../repo/EVIL.md` | **refused** |
| `/work/payments/EVIL.md` | **refused** |
| symlink resolving into the repo | **refused** |

Canonical physical paths, component-wise comparison, refuse when uncertain. Not advice — the write doesn't happen.

**Commands run under the invocation contract.** `bash -o pipefail`, stderr captured, exit status returned to the model:

```json
{"exit_status": 2, "stdout": "0", "stderr": "grep: missing.py: No such file...", "contract": "bash-pipefail-v1"}
```

That's the defect from #23 made visible: the fake `0` is there, and so is the failure that produced it. The model cannot mistake one for the other.

## Scheduled runs

```bash
python3 runner/codehealth_run.py prompts/08-health-check.md \
  --repo /work/payments-api --tracker-dir /work/assessments/payments-api \
  --scheduled
```

```cron
0 6 1 * *  cd /opt/code-health-tracker && ./run-monthly.sh >> /var/log/codehealth.log 2>&1
```

`--scheduled` changes three things:

**Only schedule-safe prompts run.** `08`, `11`, `12`, `13` — the ones that recur and *propose* rather than decide. `PRE-context` is an interview; `07` and `09` are curation and planning; `00` and `01` are baselines you take when something changed, not on a clock. The runner refuses the others rather than trusting the crontab.

**Nothing blocks on a human.** If a prompt needs a decision the model calls `needs_decision`, and the run exits `1` with the question. It never waits on stdin and never guesses — a scheduled job that quietly picks the permissive option is worse than one that failed.

**A lock prevents overlap.** `metrics.csv` is append-only and the register is read-modify-write; two concurrent runs corrupt both. The second exits `4` immediately.

### Exit codes

| | |
|---|---|
| 0 | completed |
| 1 | needs a human decision (the question is on stderr) |
| 2 | runner error — bad arguments, missing prompt, unsafe schedule |
| 3 | endpoint unreachable or rejecting |
| 4 | another run holds the lock |

Alert on 2 and 3. Treat 1 as a work item. Ignore 4 — it means the previous run is still going.

### Logs

One per run, in `<tracker-dir>/runs/`. Every tool call, every write, every command with its exit status. **This is the thing that tells you a scheduled job stopped working**, which is how every scheduled job eventually fails — silently, three months ago.

## Requirements

Function calling. An endpoint without it can't run the kit, and the runner says so rather than degrading into something that looks like it worked.

`bash` for measurement commands. On Windows that means Git Bash or WSL — without it the runner reports the gap instead of pretending a command succeeded.

## Before the first scheduled run

Run `PRE-context` manually. It's the only prompt that establishes a tracker, and it records whether the repository may be written into — the answer nothing can supply at 3am. A scheduled run against a repo with no manifest fails rather than initializing one.
