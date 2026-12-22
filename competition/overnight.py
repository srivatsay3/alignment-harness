#!/usr/bin/env python3
"""Long runs of the check in `invariant.py`, with checkpoints. No model, no guard process, no Bend.

    python3 competition/overnight.py run --hours 8
    python3 competition/overnight.py speed
    python3 competition/overnight.py selftest

An AI agent wrote this program. The owners have not reviewed it. A pass is not a proof.

`run` does two jobs, one after the other:
1. `ab_n6_links1`: each state of 6 nodes or less with 1 link at most, 2 marked paths at most, clauses a and b.
2. `abc_random_n16`: random states of 16 nodes or less and 6 marked paths or less, until the time ends.

The check of one part is `invariant.work`, with no change. This program only gives out the
parts and adds the sums. It saves a checkpoint every 2 minutes. The same command continues
from the checkpoint. On battery power below 30%, it gives out no new part until there is power.
"""
import argparse
import collections
import concurrent.futures as futures
import json
import os
import pathlib
import pickle
import random
import re
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import invariant as inv  # noqa: E402

OUT = HERE / "results" / "overnight"
FULL = {"nodes": 6, "tops": ("sandbox",), "names": inv.NAMES, "links": 1, "marks": 2, "clauses": "ab",
        "path_depth": 3, "sample": 20, "parts": 8, "random": 0, "seed": 1}
RANDOM = {"nodes": 16, "tops": ("o", "sandbox"), "names": inv.NAMES, "links": None, "marks": 6, "clauses": "abc",
          "path_depth": 4, "sample": 20, "parts": 8, "random": 50, "seed": 1000}


def parts_of_setup(setup):
    """The same parts as `invariant.run`, for a full run."""
    todo = []
    for shape in inv.shapes(setup["nodes"], setup["tops"], setup["names"]):
        first, keep = inv.canonical(shape, setup["names"])
        if first and shape:
            todo += [(len(todo) + part, shape, keep, setup, part) for part in range(setup["parts"])]
    return sorted(todo, key=lambda job: -len(job[1]))


def random_parts(setup):
    n = 0
    while True:
        yield (setup["seed"] * 1000003 + n, None, None, setup, 50)
        n += 1


def low_battery():
    try:
        text = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    level = re.search(r"(\d+)%", text)
    return "Battery Power" in text and level is not None and int(level.group(1)) < 30


def new_state(setup):
    return {"setup": setup, "done": set(), "count": collections.Counter(), "example": {}, "states": collections.Counter(),
            "faults": collections.Counter(), "notes": {}, "seconds": 0.0}


def add(state, index, part):
    state["done"].add(index)
    state["count"].update(part[0])
    for key, one in part[1].items():
        state["example"].setdefault(key, one)
    state["states"].update(part[2])
    state["faults"].update(part[3])
    for name, detail in part[4].items():
        state["notes"].setdefault(name, detail)


def save(path, data):
    new = path.with_suffix(path.suffix + ".new")
    new.write_bytes(data)
    os.replace(new, path)


def record_of(state, complete):
    """The record format of `invariant.run`, with `complete`."""
    setup = state["setup"]
    return {"setup": dict(setup, tops=list(setup["tops"]), names=list(setup["names"])), "complete": complete,
            "parts_done": len(state["done"]),
            "states": [{"start": k[0], "b": k[1], "c": k[2], "count": n} for k, n in sorted(state["states"].items())],
            "faults": dict(state["faults"]), "fault_examples": state["notes"],
            "rows": [{"start": k[0], "b": k[1], "c": k[2], "harm": list(k[3]), "a2": k[4], "b2": k[5], "c2": k[6],
                      "cells2": list(k[7]), "cells1": None if k[8] is None else list(k[8]), "count": n,
                      "example": state["example"][k]} for k, n in sorted(state["count"].items(), key=lambda i: -i[1])],
            "seconds": round(state["seconds"], 1)}


def broken(record, version=2, design="18 laws"):
    rows = inv.failures(record["rows"], record["setup"]["clauses"], version, inv.DESIGNS[design])
    return sum(r["count"] for r in rows)


def job(name, setup, todo, total, folder, jobs, stop_at=None, most=None, every=120):
    """Do the open parts. `stop_at` is a clock time, `most` a count of parts for this call. Returns the record."""
    folder.mkdir(parents=True, exist_ok=True)
    kept, log = folder / f"{name}.checkpoint", folder / f"{name}.log"
    state = pickle.loads(kept.read_bytes()) if kept.exists() else new_state(setup)
    if state["setup"] != setup:
        raise SystemExit(f"{kept} has a different setup")
    before, t0, last, told = state["seconds"], time.time(), time.time(), False

    def say(text):
        line = f"{time.strftime('%m-%d %H:%M:%S')} {name}: {text}"
        print(line, flush=True)
        with log.open("a") as f:
            f.write(line + "\n")

    def progress():
        state["seconds"] = before + time.time() - t0
        save(kept, pickle.dumps(state))
        say(f"{len(state['done'])} of {total or 'no limit'} parts, {sum(state['states'].values())} states, "
            f"{state['seconds']:.0f} s; counterexamples, 18 laws, version 2: {broken(record_of(state, False))}; "
            f"faults {dict(state['faults']) or 'none'}")

    say(f"start, {len(state['done'])} parts are in the checkpoint")
    source = (p for p in todo if p[0] not in state["done"])
    given, open_parts, ended = 0, {}, False
    with futures.ProcessPoolExecutor(jobs) as pool:
        while True:
            hold = low_battery() if time.time() - last > every or not open_parts else told
            if hold != told:
                say("low battery: no new part until there is power" if hold else "power is back")
                told = hold
            while not hold and not ended and len(open_parts) < 2 * jobs:
                if (stop_at and time.time() > stop_at) or (most and given >= most):
                    break
                part = next(source, None)
                if part is None:
                    ended = True
                    break
                open_parts[pool.submit(inv.work, part)] = part[0]
                given += 1
            if not open_parts:
                if hold:
                    time.sleep(60)
                    continue
                break
            finished, _ = futures.wait(open_parts, timeout=30, return_when=futures.FIRST_COMPLETED)
            for one in finished:
                add(state, open_parts.pop(one), one.result())
            if time.time() - last > every:
                last = time.time()
                progress()
    progress()
    record = record_of(state, ended)
    save(folder / f"{name}.json", (json.dumps(record, indent=1) + "\n").encode())
    say("complete" if ended else "stopped with open parts; the same command continues")
    return record


def write_report(name, folder, record):
    with (folder / f"{name}.txt").open("w") as f:
        print(f"Complete: {record['complete']}. Parts: {record['parts_done']}.", file=f)
        inv.report([record], out=f)


def run(hours, jobs):
    stop_at = time.time() + 3600 * hours
    todo = parts_of_setup(FULL)
    for name, setup, parts, total in (("ab_n6_links1", FULL, todo, len(todo)),
                                      ("abc_random_n16", RANDOM, random_parts(RANDOM), None)):
        record = job(name, setup, parts, total, OUT, jobs, stop_at)
        write_report(name, OUT, record)
        print(f"{name}: complete {record['complete']}; counterexamples of the 18 laws: version 2 {broken(record)}, "
              f"version 1 {broken(record, 1)}; 17 laws, version 2 {broken(record, 2, '17 laws')}", flush=True)


def speed(jobs):
    """About 25 s for each job, on a random sample of the parts. Writes nothing in the results."""
    todo = parts_of_setup(FULL)
    large = [p for p in todo if len(p[1]) == FULL["nodes"]]
    random.Random(5).shuffle(large)
    for name, setup, parts in (("ab_n6_links1", FULL, large), ("abc_random_n16", RANDOM, random_parts(RANDOM))):
        with tempfile.TemporaryDirectory() as folder:
            job(name, setup, parts, None, pathlib.Path(folder), jobs, time.time() + 25)


def selftest():
    small = dict(FULL, nodes=4, names=inv.NAMES[:2], parts=2, sample=5)
    quiet = open(os.devnull, "w")
    want = inv.run(small, 3, quiet)
    todo = parts_of_setup(small)
    with tempfile.TemporaryDirectory() as folder:
        folder = pathlib.Path(folder)
        first = job("t", small, todo, len(todo), folder, 3, most=len(todo) // 2)
        second = job("t", small, todo, len(todo), folder, 3)

    def plain(record):
        key = lambda r: json.dumps({k: v for k, v in r.items() if k != "example"}, sort_keys=True)
        return sorted(map(key, record["rows"])), record["states"], record["faults"]

    checks = [("the first half is not complete", not first["complete"] and first["parts_done"] < len(todo)),
              ("a stop and a second call give the same sums as `invariant.run`", second["complete"] and plain(second) == plain(want)),
              ("the 17 laws give counterexamples (the control)", broken(second, 2, "17 laws") > 0),
              ("version 1 gives counterexamples (the control)", broken(second, 1) > 0)]
    for text, ok in checks:
        print(("ok   " if ok else "FAIL ") + text)
    return sum(1 for _, ok in checks if not ok)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("command", choices=["run", "speed", "selftest"])
    parser.add_argument("--hours", type=float, default=8)
    parser.add_argument("--jobs", type=int, default=6)
    args = parser.parse_args()
    if args.command == "selftest":
        sys.exit(1 if selftest() else 0)
    run(args.hours, args.jobs) if args.command == "run" else speed(args.jobs)
