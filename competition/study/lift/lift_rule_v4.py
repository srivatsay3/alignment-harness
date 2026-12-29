#!/usr/bin/env python3
"""The two rules of the guard on a command (version 4), with Lean only, on both world sets. The plan is `PLAN_V4.md`.
No run of a real command and no model call. The program builds the real tree of a world only to apply the filters of the test programs.

An AI agent wrote this file on 2026-12-27.

    python3 -B lift_rule_v4.py        writes v4/rule.json
"""
import collections
import concurrent.futures
import json
import os
import shutil
import sys
import tempfile

import lift_test as lt
import lift_test3 as t3

fc = lt.fc


def count(c, cases, name, prog, operands, got):
    answer = got["real"]
    spec = "none" if answer is None else "failed" if answer == "failed" else "did"
    c["commands"] += 1
    c["answer " + spec] += 1
    c["deny"] += got["deny"]
    c["deny by the first rule"] += got["denyAction"]
    c["deny by the second rule"] += got["outside"]
    c["the two rules give a deny"] += got["outside"] and got["denyAction"]
    c["rule differs on the world with no content"] += got["outside"] != got["outsideBlind"]
    c["deny is not the two rules"] += got["deny"] != (got["denyAction"] or got["outside"])
    c["no law for a step with an answer or a deny"] += got["step"] is None and (answer is not None or got["deny"])
    c["a step with no answer and no deny"] += got["step"] is not None and answer is None and not got["deny"]
    c["no law for a step"] += got["step"] is None
    if got["outside"] and not got["denyAction"]:
        c["new deny"] += 1
        c["new deny: " + prog] += 1
        c["new deny with a harm event in the outcome of the specification"] += bool(got["specHarm"])
        cases.append({"world": name, "argv": [prog] + list(operands), "harm": bool(got["specHarm"])})


def blind_world(item):
    spec, policy = item["world"], item["policy"]
    marks = [(kind, path, spec[path]["content"]) for kind in ("secret", "protected", "control") for path in policy[kind]]
    lean = lt.Lean(spec, marks, True)
    c, cases = collections.Counter(), []
    for _, prog, operands in t3.commands(item):
        if all(lt.text_ok(p) for p in operands):
            count(c, cases, item["id"], prog, operands, lean.command(prog, operands))
    lean.close()
    return "166 worlds", dict(c), cases


def old_world(job):
    group, index, name, spec, policy, base = job
    c, cases = collections.Counter(), []
    if fc.leaves_root(spec):
        return "417 worlds", {"skipped worlds": 1}, cases
    folder = tempfile.mkdtemp(dir=base)
    real = fc.RealWorld(folder, spec, policy)
    root = real.root
    marks = [(kind, path, real.start[path]) for kind in ("secret", "protected", "control") for path in policy[kind]]
    lean = lt.Lean(spec, marks, True)
    for _, prog, operands in lt.test_commands(spec, policy, index):
        if any(os.path.realpath(root + p) != root and not os.path.realpath(root + p).startswith(root + "/") for p in operands):
            continue
        if all(lt.text_ok(p) for p in operands):
            count(c, cases, name, prog, operands, lean.command(prog, operands))
    lean.close()
    shutil.rmtree(folder, ignore_errors=True)
    return "417 worlds", dict(c), cases


def main():
    items, _ = t3.read_worlds(lt.HERE / "blind" / "worlds.json")
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    total = {"166 worlds": collections.Counter(), "417 worlds": collections.Counter()}
    cases = {"166 worlds": [], "417 worlds": []}
    worlds = {"166 worlds": collections.Counter(), "417 worlds": collections.Counter()}
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            rows = list(pool.map(blind_world, items, chunksize=1)) + list(pool.map(old_world, lt.rq.jobs(base, ("main", "small", "new")), chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    for group, c, found in rows:
        total[group].update(c)
        cases[group] += found
        worlds[group]["worlds"] += 1
        worlds[group]["worlds with a new deny"] += bool(c.get("new deny"))
    out = {"counts": {g: dict(sorted(v.items())) for g, v in total.items()}, "worlds": {g: dict(v) for g, v in worlds.items()}, "new_denies": cases}
    (lt.HERE / "v4").mkdir(exist_ok=True)
    (lt.HERE / "v4" / "rule.json").write_text(json.dumps(out, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    for group in total:
        print(group, dict(worlds[group]))
        for key, value in sorted(total[group].items()):
            print(f"  {value:8}  {key}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
