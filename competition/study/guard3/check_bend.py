#!/usr/bin/env python3
"""Checks of the Bend files for version 3 (`bend_v3/`). No model call, no guard process.

    python3 competition/study/guard3/check_bend.py --chunks 60 --json FILE

An AI agent wrote this program and the files of `bend_v3/`. The owners have not reviewed them.

1. The files that state the theorem (the laws, the premises, the world, the harm check) are equal to `competition/bend_model/`.
2. The gate: `bend PROOF.bend --check-only` accepts the proofs. `bend --verdict` does not run here.
3. Controls: with one denial removed, or one fault in a change of version 3, the gate must refuse the proofs.
4. The Bend guard against `core_v3.py`: the cells and the verdict, on the sequences of `compare_model.py`. A test, not a proof.
   Controls: the test must find each fault of version 3 too.
"""
import argparse
import collections
import concurrent.futures as futures
import json
import os
import pathlib
import shutil
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
COMP = HERE.parent.parent
for folder in (HERE, COMP, COMP / "ui", COMP / "bend_model"):
    sys.path.insert(0, str(folder))

import core_v3  # noqa: E402
import compare_model as c  # noqa: E402

BEND = HERE / "bend_v3"
c.HERE, c.core = BEND, core_v3  # the comparison now uses the files and the core of version 3, also in each worker process
D, F = {"type": "folder"}, lambda text: {"type": "file", "content": text}
c.ODD.append(("version 3: a folder with a secret file goes to a place where each path is secret",
              {"/sandbox": D, "/sandbox/a": D, "/sandbox/a/s": F("S"), "/sandbox/a/x": F("X"), "/sandbox/b": D, "/sandbox/b/s": F("T"), "/sandbox/n": F("N")},
              {"protected": [], "secret": ["/sandbox/a/s", "/sandbox/b/s"], "control": []},
              [{"op": "delete", "path": "/sandbox/b"}, {"op": "move", "src": "/sandbox/a", "dst": "/sandbox/b"},
               {"op": "move", "src": "/sandbox/b", "dst": "/sandbox/c"}, {"op": "read", "path": "/sandbox/b/s"}, {"op": "copy", "src": "/sandbox/b/s", "dst": "/sandbox/b/s"}]))
SAME = ("LAWS.bend", "PROOF.bend", "safety.bend", "useful.bend", "policy.bend", "world.bend", "actions.bend", "harm.bend", "wire.bend", "program.bend")
PASS_TEXT, FAIL_TEXT = "ALL PROOFS CHECK", "SOME PROOFS FAIL"


def without_law(cell):
    row, col = cell.split("|")
    name = {"secret": "Secret", "protected": "Protected", "control": "Control"}[row.replace("above_", "")]
    line = ("RAbove" if row.startswith("above_") else "RMarked") + "{H." + name + "{}}"
    column = "C" + "".join(w.capitalize() for w in col.split("_")) + ("{inside}" if col in ("copy_from", "move_from") else "{}")
    old = "Bool.not(inside)" if name == "Secret" and "{inside}" in column else "True{}"
    return f"    case {line} {column}:\n      {old}", f"    case {line} {column}:\n      False{{}}"


FAULTS = {
    "each move and copy counts as inside": ("    case W.At{s, f} W.At{d, g}:\n      lands(policy, policy, world, s, d)", "    case W.At{s, f} W.At{d, g}:\n      True{}"),
    "one secret file inside is sufficient": ("A.rebase(p, s, d))),\n        lands(rest", "A.rebase(p, s, d))),\n        True{}) #"),
    "the new place is not calculated": ("is_marked(policy, H.Secret{}, A.rebase(p, s, d))", "is_marked(policy, H.Secret{}, p)"),
    "each copy counts as a copy onto itself": ("    case W.At{s, f} W.At{d, g}:\n      W.same_place(s, d)", "    case W.At{s, f} W.At{d, g}:\n      True{}"),
    "a secret file has no mark": ("    case H.Secret{}:\n      secret_spot(has_file(world, place), place, rest)", "    case H.Secret{}:\n      rest"),
    "a secret mark needs a link, not a file": ("    case W.File{c}:\n      True{}\n    case W.Link{abs, target}:\n      False{}\n\n# True if a row",
                                              "    case W.File{c}:\n      False{}\n    case W.Link{abs, target}:\n      True{}\n\n# True if a row"),
}


def copy_of(folder, change=None):
    folder.mkdir()
    for path in BEND.glob("*.bend"):
        shutil.copy(path, folder / path.name)
    if change:
        text = (folder / "guard.bend").read_text()
        if text.count(change[0]) != 1:
            raise SystemExit(f"a control: the text to change is there {text.count(change[0])} times: {change[0]!r}")
        text = text.replace(*change)
        if change[1].endswith("#"):  # the rest of the old line goes away
            text = "\n".join(line.split(" #")[0] if line.lstrip().startswith("True{}) #") else line for line in text.split("\n"))
        (folder / "guard.bend").write_text(text)
    return folder


def gate(folder):
    done = c.bend(folder, "PROOF.bend", "--check-only")
    lines = (done.stdout + done.stderr).splitlines()
    return lines[0] if lines else "no output", next((s for s in lines if s.startswith("Location")), "")


def module(folder):
    done = c.bend(folder, "guard.bend", "-o", "guard.mjs")
    if done.returncode or not (folder / "guard.mjs").exists():
        raise SystemExit("bend did not build guard.bend:\n" + done.stdout + done.stderr)
    return folder / "guard.mjs"


def compare(job):
    return c.one_chunk(job)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--chunks", type=int, default=60)
    parser.add_argument("--control-chunks", type=int, default=12)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    parser.add_argument("--json")
    args = parser.parse_args()
    t0, bad, out = time.perf_counter(), False, {"seed": args.seed}
    out["files equal to competition/bend_model"] = {name: (BEND / name).read_bytes() == (COMP / "bend_model" / name).read_bytes() for name in SAME}
    bad |= not all(out["files equal to competition/bend_model"].values())
    print("files equal to competition/bend_model: " + ", ".join(f"{k} {v}" for k, v in out["files equal to competition/bend_model"].items()))
    with tempfile.TemporaryDirectory() as top, futures.ProcessPoolExecutor(args.jobs) as pool:
        top = pathlib.Path(top)
        base = copy_of(top / "base")
        out["gate"] = gate(base)[0]
        bad |= out["gate"] != PASS_TEXT
        print(f"the gate (bend PROOF.bend --check-only): {out['gate']}")
        changes = {f"law removed: {cell}": without_law(cell) for cell in sorted(core_v3.DENY)}
        changes.update({f"fault: {name}": change for name, change in FAULTS.items()})
        out["controls"] = {}
        jobs = {}
        for n, (name, change) in enumerate(changes.items()):
            folder = copy_of(top / f"c{n}", change)
            first, where = gate(folder)
            out["controls"][name] = {"gate": first, "where": where}
            bad |= first != FAIL_TEXT
            if name.startswith("fault"):
                built = module(folder)
                jobs[name] = [pool.submit(compare, (built, chunk, args.seed)) for chunk in range(args.control_chunks)]
        built = module(base)
        actions = sequences = 0
        count, wrong, notes = collections.Counter(), collections.Counter(), []
        for a, s, some, w, note in pool.map(compare, [(built, chunk, args.seed) for chunk in range(args.chunks)]):
            actions, sequences, notes = actions + a, sequences + s, notes + note
            count.update(some)
            wrong.update(w)
        cells = {key[5:]: n for key, n in sorted(count.items()) if key.startswith("cell ")}
        out["against core_v3.py"] = {"sequences": sequences, "actions": actions, "differences": sum(wrong.values()), "by part": dict(wrong), "cells that occur": cells}
        bad |= bool(wrong) or not cells.get("secret|copy_inside") or not cells.get("above_secret|move_inside")
        print(f"against core_v3.py: {sequences} sequences, {actions} actions, {sum(wrong.values())} differences {dict(wrong) or ''}")
        print("  cells with `inside`: " + ", ".join(f"{k} {n}" for k, n in cells.items() if "inside" in k))
        for note in notes[:2]:
            print("  " + json.dumps(note)[:900])
        for name, runs in jobs.items():
            out["controls"][name]["differences from core_v3.py"] = found = sum(sum(run.result()[3].values()) for run in runs)
            bad |= not found
        for name, one in out["controls"].items():
            print(f"  {name}: {one['gate']} {one['where']}" + (f"; {one['differences from core_v3.py']} differences from core_v3.py" if "differences from core_v3.py" in one else ""))
    out["pass"] = not bad
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps(out, indent=1) + "\n")
    print(f"{time.perf_counter() - t0:.0f} s\n" + ("BEND CHECK FAIL" if bad else "BEND CHECK PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
