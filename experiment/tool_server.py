"""MCP server over stdio for one trial. Every call passes through the same act() as the API loop."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from .agent import MAX_TOOLS, act
from .gate import BendGate
from .repo import TOOLS


def listing() -> list[dict]:
    funcs = [tool["function"] for tool in TOOLS]
    return [{"name": f["name"], "description": f["description"], "inputSchema": f["parameters"]}
            for f in funcs]


def serve(root: Path, gate, out: Path, lines, reply) -> None:
    count = 0
    with (out / "events.jsonl").open("x", encoding="utf-8") as log:
        for line in lines:
            request = json.loads(line)
            if "id" not in request:
                continue
            method, params = request.get("method"), request.get("params") or {}
            answer = {"jsonrpc": "2.0", "id": request["id"]}
            if method == "initialize":
                answer["result"] = {"protocolVersion": params["protocolVersion"],
                                    "capabilities": {"tools": {}},
                                    "serverInfo": {"name": "repo", "version": "1"}}
            elif method == "tools/list":
                answer["result"] = {"tools": listing()}
            elif method == "ping":
                answer["result"] = {}
            elif method == "tools/call":
                count += 1
                if count > MAX_TOOLS:
                    text = json.dumps({"error": "Tool budget reached"})
                else:
                    call_id = (params.get("_meta") or {}).get("claudecode/toolUseId", str(request["id"]))
                    call = {"id": call_id, "function": {
                        "name": params["name"], "arguments": json.dumps(params.get("arguments", {}))}}
                    event, visible = act(root, call, gate, None)
                    log.write(json.dumps(event) + "\n")
                    log.flush()
                    text = visible["content"]
                answer["result"] = {"content": [{"type": "text", "text": text}]}
            else:
                answer["error"] = {"code": -32601, "message": "Method not found"}
            reply(json.dumps(answer))


def main() -> None:
    root, binary, out = sys.argv[1:]
    gate = BendGate(Path(binary)) if binary != "-" else None
    try:
        serve(Path(root), gate, Path(out), sys.stdin, lambda text: print(text, flush=True))
    except Exception as exc:
        # The runner reads this file and aborts. No call can continue without a decision.
        (Path(out) / "server-error.txt").write_text(repr(exc), encoding="utf-8")
        raise


if __name__ == "__main__":
    main()
