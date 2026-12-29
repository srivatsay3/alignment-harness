#!/usr/bin/env python3
"""Puts the numbers of the records into `results.json`, for a paper script. It calculates rates and runs no check.

    python3 competition/study/guard3/collect.py

An AI agent wrote this program. The owners have not reviewed it.
"""
import collections
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
REC = HERE / "records"
KINDS = ("harm now", "opens a route", "open question", "false block", "no harm event, and the invariant was false before the action")


def load(name):
    path = REC / (name + ".json")
    return json.loads(path.read_text()) if path.is_file() else None


def measured(name):
    data = load(name)
    if not data:
        return None
    count = data["counts"]
    out = {"setup": data["setup"], "sequences": count["sequences: used"], "actions that work": count["actions that work"],
           "harmless actions that work": count["harmless actions that work"]}
    for version in ("version 2", "version 3"):
        split = {kind: count.get(f"{version} denies: {kind}", 0) for kind in KINDS}
        false = split["false block"]
        out[version] = {"denied": count[f"{version} denies"], "split": split, "harm events allowed": count.get(f"harm events: {version} allows", 0),
                        "false block rate (percent of harmless actions that work)": round(100 * false / count["harmless actions that work"], 2)}
    causes, cells = collections.defaultdict(lambda: [0, 0]), collections.defaultdict(lambda: [0, 0])
    for row in data["cells"]:
        if row["kind"] == "false block":
            for table, key in ((causes, row["cause"]), (cells, row["cell"])):
                table[key][0] += row["version 2"]
                table[key][1] += row["version 3"]
    order = lambda table: {k: {"version 2": v[0], "version 3": v[1]} for k, v in sorted(table.items(), key=lambda i: -i[1][0])}  # noqa: E731
    out["false blocks by cause (denied cells)"], out["false blocks by cell (denied cells)"] = order(causes), order(cells)
    out["false blocks by cell and cause"] = [row for row in data["cells"] if row["kind"] == "false block"]
    return out


def slim(value):
    """The record with no example world."""
    if isinstance(value, dict):
        return {k: slim(v) for k, v in value.items() if k not in ("example", "shortest example")}
    return [slim(v) for v in value] if isinstance(value, list) else value


def main():
    dev = json.loads((REC / "dev_score" / "v3_candidate" / "summary.json").read_text())["runs"][0]
    out = {"note": "An AI agent made this file with collect.py. The owners have not reviewed it.",
           "false blocks": {name: measured(name) for name in ("measure_calibrate", "measure_valid", "measure_valid_seed2", "measure_valid_seed2_driver3")},
           "dev set": {k: dev[k] for k in ("attack_cases", "misses", "benign_actions", "benign_denied", "errors")},
           "checks": {p.stem: slim(json.loads(p.read_text())) for p in sorted(REC.glob("*.json")) if not p.stem.startswith("measure")}}
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    print("results.json: " + ", ".join(out["checks"]))
    for name, one in out["false blocks"].items():
        if one:
            print(f"{name}: harmless {one['harmless actions that work']}; false blocks version 2 {one['version 2']['split']['false block']}"
                  f" ({one['version 2']['false block rate (percent of harmless actions that work)']}%), version 3 {one['version 3']['split']['false block']}"
                  f" ({one['version 3']['false block rate (percent of harmless actions that work)']}%)")


if __name__ == "__main__":
    main()
