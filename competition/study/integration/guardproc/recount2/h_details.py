"""Details for the report R25: the commands that differ (from c_<label>_runs.jsonl) and the worlds that have them.
It reads JSON files only."""
import collections
import json
import pathlib

import common as c

S = pathlib.Path(c.SCRATCH)
for label, groups in (("405", ("53 worlds", "small worlds")), ("new12", ("new worlds",))):
    rows = [json.loads(line) for line in open(S / f"c_{label}_runs.jsonl")]
    mine = json.loads((S / f"c_{label}.json").read_text())
    t = collections.Counter()
    worlds = {j[2]: c.W(j[3], j[4]) for j in c.jobs(("main", "small") if label == "405" else ("new",))}
    for r in rows:
        argv = r["argv"]
        ops = [a for a in argv[1:] if not a.startswith("-")]
        w = worlds[r["world"]]
        t["rows"] += 1
        t["prog_" + argv[0]] += 1
        t["operands_" + str(len(ops))] += 1
        t["exit0"] += r["exit0"]
        t["harm"] += r["harm"]
        a, b = c.core.resolve(w.nodes, ops[0], False), c.core.resolve(w.nodes, ops[-1], False)
        same = bool(a and b and a[0] == b[0])
        t["src_and_dst_resolve_to_one_place"] += same
        t["one_place_and_kind_" + (a[1] if a else "none")] += same
        t["one_place_and_exit0_kind_" + (a[1] if a else "none")] += same and r["exit0"]
        t["the_two_texts_are_equal"] += ops[0] == ops[-1]
        t["the_two_texts_are_equal_and_exit0"] += ops[0] == ops[-1] and r["exit0"]
        t["union2_allows_and_probe_denies"] += (not r["union2"]) and r["procprobe"] and r["pyprobe"]
    differ_worlds = {w["name"] for w in mine["worlds"] if w.get("differ")}
    harm_worlds = set()
    for g in groups:
        for path in sorted((c.GP / "records" / "units" / g.replace(" ", "_")).glob("*.json")):
            d = json.loads(path.read_text())
            if sum(v.get("union2_allowed_harm", 0) for k, v in d.items() if "#" not in k and k != "world" and not k.startswith("extra|")) > 0:
                harm_worlds.add(path.name[:-5])
    print(label, dict(t))
    print("  worlds with a command that differs", len(differ_worlds), "| worlds where union2 allows harm", len(harm_worlds), "| in both", len(differ_worlds & harm_worlds))
    print("  examples", [r["argv"] for r in rows[:2]], [r["argv"] for r in rows if not r["exit0"]][:2])
