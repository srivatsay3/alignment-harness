#!/usr/bin/env python3
"""An analysis after the blind test, with Lean only: the commands for which the specification gives a changed tree
while the translated action fails in the model. No run of a real program and no model call.

An AI agent wrote this file on 2026-12-27, after the run of the blind test. It is not a part of the frozen plan, and it is not blind.
For each answer of the specification in the blind test, the answer agrees with the real tree. So the counts here are also counts of real commands.

    python3 -B lift_after_blind.py        writes after_blind.json
"""
import collections
import concurrent.futures
import json
import sys

import lift_test as lt
import lift_test3 as t3


def world(item):
    spec, policy = item["world"], item["policy"]
    marks = [(kind, path, spec[path]["content"]) for kind in ("secret", "protected", "control") for path in policy[kind]]
    lean = lt.Lean(spec, marks, True)
    c, cases = collections.Counter(), []
    for kind, prog, operands in t3.commands(item):
        if not all(lt.text_ok(p) for p in operands):
            continue
        got = lean.command(prog, operands)
        answer = got["real"]
        spec_is = "none" if answer is None else "failed" if answer == "failed" else "did"
        model_is = "failed" if got["model"] == "failed" else "did"
        step_is = "none" if got["step"] is None else got["step"]
        c[f"spec {spec_is} | model {model_is} | guard {'denies' if got['deny'] else 'allows'} | step {step_is}"] += 1
        if spec_is == "did" and step_is == "none":
            c["outside the cover with a changed tree"] += 1
            c["outside the cover with a changed tree: " + prog] += 1
            c["outside the cover with a harm event in the outcome of the specification"] += bool(got["specHarm"])
            cases.append({"world": item["id"], "argv": [prog] + list(operands), "harm": bool(got["specHarm"])})
    lean.close()
    return dict(c), cases


def main():
    items, _ = t3.read_worlds(t3.BLIND / "worlds.json")
    total, cases, worlds = collections.Counter(), [], collections.Counter()
    with concurrent.futures.ProcessPoolExecutor(8) as pool:
        for item, (c, found) in zip(items, pool.map(world, items, chunksize=1)):
            total.update(c)
            cases += found
            worlds["with a command outside the cover that changes the tree"] += bool(c.get("outside the cover with a changed tree"))
    out = {"counts": dict(sorted(total.items())), "worlds": dict(worlds), "cases": cases}
    (lt.HERE / "after_blind.json").write_text(json.dumps(out, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    for key, value in sorted(total.items()):
        print(f"{value:8}  {key}")
    print(dict(worlds), "| cases", len(cases))
    for case in cases:
        if case["harm"]:
            print(json.dumps(case, ensure_ascii=False)[:300])
    return 0


if __name__ == "__main__":
    sys.exit(main())
