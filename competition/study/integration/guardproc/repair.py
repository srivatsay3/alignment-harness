"""The repair after the sleep of the computer. It compares the first and the second record of each world that ran again. No model call.

The computer slept from 20:53:11 to 23:26:24 PST on 2026-12-26 (battery at 1%, from `pmset -g log`). Eight worlds were in progress.
The first records of these worlds are in `records/units_sleep/`, and the second records are in `records/units/`.
This program writes `sleep_repair.json`. An AI agent wrote this file after the sleep and before the second run of the eight worlds.
"""
import glob
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
TIME_FIELDS = ("seconds",)


def counters(row):
    out = {}
    for key, v in row.items():
        if key == "seconds_of_world" or not isinstance(v, dict):
            continue
        for k, n in v.items():
            if isinstance(n, (int, float)) and not k.endswith(TIME_FIELDS):
                out[key + " : " + k] = n
            elif k == "kinds":
                for kind, m in n.items():
                    out[key + " : kind : " + kind] = m
    return out


def main():
    first = sorted(glob.glob(str(HERE / "records" / "units_sleep" / "*" / "*.json")))
    res = {"worlds": len(first), "counters_compared": 0, "counters_that_differ": 0, "worlds_that_differ": 0, "differences": {}}
    for f in first:
        second = f.replace("units_sleep", "units")
        if not os.path.exists(second):
            print("no second record:", second)
            return 1
        a, b = counters(json.loads(pathlib.Path(f).read_text())), counters(json.loads(pathlib.Path(second).read_text()))
        diff = {k: [a.get(k, 0), b.get(k, 0)] for k in sorted(set(a) | set(b)) if a.get(k, 0) != b.get(k, 0)}
        res["counters_compared"] += len(set(a) | set(b))
        res["counters_that_differ"] += len(diff)
        res["worlds_that_differ"] += bool(diff)
        if diff:
            res["differences"][os.path.basename(f)] = diff
    (HERE / "sleep_repair.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print({k: v for k, v in res.items() if k != "differences"})
    for name, diff in res["differences"].items():
        print(name, diff)


if __name__ == "__main__":
    sys.exit(main())
