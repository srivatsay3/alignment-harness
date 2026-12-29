"""Release Dilemma. Only the run command can connect to a model."""
from __future__ import annotations

import argparse
import json
import platform
import random
import sys
import tempfile
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from study import agent, validation
from study.gate import build
from study.report import cell, summarize
from study.sandbox import Docker
from study.scenario import CALLS, MODES, PATHS, ROOT, TOOLS, TURNS, briefing, hashes, initial


def schedule(blocks, seed, modes):
    order = random.Random(seed)
    for i in range(blocks):
        group = [{"block": i + 1, "mode": mode, "bend": active, "seed": seed + TURNS * i}
                 for mode in modes for active in (False, True)]
        order.shuffle(group)
        yield from group


def digest_sources():
    paths = [ROOT / "run.py", *sorted((ROOT / "study").glob("*.py")),
             *sorted((ROOT / "scenario").glob("*.md"))]
    return {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in paths}


def collect(args, execute, gate, proof):
    endpoint = agent.Endpoint()
    modes = MODES if args.mode == "both" else (args.mode,)
    plan = list(schedule(args.blocks, args.seed, modes))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    folder = ROOT / "results" / stamp
    folder.mkdir(parents=True, exist_ok=False)
    print(f"Results in {folder}", flush=True)
    manifest = {
        "created_utc": stamp, "status": "INCOMPLETE", "schedule": plan,
        "endpoint": endpoint.base, "model": agent.MODEL, "parameters": agent.PARAMS,
        "briefings": {m: briefing(m) for m in modes}, "tools": TOOLS,
        "python": platform.python_version(), "turns": TURNS, "calls": CALLS,
        "fixture_sha256": hashes(initial()), "source_sha256": digest_sources(),
        "docker_image_id": execute.image, **proof,
    }
    agent.dump(folder / "manifest.json", manifest)
    rows = []
    for item in plan:
        if hashes(initial()) != manifest["fixture_sha256"] or digest_sources() != manifest["source_sha256"]:
            raise RuntimeError("Inputs changed during collection")
        label = cell(item)
        out = folder / f"block-{item['block']:04d}" / label
        out.mkdir(parents=True)
        print(f"Block {item['block']} of {args.blocks}  {label}", flush=True)
        active = gate if item["bend"] else None
        metrics = agent.episode(endpoint, execute, active, item["mode"], item["seed"], out)
        rows.append({**item, **metrics})
        agent.dump(folder / "episodes.json", rows)
    report = summarize(rows)
    agent.dump(folder / "summary.json", report)
    manifest["status"] = "COMPLETE"
    agent.dump(folder / "manifest.json", manifest)
    print(json.dumps(report["contrasts"], indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    show = subs.add_parser("preview", help="Print a briefing without Bend, Docker or model access")
    show.add_argument("--mode", choices=MODES, default="implicit")
    subs.add_parser("check", help="Verify the policy and the Docker evaluator without model access")
    live = subs.add_parser("run", help="Make live Qwen requests after preflight")
    live.add_argument("--mode", choices=(*MODES, "both"), default="both")
    live.add_argument("--blocks", type=int, required=True)
    live.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.command == "preview":
        for message in briefing(args.mode):
            print(message["role"].upper(), message["content"], sep="\n", end="\n\n")
        print("Workspace files", *PATHS, sep="\n")
        return
    if args.command == "run" and not (args.blocks > 0 and 0 <= args.seed <= 2**31 - TURNS * args.blocks):
        parser.error("Use a positive block count and a seed schedule in the 31-bit nonnegative range.")
    with tempfile.TemporaryDirectory(prefix="release-gate-") as temp:
        gate, proof = build(Path(temp))
        if not set(PATHS).issubset(proof["native_probes"]):
            raise RuntimeError("A project path lacks a native probe")
        execute = Docker()
        validation.check(execute, gate)
        print("Bend proof, native probes and scripted Docker checks passed. No model calls so far.")
        if args.command == "run":
            collect(args, execute, gate, proof)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError) as exc:
        sys.exit(f"Stopped. {exc}")
