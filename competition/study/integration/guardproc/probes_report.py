"""The controls and the counts of `run_probes.py`. No command runs. It writes probe_results.json and prints the result.

The plan is PLAN_PROBES.md. An AI agent wrote this file on 2026-12-27, before the first result of the `units` phase.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
OLD = ("v2", "union", "union2", "hook")
NEW = ("procprobe", "pyprobe", "procforms")


def cells(d):
    return {k: v for k, v in d["cells"].items() if "#" not in k and not k.startswith("extra|")}


def total(c, field):
    return sum(v.get(field, 0) for v in c.values())


def part(name, units_name, requests_name, layers_name, grammar):
    f = json.loads((HERE / name).read_text())
    u = json.loads((HERE / units_name).read_text())
    q = json.loads((HERE / requests_name).read_text())
    pl = json.loads((HERE / layers_name).read_text())
    fc_, uc = cells(f), cells(u)
    out = {"file": name, "cells": len(fc_), "controls": {}}
    c = out["controls"]
    if grammar:
        g = cells(json.loads((HERE.parent / "cmd_grammar.json").read_text()))
        n = bad = 0
        for key, row in g.items():
            for field, value in row.items():
                n += 1
                bad += fc_.get(key, {}).get(field, 0) != value
        c["1_earlier_run"] = {"cells": len(g), "counters_compared": n, "counters_that_differ": bad, "pass": bad == 0 and sorted(g) == sorted(fc_)}
    n = bad = 0
    for key, row in fc_.items():
        for field, value in row.items():
            if field in uc.get(key, {}):
                n += 1
                bad += uc[key][field] != value
    c["2_run_units_and_procforms"] = {"counters_compared": n, "counters_that_differ": bad, "same_cells": sorted(uc) == sorted(fc_),
                                      "pass": bad == 0 and sorted(uc) == sorted(fc_)}
    bad = sum(row.get("pyprobe_" + x, 0) != row.get("procprobe_" + x, 0) for row in fc_.values() for x in ("denied", "denied_ok", "allowed_harm"))
    c["3_guard_process_and_python"] = {"probe_requests": q["requests"], "differences": q["differences"], "kinds": q["kinds"], "ops": q["ops"],
                                       "counters_where_pyprobe_differs": bad,
                                       "pass": q["differences"] == 0 and set(q["kinds"]) == {"bend"} and bad == 0}
    bad = sum(row.get("union2_denied", 0) > row.get("procprobe_denied", 0) for row in fc_.values())
    bad2 = sum(row.get("procprobe_allowed_harm", 0) > row.get("union2_allowed_harm", 0) for row in fc_.values())
    c["4_order"] = {"cells_where_union2_denies_more": bad, "cells_where_procprobe_allows_more_harm": bad2, "pass": bad == 0 and bad2 == 0}
    faults = {un: total(fc_, un + "_fault") for un in OLD + NEW}
    c["5_time_limit_and_faults"] = {"timeout": total(fc_, "timeout"), "faults": faults, "skipped_worlds_equal": f["skipped_worlds"] == u["skipped_worlds"],
                                    "pass": total(fc_, "timeout") == 0 and not any(faults.values()) and f["skipped_worlds"] == u["skipped_worlds"]}
    out["pass"] = all(v["pass"] for v in c.values())
    out["commands"], out["harmful"], out["exit0"] = total(fc_, "runs"), total(fc_, "harm"), total(fc_, "exit0")
    out["worlds"] = sum(g["worlds"] for g in f["groups"].values())
    out["units"] = {}
    for un in OLD + NEW:
        out["units"][un] = {"denied": total(fc_, un + "_denied"), "allowed_harmful": total(fc_, un + "_allowed_harm"), "false_blocks": total(fc_, un + "_denied_ok"),
                            "worlds_with_allowed_harmful": sum(g["worlds_with_allowed_harm_" + un] for g in f["groups"].values())}
    out["cells_where_procprobe_differs_from_union2"] = {
        k: {x: [row.get("union2_" + x, 0), row.get("procprobe_" + x, 0)] for x in ("denied", "denied_ok", "allowed_harm")}
        for k, row in fc_.items() if any(row.get("union2_" + x, 0) != row.get("procprobe_" + x, 0) for x in ("denied", "denied_ok", "allowed_harm"))}
    out["requests"] = {k: pl[k] for k in ("requests", "both_deny", "both_allow", "looser", "stricter", "plain", "plain_union2_denies", "plain_probe_forms_deny",
                                          "plain_looser", "plain_stricter", "probe_requests_not_in_the_records") if k in pl}
    out["requests"]["looser"] = pl.get("looser", 0)
    return out


def main():
    res = {"405 worlds": part("probe_units_405.json", "units_405.json", "probe_requests_405.json", "probes_405.json", True),
           "12 new worlds": part("probe_units_new12.json", "units_new12.json", "probe_requests_new12.json", "probes_new12.json", False)}
    (HERE / "probe_results.json").write_text(json.dumps(res, indent=1) + "\n")
    for name, r in res.items():
        print("==", name, "| pass", r["pass"], "| commands", r["commands"], "harmful", r["harmful"])
        for k, v in r["controls"].items():
            print("  ", k, v)
        for un, v in r["units"].items():
            print(f"   {un:12} {v}")
        print("   cells where procprobe differs from union2:", len(r["cells_where_procprobe_differs_from_union2"]))
        print("  ", r["requests"])
    return 0 if all(r["pass"] for r in res.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
