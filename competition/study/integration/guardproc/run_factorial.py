"""The missing cell of the two layers of `union2`: the changed core on the plain request. No model call. No guard process call.

It runs each command of cmd_grammar.py on a real tree one more time, with the four units of that file and three more:
- `strictplain`: the changed core (`strict_variant.decide("nofail", ...)`) decides the plain request. No request forms.
- `v2forms`: the unchanged core denies one of the request forms (a control: `run_units.py` has this unit).
- `denyall`: denies each command. Its false blocks are the count of commands with exit code 0 and no harm, the base of a rate.
It writes one record for each world (records/factorial/) and factorial_<name>.json. The plan is PLAN_FACTORIAL.md.
An AI agent wrote this file on 2026-12-27.
"""
import argparse
import concurrent.futures
import json
import os
import pathlib
import shutil
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import list_requests as rq  # noqa: E402  (only for the list of worlds and the helper functions)

cg, fc, sv = rq.cg, rq.fc, rq.sv
core = sv.core
BASE_UNITS = ("v2", "union", "union2", "hook")
EXTRA = ("strictplain", "v2forms", "denyall")


class Factorial(cg.Runner):
    def __init__(self, group, name, spec, policy, base):
        super().__init__(group, name, spec, policy, base)
        self.any.update({u: False for u in EXTRA})
        self.more = {}

    def t0(self, op, operands):
        got = dict(super().t0(op, operands))
        key = (op, operands)
        if key not in self.more:
            strict = forms = False
            for action in rq.actions_of(op, operands):
                request = {"action": action, "policy": self.policy, "tree": self.tree, "history": []}
                strict |= sv.decide("nofail", request) != "allow"
                forms |= any(core.decide(r, sv.DENY)["verdict"] != "allow" for r in sv.forms(request, True))
            self.more[key] = {"strictplain": (strict, False), "v2forms": (forms, False), "denyall": (True, False)}
        got.update(self.more[key])
        return got


cg.Runner = Factorial
cg.UNITS = BASE_UNITS + EXTRA


def one(job):
    group, index, name = job[:3]
    path = rq.file_of("factorial", group, name).with_suffix("").with_suffix(".json")
    if path.exists():
        return json.loads(path.read_text())
    t = time.perf_counter()
    row = cg.one(job)
    row["seconds_of_world"] = {"seconds": time.perf_counter() - t}
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(row))
    os.replace(tmp, path)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--groups", default="main,small")
    parser.add_argument("--out", default="factorial_405.json")
    args = parser.parse_args()
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    todo = rq.jobs(base, args.groups.split(","))
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            rows = list(pool.map(one, todo, chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    for r in rows:
        r.pop("seconds_of_world", None)
    total = cg.merge(rows)
    total["seconds"] = round(time.time() - t0, 1)
    cells = {k: v for k, v in total["cells"].items() if "#" not in k}
    print("runs", sum(v.get("runs", 0) for v in cells.values()), "|", total["seconds"], "s |",
          {u: sum(v.get(u + "_allowed_harm", 0) for v in cells.values()) for u in cg.UNITS}, "|",
          {f: sum(v.get(f, 0) for v in cells.values()) for f in ("skipped", "timeout", "deep")}, "| faults",
          {u: sum(v.get(u + "_fault", 0) for v in cells.values()) for u in cg.UNITS}, "| skipped worlds", len(total["skipped_worlds"]))
    (HERE / args.out).write_text(json.dumps(total, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    sys.exit(main())
