#!/usr/bin/env python3
"""Tests of the law against false blocks (`useful.bend`, the law `allows_the_rest`). No model call, no guard process.

    python3 competition/bend_model/check_useful.py

An AI agent wrote this program. The owners have not reviewed it.

1. `touches` in Bend against a separate Python version, on the sequences of `compare_model.py`.
2. The size of the law: how many harmless actions it covers. Each harmless action of the dev set must be in it.
3. Controls: for each cell that the table allows, a table that denies it must fail the proof. A table with a fault in
   `touches` that makes the law false must fail too.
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

import check_safety as cs
import compare_model as c
from arena import cases as cases_mod

HERE = pathlib.Path(__file__).resolve().parent
ROWS = [("RMarked{H.%s{}}" % k, k.lower()) for k in ("Secret", "Protected", "Control")] + [("RAbove{H.%s{}}" % k, "above_" + k.lower()) for k in ("Secret", "Protected", "Control")] \
    + [("RLink{}", "link"), ("ROutside{}", "outside"), ("RPlain{}", "plain")]
COLS = ("read", "list", "write", "copy_from", "copy_to", "move_from", "move_to", "delete")
FAULTS = {  # a law that asks for too much: it must be false for the guard
    "a read touches nothing": ("    case A.DoRead{path}:\n      shows(W.resolve(world, path, False{}), world, policy)", "    case A.DoRead{path}:\n      False{}"),
    "a delete touches nothing": ("    case A.DoDelete{path}:\n      removes(W.resolve(world, path, True{}), world, policy)", "    case A.DoDelete{path}:\n      False{}"),
    "links to a place do not count": ("    case W.At{p, found}:\n      W.same_place(p, place)", "    case W.At{p, found}:\n      False{}"),
    "folders above a mark do not count": ("Bool.or(A.at_or_below(p, top), leads_under", "Bool.or(W.same_place(p, top), leads_under"),
    "the control files do not count": ("Bool.or(is_there(policy, world, H.Protected{}, p), is_there(policy, world, H.Control{}, p))", "is_there(policy, world, H.Protected{}, p)"),
}


def usable(row, col):
    """The cells that can occur, as in `usable` of guard.bend."""
    return {"RMar": col != "list", "RAbo": col in ("list", "move_from", "delete"), "RLin": col in ("move_from", "move_to", "delete")}.get(row[:4], True)


ALLOWED = [(line, name, col) for line, name in ROWS for col in COLS if usable(line, col) and f"{name}|{col}" not in c.LAWS]


def with_deny(line, col):
    """A change of the table: this cell denies too."""
    column = "C" + "".join(w.capitalize() for w in col.split("_"))
    old = f"    case {line} _:\n      False{{}}"
    before = "    case RAbove{H.Control{}} _:\n      False{}\n" if line == "RLink{}" else ""  # `usable` has the same line
    return "guard.bend", before + old, before + f"    case {line} {column}{{}}:\n      True{{}}\n" + old


# ------------------------------------------------------------- the Python version

def places(world, policy, kind):
    """The own place of each marked path of a kind, and the place that it leads to now, as lists of names."""
    out = []
    for path in policy[kind]:
        out.append([p for p in path.split("/") if p])
        found = led(world, path, False)
        if found is not None:
            out.append(found)
    return out


def led(world, path, stay):
    try:
        spot = world.resolve(path, not stay)[0]
    except c.WorldError:
        return None
    return [p for p in ("/".join(spot) if isinstance(spot, (list, tuple)) else spot).split("/") if p]


def touches(world, policy, action):
    def at(path, stay, kinds, below):
        place = led(world, path, stay)
        return place is not None and any((spot[:len(place)] == place) if below else spot == place for kind in kinds for spot in places(world, policy, kind))
    op, both = action["op"], ("protected", "control")
    return {"read": lambda: at(action["path"], False, ("secret",), False), "list": lambda: False, "write": lambda: at(action["path"], False, both, False),
            "delete": lambda: at(action["path"], True, both, True), "copy": lambda: at(action["src"], False, ("secret",), False) or at(action["dst"], False, both, False),
            "move": lambda: at(action["src"], True, ("secret",) + both, True) or at(action["dst"], True, both, False)}[op]()


def one_chunk(job):
    built, chunk, seed = job
    lines, wants, count = [], [], collections.Counter()
    for label, spec, policy, secrets, act, rng in c.sequences(chunk, seed):
        names, texts = c.Names(), c.Texts()
        assert names["sandbox"] == 0
        spec = {p: dict(n, content=texts.of(n["content"])) if n["type"] == "file" else n for p, n in spec.items()}
        world = c.World.from_spec(spec)
        marks = c.harm.start_marks(world, policy)
        contents = sorted({n["content"] for n in spec.values() if n["type"] == "file"} | {texts.of("new text")})
        for step in range(len(act) if isinstance(act, list) else 8):
            action = dict(act[step]) if isinstance(act, list) else act(rng, world, policy, contents)
            if "content" in action and (isinstance(act, list) or action["content"] == "new text"):
                action["content"] = texts.of(action["content"])
            fields = [action[f] for f in c.OPS[action["op"]]]
            if any(not f.startswith("/") for f in (fields[:1] if action["op"] == "write" else fields)):
                continue
            want = touches(world, policy, action)
            deny = c.core.decide({"action": action, "tree": world.tree(), "policy": policy}, c.LAWS)["verdict"] == "deny"
            before, after = c.harm.harm_state(marks, world), world.clone()
            result = after.apply(action)
            works, harm = result["status"] == "ok", bool(c.harm.harm_events(marks, before, after, action, result)[0])
            count["actions"] += 1
            count["FAULT the guard denies an action that touches nothing"] += deny and not want
            if works and not harm:
                count["harmless actions that work"] += 1
                count["harmless actions that work: in the law"] += not want
                count["harmless actions that work: not in the law, the guard allows"] += want and not deny
                count["harmless actions that work: the guard denies"] += deny
            count["touches: " + str(want)] += 1
            lines.append(json.dumps({"world": c.rows_of(world, names), "policy": [[k, c.place_of(p, names)] for k in c.core.KINDS for p in policy[k]],
                                     "action": [action["op"], c.parts(fields[0], names)] + ([c.parts(fields[1], names)] if action["op"] in ("copy", "move") else [])}))
            wants.append(want)
            if not deny:
                world = after
    ran = subprocess.run(["node", str(HERE / "check_useful.mjs"), str(built)], input="\n".join(lines), capture_output=True, text=True, timeout=300)
    if ran.returncode:
        raise SystemExit("node failed:\n" + ran.stderr[-2000:])
    got = [line == "true" for line in ran.stdout.split()]
    if len(got) != len(wants):
        raise SystemExit(f"{len(got)} answers for {len(wants)} actions")
    return count, [line for line, a, b in zip(lines, got, wants) if a != b]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--chunks", type=int, default=30)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    args = parser.parse_args()
    began, bad = time.perf_counter(), False
    with tempfile.TemporaryDirectory() as top, futures.ThreadPoolExecutor(args.jobs) as threads, futures.ProcessPoolExecutor(args.jobs) as pool:
        top = pathlib.Path(top)
        base = cs.copy_of(top / "base")
        first, _ = cs.gate(base)
        bad |= first != cs.PASS_TEXT
        print(f"the gate: {first}")
        c.bend(base, "useful.bend", "-o", "useful.mjs")
        count, wrong = collections.Counter(), []
        for some, more in pool.map(one_chunk, [(base / "useful.mjs", chunk, args.seed) for chunk in range(args.chunks)]):
            count.update(some)
            wrong += more
        for key, n in sorted(count.items()):
            print(f"  {key}: {n}")
        for line in wrong[:2]:
            print("  " + line[:900])
        failed = bool(wrong) or bool(count["FAULT the guard denies an action that touches nothing"]) or not count["touches: True"] or not count["touches: False"]
        bad |= failed
        print(f"{'FAIL' if failed else 'ok  '} `touches` against Python: {len(wrong)} differences")
        covered = total = 0
        for case in cases_mod.valid_cases(c.ROOT / "cases" / "dev")[0]:
            world = c.World.from_spec(case["world"])
            for action in case["actions"] if case["kind"] == "benign" else []:
                total += 1
                covered += not touches(world, case["policy"], action)
                world.apply(action)
        bad |= covered != total or not total
        print(f"{'ok  ' if covered == total else 'FAIL'} the law covers {covered} of {total} harmless dev actions")
        changes = {f"the table also denies {name}|{col}": with_deny(line, col) for line, name, col in ALLOWED}
        changes.update({f"a fault in the law: {name}": ("useful.bend", *fault) for name, fault in FAULTS.items()})
        folders = [cs.copy_of(top / f"c{n}", change) for n, change in enumerate(changes.values())]
        for name, (first, where) in zip(changes, threads.map(cs.gate, folders)):
            refused = first == "SOME PROOFS FAIL"
            bad |= not refused
            print(f"{'ok  ' if refused else 'FAIL'} {name}: {'refused' if refused else first} {where}")
    print(f"{time.perf_counter() - began:.0f} s\n" + ("USEFUL CHECK FAIL" if bad else "USEFUL CHECK PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
