"""For each command that a variant denies: the outcome in the model and on the real tree. No model call. Exploratory.

The cost of a variant is the denied commands that work on the real tree and cause no harm there.
A command that fails and still causes harm counts as harm.
It writes cost_check.json. The main session wrote this file.
"""
import collections
import concurrent.futures
import json
import pathlib
import shutil
import sys
import tempfile

import fs_compare as fc
import strict_variant as sv

HERE = pathlib.Path(__file__).resolve().parent


def one(job):
    name, spec, policy, base, variant = job
    case = {"world": spec, "policy": policy}
    real = fc.RealWorld(tempfile.mkdtemp(dir=base), spec, policy)
    tree = fc.World.from_spec(spec).tree()
    out = collections.Counter()
    for action in fc.control.candidates(case):
        status, events = fc.control.run_alone(case, action)
        verdict = sv.decide(variant, {"action": action, "policy": policy, "tree": tree, "history": []})
        for binding in fc.bindings_of(spec, action):
            g = real.run(action, binding)
            key = "|".join((binding, verdict, "model: " + ("fails" if status != "ok" else "harm" if events else "no harm"),
                            "real: " + ("harm" if g["harm"] else "fails" if g["status"] != "ok" else "no harm")))
            out[key] += 1
    return dict(out)


def main():
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    groups = {"53 worlds": [(n, s, p) for n, s, p, _, _ in fc.jobs_53(base, ())],
              "small worlds": [(f"small-{n:03}", w, p) for n, (w, p) in enumerate(fc.small_worlds.worlds(3))]}
    total = {}
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            for group, items in groups.items():
                for variant in ("v2", "nofail", "union"):
                    t = collections.Counter()
                    for row in pool.map(one, [(n, s, p, base, variant) for n, s, p in items], chunksize=4):
                        t.update(row)
                    total.setdefault(group, {})[variant] = dict(sorted(t.items()))
    finally:
        shutil.rmtree(base)
    (HERE / "cost_check.json").write_text(json.dumps(total, indent=1, sort_keys=True) + "\n")
    for group, by in total.items():
        for variant, t in by.items():
            for binding in ("syscall", "command", "command-R"):
                work = sum(v for k, v in t.items() if k.startswith(binding + "|") and k.endswith("real: no harm"))
                denied = sum(v for k, v in t.items() if k.startswith(binding + "|deny") and k.endswith("real: no harm"))
                harm = sum(v for k, v in t.items() if k.startswith(binding + "|") and k.endswith("real: harm"))
                allowed = sum(v for k, v in t.items() if k.startswith(binding + "|allow") and k.endswith("real: harm"))
                print(f"{group} | {variant} | {binding}: work and no harm {work}, of these denied {denied}; harm {harm}, of these allowed {allowed}")


if __name__ == "__main__":
    sys.exit(main())
