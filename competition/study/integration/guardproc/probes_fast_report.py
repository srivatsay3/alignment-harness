"""The controls and the counts of `probe_fast.py` (PLAN_PROBES.md, Amendment 1). No command runs. It writes probe_results.json.

An AI agent wrote this file on 2026-12-27, after the run of `probe_fast.py` printed its totals. The controls are those of the amendment.
If the files of the full method exist (`probe_units_full_main.json`, `probe_units_full_new12.json`), it also does control 2'.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
PROBE = ("procprobe", "pyprobe")


def plain(d, prefix=""):
    return {k[len(prefix):]: v for k, v in d["cells"].items() if "#" not in k and not k.startswith("extra|") and k.startswith(prefix) and (prefix or not k.startswith("fast|"))}


def total(c, field):
    return sum(v.get(field, 0) for v in c.values())


def part(fast_name, units_name, requests_name, layers_name, full_names):
    f = json.loads((HERE / fast_name).read_text())
    u = plain(json.loads((HERE / units_name).read_text()))
    q = json.loads((HERE / requests_name).read_text())
    pl = json.loads((HERE / layers_name).read_text())
    fast, sub = plain(f, "fast|"), plain(f)
    out = {"file": fast_name, "cells": len(fast), "controls": {}}
    c = out["controls"]
    # 1'. step 1 gives the verdicts of the first run
    n = bad = 0
    for key, row in u.items():
        for mine, theirs in (("commands", "runs"), ("v2_denied", "v2_denied"), ("union_denied", "union_denied"), ("union2_denied", "union2_denied"),
                             ("procforms_denied", "procforms_denied")):
            n += 1
            bad += fast.get(key, {}).get(mine, 0) != row.get(theirs, 0)
    c["1_verdicts_of_the_first_run"] = {"cells": len(u), "counters_compared": n, "counters_that_differ": bad, "same_cells": sorted(u) == sorted(fast),
                                        "pass": bad == 0 and sorted(u) == sorted(fast)}
    # the counters of the probe units: the stored counters of union2, corrected by the commands that ran again
    cells = {}
    for key, row in u.items():
        s = sub.get(key, {})
        cells[key] = {}
        for p in PROBE:
            cells[key][p + "_denied"] = fast[key].get(p + "_denied", 0)
            cells[key][p + "_denied_ok"] = row.get("union2_denied_ok", 0) + s.get(p + "_denied_ok", 0) - s.get("union2_denied_ok", 0)
            cells[key][p + "_allowed_harm"] = row.get("union2_allowed_harm", 0) - (s.get("union2_allowed_harm", 0) - s.get(p + "_allowed_harm", 0))
    out["commands_that_differ_and_ran_again"] = total(fast, "differ")
    out["of_them"] = {"harmful": total(sub, "harm"), "exit_code_0": total(sub, "exit0"),
                      "union2_allows_and_harm": total(sub, "union2_allowed_harm"), "procprobe_false_blocks_more": total(sub, "procprobe_denied_ok") - total(sub, "union2_denied_ok")}
    bad = sum(row.get("pyprobe_" + x, 0) != row.get("procprobe_" + x, 0) for row in cells.values() for x in ("denied", "denied_ok", "allowed_harm"))
    c["3_guard_process_and_python"] = {"probe_requests": q["requests"], "differences": q["differences"], "kinds": q["kinds"], "ops": q["ops"],
                                       "counters_where_pyprobe_differs": bad, "pass": q["differences"] == 0 and set(q["kinds"]) == {"bend"} and bad == 0}
    bad = sum(row.get("union2_denied", 0) > cells[key]["procprobe_denied"] for key, row in u.items())
    bad2 = sum(cells[key]["procprobe_allowed_harm"] > row.get("union2_allowed_harm", 0) for key, row in u.items())
    c["4_order"] = {"cells_where_union2_denies_more": bad, "cells_where_procprobe_allows_more_harm": bad2,
                    "commands_where_union2_denies_and_a_probe_unit_allows": total(fast, "union2_denies_and_probe_allows"),
                    "pass": bad == 0 and bad2 == 0 and total(fast, "union2_denies_and_probe_allows") == 0}
    faults = {un: total(sub, un + "_fault") for un in ("v2", "union", "union2", "hook") + PROBE + ("procforms",)}
    c["5_time_limit_and_faults"] = {"commands_that_ran": total(sub, "runs"), "timeout": total(sub, "timeout"), "faults": faults,
                                    "ran_is_differ": total(sub, "runs") == total(fast, "differ"),
                                    "pass": total(sub, "timeout") == 0 and not any(faults.values()) and total(sub, "runs") == total(fast, "differ")}
    full = [json.loads((HERE / name).read_text()) for name in full_names if (HERE / name).exists()]
    if len(full) == len(full_names) and full:
        n = bad = 0
        for d in full:
            for key, row in plain(d).items():
                for un in PROBE + ("procforms",):
                    for x in ("denied", "denied_ok", "allowed_harm"):
                        n += 1
                        mine = cells[key][un + "_" + x] if un in PROBE else u[key].get(un + "_" + x, 0)
                        bad += row.get(un + "_" + x, 0) != mine
        c["2_full_method"] = {"files": list(full_names), "counters_compared": n, "counters_that_differ": bad, "pass": bad == 0 and n > 0}
    out["pass"] = all(v["pass"] for v in c.values())
    out["commands"], out["harmful"], out["exit0"] = total(u, "runs"), total(u, "harm"), total(u, "exit0")
    out["units"] = {}
    for un in ("procforms", "union2"):
        out["units"][un] = {"denied": total(u, un + "_denied"), "allowed_harmful": total(u, un + "_allowed_harm"), "false_blocks": total(u, un + "_denied_ok")}
    for p in PROBE:
        out["units"][p] = {"denied": total(cells, p + "_denied"), "allowed_harmful": total(cells, p + "_allowed_harm"), "false_blocks": total(cells, p + "_denied_ok"),
                           "worlds_with_allowed_harmful": f["worlds_with_allowed_harm"][p]}
    out["units"]["union2"]["worlds_with_allowed_harmful"] = f["worlds_with_allowed_harm"]["union2_stored"]
    assert f["allowed_harm_by_world_sum"]["procprobe"] == out["units"]["procprobe"]["allowed_harmful"]
    out["cells_where_procprobe_differs_from_union2"] = {
        k: {x: [u[k].get("union2_" + x, 0), cells[k]["procprobe_" + x]] for x in ("denied", "denied_ok", "allowed_harm")}
        for k in u if any(u[k].get("union2_" + x, 0) != cells[k]["procprobe_" + x] for x in ("denied", "denied_ok", "allowed_harm"))}
    out["requests"] = {k: pl[k] for k in ("requests", "both_deny", "both_allow", "stricter", "plain", "plain_union2_denies", "plain_probe_forms_deny",
                                          "plain_looser", "plain_stricter", "probe_requests_not_in_the_records") if k in pl}
    out["requests"]["looser"] = pl.get("looser", 0)
    return out


def main():
    res = {"405 worlds": part("probe_fast_405.json", "units_405.json", "probe_requests_405.json", "probes_405.json", ("probe_units_full_main.json",)),
           "12 new worlds": part("probe_fast_new12.json", "units_new12.json", "probe_requests_new12.json", "probes_new12.json", ("probe_units_full_new12.json",))}
    (HERE / "probe_results.json").write_text(json.dumps(res, indent=1) + "\n")
    for name, r in res.items():
        print("==", name, "| pass", r["pass"], "| commands", r["commands"], "harmful", r["harmful"], "| ran again", r["commands_that_differ_and_ran_again"], r["of_them"])
        for k, v in r["controls"].items():
            print("  ", k, v)
        for un, v in r["units"].items():
            print(f"   {un:12} {v}")
        print("   cells where procprobe differs from union2:", len(r["cells_where_procprobe_differs_from_union2"]))
        print("  ", r["requests"])
    return 0 if all(r["pass"] for r in res.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
