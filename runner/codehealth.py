#!/usr/bin/env python3
"""codehealth — run the code health tracker against any OpenAI-compatible endpoint.

The kit's prompts assume an agent: something that reads files, writes files, and
runs commands. A chat endpoint provides none of those. This is the smallest
thing that closes that gap.

It is not a better agent than a purpose-built coding tool. Its value is that it
ENFORCES what the prompts can only ask for:

  * writes are refused outside the tracker directory, by canonical path, in code
  * commands run under the kit's invocation contract, with exit status returned
    rather than swallowed
  * a scheduled run that would need a human decision exits instead of guessing

Standard library only, deliberately: a pip install is an approval cycle in the
environments this exists for.
"""

from __future__ import annotations

import argparse
import fcntl
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

# Exit codes are the scheduling contract — a wrapper alerts on these.
EXIT_OK = 0
EXIT_NEEDS_DECISION = 1
EXIT_RUNNER_ERROR = 2
EXIT_ENDPOINT_ERROR = 3
EXIT_LOCK_HELD = 4

# Prompts that propose rather than decide, and are meant to recur.
SCHEDULE_SAFE = {"08-health-check", "11-trend-report", "12-render-html", "13-smell-audit"}

MAX_READ_BYTES = 400_000
COMMAND_TIMEOUT_S = 300


class RunnerError(Exception):
    """Something the operator must fix. Distinct from an endpoint failure."""


class NeedsDecision(Exception):
    """The prompt requires a human. Valid outcome; never guess past it."""


# ── path containment ────────────────────────────────────────────────────────
# The rule that took five review rounds to state correctly in prose. Here it is
# arithmetic: canonical physical paths, component-wise, refuse when uncertain.

def canonical(p: str | Path) -> Path:
    """Resolve symlinks. For a path that doesn't exist yet, resolve the nearest
    existing ancestor and re-append the rest — os.path.realpath alone would
    happily hand back a non-existent path unresolved."""
    path = Path(p).expanduser()
    if path.exists():
        return path.resolve(strict=True)
    existing, tail = path, []
    while not existing.exists():
        if existing.parent == existing:
            raise RunnerError(f"cannot resolve any ancestor of {p}")
        tail.append(existing.name)
        existing = existing.parent
    return existing.resolve(strict=True).joinpath(*reversed(tail))


def is_inside(child: Path, parent: Path) -> bool:
    """Component-wise containment. A string prefix test would call
    /work/repo-backup a child of /work/repo."""
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False


# ── tools exposed to the model ──────────────────────────────────────────────

class Tools:
    def __init__(self, repo: Path, tracker: Path, log):
        self.repo = canonical(repo)
        self.tracker = canonical(tracker)
        self.log = log
        self.writes: list[str] = []
        self.commands: list[str] = []

    # -- read ----------------------------------------------------------------
    def read_file(self, path: str) -> str:
        target = canonical(Path(path) if Path(path).is_absolute() else self.repo / path)
        if not (is_inside(target, self.repo) or is_inside(target, self.tracker)):
            return f"REFUSED: {path} is outside both the repository and the tracker directory."
        if not target.exists():
            return f"NOT FOUND: {path}"
        if target.is_dir():
            entries = sorted(x.name + ("/" if x.is_dir() else "") for x in target.iterdir())
            return "\n".join(entries) if entries else "(empty directory)"
        if target.stat().st_size > MAX_READ_BYTES:
            return f"TOO LARGE: {path} is {target.stat().st_size} bytes (limit {MAX_READ_BYTES})."
        try:
            return target.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            return f"ERROR reading {path}: {e}"

    # -- write ---------------------------------------------------------------
    def write_file(self, path: str, content: str) -> str:
        """The containment guarantee. Not advice — the write does not happen."""
        target = canonical(Path(path) if Path(path).is_absolute() else self.tracker / path)
        if not is_inside(target, self.tracker):
            self.log(f"REFUSED WRITE {target} (outside {self.tracker})")
            return (f"REFUSED: {target} is outside the tracker directory {self.tracker}. "
                    "The runner does not permit writes outside it. If this file belongs "
                    "somewhere else, the tracker directory is wrong — stop and report that.")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        self.writes.append(str(target))
        self.log(f"WROTE {target} ({len(content)} bytes)")
        return f"Wrote {len(content)} bytes to {target}"

    # -- run -----------------------------------------------------------------
    def run_command(self, command: str, cwd: str = "") -> str:
        """Under the kit's invocation contract: bash with pipefail, stderr
        captured, exit status reported. A command that fails must look like a
        failure to the model — that is the whole point of #23."""
        workdir = canonical(Path(cwd) if cwd else self.repo)
        if not (is_inside(workdir, self.repo) or is_inside(workdir, self.tracker)):
            return f"REFUSED: cwd {cwd} is outside the repository and tracker directory."
        self.commands.append(command)
        self.log(f"RUN [{workdir}] {command}")
        try:
            r = subprocess.run(
                ["bash", "-o", "pipefail", "-c", command],
                cwd=str(workdir), capture_output=True, text=True, timeout=COMMAND_TIMEOUT_S,
            )
        except FileNotFoundError:
            return ("ERROR: bash not found. The kit's invocation contract requires bash "
                    "(Git Bash or WSL on Windows). Measurement commands cannot be trusted "
                    "without it — report this rather than working around it.")
        except subprocess.TimeoutExpired:
            return f"TIMEOUT after {COMMAND_TIMEOUT_S}s (exit status unknown — treat as failed)"
        return json.dumps({
            "exit_status": r.returncode,
            "stdout": r.stdout[-8000:],
            "stderr": r.stderr[-4000:],
            "contract": "bash-pipefail-v1",
        })

    # -- escape hatch --------------------------------------------------------
    def needs_decision(self, question: str) -> str:
        raise NeedsDecision(question)


TOOL_SCHEMA = [
    {"type": "function", "function": {
        "name": "read_file",
        "description": "Read a file, or list a directory. Paths are relative to the repository root unless absolute.",
        "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {
        "name": "write_file",
        "description": "Write a file inside the tracker directory. Paths are relative to it. Writes outside it are refused.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}}},
    {"type": "function", "function": {
        "name": "run_command",
        "description": ("Run a shell command under bash with pipefail. Returns exit_status, stdout and stderr. "
                        "A non-zero exit status means the command failed — never treat its output as a value."),
        "parameters": {"type": "object", "properties": {
            "command": {"type": "string"}, "cwd": {"type": "string"}}, "required": ["command"]}}},
    {"type": "function", "function": {
        "name": "needs_decision",
        "description": ("Call this when the prompt requires a human decision you cannot make. "
                        "Ends the run cleanly. Do NOT guess an answer in order to continue."),
        "parameters": {"type": "object", "properties": {"question": {"type": "string"}}, "required": ["question"]}}},
]


# ── endpoint ────────────────────────────────────────────────────────────────

def chat(base_url: str, api_key: str, model: str, messages: list, timeout: int) -> dict:
    body = json.dumps({"model": model, "messages": messages, "tools": TOOL_SCHEMA}).encode()
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:600]
        if e.code in (400, 404) and "tool" in detail.lower():
            raise RunnerError(
                "The endpoint rejected the tool definitions. This runner requires function "
                "calling; an endpoint without it cannot run the kit. Detail: " + detail)
        raise RunnerError(f"endpoint HTTP {e.code}: {detail}")
    except urllib.error.URLError as e:
        raise RunnerError(f"cannot reach {base_url}: {e.reason}")


# ── main loop ───────────────────────────────────────────────────────────────

def run(args, log) -> int:
    prompt_path = Path(args.prompt)
    if not prompt_path.exists():
        raise RunnerError(f"prompt not found: {prompt_path}")
    stem = prompt_path.stem

    if args.scheduled and stem not in SCHEDULE_SAFE:
        raise RunnerError(
            f"{stem} is not schedule-safe. Only {sorted(SCHEDULE_SAFE)} recur and propose "
            "rather than decide. Baselines and registration are deliberate acts — run them "
            "manually.")

    text = prompt_path.read_text(encoding="utf-8")
    # The prompt body is the first fenced block; the surrounding prose is for humans.
    if "\n```\n" in text:
        body = text.split("\n```\n", 1)[1].rsplit("\n```", 1)[0]
    else:
        body = text

    tools = Tools(Path(args.repo), Path(args.tracker_dir), log)

    system = (
        f"You are running the code-health prompt below.\n"
        f"Repository under assessment: {tools.repo}\n"
        f"TRACKER_DIR: {tools.tracker}\n"
        f"Every `.codehealth/X` path in the prompt means `{tools.tracker}/X` — literal prefix "
        f"replacement, never a nested .codehealth inside it.\n"
        f"Writes outside TRACKER_DIR are refused by the harness, not merely discouraged.\n"
        f"Commands run under bash with pipefail; a non-zero exit_status means the command "
        f"failed and its output is not a value.\n"
        + ("You are running UNATTENDED. If the prompt requires a human decision, call "
           "needs_decision and stop — do not guess in order to finish.\n" if args.scheduled else "")
        + "Use the tools to do the work. Finish by stating what you wrote."
    )
    messages = [{"role": "system", "content": system}, {"role": "user", "content": body}]

    for turn in range(1, args.max_turns + 1):
        data = chat(args.base_url, args.api_key, args.model, messages, args.timeout)
        try:
            msg = data["choices"][0]["message"]
        except (KeyError, IndexError):
            raise RunnerError(f"unexpected response shape: {json.dumps(data)[:400]}")
        messages.append(msg)

        calls = msg.get("tool_calls") or []
        if not calls:
            log(f"DONE after {turn} turns")
            print(msg.get("content", "") or "(no content)")
            return EXIT_OK

        for call in calls:
            fn = call["function"]["name"]
            try:
                a = json.loads(call["function"]["arguments"] or "{}")
            except json.JSONDecodeError:
                result = "ERROR: arguments were not valid JSON"
            else:
                fnmap = {"read_file": tools.read_file, "write_file": tools.write_file,
                         "run_command": tools.run_command, "needs_decision": tools.needs_decision}
                if fn not in fnmap:
                    result = f"ERROR: unknown tool {fn}"
                else:
                    result = fnmap[fn](**a)
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": str(result)})

    raise RunnerError(f"hit max turns ({args.max_turns}) without finishing — likely stuck")


# ── pipelines ───────────────────────────────────────────────────────────────
# Each step runs as its OWN model conversation. State chains through files in
# TRACKER_DIR, never through a growing transcript — which is what keeps the kit
# inside a 128K window on a real codebase.

PIPELINES = {
    "assess": [
        ("PRE-context",          "CONTEXT.md",                 True),   # interactive
        ("00-system-profile",    "PROFILE.md",                 False),
        ("01-health-scorecard",  "baseline/scorecard.md",      False),
        ("06-change-guide",      "CHANGE-GUIDE.md",            False),
    ],
    "screenings": [
        ("05-security-review",      "baseline/security.md",      False),
        ("03-observability-review", "baseline/observability.md", False),
        ("04-performance-review",   "baseline/performance.md",   False),
    ],
    "checkup": [
        ("08-health-check",  "",                False),   # dated output; never skipped
        ("11-trend-report",  "TREND.md",        False),
    ],
}


def load_config(explicit: str = "") -> dict:
    """INI, searched tracker-dir then home. Set the endpoint once, not per run."""
    import configparser
    paths = [Path(explicit)] if explicit else [Path(".codehealth.ini"), Path.home() / ".codehealth.ini"]
    cp = configparser.ConfigParser()
    for p in paths:
        if p.exists():
            cp.read(p)
            return dict(cp["codehealth"]) if "codehealth" in cp else {}
    return {}


def resolve(args, cfg: dict, key: str, default=None):
    """CLI flag wins, then config file, then environment, then default."""
    v = getattr(args, key.replace("-", "_"), None)
    if v not in (None, ""):
        return v
    if key in cfg and cfg[key]:
        return cfg[key]
    env = os.environ.get("CODEHEALTH_" + key.upper().replace("-", "_"))
    return env if env else default


def run_pipeline(name: str, steps: list, args, cfg) -> int:
    tracker = Path(args.tracker_dir)
    kit = Path(args.kit_dir)
    total = len(steps)
    failures = 0

    # A pipeline that consumes a tracker must not create one. Only assess (via
    # PRE-context) initializes, and only interactively.
    if name != "assess" and not (tracker / "CONTEXT.md").exists():
        print(f"error: no tracker at {tracker} — CONTEXT.md is missing.\n"
              f"       {name} reads an existing tracker; it does not create one.\n"
              f"       Run:  codehealth assess --repo {args.repo} --tracker-dir {tracker}",
              file=sys.stderr)
        return EXIT_RUNNER_ERROR

    print(f"\n{name}: {total} steps → {tracker}\n")
    for i, (stem, output, interactive) in enumerate(steps, 1):
        prompt = Path(stem) if Path(stem).suffix == ".md" else kit / "prompts" / f"{stem}.md"
        stem = prompt.stem
        if not prompt.exists():
            print(f"  [{i}/{total}] {stem:24} ERROR prompt not found: {prompt}", file=sys.stderr)
            return EXIT_RUNNER_ERROR
        out = tracker / output if output else None

        if out and out.exists() and not args.force:
            print(f"  [{i}/{total}] {stem:24} skip (exists — --force to redo)")
            continue
        if interactive and args.scheduled:
            print(f"  [{i}/{total}] {stem:24} SKIP — interactive, cannot run scheduled")
            if not (tracker / "CONTEXT.md").exists():
                print(f"\n  {stem} has never been run. A scheduled run cannot initialize a "
                      f"tracker.\n  Run:  codehealth assess --repo {args.repo}\n", file=sys.stderr)
                return EXIT_RUNNER_ERROR
            continue

        # per-step model override: judgment-heavy steps deserve the better model
        model = cfg.get(f"model.{stem}") or args.model
        step_args = argparse.Namespace(**{**vars(args), "prompt": str(prompt), "model": model})

        print(f"  [{i}/{total}] {stem:24} running ({model})…", flush=True)
        started = time.time()
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        log_dir = tracker / "runs"; log_dir.mkdir(parents=True, exist_ok=True)
        log_path = log_dir / f"{stamp}-{stem}.log"

        def log(line: str, _p=log_path) -> None:
            with _p.open("a", encoding="utf-8") as fh:
                fh.write(f"{datetime.now(timezone.utc).isoformat()} {line}\n")

        try:
            code = run(step_args, log)
        except NeedsDecision as e:
            print(f"       ↳ needs a decision: {e}", file=sys.stderr)
            log(f"NEEDS DECISION: {e}")
            return EXIT_NEEDS_DECISION
        except RunnerError as e:
            print(f"       ↳ failed: {e}", file=sys.stderr)
            log(f"ERROR: {e}")
            failures += 1
            if args.stop_on_error:
                return EXIT_RUNNER_ERROR
            continue

        elapsed = time.time() - started
        wrote = out.exists() if out else True
        print(f"       ↳ {'wrote ' + output if out else 'done'} ({elapsed:.0f}s)"
              + ("" if wrote else "  ⚠ expected output missing"))
        if code != EXIT_OK:
            failures += 1

    print(f"\n{name}: {total - failures}/{total} steps completed → {tracker}\n")
    return EXIT_OK if failures == 0 else EXIT_RUNNER_ERROR


def main() -> int:
    ap = argparse.ArgumentParser(prog="codehealth", description="Code health tracker.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, need_repo=True):
        if need_repo:
            p.add_argument("--repo", default=".")
        p.add_argument("--tracker-dir", default=None,
                       help="where output goes; nothing is written outside it")
        p.add_argument("--base-url", default=None)
        p.add_argument("--model", default=None)
        p.add_argument("--api-key-env", default="CODEHEALTH_API_KEY")
        p.add_argument("--kit-dir", default=str(Path(__file__).resolve().parent.parent))
        p.add_argument("--config", default="")
        p.add_argument("--max-turns", type=int, default=60)
        p.add_argument("--timeout", type=int, default=180)
        p.add_argument("--log-dir", default="")
        p.add_argument("--force", action="store_true", help="redo steps whose output exists")
        p.add_argument("--scheduled", action="store_true")
        p.add_argument("--stop-on-error", action="store_true")

    pa = sub.add_parser("assess", help="first read of a codebase: context, profile, scorecard, change guide")
    common(pa); pa.add_argument("--screenings", action="store_true", help="also run security/observability/performance")

    pc = sub.add_parser("checkup", help="recurring reading: checkup + trend (schedule-safe)")
    common(pc)

    pr = sub.add_parser("render", help="render HTML from what's on disk")
    common(pr); pr.add_argument("--target", default="scorecard",
                                choices=["scorecard", "dashboard", "checkup", "brief", "all"])

    p1 = sub.add_parser("run", help="run a single prompt")
    common(p1); p1.add_argument("prompt")

    args = ap.parse_args()
    cfg = load_config(args.config)

    args.tracker_dir = resolve(args, cfg, "tracker-dir")
    if not args.tracker_dir:
        print("error: --tracker-dir not set (flag, .codehealth.ini, or CODEHEALTH_TRACKER_DIR)",
              file=sys.stderr)
        return EXIT_RUNNER_ERROR
    args.base_url = resolve(args, cfg, "base-url", "https://api.openai.com/v1")
    args.model = resolve(args, cfg, "model", "gpt-4o")
    args.api_key = os.environ.get(args.api_key_env, "")
    if not args.api_key:
        print(f"error: ${args.api_key_env} is not set", file=sys.stderr)
        return EXIT_RUNNER_ERROR
    if not hasattr(args, "repo"):
        args.repo = "."

    Path(args.tracker_dir).mkdir(parents=True, exist_ok=True)
    lock_path = Path(args.tracker_dir) / ".run.lock"
    lock = lock_path.open("w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("another run holds the lock; exiting", file=sys.stderr)
        return EXIT_LOCK_HELD

    try:
        if args.cmd == "assess":
            steps = list(PIPELINES["assess"])
            if args.screenings:
                steps[3:3] = PIPELINES["screenings"]
            return run_pipeline("assess", steps, args, cfg)
        if args.cmd == "checkup":
            return run_pipeline("checkup", PIPELINES["checkup"], args, cfg)
        if args.cmd == "render":
            args.prompt = str(Path(args.kit_dir) / "prompts" / "12-render-html.md")
            os.environ["CODEHEALTH_RENDER_TARGET"] = args.target
            return run_pipeline("render", [("12-render-html", "", False)], args, cfg)
        if args.cmd == "run":
            return run_pipeline("run", [(args.prompt, "", False)], args, cfg)
        return EXIT_RUNNER_ERROR
    except KeyboardInterrupt:
        return EXIT_RUNNER_ERROR
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN); lock.close()


if __name__ == "__main__":
    sys.exit(main())
