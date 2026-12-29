#!/usr/bin/env python3
"""Runs of the earlier test programs on a second file system. No model call. Plan: PLAN.md, part C.

    GUARD_SCRATCH=<folder on the volume> python3 -B fs2.py facts LABEL    what the volume does with letter case and Unicode forms
    GUARD_SCRATCH=<folder on the volume> python3 -B fs2.py next LABEL     the next set, 53 main worlds, kinds base and upper-*
    GUARD_SCRATCH=<folder on the volume> python3 -B fs2.py lift LABEL     the second blind test of the Lean lift, version 4
    GUARD_SCRATCH=<folder on the volume> python3 -B fs2.py lift_form LABEL    the same, where only the Unicode form of a name has no effect

The results go to fs2/LABEL/. This file changes no earlier program: it gives each one a different output folder.
An AI agent wrote this file on 2026-12-27. The owners have not reviewed it.
"""
import collections
import concurrent.futures
import json
import multiprocessing
import os
import pathlib
import shutil
import sys
import tempfile
import time
import unicodedata

HERE = pathlib.Path(__file__).resolve().parent
STUDY = HERE.parent
assert os.environ.get("GUARD_SCRATCH"), "set GUARD_SCRATCH to a folder on the volume"
sys.path[:0] = [str(STUDY / "integration" / "nextset"), str(STUDY / "integration"), str(STUDY / "lift")]
import next_set as ns  # noqa: E402
import lift_test3 as t3  # noqa: E402

cg, fc, rq = ns.cg, ns.fc, ns.rq
OLD = ns.RECORDS
KINDS = ("upper-last", "upper-first")
NS_COMMANDS = ns.commands
OUT = None


def facts():
    folder = tempfile.mkdtemp(dir=fc.SCRATCH)
    out = {}
    try:
        for label, one, two in (("letter case", "name", "NAME"), ("Unicode form", unicodedata.normalize("NFC", "caf\u00e9"), unicodedata.normalize("NFD", "caf\u00e9"))):
            open(os.path.join(folder, one), "w").close()
            out[label] = "one name" if os.path.lexists(os.path.join(folder, two)) else "two names"
            out[label + ", the name that the folder gives back is the name that was written"] = one in os.listdir(folder)
            os.remove(os.path.join(folder, one))
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    return out


def file_of(folder, group, name):
    return (OLD if folder == "requests" else OUT) / folder / group.replace(" ", "_") / (name + ".json.gz")


def commands(spec, policy, index):
    for row in NS_COMMANDS(spec, policy, index):
        if row[0] == "base" or (row[0] == "text" and (row[4] or row[5]) in KINDS):
            yield row


def start(folder):
    os.chdir(folder)


def run_next():
    ns.file_of, ns.commands = file_of, commands
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    empty = tempfile.mkdtemp(dir=base)
    try:
        with concurrent.futures.ProcessPoolExecutor(8, mp_context=multiprocessing.get_context("fork"), initializer=start, initargs=(empty,)) as pool:
            rows = list(pool.map(ns.unit_world, rq.jobs(base, ("main",)), chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    cg.UNITS = ns.BASE_UNITS + ns.EXTRA + ns.PROC
    total = cg.merge(rows)
    total["seconds"] = round(time.time() - t0, 1)
    (OUT / "next.json").write_text(json.dumps(total, indent=1, sort_keys=True) + "\n")
    cells = {k: v for k, v in total["cells"].items() if "#" not in k}
    print("runs", sum(v.get("runs", 0) for v in cells.values()), {f: sum(v.get(f, 0) for v in cells.values()) for f in ("harm", "exit0", "skipped", "timeout", "deep")}, total["seconds"], "s")


def run_lift(folder="lift"):
    multiprocessing.set_start_method("fork")
    (OUT / folder).mkdir(parents=True, exist_ok=True)
    shutil.copyfile(STUDY / "lift" / "blind" / "worlds.json", OUT / folder / "worlds.json")
    t3.BLIND = OUT / folder
    sys.argv = [sys.argv[0], "--run"]
    return t3.main()


def main():
    global OUT
    phase, label = sys.argv[1], sys.argv[2]
    OUT = HERE / "fs2" / label
    OUT.mkdir(parents=True, exist_ok=True)
    if phase == "facts":
        out = facts()
        (OUT / "facts.json").write_text(json.dumps(out, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
        print(out)
    elif phase == "next":
        run_next()
    elif phase == "lift":
        run_lift()
    elif phase == "lift_form":
        # Addendum 2 of the plan, after the first run on the image: the names that `fold` takes as one name are now the
        # names with one Unicode form only. The letter case makes two names. The mode `exact` does not change.
        t3.lt.fs_key = lambda name: unicodedata.normalize("NFD", name)
        run_lift("lift_form")
    else:
        raise SystemExit("give facts, next or lift")


if __name__ == "__main__":
    main()
