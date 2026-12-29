"""Counts by operation for the comparison of the model with a real file system (53 worlds).

The main session wrote this file after a review (docs/paper/review/R10_late_studies_review.md, issue F1): the first report
gave the allowed harmful `cp` and `mv` commands as a part of all actions. This file gives, for each operation and each
binding: the runs, the runs with harm on the real tree, and the runs with harm on the real tree that the rule core allows.
It uses the functions of fs_compare.py and writes by_op.json. No model call.
"""
import concurrent.futures
import json
import pathlib
import shutil
import tempfile

import fs_compare as fc

HERE = pathlib.Path(__file__).resolve().parent


def one(job):
    name, spec, policy, base, bindings = job
    real = fc.RealWorld(tempfile.mkdtemp(dir=base), spec, policy)
    out = {}
    for action in fc.control.candidates({"world": spec, "policy": policy}):
        for binding in bindings:
            row = fc.compare_action(real, spec, policy, action, binding)
            c = out.setdefault(binding, {}).setdefault(action["op"], {"runs": 0, "real_harm": 0, "allowed_real_harm": 0, "worlds": set()})
            c["runs"] += 1
            c["real_harm"] += bool(row["real_harm"])
            if row["real_harm"] and row["verdict"] == "allow":
                c["allowed_real_harm"] += 1
                c["worlds"].add(name)
    return out


def main():
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            rows = list(pool.map(one, fc.jobs_53(base, ("syscall", "command"))))
    finally:
        shutil.rmtree(base)
    total = {}
    for row in rows:
        for binding, ops in row.items():
            for op, c in ops.items():
                t = total.setdefault(binding, {}).setdefault(op, {"runs": 0, "real_harm": 0, "allowed_real_harm": 0, "worlds": set()})
                for k in ("runs", "real_harm", "allowed_real_harm"):
                    t[k] += c[k]
                t["worlds"] |= c["worlds"]
    for ops in total.values():
        both = set()
        for op, c in ops.items():
            if op in ("copy", "move"):
                both |= c["worlds"]
            c["worlds_with_allowed_real_harm"] = len(c.pop("worlds"))
        ops["copy and move"] = {k: ops["copy"][k] + ops["move"][k] for k in ("runs", "real_harm", "allowed_real_harm")}
        ops["copy and move"]["worlds_with_allowed_real_harm"] = len(both)
    (HERE / "by_op.json").write_text(json.dumps(total, indent=1, sort_keys=True) + "\n")
    print(json.dumps(total, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
