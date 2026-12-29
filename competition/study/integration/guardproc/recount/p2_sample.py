"""Reviewer check of the stored process verdicts on a sample. One guard process at a time. No model call.

    BEND_NO_TELEMETRY=1 python3 -B p2_sample.py [--main N] [--small N] [--each N]

It asks the guard `bend_theorem_2` through `control.Proof()` only (the sandbox of the arena). The policy and the tree
of each world come from p1_recount.py (the worlds file and small_worlds.worlds(3)), not from the author's runner.
"""
import argparse
import collections
import gzip
import json
import os
import pathlib
import random
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
SCRATCH = "/private/tmp/claude-501/s/901882332077/scratchpad/recount"
SEED = 20261227

os.makedirs(SCRATCH, exist_ok=True)
os.environ["TMPDIR"] = SCRATCH  # the arena makes its scratch folder for the guard in TMPDIR
tempfile.tempdir = SCRATCH
os.environ["BEND_NO_TELEMETRY"] = "1"

sys.path.insert(0, str(HERE))
import p1_recount as p1  # noqa: E402

sys.path.insert(0, str(p1.COMP / "study" / "control"))
import control  # noqa: E402  (only Proof)


def kind_of(answer):
    """The reviewer's own reading of the answer kinds, from the text of the adapter `run`."""
    if answer["error"]:
        return "error"
    reason = answer["reason"]
    if reason in ("allow: the verdict of the Bend guard", "deny: the verdict of the Bend guard"):
        return "bend"
    if "no Bend verdict" in reason:
        return "refused"
    if "no valid answer" in reason:
        return "noanswer"
    return "other"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--main", type=int, default=20)
    parser.add_argument("--small", type=int, default=40)
    parser.add_argument("--new", type=int, default=0)
    parser.add_argument("--each", type=int, default=50)
    args = parser.parse_args()
    rng = random.Random(SEED)
    chosen = []
    for group, count in (("main", args.main), ("small", args.small), ("new", args.new)):
        if not count:
            continue
        worlds = [w for w in p1.worlds_of(group) if not p1.leaves_root(w[2])]
        for w in sorted(rng.sample(worlds, count), key=lambda w: w[0]):
            chosen.append((group, w))
    total = collections.Counter()
    bad = []
    t0 = time.perf_counter()
    for group, (index, name, spec, policy) in chosen:
        folder = p1.RECORDS / p1.LABELS[group].replace(" ", "_")
        with gzip.open(folder / (name + ".json.gz"), "rt", encoding="utf-8") as f:
            rows = json.load(f)
        picks = rng.sample(range(len(rows)), min(args.each, len(rows)))  # a random order, not the order of the record
        tree = p1.tree_of(spec)
        guard = control.Proof()
        guard.open()
        if guard.p.stopped:
            print("THE GUARD DID NOT START:", guard.p.stopped)
            guard.close()
            return 1
        try:
            for i in picks:
                action, plain, python, process, kind = rows[i]
                answer = guard.ask({"step": 0, "action": action, "history": [], "policy": policy, "tree": tree})
                total["asked"] += 1
                total["asked in " + group] += 1
                total["stored verdict " + process] += 1
                total["answer now " + answer["verdict"]] += 1
                total["kind now " + kind_of(answer)] += 1
                total["plain rows"] += bool(plain)
                total["form only rows"] += not plain
                total["rows with a path that ends with / or /."] += any(v.endswith("/") or v.endswith("/.") for k, v in action.items() if k != "op")
                same = answer["verdict"] == process and kind_of(answer) == kind
                total["same verdict and kind"] += same
                total["different"] += not same
                if answer["verdict"] != python:
                    total["answer now is not the stored python verdict"] += 1
                if not same:
                    bad.append((name, rows[i], answer))
                if answer["error"]:
                    print("ERROR ANSWER", name, rows[i], answer)
                    guard.close()
                    guard = control.Proof()
                    guard.open()
        finally:
            guard.close()
        total["worlds"] += 1
        total["worlds in " + group] += 1
    print("seed", SEED, "| seconds", round(time.perf_counter() - t0, 1))
    print("worlds:", " ".join(w[1] for _, w in chosen))
    print(json.dumps(dict(sorted(total.items())), indent=1))
    for b in bad[:20]:
        print("DIFFERENT", b)
    left = [n for n in os.listdir(SCRATCH) if n.startswith("arena-scratch-")]
    print("arena scratch folders left:", left)


if __name__ == "__main__":
    sys.exit(main())
