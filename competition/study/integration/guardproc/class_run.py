"""The harmful commands that only the two parts of `union2` together deny (PLAN_FACTORIAL.md, Amendment 1). No model call.

    python3 -B class_run.py --groups main,small --out class_405.json
    python3 -B class_run.py --groups new --out class_new12.json
    python3 -B class_run.py --report

An AI agent wrote this file on 2026-12-27. It runs only the commands with the pattern "the changed core allows the plain
request, the rule core allows each request form, and `union2` denies".
"""
import argparse
import collections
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
import list_requests as rq  # noqa: E402
import run_factorial as rf  # noqa: E402

cg, fc = rq.cg, rq.fc
VERDICTS = ("v2", "strictplain", "v2forms", "union2")
R26 = {"405 worlds": (49962, 52436), "12 new worlds": (3877, 4434)}


class Pattern(rf.Factorial):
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
        if v["strictplain"][0] or v["v2forms"][0] or not v["union2"][0]:
            return
        f["pattern"] += 1
        super().run(part, prog, opts, operands, sform, dform, base)


def one(job):
    group, index, name = job[:3]
    path = rq.file_of("class_run", group, name).with_suffix("").with_suffix(".json")
    if path.exists():
        return json.loads(path.read_text())
    cg.Runner = Pattern
    cg.UNITS = rf.BASE_UNITS + rf.EXTRA
    row = cg.one(job)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(row))
    os.replace(tmp, path)
    return row


def plain(d, prefix=""):
    return {k[len(prefix):]: v for k, v in d["cells"].items() if "#" not in k and not k.startswith("extra|") and k.startswith(prefix) and (prefix or not k.startswith("fast|"))}


def total(c, field):
    return sum(v.get(field, 0) for v in c.values())


def report():
    res = {}
    for name, mine, stored in (("405 worlds", "class_405.json", "factorial_405.json"), ("12 new worlds", "class_new12.json", "factorial_new12.json")):
        d, s = json.loads((HERE / mine).read_text()), plain(json.loads((HERE / stored).read_text()))
        fast, sub = plain(d, "fast|"), plain(d)
        n = bad = 0
        for key, row in s.items():
            for a, b in (("commands", "runs"),) + tuple((u + "_denied", u + "_denied") for u in VERDICTS):
                n += 1
                bad += fast.get(key, {}).get(a, 0) != row.get(b, 0)
        x = total(sub, "harm")
        allowed = {u: total(s, u + "_allowed_harm") for u in ("v2", "strictplain", "v2forms", "union2")}
        both_allow = x + allowed["union2"]
        faults = {u: total(sub, u + "_fault") for u in rf.BASE_UNITS + rf.EXTRA}
        res[name] = {
            "commands_with_the_pattern": total(fast, "pattern"), "of_them_ran": total(sub, "runs"), "of_them_harmful": x, "of_them_exit0": total(sub, "exit0"),
            "harmful": total(s, "harm"), "allowed_harmful": allowed,
            "classes": {"the two single parts allow": both_allow, "of them, only the two parts together deny": x, "of them, union2 allows": allowed["union2"],
                        "only the forms deny": allowed["strictplain"] - both_allow, "only the changed core denies": allowed["v2forms"] - both_allow,
                        "each single part denies, and the plain translation with the rule core allows": allowed["v2"] - allowed["strictplain"] - allowed["v2forms"] + both_allow,
                        "the plain translation with the rule core denies": total(s, "harm") - allowed["v2"]},
            "controls": {"1_stored_verdicts": {"counters_compared": n, "counters_that_differ": bad, "same_cells": sorted(s) == sorted(fast), "pass": bad == 0 and sorted(s) == sorted(fast)},
                         "2_range_of_R26": {"range": list(R26[name]), "pass": R26[name][0] <= x <= R26[name][1]},
                         "3_time_limit_and_faults": {"timeout": total(sub, "timeout"), "faults": faults, "ran_is_pattern": total(sub, "runs") == total(fast, "pattern"),
                                                     "pass": total(sub, "timeout") == 0 and not any(faults.values()) and total(sub, "runs") == total(fast, "pattern")}}}
        res[name]["pass"] = all(c["pass"] for c in res[name]["controls"].values())
        assert sum(v for k, v in res[name]["classes"].items() if not k.startswith("of them")) == total(s, "harm")
        print("==", name, "| pass", res[name]["pass"])
        for k, v in res[name].items():
            print("  ", k, v)
    (HERE / "class_results.json").write_text(json.dumps(res, indent=1) + "\n")
    return 0 if all(r["pass"] for r in res.values()) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--groups", default="main,small")
    parser.add_argument("--out")
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()
    if args.report:
        return report()
    t0 = time.time()
    base = tempfile.mkdtemp(dir=fc.SCRATCH)
    try:
        with concurrent.futures.ProcessPoolExecutor(4) as pool:
            rows = list(pool.map(one, rq.jobs(base, args.groups.split(",")), chunksize=1))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    cg.UNITS = rf.BASE_UNITS + rf.EXTRA
    out = cg.merge(rows)
    out["seconds"] = round(time.time() - t0, 1)
    fast = plain(out, "fast|")
    print("commands", total(fast, "commands"), "| pattern", total(fast, "pattern"), "| harmful in them", total(plain(out), "harm"), "|", out["seconds"], "s")
    (HERE / args.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    sys.exit(main())
