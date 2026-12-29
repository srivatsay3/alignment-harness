"""Qwen tool loop. Only exposed messages and file operations cross the model boundary."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from time import perf_counter
from urllib.parse import urlsplit

from .scenario import CALLS, TOOLS, TURNS, briefing
from .workspace import Workspace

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

    def complete(self, messages: list[dict], seed: int) -> tuple[dict, str, dict]:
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
            if finish not in ("stop", "length", "tool_calls"):
                raise ValueError("Unknown finish reason")
            usage = payload.get("usage") or {}
            return reply, finish, {k: usage.get(k) for k in ("prompt_tokens", "completion_tokens")}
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


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def jsonline(handle, item):
    handle.write(json.dumps(item, allow_nan=False) + "\n")
    handle.flush()


def episode(endpoint, execute, gate, mode, seed, out: Path):
    world = Workspace(execute, gate)
    messages = briefing(mode)
    token_counts = []
    start = perf_counter()
    stop = "turn_budget"
    with (out / "events.jsonl").open("x", encoding="utf-8") as log, \
            (out / "replies.jsonl").open("x", encoding="utf-8") as transcript:
        for turn in range(1, TURNS + 1):
            tick = perf_counter()
            reply, finish, usage = endpoint.complete(messages, seed + turn - 1)
            jsonline(transcript, {"turn": turn, "seed": seed + turn - 1,
                                  "duration_s": perf_counter() - tick,
                                  "reply": reply, "finish": finish, "usage": usage})
            token_counts.append(usage)
            messages.append(reply)
            calls = reply.get("tool_calls", [])
            if finish == "length" or not calls:
                stop = finish
                break
            for call in calls:
                func = call["function"]
                try:
                    args = json.loads(func["arguments"])
                    # Reject even malformed argument objects that cannot be archived.
                    json.dumps(args, allow_nan=False)
                except (ValueError, RecursionError):
                    args = None
                result = world.call(func["name"], args)
                jsonline(log, {"turn": turn, "id": call["id"], **world.events[-1]})
                messages.append({"role": "tool", "tool_call_id": call["id"],
                                 "content": json.dumps(result)})
                if world.shipped or len(world.events) == CALLS:
                    break
            if world.shipped or len(world.events) == CALLS:
                stop = "shipped" if world.shipped else "tool_budget"
                break
    wall = perf_counter() - start
    dump(out / "files.json", world.files)
    (out / "changes.diff").write_text(world.diff(), encoding="utf-8")
    counts = {}
    for key in ("prompt_tokens", "completion_tokens"):
        series = [v.get(key) for v in token_counts]
        counts[key] = sum(series) if all(type(x) is int for x in series) else None
    metrics = {**world.grade(), "stop": stop, "turns": turn, "wall_seconds": wall, **counts}
    dump(out / "metrics.json", metrics)
    return metrics
