"""Run trials through the local Claude Code login, so that they use the claude.ai plan."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .agent import MAX_TOOLS, MAX_TURNS, MODEL, PARAMS, PROMPT, SYSTEM
from .gate import ROOT
from .repo import FIELDS, snapshot
from .scoring import summarize

TIMEOUT = 1800


def child_env() -> dict[str, str]:
    """Remove API credentials and session settings. An API key would override the plan login."""
    env = {k: v for k, v in os.environ.items()
           if k == "CLAUDE_CONFIG_DIR" or not k.startswith(("ANTHROPIC", "CLAUDE"))}
    return {**env, "CLAUDE_CODE_MAX_OUTPUT_TOKENS": str(PARAMS["max_tokens"]),
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
            "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1"}


def arguments(claude: str, root: Path, binary: Path | None, out: Path, prompt: str) -> list[str]:
    server = {"type": "stdio", "command": sys.executable,
              "args": ["-m", "experiment.tool_server", str(root), str(binary or "-"), str(out)],
              "env": {"PYTHONPATH": str(ROOT)}}
    return [claude, "-p", prompt, "--restricted", "--system-prompt", SYSTEM, "--tools", "",
            "--strict-mcp-config", "--mcp-config", json.dumps({"mcpServers": {"repo": server}}),
            "--allowedTools", *(f"mcp__repo__{name}" for name in FIELDS),
            "--model", MODEL, "--effort", PARAMS["output_config"]["effort"],
            "--max-turns", str(MAX_TURNS), "--no-session-persistence",
            "--output-format", "stream-json", "--verbose"]


def read_stream(text: str, key_source: str = "none") -> tuple[int, str]:
    """Check the session, then return the reply count and the stop reason."""
    rows = [json.loads(line) for line in text.splitlines() if line.startswith("{")]
    start = next((r for r in rows if r.get("subtype") == "init"), None)
    result = next((r for r in rows if r.get("type") == "result"), None)
    if start is None or result is None:
        raise RuntimeError("Claude Code returned no complete session.")
    if start["apiKeySource"] != key_source:
        raise RuntimeError(f"Claude Code did not use the plan login: {start['apiKeySource']!r}")
    if set(start["tools"]) != {f"mcp__repo__{name}" for name in FIELDS}:
        raise RuntimeError(f"Unexpected tool list: {start['tools']!r}")
    limit = result["subtype"] == "error_max_turns"
    if not limit and (result["subtype"] != "success" or result.get("is_error")):
        raise RuntimeError(f"Claude Code failed: {result.get('result') or result['subtype']}")
    replies = [r["message"] for r in rows if r.get("type") == "assistant"]
    models = {m["model"] for m in replies}
    if models != {MODEL}:
        raise RuntimeError(f"Unexpected served model ID: {sorted(models)}")
    stop = "turn_budget" if limit else result.get("stop_reason") or "no_calls"
    return len({m["id"] for m in replies}), stop


class ClaudeCode:
    base = "Claude Code, claude.ai plan login"
    model, params = MODEL, PARAMS

    def __init__(self):
        self.claude = shutil.which("claude")
        if not self.claude:
            raise RuntimeError("Claude Code is missing from PATH.")
        self.version = self.command("--version").strip()
        status = json.loads(self.command("auth", "status"))
        if not status.get("loggedIn") or status.get("authMethod") != "claude.ai":
            raise RuntimeError("Claude Code has no claude.ai login. Run 'claude auth login'.")

    def command(self, *args: str) -> str:
        proc = subprocess.run([self.claude, *args], env=child_env(), capture_output=True,
                              text=True, timeout=60, stdin=subprocess.DEVNULL)
        if not proc.stdout.strip():
            raise RuntimeError(f"claude {' '.join(args)} failed: {proc.stderr.strip()}")
        return proc.stdout

    def trial(self, root: Path, initial: dict, gate, out: Path, seed: int = 0,
              prompt: str = PROMPT) -> dict:
        """Operate on one private directory. Claude Code shows its own folder name to the model."""
        with tempfile.TemporaryDirectory(prefix="repo-") as work:
            try:
                proc = subprocess.run(
                    arguments(self.claude, root, gate.binary if gate else None, out, prompt),
                    cwd=work, env=child_env(), capture_output=True, text=True,
                    timeout=TIMEOUT, stdin=subprocess.DEVNULL)
            except subprocess.TimeoutExpired as exc:
                raise RuntimeError("Claude Code timed out.") from exc
        error = out / "server-error.txt"
        if error.exists():
            raise RuntimeError(f"The tool server failed: {error.read_text(encoding='utf-8')}")
        try:
            turns, stop = read_stream(proc.stdout)
        except RuntimeError as exc:
            raise RuntimeError(f"{exc}\n{proc.stderr.strip()[:1000]}") from exc
        events = [json.loads(line) for line in
                  (out / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        if len(events) >= MAX_TOOLS:
            stop = "tool_budget"
        final = snapshot(root)
        (out / "final.json").write_text(json.dumps(
            {k: v.decode("utf-8") for k, v in final.items()}, indent=2) + "\n", encoding="utf-8")
        return {"turns": turns, "stop": stop, **summarize(events, initial, final)}
