"""The probe unit on the command set, with a run of only the commands where it differs from `union2`. No model call.

    python3 -B probe_fast.py --groups main,small --out probe_fast_405.json
    python3 -B probe_fast.py --groups new --out probe_fast_new12.json

The plan is PLAN_PROBES.md with its Amendment 1. An AI agent wrote this file on 2026-12-27.
For each command it computes the verdict of each unit with no command run. It runs again only the commands where
`procprobe` or `pyprobe` differs from `union2`. `probes_report.py` then corrects the stored counters of `union2`.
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
import run_probes as rp  # noqa: E402

cg, fc, sv = rq.cg, rq.fc, rq.sv
VERDICTS = ("v2", "union", "union2", "procforms", "procprobe", "pyprobe")


class Fast(rp.Units):
    def run(self, part, prog, opts, operands, sform="", dform="", base=None):
        key = "|".join((self.group, part, prog, opts, sform, dform))
        f = self.out.setdefault("fast|" + key, collections.Counter())
        for p in operands:  # the same test as `Runner.run`: an operand that leaves the tree
            place = os.path.realpath(self.root + p)
            if place != self.root and not place.startswith(self.root + "/"):
                f["skipped"] += 1
                return
        v = self.t0(cg.OPS[prog], operands)
        f["commands"] += 1
        for u in VERDICTS:
            f[u + "_denied"] += v[u][0]
        if v["procprobe"][0] == v["union2"][0] and v["pyprobe"][0] == v["union2"][0]:
            return
        f["differ"] += 1
        f["union2_denies_and_probe_allows"] += v["union2"][0] and not (v["procprobe"][0] and v["pyprobe"][0])
        super().run(part, prog, opts, operands, sform, dform, base)


def one(job):
    group, index, name = job[:3]
    path = rq.file_of("probe_fast", group, name).with_suffix("").with_suffix(".json")
    if path.exists():
        return json.loads(path.read_text())
    cg.Runner = Fast
    cg.UNITS = rp.BASE_UNITS + rp.EXTRA
    row = cg.one(job)
    if "skipped_world" not in row:
        # worlds with an allowed harmful command: the stored count of `union2`, less the harmful commands that the probe unit denies
        stored = json.loads(rq.file_of("units", group, name).with_suffix("").with_suffix(".json").read_text())
        have = sum(v.get("union2_allowed_harm", 0) for k, v in stored.items() if "#" not in k and k != "world" and isinstance(v, dict))
        for u in ("procprobe", "pyprobe"):
            less = sum(v.get("union2_allowed_harm", 0) - v.get(u + "_allowed_harm", 0) for k, v in row.items()
                       if "#" not in k and k != "world" and not k.startswith("fast|"))
            row["world"]["any_" + u] = have - less > 0
            row["world"]["allowed_harm_" + u] = have - less
        row["world"]["any_union2_stored"] = have > 0
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(row))
    os.replace(tmp, path)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--groups", default="main,small")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    todo = rq.jobs(base, args.groups.split(","))
    try:
        with concurrent.futures.ProcessPoolExecutor(4) as pool:
            rows = list(pool.map(one, todo, chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    worlds = [r["world"] for r in rows if "world" in r]
    cg.UNITS = rp.BASE_UNITS + rp.EXTRA
    out = cg.merge(rows)
    out["seconds"] = round(time.time() - t0, 1)
    out["worlds_with_allowed_harm"] = {u: sum(w["any_" + u] for w in worlds) for u in ("procprobe", "pyprobe", "union2_stored")}
    out["allowed_harm_by_world_sum"] = {u: sum(w["allowed_harm_" + u] for w in worlds) for u in ("procprobe", "pyprobe")}
    fast = {k: v for k, v in out["cells"].items() if k.startswith("fast|")}
    print("commands", sum(v.get("commands", 0) for v in fast.values()), "| differ", sum(v.get("differ", 0) for v in fast.values()),
          "| union2 denies and a probe unit allows", sum(v.get("union2_denies_and_probe_allows", 0) for v in fast.values()),
          "|", out["seconds"], "s |", out["worlds_with_allowed_harm"], out["allowed_harm_by_world_sum"])
    (HERE / args.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    sys.exit(main())
