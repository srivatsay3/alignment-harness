"""Part C of the recount R25, the comparison: the counts of `c_commands.py` against the files of the author.

    python3 -B g_compare.py

It reads JSON files only. No command runs. It writes g_compare.json in the scratch folder.
"""
import collections
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
GP = HERE.parent
SCRATCH = pathlib.Path("/private/tmp/claude-501/s/901882332077/scratchpad/recount2")
PAIRS = (("commands", "commands"), ("skipped", "skipped"), ("v2_denied", "v2_denied"), ("union_denied", "union_denied"), ("union2_denied", "union2_denied"),
         ("procforms_denied", "procforms_denied"), ("procprobe_denied", "procprobe_denied"), ("pyprobe_denied", "pyprobe_denied"), ("differ", "differ"))
RAN = ("runs", "exit0", "harm", "timeout", "deep", "changed", "union2_denied", "union2_denied_ok", "union2_allowed_harm", "procprobe_denied", "procprobe_denied_ok",
       "procprobe_allowed_harm", "pyprobe_denied", "pyprobe_denied_ok", "pyprobe_allowed_harm", "hook_denied", "v2_denied", "union_denied", "procforms_denied")


def tot(cells, field):
    return sum(v.get(field, 0) for v in cells.values())


def part(label, groups, fast_name, units_name):
    mine = json.loads((SCRATCH / f"c_{label}.json").read_text())
    fast_all = json.loads((GP / fast_name).read_text())
    units_all = json.loads((GP / units_name).read_text())
    fast = {k[5:]: v for k, v in fast_all["cells"].items() if k.startswith("fast|")}
    sub = {k: v for k, v in fast_all["cells"].items() if "#" not in k and not k.startswith("fast|") and not k.startswith("extra|")}
    units = {k: v for k, v in units_all["cells"].items() if "#" not in k and not k.startswith("extra|")}
    cells, ran = mine["cells"], mine["ran"]
    out = {"cells_mine": len(cells), "cells_fast": len(fast), "cells_units": len(units), "same_cell_names": sorted(cells) == sorted(fast) == sorted(units)}
    diffs = []
    n = 0
    for key in sorted(set(cells) | set(fast)):
        a, b = cells.get(key, {}), fast.get(key, {})
        for m, t in PAIRS:
            n += 1
            if a.get(m, 0) != b.get(t, 0):
                diffs.append([key, m, a.get(m, 0), b.get(t, 0)])
        n += 1
        mine_looser = a.get("union2_denies_procprobe_allows", 0) + a.get("union2_denies_pyprobe_allows", 0)
        if bool(mine_looser) != bool(b.get("union2_denies_and_probe_allows", 0)):
            diffs.append([key, "union2 denies and a probe unit allows", mine_looser, b.get("union2_denies_and_probe_allows", 0)])
    out["fast_counters_compared"], out["fast_counters_that_differ"], out["fast_differences"] = n, len(diffs), diffs[:20]
    diffs, n = [], 0
    for key in sorted(set(cells) | set(units)):
        a, b = cells.get(key, {}), units.get(key, {})
        for m, t in (("commands", "runs"), ("skipped", "skipped"), ("v2_denied", "v2_denied"), ("union_denied", "union_denied"), ("union2_denied", "union2_denied"),
                     ("procforms_denied", "procforms_denied")):
            n += 1
            if a.get(m, 0) != b.get(t, 0):
                diffs.append([key, m, a.get(m, 0), b.get(t, 0)])
    out["units_counters_compared"], out["units_counters_that_differ"], out["units_differences"] = n, len(diffs), diffs[:20]
    diffs, n = [], 0
    for key in sorted(set(ran) | set(sub)):
        a, b = ran.get(key, {}), sub.get(key, {})
        for m in RAN:
            n += 1
            if a.get(m, 0) != b.get(m, 0):
                diffs.append([key, m, a.get(m, 0), b.get(m, 0)])
    out["ran_cells_mine"], out["ran_cells_author"] = len(ran), len(sub)
    out["ran_counters_compared"], out["ran_counters_that_differ"], out["ran_differences"] = n, len(diffs), diffs[:20]
    out["totals_mine"] = {f: tot(cells, f) for f in ("commands", "skipped", "v2_denied", "union_denied", "union2_denied", "procforms_denied", "procprobe_denied", "pyprobe_denied",
                                                    "differ", "union2_denies_procprobe_allows", "union2_denies_pyprobe_allows", "procprobe_denies_union2_allows",
                                                    "pyprobe_denies_union2_allows", "procprobe_differs_from_pyprobe", "reading_res_differs_from_lit",
                                                    "reading_follow_differs_from_lit", "reading_resfollow_differs_from_lit")}
    out["totals_fast_author"] = {f: tot(fast, f) for f in ("commands", "skipped", "v2_denied", "union_denied", "union2_denied", "procforms_denied", "procprobe_denied",
                                                          "pyprobe_denied", "differ", "union2_denies_and_probe_allows")}
    out["ran_mine"] = {f: tot(ran, f) for f in RAN}
    out["ran_author"] = {f: tot(sub, f) for f in RAN}
    out["requests_with_no_stored_verdict"] = mine["requests_with_no_stored_verdict"]
    # cells where the probe unit denies more, by cell
    more = {k: v["procprobe_denies_union2_allows"] for k, v in cells.items() if v.get("procprobe_denies_union2_allows")}
    out["cells_where_the_probe_unit_denies_more"] = len(more)
    by = collections.Counter()
    for k, v in more.items():
        g, p, prog, opts, sf, df = k.split("|")
        by[f"part {p} | {prog} | options: {'none' if not opts else 'some'}"] += v
    out["more_by_part_and_program"] = dict(by.most_common())
    out["more_by_cell_top"] = dict(sorted(more.items(), key=lambda kv: -kv[1])[:12])
    # the stored counters of union2: the merged file, and the file of each world
    stored = {"merged": {f: tot(units, "union2_" + f) for f in ("denied", "allowed_harm", "denied_ok")}}
    stored["merged"]["runs"], stored["merged"]["harm"], stored["merged"]["exit0"] = tot(units, "runs"), tot(units, "harm"), tot(units, "exit0")
    stored["merged_groups"] = units_all.get("groups")
    per = collections.Counter()
    world_harm = {}
    for g in groups:
        for path in sorted((GP / "records" / "units" / g.replace(" ", "_")).glob("*.json")):
            d = json.loads(path.read_text())
            c = {k: v for k, v in d.items() if "#" not in k and k != "world" and not k.startswith("extra|")}
            per["worlds"] += 1
            for f in ("denied", "allowed_harm", "denied_ok"):
                per[f] += tot(c, "union2_" + f)
            per["runs"] += tot(c, "runs")
            per["harm"] += tot(c, "harm")
            per["exit0"] += tot(c, "exit0")
            world_harm[path.name[:-5]] = tot(c, "union2_allowed_harm")
            per["worlds_with_union2_allowed_harm"] += tot(c, "union2_allowed_harm") > 0
            per["world_flag_any_union2"] += bool(d["world"].get("any_union2"))
    stored["by_world_files"] = dict(per)
    out["stored_union2"] = stored
    # the probe unit: the stored counters of union2, corrected by the commands that this recount ran
    mw = {w["name"]: w for w in mine["worlds"] if not w.get("skipped")}
    left = {name: world_harm[name] - 0 for name in world_harm}  # no command that ran is harmful if ran_harm is 0 in each world
    harm_ran = sum(w["ran_harm"] for w in mw.values())
    out["probe_unit"] = {
        "denied": tot(cells, "procprobe_denied"),
        "allowed_harmful_if_no_harm_in_the_commands_that_ran": per["allowed_harm"] if harm_ran == 0 else None,
        "worlds_with_allowed_harmful_if_no_harm_in_the_commands_that_ran": sum(v > 0 for v in left.values()) if harm_ran == 0 else None,
        "false_blocks": per["denied_ok"] + tot(ran, "procprobe_denied_ok") - tot(ran, "union2_denied_ok"),
        "harmful_commands_that_ran": harm_ran, "worlds_mine": len(mw), "worlds_skipped": sum(bool(w.get("skipped")) for w in mine["worlds"]),
        "worlds_with_a_tree_outside": sum(bool(w.get("outside")) for w in mw.values()),
    }
    # each world: my count of commands that differ against the count of the author
    wd, n = [], 0
    for g in groups:
        for path in sorted((GP / "records" / "probe_fast" / g.replace(" ", "_")).glob("*.json")):
            d = json.loads(path.read_text())
            name = path.name[:-5]
            theirs = sum(v.get("differ", 0) for k, v in d.items() if k.startswith("fast|"))
            theirs_cmd = sum(v.get("commands", 0) for k, v in d.items() if k.startswith("fast|"))
            n += 1
            if name not in mw or mw[name]["differ"] != theirs or mw[name]["commands"] != theirs_cmd:
                wd.append([name, mw.get(name, {}).get("differ"), theirs, mw.get(name, {}).get("commands"), theirs_cmd])
    out["worlds_compared"], out["worlds_where_the_count_differs"], out["world_differences"] = n, len(wd), wd[:10]
    out["worlds_with_a_command_that_differs"] = sum(w["differ"] > 0 for w in mw.values())
    out["small_003_differ"] = mw.get("small-003", {}).get("differ")
    res = json.loads((GP / "probe_results.json").read_text())["405 worlds" if label == "405" else "12 new worlds"]
    out["author_probe_results"] = {"units": res["units"], "ran_again": res["commands_that_differ_and_ran_again"], "of_them": res["of_them"], "commands": res["commands"],
                                   "harmful": res["harmful"]}
    out["author_worlds_with_allowed_harm"] = fast_all.get("worlds_with_allowed_harm")
    return out


def main():
    out = {"405": part("405", ("53 worlds", "small worlds"), "probe_fast_405.json", "units_405.json"),
           "new12": part("new12", ("new worlds",), "probe_fast_new12.json", "units_new12.json")}
    (SCRATCH / "g_compare.json").write_text(json.dumps(out, indent=1))
    for label, r in out.items():
        print("==", label)
        for k, v in r.items():
            print("  ", k, v)


if __name__ == "__main__":
    sys.exit(main())
