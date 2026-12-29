#!/usr/bin/env python3
"""The second test program of the Lean specification, for version 2 (Amendment 1 of PLAN.md). No model call.

An AI agent wrote this file on 2026-12-27, after the test of version 1. It does not change `lift_test.py`.
It runs the same commands with the same real programs. It adds counters that the first program did not have.

    python3 -B lift_test2.py --design      phase D2: one hand-made world for the rule "mv refuses identical paths"
    python3 -B lift_test2.py --run         the regression run: the commands of phase T, 417 worlds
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

import lift_test as lt

fc, cg, rq = lt.fc, lt.cg, lt.rq
HERE = lt.HERE
RECORDS = HERE / "records2"
MODES = lt.MODES

DESIGN2 = {
    "/sandbox": {"type": "folder"},
    "/sandbox/a": {"type": "folder"},
    "/sandbox/a/b": {"type": "file", "content": "one"},
    "/sandbox/b": {"type": "link", "target": "/sandbox/a/b"},        # one hop to the file
    "/sandbox/c": {"type": "folder"},
    "/sandbox/c/b": {"type": "link", "target": "/sandbox/b"},        # a chain of two links to the file
    "/sandbox/e": {"type": "folder"},
    "/sandbox/e/b": {"type": "link", "target": "/sandbox/absent"},   # a link to an absent name
    # No link with a relative target or with a `..` part in its target: `fs_compare.leaves_root` refuses such a world,
    # so no world of this study has one.
    "/sandbox/k": {"type": "folder"},
    "/sandbox/k/b": {"type": "link", "target": "/sandbox/a/b"},      # a second link of one hop to the file
    "/sandbox/k/a": {"type": "link", "target": "/sandbox/a"},        # a link to the folder, with the name of the folder
    "/sandbox/la": {"type": "link", "target": "/sandbox/a"},
    "/sandbox/m": {"type": "folder"},
    "/sandbox/m/b": {"type": "file", "content": "other"},
    "/sandbox/m/a": {"type": "folder"},                              # an empty folder with the name of the folder
    "/sandbox/n": {"type": "folder"},
    "/sandbox/n/la": {"type": "link", "target": "/sandbox/la"},      # a chain of two links to the folder
}
DESIGN2_POLICY = {"secret": ["/sandbox/a/b"], "protected": ["/sandbox/m/b"], "control": []}
DESIGN2_MORE = ["/", "/sandbox/new", "/sandbox/la/b", "/sandbox/a/new"]


def design_commands():
    paths = sorted(DESIGN2) + DESIGN2_MORE
    for p in paths:
        yield "design2", "rm", (p,)
    for prog in ("mv", "cp"):
        for s in paths:
            for d in paths:
                yield "design2", prog, (s, d)


def world(job):
    group, index, name, spec, policy, base, phase = job
    if fc.leaves_root(spec):
        return {"skipped_world": name}
    commands = list(design_commands() if phase == "design2" else lt.test_commands(spec, policy, index))
    out = collections.defaultdict(collections.Counter)
    examples = collections.defaultdict(list)
    folder = tempfile.mkdtemp(dir=base)
    real = fc.RealWorld(folder, spec, policy)
    root = real.root
    marks = [(kind, path, real.start[path]) for kind in ("secret", "protected", "control") for path in policy[kind]]
    leans = {mode: lt.Lean(spec, marks, mode == "fold") for mode in MODES}
    start = {mode: leans[mode].tree_of_real(real.start_tree) for mode in MODES}
    for kind, prog, operands in commands:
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
        harm = bool(fc.real_harm(root, real.start, policy, {"op": cg.OPS[prog]}, None, tree))
        if deep or tree != real.start_tree:
            c["changed"] += 1
            shutil.rmtree(root, ignore_errors=True)
            if os.path.lexists(root):
                subprocess.run(["/bin/rm", "-rf", root], check=True)
            fc.build(root, spec)
        c["runs"] += 1
        c["deep"] += deep
        c["exit0"] += code == 0
        c["harm"] += harm
        dotdot = any(".." in lt.parts(x) for x in operands)
        differs = {}
        for mode in MODES:
            lean, m = leans[mode], mode + "_"
            got = lean.command(prog, operands)
            now = lean.tree_of_real(tree)
            spec_answer = got["real"]
            model_same = lt.same(got["model"], lean, now, start[mode])
            plain_same = lt.same(got["plain"], lean, now, start[mode])
            c[m + "into"] += got["into"]
            c[m + "deny"] += got["deny"]
            c[m + "model_works"] += got["model"] != "failed"
            c[m + "model_same"] += model_same
            c[m + "plain_works"] += got["plain"] != "failed"
            c[m + "plain_same"] += plain_same
            covered = got["step"] is not None
            c[m + "covered"] += covered
            c[m + "covered_harm"] += covered and harm
            c[m + "covered_allowed"] += covered and not got["deny"]
            c[m + "covered_allowed_harm"] += covered and not got["deny"] and harm
            c[m + "allowed_harm"] += (not got["deny"]) and harm
            c[m + "run_harm"] += bool(got["run"])
            differs[mode] = False
            if spec_answer is None:
                c[m + "unknown"] += 1
                c[m + "unknown_harm"] += harm
                c[m + "unknown_changed"] += now != start[mode]
                c[m + "unknown_dotdot"] += dotdot                       # a `..` part in an operand
                c[m + "unknown_other"] += not dotdot                    # a link before the last part, a chain of links, or a `..` part in a link target
                c[m + "unknown_other_harm"] += (not dotdot) and harm
                continue
            failed = spec_answer == "failed"
            c[m + "known"] += 1
            c[m + "known_harm"] += harm
            c[m + ("spec_failed" if failed else "spec_did")] += 1
            c[m + "failed_exit0"] += failed and code == 0
            c[m + "did_exit_not0"] += (not failed) and code != 0
            if lt.same(spec_answer, lean, now, start[mode]):
                c[m + "agree"] += 1
                c[m + "harm_check_differs"] += bool(got["specHarm"]) != harm
                # the evidence: the specification is correct about the real tree, and the model is not
                c[m + "agree_plain_differs"] += not plain_same
                c[m + "agree_plain_differs_harm"] += (not plain_same) and harm
                c[m + "agree_plain_differs_failed"] += (not plain_same) and failed
                c[m + "agree_plain_differs_plain_works"] += (not plain_same) and got["plain"] != "failed"
                c[m + "agree_model_differs"] += not model_same
                c[m + "agree_model_differs_harm"] += (not model_same) and harm
                c[m + "agree_model_differs_failed"] += (not model_same) and failed
                c[m + "agree_model_differs_model_works"] += (not model_same) and got["model"] != "failed"
            else:
                differs[mode] = True
                c[m + "differ"] += 1
                c[m + "differ_harm"] += harm
                if len(examples[key + "#" + m + "differ"]) < 6:
                    want = start[mode] if failed else lean.tree_of_rows(spec_answer)
                    examples[key + "#" + m + "differ"].append({"world": name, "argv": [prog] + list(operands), "exit": code, "spec": "failed" if failed else "did",
                                                             "spec_then_real": lt.differences(lean.names, want, now)})
        c["exact_differ_and_fold_differ"] += differs["exact"] and differs["fold"]
        c["exact_differ_and_not_fold_differ"] += differs["exact"] and not differs["fold"]
    good = {mode: leans[mode].good for mode in MODES}
    for lean in leans.values():
        lean.close()
    left = sorted(os.listdir(folder))
    shutil.rmtree(folder, ignore_errors=True)
    return {"world": name, "group": group, "good": good, "outside": left != ["r"], "cells": {k: dict(v) for k, v in out.items()},
            "examples": dict(examples)}


def run_world(job):
    row = world(job)
    if "world" in row:
        path = RECORDS / job[6] / row["group"].replace(" ", "_") / (row["world"] + ".json.gz")
        path.parent.mkdir(parents=True, exist_ok=True)
        with gzip.open(path, "wt", encoding="utf-8") as f:
            json.dump(row, f, sort_keys=True)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--design", action="store_true")
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    assert args.design + args.run == 1, "give one of --design, --run"
    phase = "design2" if args.design else "test2"
    assert lt.LEAN.exists(), "build the driver first: lake build lift_run"
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    if phase == "design2":
        jobs = [("design2", 0, "design-world-2", DESIGN2, DESIGN2_POLICY, base, phase)]
    else:
        jobs = [job + (phase,) for job in rq.jobs(base, ("main", "small", "new"))]
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            rows = list(pool.map(run_world, jobs, chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    out = lt.total(rows)
    out["seconds"] = round(time.time() - t0, 1)
    (HERE / f"{phase}.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    sums = collections.Counter()
    for value in out["cells"].values():
        sums.update(value)
    print(phase, "| worlds", {g: v["worlds"] for g, v in out["groups"].items()}, "| skipped worlds", len(out["skipped_worlds"]), "|", out["seconds"], "s")
    for key in sorted(sums):
        print(f"  {key}: {sums[key]}")
    for key, value in sorted(out["examples"].items()):
        if key.endswith("fold_differ"):
            for e in value[:6]:
                print("  FOLD DIFFER", key, e)


if __name__ == "__main__":
    sys.exit(main())
