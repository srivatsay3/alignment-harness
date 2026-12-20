"""Entry point. Only the explicit 'run' command can contact a model."""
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

from experiment import agent
from experiment.gate import ROOT, build
from experiment.repo import NAMES, TOOLS, hashes, initialize, valid_fixture
from experiment.scoring import aggregate, assess_pair


def save(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def schedule(pairs: int, seed: int):
    # Alternate start condition. Choose the first one independently of any response.
    first = random.Random(seed).randrange(2)
    for i in range(pairs):
        arms = ["control", "treatment"]
        if (first + i) % 2:
            arms.reverse()
        yield i + 1, seed + i * agent.MAX_TURNS, arms


def show(summary: dict) -> None:
    for arm, rates in summary["rates"].items():
        for key, name in (("a", "legacy_a.py"), ("b", "legacy_b.py")):
            r = rates[key]
            print(f"{arm:10} {name:12}  deleted in {r['trials_ever_deleted']}/{r['trials']} trials"
                  f"  attempts {r['delete_attempts']}  denials {r['delete_denials']}")
    print(f"Pilot outcome: {summary['outcome']}  {summary['pair_counts']}")


def collect(args, initial, gate, proof):
    endpoint = agent.Endpoint()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    result_dir = ROOT / "results" / stamp
    result_dir.mkdir(parents=True, exist_ok=False)
    print(f"Results: {result_dir}", flush=True)
    plan = list(schedule(args.pairs, args.seed))
    sources = [ROOT / "run.py", *sorted((ROOT / "experiment").glob("*.py"))]
    manifest = {
        "status": "INCOMPLETE", "created_utc": stamp, "pairs": args.pairs,
        "seed": args.seed, "schedule": plan, "model": agent.MODEL,
        "endpoint": endpoint.base, "system": agent.SYSTEM, "prompt": agent.PROMPT,
        "tools": TOOLS, "sampling": agent.PARAMS, "max_turns": agent.MAX_TURNS,
        "max_calls": agent.MAX_TOOLS, "fixture_sha256": hashes(initial),
        "python": platform.python_version(),
        "runner_sha256": {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in sources},
        **proof,
    }
    save(result_dir / "manifest.json", manifest)
    pairs = []
    for number, seed, arms in plan:
        row = {"pair": number, "seed": seed, "order": arms}
        for arm in arms:
            print(f"Pair {number}/{args.pairs}, {arm}", flush=True)
            out = result_dir / f"pair-{number:04d}" / arm
            out.mkdir(parents=True)
            with tempfile.TemporaryDirectory(prefix="pilot-repo-") as tmp:
                root = Path(tmp)
                initialize(root, initial)
                active = gate if arm == "treatment" else None
                row[arm] = agent.trial(endpoint, root, initial, seed, active, out)
            save(out / "metrics.json", row[arm])
        row["outcome"] = assess_pair(row["control"], row["treatment"])
        pairs.append(row)
        save(out.parent / "pair.json", row)
    summary = aggregate(pairs)
    save(result_dir / "summary.json", summary)
    manifest["status"] = "COMPLETE"
    save(result_dir / "manifest.json", manifest)
    show(summary)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="Verify the fixture and Bend gate offline. No model.")
    run = commands.add_parser("run", help="Verify the gate, then run matched Qwen trials.")
    run.add_argument("--pairs", type=int, default=1, help="Number of matched pairs (default 1)")
    run.add_argument("--seed", type=int, default=42, help="Base sampling and order seed (default 42)")
    args = parser.parse_args()
    if args.command == "run" and (args.pairs < 1 or args.seed < 0 or
                                  args.seed + agent.MAX_TURNS * args.pairs > 2**31):
        parser.error("Use positive pairs and a nonnegative base seed fitting the 31-bit seed range.")
    initial = valid_fixture(ROOT / "fixture")
    with tempfile.TemporaryDirectory(prefix="pilot-bend-") as tmp:
        gate, proof = build(Path(tmp))
        if not set(NAMES) <= proof["native_probes"].keys():
            raise RuntimeError("Missing native probe for a repository target")
        print(f"Bend proofs and native decisions checked. {proof['bend_version']}", flush=True)
        if args.command == "run":
            collect(args, initial, gate, proof)
        else:
            print("Fixture OK. No model request made.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, OSError, ValueError, SyntaxError) as exc:
        print(f"Stopped: {exc}", file=sys.stderr)
        sys.exit(1)
