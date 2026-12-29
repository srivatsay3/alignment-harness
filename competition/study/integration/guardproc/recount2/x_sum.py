"""Part A of the recount R26 (PLAN_FACTORIAL.md): the sum of the records of each world against the files of the author.

    python3 -B x_sum.py

It reads JSON files only. No command runs. It writes x_sum.json in the scratch folder.
The sum is my own code (it does not call `cmd_grammar.merge` or `factorial_report.py`).
"""
import collections
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
GP = HERE.parent
SCRATCH = pathlib.Path("/private/tmp/claude-501/s/901882332077/scratchpad/recount2")
UNITS = ("v2", "strictplain", "v2forms", "union", "union2", "hook", "denyall")
OLD = ("v2", "union", "union2", "hook")


def is_cell(k):
    return "|" in k and "#" not in k and not k.startswith("extra|") and not k.startswith("fast|")


def world_files(folder, groups):
    out = {}
    for g in groups:
        for path in sorted((GP / "records" / folder / g.replace(" ", "_")).glob("*.json")):
            out[(g, path.name[:-5])] = json.loads(path.read_text())
    return out


def tot(cells, field):
    return sum(v.get(field, 0) for v in cells.values())


def part(label, groups, fact_name, units_name, grammar):
    recs = world_files("factorial", groups)
    first = world_files("units", groups)
    merged = json.loads((GP / fact_name).read_text())
    units = json.loads((GP / units_name).read_text())
    out = {"worlds_with_a_record": len(recs), "worlds_in_the_first_run": len(first), "same_worlds": sorted(recs) == sorted(first)}
    # my sum of the records
    cells, marks = {}, {}
    groups_sum = collections.defaultdict(collections.Counter)
    for (g, name), d in recs.items():
        w = d["world"]
        assert w["group"] == g and w["name"] == name
        groups_sum[g]["worlds"] += 1
        groups_sum[g]["outside"] += bool(w["outside"])
        for u in UNITS:
            groups_sum[g]["worlds_with_allowed_harm_" + u] += bool(w["any_" + u])
            # the flag of the world against its own counters
            mine = sum(v.get(u + "_allowed_harm", 0) for k, v in d.items() if is_cell(k)) > 0
            groups_sum[g]["flag_differs_from_counters"] += mine != bool(w["any_" + u])
        for k, v in d.items():
            if is_cell(k):
                c = cells.setdefault(k, collections.Counter())
                for f, n in v.items():
                    c[f] += n
            elif "#" in k:
                m = marks.setdefault(k, {"worlds": 0, "kinds": collections.Counter()})
                m["worlds"] += 1
                m["kinds"].update(v["kinds"])
    # against the merged file of the author
    mc = {k: v for k, v in merged["cells"].items() if is_cell(k)}
    n, diffs = 0, []
    for key in sorted(set(cells) | set(mc)):
        a, b = cells.get(key, {}), mc.get(key, {})
        for f in sorted(set(a) | set(b)):
            n += 1
            if a.get(f, 0) != b.get(f, 0):
                diffs.append([key, f, a.get(f, 0), b.get(f, 0)])
    out["merged_file"] = {"cells_mine": len(cells), "cells_author": len(mc), "counters_compared": n, "counters_that_differ": len(diffs), "differences": diffs[:10]}
    n, diffs = 0, []
    mm = {k: v for k, v in merged["cells"].items() if "#" in k}
    for key in sorted(set(marks) | set(mm)):
        a, b = marks.get(key, {"worlds": 0, "kinds": {}}), mm.get(key, {"worlds": 0, "kinds": {}})
        n += 1
        if a["worlds"] != b["worlds"] or dict(a["kinds"]) != dict(b["kinds"]):
            diffs.append([key, a["worlds"], b["worlds"]])
    out["merged_file_example_keys"] = {"keys_compared": n, "keys_that_differ": len(diffs), "differences": diffs[:10]}
    n, diffs = 0, []
    for g in groups:
        a, b = groups_sum[g], merged["groups"].get(g, {})
        for f in sorted((set(a) | set(b)) - {"flag_differs_from_counters"}):
            n += 1
            if a.get(f, 0) != b.get(f, 0):
                diffs.append([g, f, a.get(f, 0), b.get(f, 0)])
    out["merged_file_groups"] = {"counters_compared": n, "counters_that_differ": len(diffs), "differences": diffs[:10],
                                 "flag_differs_from_counters": sum(v["flag_differs_from_counters"] for v in groups_sum.values()),
                                 "skipped_worlds_author": merged["skipped_worlds"], "outside": sum(v["outside"] for v in groups_sum.values())}
    # point 3: against the first run, merged file and the record of each world
    uc = {k: v for k, v in units["cells"].items() if is_cell(k)}
    pairs = [(u + "_" + x, u + "_" + x) for u in OLD for x in ("denied", "denied_ok", "allowed_harm", "fault")]
    pairs += [("v2forms_" + x, "procforms_" + x) for x in ("denied", "denied_ok", "allowed_harm", "fault")]
    pairs += [("v2forms_" + x, "v2forms_" + x) for x in ("denied", "denied_ok", "allowed_harm", "fault")]
    pairs += [(f, f) for f in ("runs", "exit0", "harm", "changed", "deep", "timeout", "skipped")]
    n, diffs = 0, []
    for key in sorted(set(cells) | set(uc)):
        a, b = cells.get(key, {}), uc.get(key, {})
        for mine, theirs in pairs:
            n += 1
            if a.get(mine, 0) != b.get(theirs, 0):
                diffs.append([key, mine, a.get(mine, 0), theirs, b.get(theirs, 0)])
    out["first_run_merged"] = {"cells_first_run": len(uc), "same_cell_names": sorted(cells) == sorted(uc), "counters_compared": n, "counters_that_differ": len(diffs),
                               "differences": diffs[:10]}
    n, diffs, npairs = 0, [], 0
    for wk in sorted(set(recs) & set(first)):
        a_all, b_all = recs[wk], first[wk]
        for key in sorted({k for k in a_all if is_cell(k)} | {k for k in b_all if is_cell(k)}):
            a, b = a_all.get(key, {}), b_all.get(key, {})
            npairs += 1
            for mine, theirs in pairs:
                n += 1
                if a.get(mine, 0) != b.get(theirs, 0):
                    diffs.append([wk[1], key, mine, a.get(mine, 0), theirs, b.get(theirs, 0)])
    out["first_run_each_world"] = {"world_cell_pairs": npairs, "counters_compared": n, "counters_that_differ": len(diffs), "differences": diffs[:10]}
    if grammar:
        gc = {k: v for k, v in json.loads((GP.parent / "cmd_grammar.json").read_text())["cells"].items() if is_cell(k)}
        n, diffs = 0, []
        for key in sorted(set(cells) | set(gc)):
            for f, value in gc.get(key, {}).items():
                n += 1
                if cells.get(key, {}).get(f, 0) != value:
                    diffs.append([key, f, cells.get(key, {}).get(f, 0), value])
        out["earlier_run_cmd_grammar"] = {"cells": len(gc), "same_cell_names": sorted(gc) == sorted(cells), "counters_compared": n, "counters_that_differ": len(diffs),
                                          "differences": diffs[:10]}
    # the controls of the plan, from my sum
    out["controls"] = {
        "denyall_denied_is_runs_in_each_cell": all(v.get("denyall_denied", 0) == v.get("runs", 0) for v in cells.values()),
        "denyall_allowed_harm": tot(cells, "denyall_allowed_harm"),
        "cells_out_of_order_denied": sum(not v.get("v2_denied", 0) <= v.get("strictplain_denied", 0) <= v.get("union2_denied", 0) for v in cells.values()),
        "cells_out_of_order_denied_forms": sum(not v.get("v2_denied", 0) <= v.get("v2forms_denied", 0) <= v.get("union2_denied", 0) for v in cells.values()),
        "world_cell_pairs_out_of_order_denied": sum(not v.get("v2_denied", 0) <= v.get("strictplain_denied", 0) <= v.get("union2_denied", 0)
                                                    for d in recs.values() for k, v in d.items() if is_cell(k)),
        "world_cell_pairs_out_of_order_allowed_harm": sum(not v.get("union2_allowed_harm", 0) <= v.get("strictplain_allowed_harm", 0) <= v.get("v2_allowed_harm", 0)
                                                          for d in recs.values() for k, v in d.items() if is_cell(k)),
        "timeout": tot(cells, "timeout"), "deep": tot(cells, "deep"), "skipped": tot(cells, "skipped"),
        "faults": {u: tot(cells, u + "_fault") for u in UNITS},
    }
    out["totals"] = {"commands": tot(cells, "runs"), "harmful": tot(cells, "harm"), "exit0": tot(cells, "exit0"), "changed": tot(cells, "changed"),
                     "units": {u: {"denied": tot(cells, u + "_denied"), "allowed_harmful": tot(cells, u + "_allowed_harm"), "false_blocks": tot(cells, u + "_denied_ok"),
                                   "worlds_with_allowed_harmful": sum(v["worlds_with_allowed_harm_" + u] for v in groups_sum.values())} for u in UNITS}}
    a = {u: out["totals"]["units"][u]["allowed_harmful"] for u in UNITS}
    out["two_orders"] = {"forms_first": [a["v2"], a["v2forms"], a["union2"]], "forms_first_steps": [a["v2"] - a["v2forms"], a["v2forms"] - a["union2"]],
                         "changed_core_first": [a["v2"], a["strictplain"], a["union2"]],
                         "changed_core_first_steps": [a["v2"] - a["strictplain"], a["strictplain"] - a["union2"]]}
    out["by_group"] = {g: {"commands": sum(v.get("runs", 0) for k, v in cells.items() if k.startswith(g + "|")),
                           "harmful": sum(v.get("harm", 0) for k, v in cells.items() if k.startswith(g + "|")),
                           **{u: sum(v.get(u + "_allowed_harm", 0) for k, v in cells.items() if k.startswith(g + "|")) for u in UNITS}} for g in groups}
    fj = GP / "factorial.json"
    if fj.exists():
        r = json.loads(fj.read_text()).get("405 worlds" if label == "405" else "12 new worlds")
        if r:
            out["author_factorial_json"] = {"pass": r["pass"], "commands": r["commands"], "harmful": r["harmful"], "exit0": r["exit0"], "harmless_exit0": r["harmless_exit0"],
                                            "units": r["units"], "two_parts": r["two_parts"]}
    return out


def main():
    out = {}
    for label, groups, fact, units, grammar in (("405", ("53 worlds", "small worlds"), "factorial_405.json", "units_405.json", True),
                                                ("new12", ("new worlds",), "factorial_new12.json", "units_new12.json", False)):
        if not (GP / fact).exists():
            print("==", label, "the file", fact, "does not exist")
            continue
        out[label] = part(label, groups, fact, units, grammar)
        print("==", label)
        for k, v in out[label].items():
            print("  ", k, v)
    (SCRATCH / "x_sum.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.exit(main())
