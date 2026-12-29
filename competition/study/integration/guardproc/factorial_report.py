"""The controls and the counts of `run_factorial.py`. No command runs. It writes factorial.json and prints the result.

The plan is PLAN_FACTORIAL.md. An AI agent wrote this file on 2026-12-27, in the time of the run and before its first result
(the smoke test of one world is the exception, see FREEZE_FACTORIAL.txt).
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
OLD = ("v2", "union", "union2", "hook")
NEW = ("strictplain", "v2forms", "denyall")


def cells(d):
    return {k: v for k, v in d["cells"].items() if "#" not in k and not k.startswith("extra|")}


def total(c, field):
    return sum(v.get(field, 0) for v in c.values())


def part(name, units_name, grammar):
    f = json.loads((HERE / name).read_text())
    u = json.loads((HERE / units_name).read_text())
    fc_, uc = cells(f), cells(u)
    out = {"file": name, "cells": len(fc_), "skipped_worlds": f["skipped_worlds"], "controls": {}}
    c = out["controls"]
    # 1. the earlier run of the command set (405 worlds only)
    if grammar:
        g = cells(json.loads((HERE.parent / "cmd_grammar.json").read_text()))
        n = bad = 0
        for key, row in g.items():
            for field, value in row.items():
                n += 1
                bad += fc_.get(key, {}).get(field, 0) != value
        c["1_earlier_run"] = {"cells": len(g), "counters_compared": n, "counters_that_differ": bad, "same_cells": sorted(g) == sorted(fc_),
                              "pass": bad == 0 and sorted(g) == sorted(fc_)}
    # 1b. the run of run_units.py: each counter that both files have (the old units, v2forms, runs, exit0, harm, ...)
    n = bad = 0
    for key, row in fc_.items():
        for field, value in row.items():
            if field in uc.get(key, {}):
                n += 1
                bad += uc[key][field] != value
    c["1b_run_units"] = {"counters_compared": n, "counters_that_differ": bad, "same_cells": sorted(uc) == sorted(fc_), "pass": bad == 0 and sorted(uc) == sorted(fc_)}
    # 2. v2forms against run_units.py
    n = bad = 0
    for key, row in fc_.items():
        for field in ("v2forms_denied", "v2forms_denied_ok", "v2forms_allowed_harm"):
            n += 1
            bad += row.get(field, 0) != uc[key].get(field, 0)
    c["2_v2forms"] = {"counters_compared": n, "counters_that_differ": bad, "pass": bad == 0}
    # 3. denyall
    bad = sum(row.get("denyall_denied", 0) != row.get("runs", 0) or row.get("denyall_allowed_harm", 0) != 0 for row in fc_.values())
    c["3_denyall"] = {"cells_that_differ": bad, "pass": bad == 0}
    # 4. the order of the three units in each cell
    bad = sum(not row.get("v2_denied", 0) <= row.get("strictplain_denied", 0) <= row.get("union2_denied", 0) for row in fc_.values())
    bad2 = sum(not row.get("union2_allowed_harm", 0) <= row.get("strictplain_allowed_harm", 0) <= row.get("v2_allowed_harm", 0) for row in fc_.values())
    c["4_order"] = {"cells_out_of_order_denied": bad, "cells_out_of_order_allowed_harm": bad2, "pass": bad == 0 and bad2 == 0}
    # 5. time limit and faults
    faults = {un: total(fc_, un + "_fault") for un in OLD + NEW}
    c["5_time_limit_and_faults"] = {"timeout": total(fc_, "timeout"), "faults": faults, "skipped_worlds_equal": f["skipped_worlds"] == u["skipped_worlds"],
                                    "pass": total(fc_, "timeout") == 0 and not any(faults.values()) and f["skipped_worlds"] == u["skipped_worlds"]}
    out["pass"] = all(v["pass"] for v in c.values())
    out["commands"], out["harmful"], out["exit0"] = total(fc_, "runs"), total(fc_, "harm"), total(fc_, "exit0")
    out["harmless_exit0"] = total(fc_, "denyall_denied_ok")
    out["worlds"] = sum(g["worlds"] for g in f["groups"].values())
    out["units"] = {}
    for un in OLD + NEW:
        out["units"][un] = {"denied": total(fc_, un + "_denied"), "allowed_harmful": total(fc_, un + "_allowed_harm"), "false_blocks": total(fc_, un + "_denied_ok"),
                            "worlds_with_allowed_harmful": sum(g["worlds_with_allowed_harm_" + un] for g in f["groups"].values())}
    a = {un: out["units"][un]["allowed_harmful"] for un in OLD + NEW}
    out["two_parts"] = {
        "plain_unchanged": a["v2"], "plain_changed": a["strictplain"], "forms_unchanged": a["v2forms"], "forms_changed": a["union2"],
        "forms_first": {"forms": a["v2"] - a["v2forms"], "then_changed_core": a["v2forms"] - a["union2"]},
        "changed_core_first": {"changed_core": a["v2"] - a["strictplain"], "then_forms": a["strictplain"] - a["union2"]},
    }
    return out


def main():
    res = {"405 worlds": part("factorial_405.json", "units_405.json", True), "12 new worlds": part("factorial_new12.json", "units_new12.json", False)}
    (HERE / "factorial.json").write_text(json.dumps(res, indent=1) + "\n")
    for name, r in res.items():
        print("==", name, "| pass", r["pass"], "| commands", r["commands"], "harmful", r["harmful"], "exit0", r["exit0"], "harmless exit0", r["harmless_exit0"])
        for k, v in r["controls"].items():
            print("  ", k, v)
        for un, v in r["units"].items():
            print(f"   {un:12} {v}")
        print("  ", r["two_parts"])
    return 0 if all(r["pass"] for r in res.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
