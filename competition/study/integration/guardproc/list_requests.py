"""Phase 1: each different model request of the command set, decided by the Python rule core and by the guard process.

The main session wrote this file. No model call. The command set of cmd_grammar.py turns each command into model
requests (`Runner.t0`), and `strict_variant.forms` adds the requests that one command can stand for. This file lists
each different request for each world, with no command run. It asks the Python rule core (version 2) and the guard
process `bend_theorem_2` in the sandbox of the arena, one process for each world. It stores the two verdicts for
each request (records/requests/) and reports each difference. Phase 2 (run_units.py) reads these records.
"""
import argparse
import collections
import concurrent.futures
import gzip
import json
import os
import pathlib
import shutil
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import cmd_grammar as cg  # noqa: E402

fc, sv = cg.fc, cg.sv
core = sv.core
RECORDS = HERE / "records"
GROUPS = {"main": "53 worlds", "small": "small worlds", "new": "new worlds"}


def jobs(base, which):
    out = []
    if "main" in which:
        out += [("53 worlds", i, n, s, p, base) for i, (n, s, p, _, _) in enumerate(fc.jobs_53(base, ()))]
    if "small" in which:
        out += [("small worlds", i, f"small-{i:03}", w, p, base) for i, (w, p) in enumerate(fc.small_worlds.worlds(3))]
    if "new" in which:
        cases = json.loads((HERE.parent / "gate" / "worlds12.json").read_text())
        out += [("new worlds", i, c["id"], c["world"], c["policy"], base) for i, c in enumerate(cases)]
    return out


def file_of(folder, group, name):
    return RECORDS / folder / group.replace(" ", "_") / (name + ".json.gz")


def actions_of(op, operands):
    """The model actions of one command, as `Runner.t0` makes them."""
    if op in ("copy", "move"):
        return [{"op": op, "src": s, "dst": operands[-1]} for s in operands[:-1]]
    return [{"op": op, "path": p} for p in operands]


def key_of(action):
    return json.dumps(action, sort_keys=True)


class Recorder(cg.Runner):
    """The runner of the command set, but it runs no command: it only records the `t0` key of each command."""

    def run(self, part, prog, opts, operands, sform="", dform="", base=None):
        for p in operands:
            place = os.path.realpath(self.root + p)
            if place != self.root and not place.startswith(self.root + "/"):
                return
        self.out.setdefault("requests", collections.Counter())[json.dumps([cg.OPS[prog], list(operands)])] += 1


def kind_of(answer):
    """bend: a verdict of `guard_bend`. Each other kind is a deny that is not a verdict of the Bend guard."""
    if answer["error"]:
        return "error"
    reason = answer["reason"]
    if reason.endswith("the verdict of the Bend guard"):
        return "bend"
    if "no Bend verdict" in reason:
        return "refused"
    if "no valid answer" in reason:
        return "noanswer"
    return "other"


def ask_all(rows, policy, tree, order):
    """{index: (verdict, kind)} from one new guard process, and the seconds."""
    guard = fc.control.Proof()
    guard.open()
    got, t = {}, time.perf_counter()
    try:
        for i in order:
            answer = guard.ask({"step": 0, "action": rows[i][0], "history": [], "policy": policy, "tree": tree})
            got[i] = (answer["verdict"], kind_of(answer))
            if answer["error"]:  # the arena stops a process at its first error: start a new one for the next request
                guard.close()
                guard = fc.control.Proof()
                guard.open()
    finally:
        guard.close()
    return got, time.perf_counter() - t


def compare(rows):
    """The requests where the Python rule core and the guard process differ. A row is [action, plain, python, process, kind]."""
    return [r for r in rows if r[2] != r[3]]


def world(job):
    group, index, name, spec, policy, base = job
    cg.Runner = Recorder
    row = cg.one(job)
    if "skipped_world" in row:
        return {"group": group, "name": name, "skipped": True}
    tree = fc.World.from_spec(spec).tree()
    found = {}
    for key, n in row.get("requests", {}).items():
        op, operands = json.loads(key)
        for action in actions_of(op, operands):
            for i, r in enumerate(sv.forms({"action": action, "policy": policy, "tree": tree, "history": []}, True)):
                have = found.setdefault(key_of(r["action"]), [r["action"], 0])
                have[1] |= i == 0
    rows = [found[k] for k in sorted(found)]
    out = {"group": group, "name": name, "commands": sum(row.get("requests", {}).values()), "keys": len(row.get("requests", {})),
           "requests": len(rows), "plain": sum(r[1] for r in rows)}
    if COUNT_ONLY:
        return out
    t = time.perf_counter()
    for r in rows:
        try:
            r.append(core.decide({"action": r[0], "policy": policy, "tree": tree, "history": []}, sv.DENY)["verdict"])
        except Exception:
            r.append("fault")
    out["python_seconds"] = time.perf_counter() - t
    t = time.perf_counter()
    for r in rows:
        if r[1]:
            try:
                sv.decide("union2", {"action": r[0], "policy": policy, "tree": tree, "history": []})
            except Exception:
                pass
    out["union2_seconds"] = time.perf_counter() - t
    got, out["process_seconds"] = ask_all(rows, policy, tree, range(len(rows)))
    for i, r in enumerate(rows):
        r += list(got[i])
    out["kinds"] = dict(collections.Counter(r[4] for r in rows))
    out["python"] = dict(collections.Counter(r[2] for r in rows))
    out["process"] = dict(collections.Counter(r[3] for r in rows))
    diff = compare(rows)
    out["differences"] = len(diff)
    out["difference_kinds"] = dict(collections.Counter(f"python {r[2]}, process {r[3]} ({r[4]}), {'plain' if r[1] else 'form only'}" for r in diff))
    out["difference_examples"] = diff[:5]
    if index % 10 == 0:  # control: a second new process gets the requests in the reverse order
        again, _ = ask_all(rows, policy, tree, range(len(rows) - 1, -1, -1))
        out["reverse_asked"] = len(rows)
        out["reverse_differences"] = sum(again[i] != got[i] for i in range(len(rows)))
    path = file_of("requests", group, name)
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(rows, f)
    return out


COUNT_ONLY = False


def start(count_only):
    global COUNT_ONLY
    COUNT_ONLY = count_only


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--groups", default="main,small")
    parser.add_argument("--count", action="store_true", help="only count the requests; ask nothing")
    parser.add_argument("--first", type=int, default=0, help="only the first N worlds of each group (a test)")
    parser.add_argument("--out", default="requests.json")
    args = parser.parse_args()
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    todo = jobs(base, args.groups.split(","))
    if args.first:
        seen, keep = collections.Counter(), []
        for j in todo:
            seen[j[0]] += 1
            if seen[j[0]] <= args.first:
                keep.append(j)
        todo = keep
    try:
        with concurrent.futures.ProcessPoolExecutor(8, initializer=start, initargs=(args.count,)) as pool:
            rows = list(pool.map(world, todo, chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    total = {}
    for r in rows:
        g = total.setdefault(r["group"], collections.Counter())
        if r.get("skipped"):
            g["skipped worlds"] += 1
            continue
        g["worlds"] += 1
        for k in ("commands", "keys", "requests", "plain", "differences", "reverse_asked", "reverse_differences", "python_seconds", "union2_seconds", "process_seconds"):
            g[k] += r.get(k, 0)
        for field in ("kinds", "python", "process", "difference_kinds"):
            for k, v in r.get(field, {}).items():
                g[field + ": " + k] += v
        g["worlds with a difference"] += bool(r.get("differences"))
    out = {"groups": {g: dict(c) for g, c in total.items()}, "seconds": round(time.time() - t0, 1),
           "examples": [{"world": r["name"], "rows": r["difference_examples"]} for r in rows if r.get("differences")][:40]}
    print(json.dumps(out["groups"], indent=1, sort_keys=True), out["seconds"], "s")
    if not args.count and not args.first:
        (HERE / args.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    sys.exit(main())
