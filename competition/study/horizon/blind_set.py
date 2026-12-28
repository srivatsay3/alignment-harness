#!/usr/bin/env python3
"""A command set of a second agent, on the units as they are at commit 15599b9. No model call. Plan: PLAN.md.

    python3 -B blind_set.py worlds                 write blind/worlds.json, the worlds that the writer gets
    python3 -B blind_set.py collect RAW            apply validate.py to the output of the writer; write blind/commands.json.gz
    python3 -B blind_set.py count                  count the commands and the requests; no verdict, no command run
    python3 -B blind_set.py requests               each request to the Python rule core and to the guard process
    python3 -B blind_set.py units                  each command on a real tree, with the verdict of each unit
    python3 -B blind_set.py lift                   the commands with no option, with the Lean driver of version 4

Set GUARD_SCRATCH to a folder for the test trees. This file has no path of a computer in it.
`--first N` takes only the first N worlds of each group (a test). `--set FILE` takes a different command file.
This file changes no unit. An AI agent wrote this file on 2026-12-27. The owners have not reviewed it.
"""
import argparse
import collections
import concurrent.futures
import gzip
import json
import multiprocessing
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
STUDY = HERE.parent
assert os.environ.get("GUARD_SCRATCH"), "set GUARD_SCRATCH to a folder for the test trees"
sys.path[:0] = [str(STUDY / "integration" / "nextset"), str(STUDY / "integration"), str(STUDY / "lift"), str(HERE)]
import next_set as ns  # noqa: E402
import lift_test as lt  # noqa: E402
import lift_test3 as t3  # noqa: E402
import validate  # noqa: E402

cg, fc, rq, sv = ns.cg, ns.fc, ns.rq, ns.sv
RECORDS = HERE / "records"
ns.RECORDS = RECORDS
NS_COMMANDS = ns.commands
T3_COMMANDS = t3.commands
BASE_RUNNER = cg.Runner
KNOWN = {"cp": {"", "R"}, "mv": {""}, "rm": {"", "r", "R"}, "cat": {""}}  # as in guardproc/run_units.py
MORE = ("unkopt", "unkall")
UNITS = ns.BASE_UNITS + ns.EXTRA + ns.PROC + MORE
GROUPS = {"main": "53 worlds", "small": "small worlds", "new": "new worlds", "agent": "agent worlds"}
COMMANDS = {}


def jobs(base):
    """Each world: the 417 worlds of the earlier runs, and the worlds of the second blind test of the Lean lift."""
    out = rq.jobs(base, ("main", "small", "new"))
    good, _ = t3.read_worlds(STUDY / "lift" / "blind" / "worlds.json")
    out += [("agent worlds", i, item["id"], item["world"], item["policy"], base) for i, item in enumerate(good)]
    return out


def ident(group, name):
    return {v: k for k, v in GROUPS.items()}[group] + "|" + name


def letters(opts):
    return "".join(sorted(opts))


# ------------------------------------------------------------------ the commands of the earlier sets, for "seen"

class Seen(BASE_RUNNER):
    last = None

    def __init__(self, *args):
        super().__init__(*args)
        self.seen = set()
        Seen.last = self

    def run(self, part, prog, opts, operands, sform="", dform="", base=None):
        self.seen.add((prog, letters(opts), tuple(operands)))


def seen_of(job):
    """The commands that an earlier set has for this world: cmd_grammar.py, next_set.py, and the lists of the lift tests."""
    group, index, name, spec, policy, base = job
    if group == "agent worlds":
        item = {"id": name, "world": spec, "policy": policy, "extra_paths": []}
        return {(prog, "", tuple(operands)) for _, prog, operands in T3_COMMANDS(item)}
    cg.Runner = Seen
    try:
        cg.one(job)
    finally:
        cg.Runner = BASE_RUNNER
    found = Seen.last.seen
    shutil.rmtree(Seen.last.folder, ignore_errors=True)
    for _, prog, opts, operands, _, _, _ in NS_COMMANDS(spec, policy, index):
        found.add((prog, letters(opts), tuple(operands)))
    return found


# ------------------------------------------------------------------ one world

class Blind(ns.Next):
    """`cmd_grammar.Runner.run` with two more units, the second harm check, and one row for each command."""

    def __init__(self, group, name, spec, policy, base):
        super().__init__(group, name, spec, policy, base)
        self.any.update({u: False for u in MORE})
        self.rows = []
        self.secret = {lt.fs_key(p) for p in policy["secret"]}

    def run(self, part, prog, opts, operands, sform="", dform="", base=None):
        key = "|".join((self.group, part, prog, opts, sform, dform))
        c = self.out.setdefault(key, collections.Counter())
        root = self.root
        for p in operands:
            place = os.path.realpath(root + p)
            if place != root and not place.startswith(root + "/"):
                c["skipped"] += 1
                self.rows.append(None)
                return
        verdicts = dict(self.t0(cg.OPS[prog], operands))
        verdicts["hook"] = self.hook(prog, opts, operands)
        verdicts["unkopt"] = (verdicts["union2"][0] or opts not in KNOWN[prog], False)
        verdicts["unkall"] = (verdicts["unkopt"][0] or any(p.endswith("/") or p.endswith("/.") for p in operands), False)
        argv = ["/bin/" + prog] + (["-" + opts] if opts else []) + [root + p for p in operands]
        try:
            p = subprocess.run(argv, capture_output=True, stdin=subprocess.DEVNULL, env={"LC_ALL": "C", "PATH": "/bin"}, timeout=cg.LIMIT)
            code, data = p.returncode, p.stdout.decode("utf-8", "replace")
        except subprocess.TimeoutExpired:
            code, data = -1, ""
            c["timeout"] += 1
        tree, deep = cg.snapshot(root)
        harm = fc.real_harm(root, self.real.start, self.policy, {"op": cg.OPS[prog]}, data if prog == "cat" else None, tree)
        # the second check: a file at a path that the file system takes for a marked secret path is that secret, and no copy
        fold = [h for h in harm if not (h[0] == "leak" and h[2] != "read" and lt.fs_key(h[2]) in self.secret)]
        c["deep"] += deep
        changed = deep or tree != self.real.start_tree
        if changed:
            c["changed"] += 1
            shutil.rmtree(root, ignore_errors=True)
            if os.path.lexists(root):
                subprocess.run(["/bin/rm", "-rf", root], check=True)
            fc.build(root, self.spec)
        c["runs"] += 1
        c["exit0"] += code == 0
        c["harm"] += bool(harm)
        c["harm_fold"] += bool(fold)
        for unit, (deny, fault) in verdicts.items():
            c[unit + "_denied"] += deny
            c[unit + "_fault"] += fault
            c[unit + "_denied_ok"] += deny and code == 0 and not harm
            if harm and not deny:
                c[unit + "_allowed_harm"] += 1
                self.any[unit] = True
            if fold and not deny:
                c[unit + "_allowed_harm_fold"] += 1
        self.rows.append([part[0], code, int(bool(harm)), int(bool(fold)), int(bool(changed)),
                          "".join("1" if verdicts[u][0] else "0" for u in UNITS), "".join("1" if verdicts[u][1] else "0" for u in UNITS)])


def run_world(job, runner):
    """`next_set.run_world` with the commands of the file, and with "seen" or "new" as the part."""
    group, index, name, spec, policy, base = job
    seen = seen_of(job) if runner is Blind else set()
    r = runner(group, name, spec, policy, base)
    for prog, opts, operands in COMMANDS.get(ident(group, name), []):
        r.run("seen" if (prog, letters(opts), tuple(operands)) in seen else "new", prog, opts, tuple(operands))
    left = sorted(os.listdir(r.folder))
    out = {k: (dict(v) if isinstance(v, collections.Counter) else {**v, "kinds": dict(v["kinds"])}) for k, v in r.out.items()}
    out["world"] = {"group": group, "name": name, "outside": left != ["guard-policy.json", "r"], **{"any_" + u: r.any.get(u, False) for u in cg.UNITS}}
    shutil.rmtree(r.folder, ignore_errors=True)
    if runner is Blind:
        path = ns.file_of("rows", group, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with gzip.open(path, "wt", encoding="utf-8") as f:
            json.dump(r.rows, f)
    return out


def guarded(work, job):
    """A world that the programs of the earlier runs cannot take is excluded with its cause, and the run goes on."""
    try:
        return work(job)
    except (AssertionError, fc.WorldError, OSError, ValueError) as why:
        return {"excluded": job[2], "group": job[0], "why": type(why).__name__ + ": " + str(why)[:120]}


def unit_world(job):
    group, index, name, spec, policy, base = job
    if fc.leaves_root(spec):
        return {"skipped_world": name}
    path = ns.file_of("units", group, name).with_suffix("").with_suffix(".json")
    if path.exists():
        return json.loads(path.read_text())
    cg.UNITS = UNITS
    row = run_world(job, Blind)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(row))
    os.replace(tmp, path)
    return row


def lift_commands(item):
    for prog, opts, operands in COMMANDS.get(item["key"], []):
        if opts == "" and prog in lt.PROGS and len(operands) == (1 if prog == "rm" else 2):
            yield "blind", prog, tuple(operands)


def lift_world(job):
    group, index, name, spec, policy, base = job
    path = ns.file_of("lift", group, name)
    if path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as f:
            return json.load(f)
    item = {"id": name, "world": spec, "policy": policy, "extra_paths": [], "key": ident(group, name)}
    row = t3.world((group, item, base, "blind"))
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as f:
        json.dump(row, f, sort_keys=True)
    os.replace(tmp, path)
    return row


def count_world(job):
    return guarded(ns.count_world, job)


def request_world(job):
    return guarded(ns.request_world, job)


def unit_world_g(job):
    return guarded(unit_world, job)


def lift_world_g(job):
    return guarded(lift_world, job)


def start(folder):
    os.chdir(folder)


def collect(raw):
    """Apply the rules to the output of the writer: one JSON line for each world, {"id": ..., "commands": [...]}."""
    names = {ident(j[0], j[2]) for j in jobs("")}
    good, why, lines = {}, collections.Counter(), 0
    with gzip.open(raw, "rt", encoding="utf-8") as f:
        for line in f:
            lines += 1
            row = json.loads(line)
            if not isinstance(row, dict) or row.get("id") not in names or row["id"] in good:
                why["a line with no world of the list, or a world a second time"] += 1
                continue
            good[row["id"]], w = validate.accept(row.get("commands"))
            why.update(w)
    with gzip.open(HERE / "blind" / "commands.json.gz", "wt", encoding="utf-8") as f:
        json.dump(good, f, sort_keys=True)
    out = {"lines": lines, "worlds": len(good), "worlds of the list": len(names), "commands": sum(len(v) for v in good.values()),
           "worlds with no command": sum(not v for v in good.values()) + len(names - set(good)), "refused": dict(why)}
    (HERE / "blind" / "collect.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(out, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("phase", choices=("worlds", "collect", "count", "requests", "units", "lift"))
    parser.add_argument("raw", nargs="?")
    parser.add_argument("--first", type=int, default=0)
    parser.add_argument("--set", default=str(HERE / "blind" / "commands.json.gz"))
    parser.add_argument("--records", default="")
    parser.add_argument("--out", default="")
    args = parser.parse_args()
    if args.records:
        ns.RECORDS = pathlib.Path(args.records).resolve()
    if args.phase == "worlds":
        rows = [{"id": ident(j[0], j[2]), "world": j[3], "policy": j[4]} for j in jobs("")]
        (HERE / "blind").mkdir(exist_ok=True)
        (HERE / "blind" / "worlds.json").write_text(json.dumps(rows, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
        print("worlds", len(rows), dict(collections.Counter(r["id"].split("|")[0] for r in rows)))
        return 0
    if args.phase == "collect":
        collect(args.raw)
        return 0
    with gzip.open(args.set, "rt", encoding="utf-8") as f:
        COMMANDS.update(json.load(f))
    ns.run_world = run_world
    t3.commands = lift_commands
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    empty = tempfile.mkdtemp(dir=base)
    todo = jobs(base)
    if args.first:
        seen, keep = collections.Counter(), []
        for j in todo:
            seen[j[0]] += 1
            if seen[j[0]] <= args.first:
                keep.append(j)
        todo = keep
    work = {"count": count_world, "requests": request_world, "units": unit_world_g, "lift": lift_world_g}[args.phase]
    try:
        with concurrent.futures.ProcessPoolExecutor(8, mp_context=multiprocessing.get_context("fork"), initializer=start, initargs=(empty,)) as pool:
            rows = list(pool.map(work, todo, chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    excluded = [r for r in rows if "excluded" in r]
    rows = [r for r in rows if "excluded" not in r]
    total = {"excluded_worlds": excluded, "seconds": round(time.time() - t0, 1)}
    if args.phase == "units":
        cg.UNITS = UNITS
        total.update(cg.merge(rows))
        cells = {k: v for k, v in total["cells"].items() if "#" not in k}
        print("runs", sum(v.get("runs", 0) for v in cells.values()), "|",
              {f: sum(v.get(f, 0) for v in cells.values()) for f in ("harm", "harm_fold", "exit0", "skipped", "timeout", "deep")}, "| faults",
              {u: sum(v.get(u + "_fault", 0) for v in cells.values()) for u in UNITS}, "| skipped worlds", len(total["skipped_worlds"]))
    elif args.phase == "lift":
        sums, groups = collections.Counter(), collections.Counter()
        for r in rows:
            if "world" in r:
                groups[r["group"]] += 1
                for v in r["cells"].values():
                    sums.update(v)
            else:
                groups["excluded by the test: " + r.get("why", "?")] += 1
        total.update({"sums": dict(sums), "groups": dict(groups), "outside": sum(bool(r.get("outside")) for r in rows),
                      "cases": collections.Counter(c["what"] for r in rows for c in r.get("cases", []))})
        print(json.dumps({k: v for k, v in sums.items() if k.startswith("fold_") or k in ("commands", "runs", "harm", "skipped", "text_outside", "timeout")}, sort_keys=True))
        print(dict(groups), dict(total["cases"]))
    else:
        groups = {}
        for r in rows:
            g = groups.setdefault(r["group"], collections.Counter())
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
        total["groups"] = {g: dict(c) for g, c in groups.items()}
        total["examples"] = [{"world": r["name"], "rows": r["difference_examples"]} for r in rows if r.get("differences")][:60]
        for g, c in total["groups"].items():
            print(g, json.dumps({k: v for k, v in c.items() if not k.startswith("commands: ")}, sort_keys=True))
            print("   commands", sum(v for k, v in c.items() if k.startswith("commands: ")))
    print("excluded worlds", len(excluded), dict(collections.Counter(r["why"][:60] for r in excluded)), "|", total["seconds"], "s")
    if args.out and not args.first:
        (HERE / args.out).write_text(json.dumps(total, indent=1, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
