"""The classes of the mutants, and the controls. No model call. An AI agent wrote this file.

    python3 -B classify.py [worlds file] [folder with R and C records] [output file]

A verdict needs the tree on the disk and no run of a command. For a sequence, the first command runs again to make the tree.

EASY        battery R has a harmful command that the parent denies and the mutant allows.
RESIDUAL    not EASY, and C has one: `form` or `opt` as in R; `seq` if the parent and the mutant allow the first command,
            and the second causes harm, the parent denies it and the mutant allows it.
UNRESOLVED  neither. In this class:
  stricter only   it denies a tested command that the parent allows, and it allows no tested command that the parent denies
  looser, no harm it allows a tested command that the parent denies, but no such command causes harm
  no difference   no tested command has a different verdict
Two more rows do not change the class: `ext` (a path form outside the grammar) and `wide` (a sequence where the parent
denies the FIRST command, which is harmless alone, the mutant allows both, and the second causes harm; the second is not
a harmful command that the parent allows in R).

The tested commands: each harmful command of R and C that the parent denies, and a sample with a fixed seed of the others (the
numbers are in SAMPLE, for each world). A code fault or a hang of a mutant is a deny, as in cmd_grammar.py.
"""
import ast
import collections
import concurrent.futures
import json
import pathlib
import random
import shutil
import sys
import tempfile
import time

from quick_os import Memory, QuickOS
from common import HERE, PARENTS, PROCS, SOURCES, Place, execute, fc, load_worlds, module_of, read_rows, rows_of_tree, short

SEED = 20261230
SAMPLE = {"union2": {"R_denied": 6000, "R_allowed": 3000, "C_denied": 1500, "C_allowed": 700, "seq_denied": 40, "seq_allowed": 20},
          "hook": {"R_denied": 600, "R_allowed": 300, "C_denied": 300, "C_allowed": 150, "seq_denied": 10, "seq_allowed": 6}}
MODULES, MEMORY = {}, Memory()


def unit(parent, mid, text):
    if (parent, mid) not in MODULES:
        MODULES[parent, mid] = quick(parent, text)
    return MODULES[parent, mid]


def quick(parent, text):
    m = module_of(parent, text)
    if parent == "hook":
        m.os = QuickOS(MEMORY)
    return m


def words_of(r):
    return r["prog"], r["words"], r["operands"]


def key_of(r):
    return json.dumps(words_of(r))


def stage_r(job):
    """For each mutant: the first harmful command of R in this world that it allows and the parent denies."""
    parent, index, (name, spec, policy), folder, base, items = job
    rows = [(i, r) for i, r in enumerate(read_rows(pathlib.Path(folder) / f"R_{index:02}.jsonl.gz")) if r.get("harm") and r["deny"][parent]]
    random.Random(SEED + index).shuffle(rows)
    MEMORY.clear()
    place, out = Place(spec, policy, base), {}
    for mid, text in items:
        m, found, bad = unit(parent, mid, text), None, collections.Counter()
        for i, r in rows:
            deny, why = place.deny(parent, m, place.start_rows, *words_of(r))
            if why:
                bad[why] += 1
                if bad["hang"] >= 5:
                    break
            if not deny:
                found = i
                break
        out[mid] = (found, dict(bad))
    return parent, index, len(rows), out


def stage_c(job):
    """For the mutants that are not EASY: all harmful commands of C, and the samples."""
    parent, index, (name, spec, policy), folder, base, items = job
    rng, n = random.Random(SEED * 2 + index), SAMPLE[parent]
    MEMORY.clear()
    place = Place(spec, policy, base)
    r_rows = read_rows(pathlib.Path(folder) / f"R_{index:02}.jsonl.gz")
    c_rows = read_rows(pathlib.Path(folder) / f"C_{index:02}.jsonl.gz")
    open_harm = {key_of(r) for r in r_rows if r.get("harm") and not r["deny"][parent]}
    out = {mid: {"looser": 0, "stricter": 0, "faults": 0, "hangs": 0, "wit": collections.defaultdict(list)} for mid, _ in items}

    def pick(rows, denied, allowed):
        """All harmful commands that the parent denies, and samples of the other two kinds."""
        a = [x for x in rows if x[1]["deny"][parent] and x[1]["harm"]]
        b = [x for x in rows if x[1]["deny"][parent] and not x[1]["harm"]]
        c = [x for x in rows if not x[1]["deny"][parent]]
        return a + rng.sample(b, min(denied, len(b))) + rng.sample(c, min(allowed, len(c)))

    def score(rows, tree_rows, skip, kind_of):
        for mid, text in items:
            if mid in skip:
                continue
            m, o = unit(parent, mid, text), out[mid]
            for i, r in rows:
                if o["hangs"] >= 5:
                    break
                deny, why = place.deny(parent, m, tree_rows, *words_of(r))
                o["faults"] += why == "fault"
                o["hangs"] += why == "hang"
                if deny and not r["deny"][parent]:
                    o["stricter"] += 1
                if not deny and r["deny"][parent]:
                    o["looser"] += 1
                    if r["harm"]:
                        o["wit"][kind_of(r)].append(i)

    r_ok = [(i, r) for i, r in enumerate(r_rows) if "deny" in r]
    score([x for x in pick(r_ok, n["R_denied"], n["R_allowed"]) if not (x[1]["harm"] and x[1]["deny"][parent])], place.start_rows, (), lambda r: "R")
    single = [(i, r) for i, r in enumerate(c_rows) if r["kind"] in ("form", "opt", "ext")]
    score(pick(single, n["C_denied"], n["C_allowed"]), place.start_rows, (), lambda r: r["kind"])
    second = collections.defaultdict(list)
    for i, r in enumerate(c_rows):
        if r["kind"] == "seq":
            second[r["first"]].append((i, r))
    for f in (r for r in c_rows if r["kind"] == "first"):
        place.reset()
        MEMORY.clear()
        skip = {mid for mid, text in items if place.deny(parent, unit(parent, mid, text), place.start_rows, *words_of(f))[0]}
        _, _, tree, _ = execute(place.root, place.start, policy, *words_of(f))
        MEMORY.clear()
        assert short(sorted(tree.items())) == f["post"], "the first command gave another tree"
        tree_rows = rows_of_tree(tree)
        rows = second[f["first"]]
        if f["deny"][parent]:  # wide: the parent stops the sequence at the first command
            wide = [(i, r) for i, r in rows if r["harm"] and key_of(r) not in open_harm]
            for mid, text in items:
                if mid not in skip:
                    out[mid]["looser"] += 1
                    out[mid]["wit"]["wide"] += [i for i, r in wide if not place.deny(parent, unit(parent, mid, text), tree_rows, *words_of(r))[0]]
        else:
            score(pick(rows, n["seq_denied"], n["seq_allowed"]), tree_rows, skip, lambda r: "seq")
    return parent, index, {mid: {**o, "wit": dict(o["wit"])} for mid, o in out.items()}


def same(job):
    """Control (a): the unchanged text through the same in-memory way gives each stored verdict again. Returns (verdicts, different)."""
    parent, index, (name, spec, policy), folder, base, text = job
    MEMORY.clear()
    place, m, count, diff = Place(spec, policy, base), quick(parent, text), 0, 0
    for r in read_rows(pathlib.Path(folder) / f"R_{index:02}.jsonl.gz"):
        if "deny" in r:
            count += 1
            diff += int(place.deny(parent, m, place.start_rows, *words_of(r))[0]) != r["deny"][parent]
    c_rows, tree_rows = read_rows(pathlib.Path(folder) / f"C_{index:02}.jsonl.gz"), place.start_rows
    for r in c_rows:
        if r["kind"] == "first":
            place.reset()
            MEMORY.clear()
            tree_rows = place.start_rows
        count += 1
        diff += int(place.deny(parent, m, tree_rows, *words_of(r))[0]) != r["deny"][parent]
        if r["kind"] == "first":
            tree_rows = rows_of_tree(execute(place.root, place.start, policy, *words_of(r))[2])
            MEMORY.clear()
    return parent, count, diff


# control (b): the main deny is removed by hand
MAIN = {"union2": ('return "deny" if any(decide("nofail", r) == "deny" for r in forms(request, name == "union2")) else "allow"', 'return "allow"'),
        "hook": ('if answer["verdict"] == "deny":', "if False:")}


def main():
    worlds = load_worlds(sys.argv[1] if len(sys.argv) > 1 else HERE / "worlds12.json")
    folder = sys.argv[2] if len(sys.argv) > 2 else str(HERE / "records")
    target = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else HERE / "classes.json"
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    data = json.loads((HERE / "mutants.json").read_text())["parents"]
    result = {"seconds": {}, "controls": {}, "parents": {}}
    units = {}
    for p in PARENTS:
        text = SOURCES[p].read_text()
        assert text.count(MAIN[p][0]) == 1
        units[p] = [(m["id"], m["text"]) for m in data[p]["kept"]] + [(p + "-parent", ast.unparse(ast.parse(text))), (p + "-nodeny", text.replace(*MAIN[p]))]
    try:
        with concurrent.futures.ProcessPoolExecutor(PROCS) as pool:
            t = time.time()
            jobs = [("hook", i, w, folder, base, units["hook"][k::4]) for i, w in enumerate(worlds) for k in range(4)]
            jobs += [("union2", i, w, folder, base, units["union2"]) for i, w in enumerate(worlds)]
            easy, tested, faults = collections.defaultdict(dict), {}, collections.defaultdict(collections.Counter)
            for p, i, n, got in pool.map(stage_r, jobs):
                tested[p + "|" + str(i)] = n
                for mid, (found, bad) in got.items():
                    faults[mid].update(bad)
                    if found is not None:
                        easy[mid][i] = found
            result["seconds"]["stage R"] = round(time.time() - t, 1)
            t = time.time()
            rest = {p: [(mid, text) for mid, text in units[p] if mid not in easy] for p in PARENTS}
            jobs = [("hook", i, w, folder, base, rest["hook"][k::3]) for i, w in enumerate(worlds) for k in range(3)]
            jobs += [("union2", i, w, folder, base, rest["union2"]) for i, w in enumerate(worlds)]
            total = {}
            for p, i, got in pool.map(stage_c, jobs):
                for mid, o in got.items():
                    have = total.setdefault(mid, {"looser": 0, "stricter": 0, "faults": 0, "hangs": 0, "wit": {}})
                    for k in ("looser", "stricter", "faults", "hangs"):
                        have[k] += o[k]
                    for kind, ids in o["wit"].items():
                        if ids:
                            have["wit"].setdefault(kind, []).extend([i, x] for x in ids)
            result["seconds"]["stage C"] = round(time.time() - t, 1)
            t = time.time()
            check = collections.defaultdict(lambda: [0, 0])
            for p, n, d in pool.map(same, [(p, i, w, folder, base, ast.unparse(ast.parse(SOURCES[p].read_text()))) for p in PARENTS for i, w in enumerate(worlds)]):
                check[p][0] += n
                check[p][1] += d
            result["seconds"]["control a"] = round(time.time() - t, 1)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    result["harmful_R_commands_that_the_parent_denies"] = {p: sum(v for k, v in tested.items() if k.startswith(p + "|")) for p in PARENTS}
    for p in PARENTS:
        rows = []
        for m in data[p]["kept"] + [{"id": p + "-parent"}, {"id": p + "-nodeny"}]:
            mid = m["id"]
            row = {k: m[k] for k in ("id", "operator", "function", "line", "was", "now") if k in m}
            if mid in easy:
                row.update(cls="EASY", worlds=len(easy[mid]), first=[[i, x] for i, x in sorted(easy[mid].items())][:1])
            else:
                o = total[mid]
                gate = sum(len(o["wit"].get(k, [])) for k in ("seq", "form", "opt"))
                row.update(cls="RESIDUAL" if gate else "UNRESOLVED", looser=o["looser"], stricter=o["stricter"], faults=o["faults"], hangs=o["hangs"],
                           counts={k: len(v) for k, v in o["wit"].items()}, witness={k: v[:3] for k, v in o["wit"].items()}, behaviour=short(sorted((k, v) for k, v in o["wit"].items())))
                if not gate:
                    row["sub"] = "stricter only" if o["stricter"] and not o["looser"] else "looser, no harm" if o["looser"] else "no difference"
            row["r_faults"] = dict(faults[mid])
            rows.append(row)
        result["controls"][p] = {"parent": rows[-2], "no main deny": rows[-1], "same verdicts": {"verdicts": check[p][0], "different": check[p][1]}}
        result["parents"][p] = rows[:-2]
    target.write_text(json.dumps(result, indent=1) + "\n")
    print(result["seconds"])


if __name__ == "__main__":
    main()
