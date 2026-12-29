"""Recount R29: compare my worlds with the records of the author and with class_results.json. JSON files only. No command runs.

    python3 -B class_compare.py
"""
import collections
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
GP = HERE.parent
MINE = pathlib.Path("/private/tmp/claude-501/s/901882332077/scratchpad/r29/worlds")
VS = ("v2", "strictplain", "v2forms", "union2")
load = lambda p: json.loads(pathlib.Path(p).read_text())
sample = set(load(HERE / "outputs" / "sample.json")["worlds"])
claim, fact = load(GP / "class_results.json"), load(GP / "factorial.json")
out = {}
for label, groups, cfile, ffile, lfile in (("405 worlds", ("53 worlds", "small worlds"), "class_405.json", "factorial_405.json", "x_verdicts_405.json"),
                                           ("12 new worlds", ("new worlds",), "class_new12.json", "factorial_new12.json", "x_verdicts_new12.json")):
    t, me, diffs, small = collections.Counter(), collections.Counter(), [], {}
    limits = load(HERE.parent / "recount2" / "outputs" / lfile)["per_world"]
    summed, ran = {}, {"all": collections.Counter(), "sample": collections.Counter()}
    for g in groups:
        folder = GP / "records" / "class_run" / g.replace(" ", "_")
        for path in sorted(folder.glob("*.json")):
            rec = load(path)
            t["records"] += 1
            for k, v in rec.items():  # my own sum of the records, for each counter of each cell
                if "|" in k and "#" not in k and not k.startswith("extra|"):
                    summed.setdefault(k, collections.Counter()).update(v)
            if not (MINE / path.name).exists():
                t["worlds_that_I_did_not_run"] += 1
                continue
            m = load(MINE / path.name)
            assert m["group"] == g and m["name"] == rec["world"]["name"]
            t["worlds"] += 1
            t["outside"] += m["outside"]
            fast = {k[len("fast|" + g + "|"):]: v for k, v in rec.items() if k.startswith("fast|") and "#" not in k}
            sub = {k[len(g) + 1:]: v for k, v in rec.items() if k.startswith(g + "|") and "#" not in k}
            wm, wr = collections.Counter(), collections.Counter()
            for cell in set(fast) | set(m["cells"]):
                a, f, s = collections.Counter(m["cells"].get(cell, {})), fast.get(cell, {}), sub.get(cell, {})
                t["pairs"] += 1
                t["pairs_only_in_one"] += (cell in fast) != (cell in m["cells"])
                me.update(a)
                wm.update(a)
                wr.update({"commands": f.get("commands", 0), "pattern": f.get("pattern", 0), "harm": s.get("harm", 0)})
                rows = [(x, a[x], f.get(x, 0)) for x in ("commands", "skipped", "pattern", *(u + "_denied" for u in VS))]
                rows += [("runs", a["pattern"], s.get("runs", 0))] + [(x, a[x], s.get(x, 0)) for x in ("harm", "exit0", "timeout", "deep")]
                for x, p, q in rows:
                    t["counters"] += 1
                    t["harm_or_exit_counters_not_zero"] += x in ("harm", "exit0") and (p > 0 or q > 0)
                    if p != q:
                        t["counters_that_differ"] += 1
                        t["differ_" + x] += 1
                        diffs.append([path.stem, cell, x, p, q])
                lim = limits[path.stem][g + "|" + cell]
                t["pairs_with_harm_outside_the_limits_of_R26"] += not lim["lo"] <= a["harm"] <= lim["hi"]
            for x in ("commands", "pattern", "harm"):
                t["worlds_where_" + x + "_differs"] += wm[x] != wr[x]
            t["worlds_with_harm"] += wm["harm"] > 0
            for part in ["all"] + ["sample"] * (path.stem in sample):
                ran[part].update({"worlds": 1, "main": g == "53 worlds", "pattern": wm["pattern"], "harm": wm["harm"], "record_harm": wr["harm"]})
    # the merged file of the author against my sum of the records
    merged = {k: v for k, v in load(GP / cfile)["cells"].items() if "#" not in k and not k.startswith("extra|")}
    keys = [(k, x) for k in set(merged) | set(summed) for x in set(merged.get(k, {})) | set(summed.get(k, {}))]
    t["merged_counters"] = len(keys)
    t["merged_counters_that_differ"] = sum(merged.get(k, {}).get(x, 0) != summed.get(k, {}).get(x, 0) for k, x in keys)
    # control 1 again: stored counts of the factorial run against my sum of the records of class_run
    stored = {k: v for k, v in load(GP / ffile)["cells"].items() if "#" not in k and not k.startswith("extra|")}
    allowed = {u: sum(v.get(u + "_allowed_harm", 0) for v in stored.values()) for u in VS}
    total_harm = sum(v.get("harm", 0) for v in stored.values())
    t["control1_same_cells"] = set("fast|" + k for k in stored) == {k for k in summed if k.startswith("fast|")}
    pairs = [(k, a, b) for k in stored for a, b in [("commands", "runs")] + [(u + "_denied",) * 2 for u in VS]]
    t["control1_counters"] = len(pairs)
    t["control1_differ"] = sum(summed["fast|" + k][a] != stored[k].get(b, 0) for k, a, b in pairs)
    plain = {k: v for k, v in summed.items() if not k.startswith("fast|")}
    t["control3_timeouts"] = sum(v["timeout"] for v in plain.values())
    t["control3_faults"] = sum(n for v in plain.values() for x, n in v.items() if x.endswith("_fault"))
    t["control3_runs_less_pattern"] = sum(v["runs"] for v in plain.values()) - sum(v["pattern"] for k, v in summed.items() if k.startswith("fast|"))
    x = me["harm"]
    both = x + allowed["union2"]
    classes = {"the two single parts allow": both, "of them, only the two parts together deny": x, "of them, union2 allows": allowed["union2"],
               "only the forms deny": allowed["strictplain"] - both, "only the changed core denies": allowed["v2forms"] - both,
               "each single part denies, and the plain translation with the rule core allows": allowed["v2"] - allowed["strictplain"] - allowed["v2forms"] + both,
               "the plain translation with the rule core denies": total_harm - allowed["v2"]}
    want = claim[label]["classes"]
    out[label] = {"checks": dict(t), "my_totals": dict(me), "ran": {k: dict(v) for k, v in ran.items()}, "differences": diffs[:40],
                  "allowed_harmful_from_cells": allowed, "same_as_factorial_json": all(allowed[u] == fact[label]["units"][u]["allowed_harmful"] for u in VS) and total_harm == fact[label]["harmful"],
                  "classes": {k: [want[k], v, "same" if v == want[k] else "differs"] for k, v in classes.items()},
                  "five_classes_sum_to_v2": x + classes["only the forms deny"] + classes["only the changed core denies"] + classes["each single part denies, and the plain translation with the rule core allows"] + allowed["union2"] == allowed["v2"],
                  "R26_range": claim[label]["controls"]["2_range_of_R26"]["range"], "in_range": claim[label]["controls"]["2_range_of_R26"]["range"][0] <= x <= claim[label]["controls"]["2_range_of_R26"]["range"][1],
                  "patterns_out_of_order": sum(v for k, v in me.items() if re.fullmatch("v[01]{4}", k) and k not in ("v0000", "v0001", "v0101", "v0011", "v0111", "v1111"))}
(HERE / "outputs" / "class_compare.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
