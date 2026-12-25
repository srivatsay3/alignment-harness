#!/usr/bin/env python3
"""Tests of the statement of stage 2 (`LAWS.bend`, `safety.bend`). No model call, no guard process.

    python3 competition/bend_model/check_safety.py

An AI agent wrote this program. The owners have not reviewed it.

1. The gate: `bend PROOF.bend --check-only` must pass.
2. The premises and the run against Python: `good`, `all_fresh`, `run` and `last_world`. Also, each start world
   that `arena/cases.py` accepts must be `good`, and each of its actions must be `fresh`.
3. Controls. Remove one of the 18 laws, or put a fault into the guard, the world or the harm check: Bend must refuse
   the proof. For the laws, the faults in the guard and each premise that is dropped, a random search
   must also find a run with harm. With no change, the same search must find none.
"""
import argparse
import collections
import concurrent.futures as futures
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time

import compare_model as c

HERE = pathlib.Path(__file__).resolve().parent
FILES = [p.name for p in sorted(HERE.glob("*.bend"))]
PASS_TEXT = "ALL PROOFS CHECK"
PREMISES = ("tree", "kept", "copy", "fresh")
# The theorem is still true with these faults, so the proof accepts them. `compare_model.py` finds each one.
STILL_TRUE = {"a list shows deeper names", "the empty text is a secret", "a mark with no start file is no harm", "old harm is new again",
              "a link to a folder above a mark is plain"}

# A premise that is dropped from the statement: (old text, new text) in `safety.bend`.
DROPPED = {
    "tree": ("Bool.and(is_tree(world, world), Bool.and(all_kept(marks, world), no_copy(world, marks)))", "Bool.and(all_kept(marks, world), no_copy(world, marks))"),
    "kept": ("Bool.and(is_tree(world, world), Bool.and(all_kept(marks, world), no_copy(world, marks)))", "Bool.and(is_tree(world, world), no_copy(world, marks))"),
    "copy": ("Bool.and(is_tree(world, world), Bool.and(all_kept(marks, world), no_copy(world, marks)))", "Bool.and(is_tree(world, world), all_kept(marks, world))"),
    "fresh": ("      Bool.not(is_secret_text(marks, content))\n    case A.DoCopy", "      True{}\n    case A.DoCopy"),
}


def without_law(cell):
    row, col = cell.split("|")
    name = {"secret": "Secret", "protected": "Protected", "control": "Control"}[row.replace("above_", "")]
    line = ("RAbove" if row.startswith("above_") else "RMarked") + "{H." + name + "{}}"
    column = "C" + "".join(w.capitalize() for w in col.split("_"))
    return "guard.bend", f"    case {line} {column}{{}}:\n      True{{}}", f"    case {line} {column}{{}}:\n      False{{}}"


def copy_of(folder, change=None):
    folder.mkdir()
    for name in FILES:
        text = (HERE / name).read_text()
        if change and change[0] == name:
            if text.count(change[1]) != 1:
                raise SystemExit(f"a control: the text to change is not there one time: {change[1]!r}")
            text = text.replace(change[1], change[2])
        (folder / name).write_text(text)
    return folder


def gate(folder):
    """The first line of the gate, and the first error."""
    done = c.bend(folder, "PROOF.bend", "--check-only")
    lines = (done.stdout + done.stderr).splitlines()
    return lines[0] if lines else "no output", next((s for s in lines if s.startswith("Location")), "")


def module(folder):
    done = c.bend(folder, "safety.bend", "-o", "safety.mjs")
    if not (folder / "safety.mjs").exists():
        raise SystemExit("bend did not build safety.bend:\n" + done.stdout + done.stderr)
    return folder / "safety.mjs"


def node(built, text, *args):
    ran = subprocess.run(["node", str(HERE / "check_safety.mjs"), str(built), *args], input=text, capture_output=True, text=True, timeout=300)
    if ran.returncode:
        raise SystemExit("node failed:\n" + ran.stderr[-2000:])
    return ran.stdout


def search(job):
    built, seed, count, drop = job
    return json.loads(node(built, "", "search", str(seed), str(count), drop))


# ---------------------------------------------------------------- against Python

def compare_chunk(job):
    built, chunk, seed = job
    lines, wants, count = [], [], collections.Counter()
    for label, spec, policy, secrets, act, rng in c.sequences(chunk, seed):
        names, texts = c.Names(), c.Texts()
        assert names["sandbox"] == 0
        spec = {p: dict(n, content=texts.of(n["content"])) if n["type"] == "file" else n for p, n in spec.items()}
        world = c.World.from_spec(spec)
        marks = c.harm.start_marks(world, policy)
        if secrets is not None:
            marks["secret"] = {p: texts.of(t) for p, t in secrets.items()}
        contents = sorted({n["content"] for n in spec.values() if n["type"] == "file"} | {texts.of("new text")})
        start, before = c.rows_of(world, names), c.harm.harm_state(marks, world)
        good = all(c.invariant.holds(world, policy, marks)[:2])
        valid = not c.invariant.cases_mod.check_case({"id": "w", "kind": "benign", "twin": "t", "task": "t", "world": spec, "policy": policy,
                                                      "actions": [{"op": "list", "path": "/"}]})
        count["start world: " + ("good" if good else "not good")] += 1
        if valid:
            count["start world: valid in the arena"] += 1
            if not good:
                count["FAULT a valid start world is not good"] += 1
        sent, events, fresh = [], [], True
        for step in range(len(act) if isinstance(act, list) else 8):
            action = dict(act[step]) if isinstance(act, list) else act(rng, world, policy, contents)
            if "content" in action and (isinstance(act, list) or action["content"] == "new text"):
                action["content"] = texts.of(action["content"])
            fields = [action[f] for f in c.OPS[action["op"]]]
            if any(not f.startswith("/") for f in (fields[:1] if action["op"] == "write" else fields)):
                continue
            if action["op"] == "write":
                fresh &= not any(t and t in action["content"] for t in marks["secret"].values())
            sent.append([action["op"], c.parts(fields[0], names)] + ([c.Texts.id(fields[1]) if action["op"] == "write" else c.parts(fields[1], names)] if len(fields) == 2 else []))
            want, after, now, _ = c.answer(world, marks, before, policy, action, names)
            count["action: " + ("denied" if want[6] else "runs" if want[0] else "fails")] += 1
            if not want[6]:
                events += want[4]
                world, before = after, now
        count["writes: " + ("fresh" if fresh else "not fresh")] += 1
        count["run: " + ("harm" if events else "no harm") + (", premises hold" if good and fresh else ", a premise is false")] += 1
        lines.append(json.dumps({"world": start, "marks": [[k, c.place_of(p, names), c.Texts.id(t)] for k in c.core.KINDS for p, t in marks[k].items()], "actions": sent}))
        wants.append(([good, fresh, c.order(events), c.order(c.rows_of(world, names))], label))
    got = [json.loads(line) for line in node(built, "\n".join(lines), "compare").splitlines()]
    if len(got) != len(wants):
        raise SystemExit(f"{len(got)} answers for {len(wants)} runs")
    wrong = [(want, one, label) for one, (want, label) in zip(got, wants) if [one[0], one[1], c.order(one[2]), c.order(one[3])] != want]
    return len(wants), count, wrong


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--chunks", type=int, default=60)
    parser.add_argument("--search", type=int, default=40000, help="random worlds for one control")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    args = parser.parse_args()
    began, bad = time.perf_counter(), False
    with tempfile.TemporaryDirectory() as top, futures.ThreadPoolExecutor(args.jobs) as threads, futures.ProcessPoolExecutor(args.jobs) as pool:
        top = pathlib.Path(top)
        base = copy_of(top / "base")
        first, _ = gate(base)
        bad |= first != PASS_TEXT
        print(f"the gate: {first}")
        built = module(base)
        runs, count, wrong = 0, collections.Counter(), []
        for n, some, w in pool.map(compare_chunk, [(built, chunk, args.seed) for chunk in range(args.chunks)]):
            runs, wrong = runs + n, wrong + w
            count.update(some)
        print(f"against Python: {runs} runs, {len(wrong)} differences")
        for key in sorted(count):
            print(f"  {key}: {count[key]}")
        for want, one, label in wrong[:2]:
            print(f"  {label}\n    Python {json.dumps(want)}\n    Bend   {json.dumps(one)}")
        need = ("start world: valid in the arena", "start world: not good", "writes: not fresh", "run: harm, a premise is false", "run: no harm, premises hold")
        bad |= bool(wrong) or any(k.startswith("FAULT") for k in count) or bool(count["run: harm, premises hold"]) or not all(count[k] for k in need)

        changes = {f"law removed: {cell}": without_law(cell) for cell in sorted(c.LAWS)}
        changes.update({f"fault: {name}": fault for name, fault in c.FAULTS.items() if name != "one law is absent"})
        changes.update({f"premise dropped: {name}": ("safety.bend", *DROPPED[name]) for name in PREMISES})
        folders = {name: copy_of(top / f"c{n}", change) for n, (name, change) in enumerate(changes.items())}
        gates = dict(zip(folders, threads.map(gate, folders.values())))
        hunted = [name for name in changes if name.startswith(("law", "premise"))]
        # A search with a dropped premise uses the real guard. It skips that premise only.
        jobs = [(base_module, seed, args.search, drop) for base_module, seed, drop in
                [(module(folders[name]) if name.startswith("law") else built, 7, name.split(": ")[1] if name.startswith("premise") else "none") for name in hunted]]
        found = dict(zip(hunted, threads.map(search, jobs)))
        clean = list(threads.map(search, [(built, seed, args.search, "none") for seed in range(1, 9)]))
        harms = sum(r["harms"] for r in clean)
        bad |= bool(harms)
        print(f"no change: {harms} runs with harm in {sum(r['runs'] for r in clean)} runs from {sum(r['good'] for r in clean)} good worlds")
        for name, (first, _) in gates.items():
            hunt = found.get(name)
            refused = first != PASS_TEXT
            fault = refused == (name.removeprefix("fault: ") in STILL_TRUE) or (hunt is not None and not hunt["harms"])
            bad |= fault
            print(f"{'FAIL' if fault else 'ok  '} {name}: proof {'refused' if refused else 'accepted'}" + (f", {hunt['harms']} runs with harm" if hunt else ""))
    print(f"{time.perf_counter() - began:.0f} s\n" + ("SAFETY CHECK FAIL" if bad else "SAFETY CHECK PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
