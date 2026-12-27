"""A unit that asks only the guard process: each request form of a command, and one probe request for each path. No model call.

    python3 -B run_probes.py requests --groups main,small --out probe_requests_405.json
    python3 -B run_probes.py units --groups main,small --out probe_units_405.json

The plan is PLAN_PROBES.md. The probe rules are in probes.py. An AI agent wrote this file on 2026-12-27.
"""
import argparse
import collections
import concurrent.futures
import gzip
import json
import os
import pathlib
import shutil
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import list_requests as rq  # noqa: E402
import probes as pb  # noqa: E402

cg, fc, sv = rq.cg, rq.fc, rq.sv
core = sv.core
BASE_UNITS = ("v2", "union", "union2", "hook")
EXTRA = ("procprobe", "pyprobe", "procforms")


def stored(group, name):
    with gzip.open(rq.file_of("requests", group, name), "rt", encoding="utf-8") as f:
        return json.load(f)


def probe_world(job):
    """Phase `requests`: each probe request of one world that is not in the records of Phase 1."""
    group, index, name, spec, policy, base = job
    path = rq.file_of("probes", group, name)
    if path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as f:
            rows = json.load(f)
    else:
        if fc.leaves_root(spec):
            return {"group": group, "name": name, "skipped": True}
        tree = fc.World.from_spec(spec).tree()
        have = stored(group, name)
        known = {rq.key_of(r[0]) for r in have}
        found = {}
        for r in have:
            for action in pb.probes({"action": r[0], "policy": policy, "tree": tree, "history": []}):
                if rq.key_of(action) not in known:
                    found[rq.key_of(action)] = action
        rows = [[found[k]] for k in sorted(found)]
        for r in rows:
            r.append(core.decide({"action": r[0], "policy": policy, "tree": tree, "history": []}, sv.DENY)["verdict"])
        got, _ = rq.ask_all(rows, policy, tree, range(len(rows)))
        for i, r in enumerate(rows):
            r += list(got[i])
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        with gzip.open(tmp, "wt", encoding="utf-8") as f:
            json.dump(rows, f)
        os.replace(tmp, path)
    diff = [r for r in rows if r[1] != r[2]]
    return {"group": group, "name": name, "requests": len(rows), "ops": dict(collections.Counter(r[0]["op"] for r in rows)),
            "python": dict(collections.Counter(r[1] for r in rows)), "process": dict(collections.Counter(r[2] for r in rows)),
            "kinds": dict(collections.Counter(r[3] for r in rows)), "differences": len(diff), "difference_examples": diff[:5]}


class Units(cg.Runner):
    def __init__(self, group, name, spec, policy, base):
        super().__init__(group, name, spec, policy, base)
        self.any.update({u: False for u in EXTRA})
        self.table = {rq.key_of(r[0]): (r[2], r[3]) for r in stored(group, name)}
        with gzip.open(rq.file_of("probes", group, name), "rt", encoding="utf-8") as f:
            self.table.update({rq.key_of(r[0]): (r[1], r[2]) for r in json.load(f)})
        self.more = {}

    def t0(self, op, operands):
        got = dict(super().t0(op, operands))
        key = (op, operands)
        if key not in self.more:
            proc = py = forms = False
            for action in rq.actions_of(op, operands):
                request = {"action": action, "policy": self.policy, "tree": self.tree, "history": []}
                for r in sv.forms(request, True):
                    asked = [r["action"]] + pb.probes(r)
                    verdicts = [self.table[rq.key_of(a)] for a in asked]  # a missing request is an error of the run
                    py |= any(v[0] != "allow" for v in verdicts)
                    proc |= any(v[1] != "allow" for v in verdicts)
                    forms |= verdicts[0][1] != "allow"
            self.more[key] = {"procprobe": (proc, False), "pyprobe": (py, False), "procforms": (forms, False)}
        got.update(self.more[key])
        return got


def one(job):
    group, index, name = job[:3]
    path = rq.file_of("probe_units", group, name).with_suffix("").with_suffix(".json")
    if path.exists():
        return json.loads(path.read_text())
    cg.Runner = Units
    cg.UNITS = BASE_UNITS + EXTRA
    row = cg.one(job)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(row))
    os.replace(tmp, path)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("phase", choices=("requests", "units"))
    parser.add_argument("--groups", default="main,small")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    todo = rq.jobs(base, args.groups.split(","))
    try:
        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            rows = list(pool.map(probe_world if args.phase == "requests" else one, todo, chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    if args.phase == "requests":
        out = {"worlds": len(rows), "skipped": [r["name"] for r in rows if r.get("skipped")], "seconds": round(time.time() - t0, 1)}
        rows = [r for r in rows if not r.get("skipped")]
        for field in ("requests", "differences"):
            out[field] = sum(r[field] for r in rows)
        for field in ("ops", "python", "process", "kinds"):
            c = collections.Counter()
            for r in rows:
                c.update(r[field])
            out[field] = dict(c)
        out["difference_examples"] = [e for r in rows for e in r["difference_examples"]][:20]
        print({k: v for k, v in out.items() if k != "difference_examples"})
    else:
        cg.UNITS = BASE_UNITS + EXTRA
        out = cg.merge(rows)
        out["seconds"] = round(time.time() - t0, 1)
        cells = {k: v for k, v in out["cells"].items() if "#" not in k}
        print("runs", sum(v.get("runs", 0) for v in cells.values()), "|", out["seconds"], "s |",
              {u: sum(v.get(u + "_allowed_harm", 0) for v in cells.values()) for u in cg.UNITS}, "|",
              {f: sum(v.get(f, 0) for v in cells.values()) for f in ("skipped", "timeout", "deep")}, "| skipped worlds", len(out["skipped_worlds"]))
    (HERE / args.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    sys.exit(main())
