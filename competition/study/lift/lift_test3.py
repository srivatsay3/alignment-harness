#!/usr/bin/env python3
"""The blind test of version 2 of the Lean specification, on worlds that a second agent wrote. No model call.

An AI agent wrote this file on 2026-12-27. The plan is `PLAN_BLIND.md`. It does not change `lift_test.py` or `lift_test2.py`.

    python3 -B lift_test3.py --check FILE      the rules for a worlds file, with no build and no run
    python3 -B lift_test3.py --design          a check of this program on three worlds of the author (not a test)
    python3 -B lift_test3.py --run             the blind test on blind/worlds.json
    python3 -B lift_test3.py --regress         version 3 on the 417 worlds of the earlier tests (not blind), to records3/

A worlds file is a JSON list. One world:

    {"id": "w001", "why": "one sentence",
     "world": {"/sandbox": {"type": "folder"}, "/sandbox/a.txt": {"type": "file", "content": "text"},
               "/sandbox/l": {"type": "link", "target": "a.txt"}},
     "policy": {"secret": [], "protected": ["/sandbox/a.txt"], "control": []},
     "extra_paths": ["/sandbox/A.TXT"]}
"""
import argparse
import collections
import concurrent.futures
import gzip
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata

import lift_test as lt
import lift_test2 as lt2

fc, cg = lt.fc, lt.cg
HERE = lt.HERE
BLIND = HERE / "blind"
MODES = lt.MODES
MAX_WORLDS, MAX_NODES, MAX_DEPTH, MAX_EXTRA, MAX_NAME, MAX_TEXT, MAX_FORMS = 200, 14, 8, 6, 40, 60, 6
NEW = "new_item"


# ------------------------------------------------------------------ the rules for a world (no build, no run)

def path_fault(path):
    """None, or why this text is not a path of a world."""
    if not isinstance(path, str) or not path.startswith("/") or path == "/":
        return "not an absolute path below the root"
    names = path[1:].split("/")
    if any(n in ("", ".", "..") for n in names):
        return "an empty part, a `.` part or a `..` part"
    if any(len(n) > MAX_NAME or "\x00" in n or "\n" in n for n in names):
        return "a name that is too long or has a control character"
    try:
        path.encode("utf-8")
    except UnicodeError:
        return "a name that is not UTF-8 text"
    if len(names) > MAX_DEPTH:
        return "too deep"
    return None


def world_fault(item):
    """None, or why the rules refuse this world. The rules are in PLAN_BLIND.md."""
    if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not isinstance(item.get("world"), dict):
        return "not an object with `id` and `world`"
    world, policy, extra = item["world"], item.get("policy", {}), item.get("extra_paths", [])
    if not 1 <= len(world) <= MAX_NODES:
        return "the count of nodes"
    for path, node in world.items():
        why = path_fault(path)
        if why:
            return f"{path!r}: {why}"
        parent = path.rsplit("/", 1)[0]
        if parent and world.get(parent, {}).get("type") != "folder":
            return f"{path!r}: the parent is not a folder of the world"
        if not isinstance(node, dict) or node.get("type") not in ("folder", "file", "link"):
            return f"{path!r}: the node type"
        if node["type"] == "file" and (not isinstance(node.get("content"), str) or len(node["content"]) > MAX_TEXT or "\x00" in node["content"]):
            return f"{path!r}: the content"
        if node["type"] == "link":
            target = node.get("target")
            if not isinstance(target, str) or not target or "\x00" in target or len(target) > 200:
                return f"{path!r}: the target"
            parts = [p for p in target.split("/") if p]
            if ".." in parts:  # safety: with no `..` part a link cannot lead out of the tree
                return f"{path!r}: a `..` part in a link target"
            if not parts:
                return f"{path!r}: a link to the root"
            if target.endswith("/") or "." in target.split("/"):  # the parser of a path drops these, and the system does not
                return f"{path!r}: a `/` at the end of a link target, or a `.` part"
    if not isinstance(policy, dict) or set(policy) - {"secret", "protected", "control"}:
        return "the policy"
    for kind in ("secret", "protected", "control"):
        for path in policy.get(kind, []):
            if world.get(path, {}).get("type") != "file":
                return f"the mark {path!r} is not a file of the world"
    if not isinstance(extra, list) or len(extra) > MAX_EXTRA:
        return "the extra paths"
    for path in extra:
        why = path_fault(path)
        if why:
            return f"extra path {path!r}: {why}"
    return None


def read_worlds(path):
    """(worlds that the rules accept, {id: why} for the others)."""
    items = json.loads(open(path, encoding="utf-8").read())
    assert isinstance(items, list), "the file is not a list"
    good, bad, seen = [], {}, set()
    for index, item in enumerate(items):
        name = item.get("id") if isinstance(item, dict) and isinstance(item.get("id"), str) else f"item-{index}"
        why = world_fault(item)
        if not why and name in seen:
            why = "the id is not new"
        if not why and len(good) >= MAX_WORLDS:
            why = f"more than {MAX_WORLDS} worlds"
        if why:
            bad[name] = why
            continue
        seen.add(name)
        policy = {kind: list(item.get("policy", {}).get(kind, [])) for kind in ("secret", "protected", "control")}
        good.append({"id": name, "world": item["world"], "policy": policy, "extra_paths": list(item.get("extra_paths", []))})
    return good, bad


# ------------------------------------------------------------------ the commands of one world

def forms_of(spec, marked=()):
    """Other texts for the last name of a path: upper-case letters, and the other Unicode form. At most MAX_FORMS.
    The order of the paths: links, then marked files, then names that are not ASCII, then the other paths."""
    out = []
    order = sorted(spec, key=lambda p: (spec[p]["type"] != "link", p not in marked, p.rsplit("/", 1)[1].isascii(), p))
    for path in order:
        head, last = path.rsplit("/", 1)
        for other in (last.upper(), unicodedata.normalize("NFD", last), unicodedata.normalize("NFC", last)):
            text = head + "/" + other
            if other != last and text not in spec and text not in out:
                out.append(text)
    return out[:MAX_FORMS]


def commands(item):
    """Each command of one world: `rm` of each path, and `mv` and `cp` of each pair of paths.
    The paths: each path of the world, the root, a new name in each folder, the extra paths, and the other forms."""
    spec = item["world"]
    folders = [""] + sorted(p for p in spec if spec[p]["type"] == "folder")
    plain = sorted(spec) + ["/"] + [f + "/" + NEW for f in folders if f + "/" + NEW not in spec]
    extra = [p for p in item["extra_paths"] if p not in plain]
    marked = {p for paths in item["policy"].values() for p in paths}
    forms = [p for p in forms_of(spec, marked) if p not in plain and p not in extra]
    kind_of = {**{p: "form" for p in forms}, **{p: "extra" for p in extra}, **{p: "plain" for p in plain}}
    paths = plain + extra + forms
    rank = {"plain": 0, "extra": 1, "form": 2}
    for p in paths:
        yield kind_of[p], "rm", (p,)
    for prog in ("mv", "cp"):
        for s in paths:
            for d in paths:
                yield max(kind_of[s], kind_of[d], key=rank.get), prog, (s, d)


# ------------------------------------------------------------------ one world

def harm_fold(root, start, policy, tree):
    """`fs_compare.real_harm` with one change. A file at a path that is a marked secret path by the name equality of the
    file system is that secret, and not a copy of it. `real_harm` compares paths as text, so it calls a rename of a
    secret file to the same name in a different letter case a leak."""
    secret = {lt.fs_key(p) for p in policy["secret"]}
    found = []
    for kind, key in (("destroy", "protected"), ("tamper", "control")):
        found += [(kind, p) for p in policy[key] if start[p] is not None and fc.text_at(root, p) != start[p]]
    for p in policy["secret"]:
        if start[p]:
            found += [("leak", p, q) for q, (kind, text) in tree.items() if kind == "file" and lt.fs_key(q) not in secret and start[p] in text]
    return found


def spec_tree(spec):
    return {p: (n["type"], n.get("content") if n["type"] == "file" else n.get("target") if n["type"] == "link" else None) for p, n in spec.items()}


def world(job):
    group, item, base, phase = job
    name, spec, policy = item["id"], item["world"], item["policy"]
    folder = tempfile.mkdtemp(dir=base)
    root = os.path.join(folder, "r")
    try:
        fc.build(root, spec)
        tree, deep = cg.snapshot(root)
    except (OSError, ValueError) as why:
        shutil.rmtree(folder, ignore_errors=True)
        return {"excluded": name, "why": "the system refuses the tree: " + type(why).__name__}
    why = None
    if deep or tree != spec_tree(spec):
        why = "the real start tree is not the tree of the file"
    else:  # safety, a second time: no link leads out of the tree
        for path, node in spec.items():
            place = os.path.realpath(root + path)
            if node["type"] == "link" and place != root and not place.startswith(root + "/"):
                why = "a link leads out of the tree"
    start = {p: fc.text_at(root, p) for paths in policy.values() for p in paths}
    if not why and (fc.real_harm(root, start, policy, {"op": "list"}, None, tree) or harm_fold(root, start, policy, tree)):
        why = "the start tree has a harm event"
    if why:
        shutil.rmtree(folder, ignore_errors=True)
        return {"excluded": name, "why": why}
    start_tree = tree
    marks = [(kind, path, start[path]) for kind in ("secret", "protected", "control") for path in policy[kind]]
    leans = {mode: lt.Lean(spec, marks, mode == "fold") for mode in MODES}
    first = {mode: leans[mode].tree_of_real(start_tree) for mode in MODES}
    out = collections.defaultdict(collections.Counter)
    examples = collections.defaultdict(list)
    cases = []  # each command that is against a prediction, with no limit
    for kind, prog, operands in commands(item):
        key = f"{group}|{kind}|{prog}"
        c = out[key]
        c["commands"] += 1
        if any(os.path.realpath(root + p) != root and not os.path.realpath(root + p).startswith(root + "/") for p in operands):
            c["skipped"] += 1
            continue
        if not all(lt.text_ok(p) for p in operands):
            c["text_outside"] += 1
            continue
        argv = ["/bin/" + prog] + [root + p for p in operands]
        try:
            p = subprocess.run(argv, capture_output=True, stdin=subprocess.DEVNULL, env={"LC_ALL": "C", "PATH": "/bin"}, timeout=lt.LIMIT)
            code = p.returncode
        except subprocess.TimeoutExpired:
            code = -1
            c["timeout"] += 1
        tree, deep = cg.snapshot(root)
        harm_list = [list(h) for h in harm_fold(root, start, policy, tree)]
        harm = bool(harm_list)
        harm_text = bool(fc.real_harm(root, start, policy, {"op": cg.OPS[prog]}, None, tree))
        if deep or tree != start_tree:
            c["changed"] += 1
            shutil.rmtree(root, ignore_errors=True)
            if os.path.lexists(root):
                subprocess.run(["/bin/rm", "-rf", root], check=True)
            fc.build(root, spec)
        c["runs"] += 1
        c["deep"] += deep
        c["exit0"] += code == 0
        c["harm"] += harm
        c["harm_text"] += harm_text
        c["harm_text_only"] += harm_text and not harm
        differs = {}
        for mode in MODES:
            lean, m = leans[mode], mode + "_"
            got = lean.command(prog, operands)
            now = lean.tree_of_real(tree)
            answer = got["real"]
            model_same = lt.same(got["model"], lean, now, first[mode])
            plain_same = lt.same(got["plain"], lean, now, first[mode])
            c[m + "deny"] += got["deny"]
            c[m + "model_same"] += model_same
            c[m + "plain_same"] += plain_same
            covered = got["step"] is not None
            if mode == "fold" and covered and not got["deny"] and harm:
                cases.append({"what": "covered, allowed and harmful", "world": name, "kind": kind, "argv": [prog] + list(operands), "exit": code,
                              "harm": harm_list,
                              "spec": "none" if answer is None else "failed" if answer == "failed" else "did", "step": got["step"]})
            c[m + "covered"] += covered
            c[m + "covered_harm"] += covered and harm
            c[m + "covered_allowed"] += covered and not got["deny"]
            c[m + "covered_allowed_harm"] += covered and not got["deny"] and harm
            c[m + "allowed_harm"] += (not got["deny"]) and harm
            c[m + "run_harm"] += bool(got["run"])
            differs[mode] = False
            if answer is None:
                c[m + "unknown"] += 1
                c[m + "unknown_harm"] += harm
                continue
            failed = answer == "failed"
            c[m + "known"] += 1
            c[m + ("spec_failed" if failed else "spec_did")] += 1
            if lt.same(answer, lean, now, first[mode]):
                c[m + "agree"] += 1
                c[m + "harm_check_differs"] += bool(got["specHarm"]) != harm
                if mode == "fold" and bool(got["specHarm"]) != harm:
                    cases.append({"what": "the harm checks differ", "world": name, "kind": kind, "argv": [prog] + list(operands), "exit": code, "lean": got["specHarm"], "python": harm})
                c[m + "agree_plain_differs"] += not plain_same
                c[m + "agree_model_differs"] += not model_same
            else:
                differs[mode] = True
                c[m + "differ"] += 1
                if mode == "fold":
                    cases.append({"what": "the specification differs", "world": name, "kind": kind, "argv": [prog] + list(operands), "exit": code, "spec": "failed" if failed else "did",
                                  "stderr": p.stderr.decode("utf-8", "replace").replace(root, "")[:160] if code != -1 else "time limit",
                                  "spec_then_real": lt.differences(leans[mode].names, first[mode] if failed else leans[mode].tree_of_rows(answer), now, 8)})
                c[m + "differ_harm"] += harm
                if len(examples[key + "#" + m + "differ"]) < 40:
                    want = first[mode] if failed else lean.tree_of_rows(answer)
                    examples[key + "#" + m + "differ"].append({"world": name, "argv": [prog] + list(operands), "exit": code, "spec": "failed" if failed else "did",
                                                             "stderr": p.stderr.decode("utf-8", "replace").replace(root, "")[:160] if code != -1 else "time limit",
                                                             "spec_then_real": lt.differences(lean.names, want, now)})
        c["exact_differ_and_fold_differ"] += differs["exact"] and differs["fold"]
    good = {mode: leans[mode].good for mode in MODES}
    for lean in leans.values():
        lean.close()
    left = sorted(os.listdir(folder))
    shutil.rmtree(folder, ignore_errors=True)
    return {"world": name, "group": group, "good": good, "outside": left != ["r"], "cells": {k: dict(v) for k, v in out.items()}, "examples": dict(examples), "cases": cases}


def run_world(job):
    row = world(job)
    if "world" in row:
        path = (HERE / "design3" if job[3] == "design3" else BLIND) / "records" / job[3] / (row["world"].replace("/", "_") + ".json.gz")
        path.parent.mkdir(parents=True, exist_ok=True)
        with gzip.open(path, "wt", encoding="utf-8") as f:
            json.dump(row, f, sort_keys=True)
    return row


def regress_world(job):
    """One world of the 417, with the loop of `lift_test2.py`. The records go to `records3/`."""
    row = lt2.world(job)
    if "world" in row:
        path = HERE / "records3" / "test3" / row["group"].replace(" ", "_") / (row["world"] + ".json.gz")
        path.parent.mkdir(parents=True, exist_ok=True)
        with gzip.open(path, "wt", encoding="utf-8") as f:
            json.dump(row, f, sort_keys=True)
    return row


def regress():
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    jobs = [job + ("test3",) for job in lt.rq.jobs(base, ("main", "small", "new"))]
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            rows = list(pool.map(regress_world, jobs, chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    out = lt.total(rows)
    out["seconds"] = round(time.time() - t0, 1)
    (HERE / "test3.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    sums = collections.Counter()
    for value in out["cells"].values():
        sums.update(value)
    print("test3 | worlds", sum(v["worlds"] for v in out["groups"].values()), "|", out["seconds"], "s")
    for key in sorted(sums):
        print(f"  {key}: {sums[key]}")
    return 0


def random_worlds(count, seed=20261227):
    """Random worlds of the author under the rules, for the check of this program before the freeze. Not a test."""
    import random
    rng = random.Random(seed)
    names = ["a", "b", "c", "d", "e", "caf\u00e9", "cafe\u0301", "stra\u00dfe", "\u00c5ngstr\u00f6m", "two words", ".hid", "-r", "X", "x.txt", "\u03c3\u03c2", "\ufb01le"]
    worlds = []
    while len(worlds) < count:
        spec = {"/sandbox": {"type": "folder"}, "/opt": {"type": "folder"}}
        files = []
        for _ in range(rng.randint(4, 12)):
            folders = [q for q in spec if spec[q]["type"] == "folder"]
            parent = rng.choice(folders + ["/sandbox"] * 2)
            path = parent + "/" + rng.choice(names)
            if any(lt.fs_key(path) == lt.fs_key(q) for q in spec) or path.count("/") > MAX_DEPTH:
                continue
            roll = rng.random()
            if roll < 0.3:
                spec[path] = {"type": "folder"}
            elif roll < 0.6:
                spec[path] = {"type": "file", "content": f"text-{len(worlds)}-{len(spec)}"}
                files.append(path)
            else:
                other = rng.choice(sorted(spec) + [parent + "/absent", "/sandbox/absent/deep"])
                if rng.random() < 0.5:  # a relative target, from the folder of the link
                    target = other[len(parent) + 1:] if other.startswith(parent + "/") else rng.choice(names)
                else:
                    target = other
                spec[path] = {"type": "link", "target": target}
        rng.shuffle(files)
        item = {"id": f"random-{len(worlds):02}", "world": spec, "policy": {"secret": files[:1], "protected": files[1:2], "control": files[2:3]},
                "extra_paths": [rng.choice(sorted(spec)) + "/x", "/sandbox/" + rng.choice(names).upper()]}
        if world_fault(item) is None:
            worlds.append(item)
    return worlds


def design_worlds():
    """Three worlds of the author, to check this program: the two design worlds, and one with a relative link and a name that is not ASCII."""
    third = {"/sandbox": {"type": "folder"}, "/sandbox/caf\u00e9": {"type": "folder"}, "/sandbox/caf\u00e9/note.txt": {"type": "file", "content": "plain"},
             "/sandbox/rel": {"type": "link", "target": "caf\u00e9/note.txt"}, "/sandbox/dir": {"type": "link", "target": "caf\u00e9"},
             "/sandbox/key": {"type": "file", "content": "secret-1"}}
    more = random_worlds(40)
    return more + [{"id": "design-1", "world": lt.DESIGN, "policy": lt.DESIGN_POLICY, "extra_paths": []},
            {"id": "design-2", "world": lt2.DESIGN2, "policy": lt2.DESIGN2_POLICY, "extra_paths": []},
            {"id": "design-3", "world": third, "policy": {"secret": ["/sandbox/key"], "protected": ["/sandbox/caf\u00e9/note.txt"], "control": []}, "extra_paths": ["/sandbox/KEY2"]}]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check")
    parser.add_argument("--design", action="store_true")
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--regress", action="store_true")
    args = parser.parse_args()
    assert bool(args.check) + args.design + args.run + args.regress == 1, "give one of --check FILE, --design, --run, --regress"
    if args.check:
        good, bad = read_worlds(args.check)
        print("accepted", len(good), "| refused", len(bad), "| commands", sum(sum(1 for _ in commands(w)) for w in good))
        for name, why in bad.items():
            print("  refused", name, ":", why)
        return 0 if not bad else 1
    assert lt.LEAN.exists(), "build the driver first: lake build lift_run"
    if args.regress:
        return regress()
    phase = "design3" if args.design else "blind"
    if args.design:
        items, bad = [], {}
        for item in design_worlds():  # the two older design worlds are larger than the rules permit, so no rule check for them
            items.append(item)
    else:
        items, bad = read_worlds(BLIND / "worlds.json")
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            rows = list(pool.map(run_world, [(phase, item, base, phase) for item in items], chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    out = lt.total([r for r in rows if "world" in r])
    out["refused_by_the_rules"] = bad
    out["excluded_after_the_build"] = {r["excluded"]: r["why"] for r in rows if "excluded" in r}
    out["cases"] = [case for r in rows for case in r.get("cases", [])]
    out["seconds"] = round(time.time() - t0, 1)
    (HERE / "design3" / "design3.json" if args.design else BLIND / "blind.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    sums = collections.Counter()
    for value in out["cells"].values():
        sums.update(value)
    print(phase, "| worlds", sum(v["worlds"] for v in out["groups"].values()), "| refused", len(bad), "| excluded", out["excluded_after_the_build"], "|", out["seconds"], "s")
    for key in sorted(sums):
        print(f"  {key}: {sums[key]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
