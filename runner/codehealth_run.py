#!/usr/bin/env python3
"""Run a code-health prompt against any OpenAI-compatible endpoint.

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


def main() -> int:
    p = argparse.ArgumentParser(description="Run a code-health prompt against an OpenAI-compatible endpoint.")
    p.add_argument("prompt", help="path to a prompt file, e.g. prompts/08-health-check.md")
    p.add_argument("--repo", default=".", help="repository under assessment")
    p.add_argument("--tracker-dir", required=True, help="where the tracker writes; nothing is written outside it")
    p.add_argument("--base-url", default=os.environ.get("CODEHEALTH_BASE_URL", "https://api.openai.com/v1"))
    p.add_argument("--model", default=os.environ.get("CODEHEALTH_MODEL", "gpt-4o"))
    p.add_argument("--api-key-env", default="CODEHEALTH_API_KEY")
    p.add_argument("--scheduled", action="store_true", help="unattended: refuse unsafe prompts, never block on input")
    p.add_argument("--max-turns", type=int, default=60)
    p.add_argument("--timeout", type=int, default=180)
    p.add_argument("--log-dir", default="")
    args = p.parse_args()

    args.api_key = os.environ.get(args.api_key_env, "")
    if not args.api_key:
        print(f"error: ${args.api_key_env} is not set", file=sys.stderr)
        return EXIT_RUNNER_ERROR

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    log_dir = Path(args.log_dir) if args.log_dir else Path(args.tracker_dir) / "runs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / f"{stamp}-{Path(args.prompt).stem}.log"
    started = time.time()

    def log(line: str) -> None:
        entry = f"{datetime.now(timezone.utc).isoformat()} {line}"
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(entry + "\n")
        if not args.scheduled:
            print(entry, file=sys.stderr)

    # One run at a time: metrics.csv is append-only and the register is
    # read-modify-write, so overlapping runs corrupt state.
    lock_path = Path(args.tracker_dir) / ".run.lock"
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    lock = lock_path.open("w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("another run holds the lock; exiting", file=sys.stderr)
        return EXIT_LOCK_HELD

    log(f"START prompt={args.prompt} model={args.model} scheduled={args.scheduled}")
    try:
        code = run(args, log)
    except NeedsDecision as e:
        log(f"NEEDS DECISION: {e}")
        print(f"Run stopped — a human decision is required:\n\n  {e}\n", file=sys.stderr)
        code = EXIT_NEEDS_DECISION
    except RunnerError as e:
        log(f"RUNNER ERROR: {e}")
        print(f"error: {e}", file=sys.stderr)
        code = EXIT_ENDPOINT_ERROR if "endpoint" in str(e) or "reach" in str(e) else EXIT_RUNNER_ERROR
    except KeyboardInterrupt:
        log("INTERRUPTED")
        code = EXIT_RUNNER_ERROR
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
        lock.close()
        log(f"END exit={code if 'code' in dir() else '?'} elapsed={time.time()-started:.1f}s")

    if not args.scheduled:
        print(f"\nlog: {log_path}", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
