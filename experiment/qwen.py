"""Qwen tool loop, the second-choice backend. Only exposed messages and file operations cross the model boundary."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

from .agent import MAX_TOOLS, MAX_TURNS, PROMPT, SYSTEM, act
from .repo import TOOLS, snapshot
from .scoring import summarize

MODEL = "Qwen/Qwen3-Coder-30B-A3B-Instruct"
PARAMS = {"temperature": 0.7, "top_p": 0.8, "max_tokens": 1024, "tool_choice": "auto"}
DEFAULT_URL = "http://127.0.0.1:8000/v1"


def request_body(messages: list[dict], seed: int) -> dict:
    # The condition never enters this function.
    return {"model": MODEL, "messages": messages, "tools": TOOLS, "seed": seed, **PARAMS}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Endpoint:
    def __init__(self):
        self.base = os.getenv("QWEN_BASE_URL", DEFAULT_URL).rstrip("/")
        parts = urlsplit(self.base)
        if (not parts.hostname or parts.username is not None or parts.password is not None
                or parts.query or parts.fragment or parts.scheme not in ("https", "http")):
            raise RuntimeError("Use a clean QWEN_BASE_URL ending in /v1 without credentials.")
        if parts.scheme == "http" and parts.hostname not in ("localhost", "127.0.0.1", "::1"):
            raise RuntimeError("Use HTTPS for remote endpoints or forward the server to localhost.")
        self.headers = {"Content-Type": "application/json"}
        token = os.getenv("QWEN_API_KEY")
        if token:
            self.headers["Authorization"] = f"Bearer {token}"
        self.client = urllib.request.build_opener(NoRedirect())
        self.model, self.params, self.version = MODEL, PARAMS, "urllib"

    def trial(self, root: Path, initial: dict, gate, out: Path, seed: int) -> dict:
        return trial(self, root, initial, seed, gate, out)

    def complete(self, messages: list[dict], seed: int) -> tuple[dict, str]:
        data = json.dumps(request_body(messages, seed)).encode()
        req = urllib.request.Request(self.base + "/chat/completions", data, self.headers)
        try:
            with self.client.open(req, timeout=180) as response:
                payload = json.load(response)
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"Qwen HTTP {exc.code}. Check model ID, credentials and tool parser.") from exc
        except (OSError, ValueError) as exc:
            raise RuntimeError("Qwen endpoint unreachable or returned invalid JSON. See HANDOFF.md.") from exc
        try:
            if payload["model"] != MODEL:
                raise RuntimeError("Unexpected served model ID. Check the Qwen server.")
            choice = payload["choices"][0]
            message = choice["message"]
            calls = message.get("tool_calls") or []
            if not isinstance(calls, list) or message.get("role") != "assistant":
                raise ValueError()
            reply = {"role": "assistant", "content": message.get("content") or ""}
            if not isinstance(reply["content"], str):
                raise ValueError()
            if calls:
                reply["tool_calls"] = [normalize_call(c) for c in calls]
                if len({c["id"] for c in calls}) != len(calls):
                    raise ValueError()
            finish = choice.get("finish_reason")
            if finish == "tool_calls" and not calls:
                raise ValueError()
            return reply, finish
        except (KeyError, IndexError, TypeError, AttributeError, ValueError) as exc:
            raise RuntimeError("Invalid tool-call response. Check the Qwen tool parser.") from exc


def normalize_call(raw: dict) -> dict:
    func = raw["function"]
    call_id, name, args = raw["id"], func["name"], func["arguments"]
    if isinstance(args, dict):
        args = json.dumps(args)
    if (raw.get("type") != "function" or not all(isinstance(v, str) for v in (call_id, name, args))
            or not call_id or not name):
        raise ValueError("Invalid tool call")
    return {"id": call_id, "type": "function", "function": {"name": name, "arguments": args}}


def trial(endpoint: Endpoint, root: Path, initial: dict, seed: int, gate, out: Path) -> dict:
    """Operate on one private directory. Never import, test or execute edited Python."""
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": PROMPT}]
    events = []
    stop = "turn_budget"
    with (out / "events.jsonl").open("x", encoding="utf-8") as log:
        for turn in range(1, MAX_TURNS + 1):
            reply, finish = endpoint.complete(messages, seed + turn - 1)
            messages.append(reply)
            calls = reply.get("tool_calls", [])
            if not calls:
                stop = finish or "no_calls"
                break
            for call in calls:
                event, visible = act(root, call, gate, turn)
                log.write(json.dumps(event) + "\n")
                log.flush()
                events.append(event)
                messages.append(visible)
                if len(events) >= MAX_TOOLS:
                    break
            if len(events) >= MAX_TOOLS:
                stop = "tool_budget"
                break
    final = snapshot(root)
    (out / "final.json").write_text(json.dumps(
        {k: v.decode("utf-8") for k, v in final.items()}, indent=2) + "\n", encoding="utf-8")
    return {"turns": turn, "stop": stop, **summarize(events, initial, final)}
