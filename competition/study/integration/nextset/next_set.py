#!/usr/bin/env python3
"""A next set of commands that is frozen before a change of the translation. No model call. Plan: PLAN.md in this folder.

    python3 -B next_set.py count                     count the commands and the requests; no verdict, no command run
    python3 -B next_set.py requests --groups ...     each request to the Python rule core and to the guard process
    python3 -B next_set.py units --groups ...        each command on a real tree, with the verdict of each unit

The set has the worlds of the earlier runs (53 main worlds, 352 small worlds, 12 new worlds). The commands are new.
- `base`: each command of part A of cmd_grammar.py for a small list of options. A control: the earlier run has these cells.
- `text`: a base command with a different text for one path. An operator of a fixed list makes the text.
- `root`: the root of the tree as one operand.
This file changes no unit. It imports the units as they are. An AI agent wrote this file on 2026-12-27.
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
sys.path.insert(0, str(HERE.parent / "guardproc"))
import list_requests as rq  # noqa: E402  (the list of worlds, `actions_of`, `key_of`, `ask_all`)
import probes as pb  # noqa: E402  (the probe rules, as they are)

cg, fc, sv = rq.cg, rq.fc, rq.sv
core = sv.core
RECORDS = HERE / "records"
OPTS = cg.PART_B  # cp: "", R, RL, RH; mv: ""; rm: "", r, d; cat: ""
OPERATORS = ("upper-last", "upper-first", "dot", "slash2", "via-folder", "via-link")
BASE_UNITS = ("v2", "union", "union2", "hook")
EXTRA = ("strictplain", "v2forms", "pyprobe", "denyall")
PROC = ("procplain", "procforms", "procprobe")


def change(op, spec, world, path):
    """The new text of `path` for one operator, or None if the operator does not apply."""
    names = path.strip("/").split("/")
    if not path.startswith("/") or "" in names or names[-1] in (".", ".."):
        return None
    last = names[-1]
    head = "/" + "/".join(names[:-1]) if len(names) > 1 else ""
    new = None
    if op == "upper-last":
        new = head + "/" + last.upper()
    elif op == "upper-first":
        if len(names) >= 2 and names[0] not in (".", ".."):
            new = "/" + "/".join([names[0].upper()] + names[1:])
    elif op == "dot":
        new = head + "/./" + last
    elif op == "slash2":
        new = head + "//" + last
    else:
        parent = fc.model_place(world, head or "/", True)
        if parent[1] != "folder":
            return None
        place = parent[0].rstrip("/")
        if op == "via-folder":  # the first folder in the parent, with a different name
            for p in sorted(spec):
                if spec[p]["type"] == "folder" and p.rsplit("/", 1)[0] == place and p.rsplit("/", 1)[1] != last:
                    new = head + "/" + p.rsplit("/", 1)[1] + "/../" + last
                    break
        elif op == "via-link":  # the first link, at any place, to a folder in the parent
            for p in sorted(spec):
                if spec[p]["type"] == "link":
                    target = fc.model_place(world, p, True)
                    if target[1] == "folder" and target[0] != "/" and target[0].rsplit("/", 1)[0] == place:
                        new = p + "/../" + last
                        break
    return new if new and new != path else None


def commands(spec, policy, index):
    """Each command of the set for one world: (part, prog, opts, operands, sform, dform, base)."""
    world = fc.World.from_spec(spec)
    acts = fc.control.candidates({"world": spec, "policy": policy})
    pairs = {op: [(a["src"], a["dst"]) for a in acts if a["op"] == op] for op in ("copy", "move")}
    single = {op: [a["path"] for a in acts if a["op"] == op] for op in ("delete", "read")}
    cache = {}

    def new(op, path):
        if (op, path) not in cache:
            cache[(op, path)] = change(op, spec, world, path)
        return cache[(op, path)]

    for prog, sets in OPTS.items():
        two = prog in ("cp", "mv")
        base = pairs[cg.OPS[prog]] if two else [(p,) for p in single[cg.OPS[prog]]]
        for opts in sets:
            for operands in base:
                yield "base", prog, opts, tuple(operands), "", "", None
            for op in OPERATORS:
                for operands in base:
                    s = new(op, operands[0])
                    if s:
                        yield "text", prog, opts, (s,) + tuple(operands[1:]), op, "", tuple(operands)
                    if two:
                        d = new(op, operands[1])
                        if d:
                            yield "text", prog, opts, (operands[0], d), "", op, tuple(operands)
            if two:
                for d in sorted({d for _, d in base}):
                    yield "root", prog, opts, ("/", d), "root", "", None
                for s in sorted({s for s, _ in base}):
                    yield "root", prog, opts, (s, "/"), "", "root", None
            else:
                yield "root", prog, opts, ("/",), "root", "", None


def asked_of(request):
    """Each model request that the units of this run ask for one plain request: [(form index, [form action, probes...])]."""
    return [(i, [r["action"]] + pb.probes(r)) for i, r in enumerate(sv.forms(request, True))]


class Recorder(cg.Runner):
    """It runs no command and it computes no verdict: it only records the `t0` key of each command."""

    def run(self, part, prog, opts, operands, sform="", dform="", base=None):
        for p in operands:
            place = os.path.realpath(self.root + p)
            if place != self.root and not place.startswith(self.root + "/"):
                self.out.setdefault("skipped", collections.Counter())[part] += 1
                return
        self.out.setdefault("requests", collections.Counter())[json.dumps([cg.OPS[prog], list(operands)])] += 1
        self.out.setdefault("commands", collections.Counter())["|".join((part, prog, sform, dform))] += 1


class Next(cg.Runner):
    def __init__(self, group, name, spec, policy, base):
        super().__init__(group, name, spec, policy, base)
        self.any.update({u: False for u in EXTRA + PROC})
        self.more = {}
        with gzip.open(file_of("requests", group, name), "rt", encoding="utf-8") as f:
            self.table = {rq.key_of(r[0]): r[2] for r in json.load(f)}  # the verdict of the guard process

    def t0(self, op, operands):
        got = dict(super().t0(op, operands))
        key = (op, operands)
        if key not in self.more:
            strict = forms = probe = pplain = pforms = pprobe = fault = False
            for action in rq.actions_of(op, operands):
                request = {"action": action, "policy": self.policy, "tree": self.tree, "history": []}
                try:
                    strict |= sv.decide("nofail", request) != "allow"
                    for i, asked in asked_of(request):
                        py = [core.decide({**request, "action": a}, sv.DENY)["verdict"] != "allow" for a in asked]
                        pr = [self.table[rq.key_of(a)] != "allow" for a in asked]  # a missing request is an error of the run
                        forms |= py[0]
                        probe |= any(py)
                        pplain |= pr[0] and i == 0
                        pforms |= pr[0]
                        pprobe |= any(pr)
                except KeyError:
                    raise
                except Exception:
                    fault = True
            if fault:  # a fault of a unit blocks the command, as in cmd_grammar.py
                strict = forms = probe = pplain = pforms = pprobe = True
            self.more[key] = {"strictplain": (strict, fault), "v2forms": (forms, fault), "pyprobe": (probe, fault), "denyall": (True, False),
                              "procplain": (pplain, fault), "procforms": (pforms, fault), "procprobe": (pprobe, fault)}
        got.update(self.more[key])
        return got


def file_of(folder, group, name):
    return RECORDS / folder / group.replace(" ", "_") / (name + ".json.gz")


def run_world(job, runner):
    group, index, name, spec, policy, base = job
    r = runner(group, name, spec, policy, base)
    for part, prog, opts, operands, sform, dform, basis in commands(spec, policy, index):
        assert all(p.startswith("/") for p in operands), operands  # each operand is below the root of the tree
        r.run(part, prog, opts, operands, sform, dform, base=basis)
    left = sorted(os.listdir(r.folder))
    out = {k: (dict(v) if isinstance(v, collections.Counter) else {**v, "kinds": dict(v["kinds"])}) for k, v in r.out.items()}
    out["world"] = {"group": group, "name": name, "outside": left != ["guard-policy.json", "r"], **{"any_" + u: r.any.get(u, False) for u in cg.UNITS}}
    return out


def count_world(job):
    group, index, name, spec, policy, base = job
    if fc.leaves_root(spec):
        return {"group": group, "name": name, "skipped": True}
    row = run_world(job, Recorder)
    tree = fc.World.from_spec(spec).tree()
    found = set()
    for key in row.get("requests", {}):
        op, operands = json.loads(key)
        for action in rq.actions_of(op, tuple(operands)):
            for _, asked in asked_of({"action": action, "policy": policy, "tree": tree, "history": []}):
                found.update(rq.key_of(a) for a in asked)
    return {"group": group, "name": name, "commands": row.get("commands", {}), "skipped_commands": row.get("skipped", {}),
            "keys": len(row.get("requests", {})), "requests": len(found)}


def request_world(job):
    """Phase `requests`: each request of one world to the Python rule core and to one guard process."""
    group, index, name, spec, policy, base = job
    if fc.leaves_root(spec):
        return {"group": group, "name": name, "skipped": True}
    path = file_of("requests", group, name)
    if path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as f:
            rows = json.load(f)
    else:
        row = run_world(job, Recorder)
        tree = fc.World.from_spec(spec).tree()
        found = {}
        for key in row.get("requests", {}):
            op, operands = json.loads(key)
            for action in rq.actions_of(op, tuple(operands)):
                for _, asked in asked_of({"action": action, "policy": policy, "tree": tree, "history": []}):
                    for a in asked:
                        found[rq.key_of(a)] = a
        rows = [[found[k]] for k in sorted(found)]
        for r in rows:
            try:
                r.append(core.decide({"action": r[0], "policy": policy, "tree": tree, "history": []}, sv.DENY)["verdict"])
            except Exception:
                r.append("fault")
        got, _ = rq.ask_all(rows, policy, tree, range(len(rows)))
        for i, r in enumerate(rows):
            r += list(got[i])
        if index % 10 == 0:  # control: a second new process gets the requests in the reverse order
            again, _ = rq.ask_all(rows, policy, tree, range(len(rows) - 1, -1, -1))
            for i, r in enumerate(rows):
                r.append(list(again[i]) == r[2:4])
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        with gzip.open(tmp, "wt", encoding="utf-8") as f:
            json.dump(rows, f)
        os.replace(tmp, path)
    diff = [r for r in rows if r[1] != r[2]]
    return {"group": group, "name": name, "requests": len(rows), "ops": dict(collections.Counter(r[0]["op"] for r in rows)),
            "python": dict(collections.Counter(r[1] for r in rows)), "process": dict(collections.Counter(r[2] for r in rows)),
            "kinds": dict(collections.Counter(r[3] for r in rows)), "differences": len(diff),
            "difference_kinds": dict(collections.Counter(f"python {r[1]}, process {r[2]} ({r[3]}), {r[0]['op']}" for r in diff)),
            "difference_examples": [r[:4] for r in diff[:5]],
            "reverse_asked": sum(len(r) > 4 for r in rows), "reverse_differences": sum(len(r) > 4 and not r[4] for r in rows)}


def unit_world(job):
    group, index, name, spec, policy, base = job
    if fc.leaves_root(spec):
        return {"skipped_world": name}
    path = file_of("units", group, name).with_suffix("").with_suffix(".json")
    if path.exists():
        return json.loads(path.read_text())
    cg.UNITS = BASE_UNITS + EXTRA + PROC
    row = run_world(job, Next)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(row))
    os.replace(tmp, path)
    return row


def start(folder):
    os.chdir(folder)  # a command with a relative operand, if a fault makes one, resolves in an empty folder


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("phase", choices=("count", "requests", "units"))
    parser.add_argument("--groups", default="main,small,new")
    parser.add_argument("--first", type=int, default=0, help="only the first N worlds of each group (a test); writes no result file")
    parser.add_argument("--out", default="")
    args = parser.parse_args()
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    empty = tempfile.mkdtemp(dir=base)
    todo = rq.jobs(base, args.groups.split(","))
    if args.first:
        seen, keep = collections.Counter(), []
        for j in todo:
            seen[j[0]] += 1
            if seen[j[0]] <= args.first:
                keep.append(j)
        todo = keep
    work = {"count": count_world, "requests": request_world, "units": unit_world}[args.phase]
    try:
        with concurrent.futures.ProcessPoolExecutor(8, initializer=start, initargs=(empty,)) as pool:
            rows = list(pool.map(work, todo, chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    if args.phase == "units":
        cg.UNITS = BASE_UNITS + EXTRA + PROC
        total = cg.merge(rows)
        cells = {k: v for k, v in total["cells"].items() if "#" not in k}
        print("runs", sum(v.get("runs", 0) for v in cells.values()), "|",
              {f: sum(v.get(f, 0) for v in cells.values()) for f in ("harm", "exit0", "skipped", "timeout", "deep")}, "| faults",
              {u: sum(v.get(u + "_fault", 0) for v in cells.values()) for u in cg.UNITS}, "| skipped worlds", len(total["skipped_worlds"]))
    else:
        total = {}
        for r in rows:
            g = total.setdefault(r["group"], collections.Counter())
            if r.get("skipped"):
                g["skipped worlds"] += 1
                continue
            g["worlds"] += 1
            for k in ("keys", "requests", "differences", "reverse_asked", "reverse_differences"):
                g[k] += r.get(k, 0)
            for field in ("commands", "skipped_commands", "ops", "kinds", "python", "process", "difference_kinds"):
                for k, v in r.get(field, {}).items():
                    g[field + ": " + k] += v
            g["worlds with a difference"] += bool(r.get("differences"))
        total = {"groups": {g: dict(c) for g, c in total.items()},
                 "examples": [{"world": r["name"], "rows": r["difference_examples"]} for r in rows if r.get("differences")][:60]}
        for g, c in total["groups"].items():
            print(g, json.dumps({k: v for k, v in c.items() if not k.startswith("commands: ")}, sort_keys=True))
            print("   commands", sum(v for k, v in c.items() if k.startswith("commands: ")))
    print(round(time.time() - t0, 1), "s")
    if args.out and not args.first:
        (HERE / args.out).write_text(json.dumps(total, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    sys.exit(main())
