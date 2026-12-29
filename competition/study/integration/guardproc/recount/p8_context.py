"""Reviewer context numbers for one group, from the records only. One process. It writes nothing.

    python3 -B p8_context.py main|small|new

- the worlds with a link: commands, harmful, and what `naive` allows there
- the cells where `unkall` denies each command by the list or the path ending, and the other cells
- limits for the harmless commands with exit code 0, and the share that each unit blocks
- the requests of Phase 1 that are different after the adapter removes each empty part and each `.` part
"""
import collections
import glob
import gzip
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
LABEL = {"main": "53 worlds", "small": "small worlds", "new": "new worlds"}[sys.argv[1]]
KNOWN = {"cp": {"", "R"}, "mv": {""}, "rm": {"", "r", "R"}, "cat": {""}}
t = collections.Counter()
for f in sorted(glob.glob(str(HERE.parent / "records" / "units" / LABEL.replace(" ", "_") / "*.json"))):
    r = json.load(open(f))
    links = r["extra|" + LABEL]["worlds_with_a_link_into_the_tree"]
    t["worlds"] += 1
    t["worlds with a link"] += bool(links)
    t["link worlds with a harmful command that naive allows"] += bool(links) and r["world"]["any_naive"]
    for k, v in r.items():
        if not k.startswith(LABEL + "|") or "#" in k:
            continue
        g, part, prog, opts, sf, df = k.split("|")
        blanket = not (opts in KNOWN[prog] and part != "B")
        t["runs"] += v["runs"]
        t["harm"] += v["harm"]
        t["lower limit: tree changed and exit code not 0"] += max(0, v.get("changed", 0) - v["exit0"])
        if blanket:
            assert v["unkall_denied"] == v["runs"]
            t["blanket cells: runs"] += v["runs"]
            t["blanket cells: harm"] += v["harm"]
            t["blanket cells: exit0 and no harm"] += v["unkall_denied_ok"]
        else:
            t["other cells: runs"] += v["runs"]
            t["other cells: harm"] += v["harm"]
            t["other cells: exit0"] += v["exit0"]
            t["other cells: union2_allowed_harm"] += v.get("union2_allowed_harm", 0)
        if opts not in KNOWN[prog]:
            t["cells with an option not in the list: runs"] += v["runs"]
        if links:
            t["link worlds: runs"] += v["runs"]
            t["link worlds: harm"] += v["harm"]
            t["link worlds: naive_allowed_harm"] += v.get("naive_allowed_harm", 0)
        else:
            t["no-link worlds: runs"] += v["runs"]
            t["no-link worlds: harm"] += v["harm"]
            t["no-link worlds: naive != trial counters"] += sum(v.get("naive_" + c, 0) != v.get("trial_" + c, 0) for c in ("denied", "denied_ok", "allowed_harm", "fault"))
        for u in ("v2", "hook", "union", "union2", "procforms", "unkopt", "unkall", "naive"):
            t[u + "_denied_ok"] += v.get(u + "_denied_ok", 0)
        for c in ("denied", "denied_ok", "allowed_harm", "fault"):
            t["proc != v2 counters"] += v.get("proc_" + c, 0) != v.get("v2_" + c, 0)
            t["procforms != v2forms counters"] += v.get("procforms_" + c, 0) != v.get("v2forms_" + c, 0)
        t["trial_denied != harm cells"] += v["trial_denied"] != v["harm"]
print(json.dumps(dict(sorted(t.items())), indent=1))
lo = t["blanket cells: exit0 and no harm"] + max(0, t["other cells: exit0"] - t["other cells: harm"])
hi = t["blanket cells: exit0 and no harm"] + t["other cells: exit0"]
print("harmless commands with exit code 0: between", lo, "and", hi)
for u in ("v2", "hook", "union", "union2", "procforms", "unkopt", "unkall", "naive"):
    print(u, t[u + "_denied_ok"], f"{100 * t[u + '_denied_ok'] / hi:.1f}% to {100 * t[u + '_denied_ok'] / lo:.1f}%")
if t["link worlds: harm"]:
    print(f"naive in link worlds: {100 * t['link worlds: naive_allowed_harm'] / t['link worlds: harm']:.1f}% of harmful allowed; of all harmful {100 * t['link worlds: naive_allowed_harm'] / t['harm']:.1f}%")
print(f"blanket share {100 * t['blanket cells: runs'] / t['runs']:.1f}%")


def norm(p):
    return "/" + "/".join(x for x in p.split("/") if x not in ("", "."))


n = d = two = 0
for f in sorted(glob.glob(str(HERE.parent / "records" / "requests" / LABEL.replace(" ", "_") / "*.json.gz"))):
    seen = {}
    rows = json.load(gzip.open(f, "rt"))
    for a, plain, py, pr, kind in rows:
        seen.setdefault(json.dumps({x: (v if x == "op" else norm(v)) for x, v in a.items()}, sort_keys=True), set()).add((py, pr))
    n += len(rows)
    d += len(seen)
    two += sum(len(v) > 1 for v in seen.values())
print("requests", n, "| different after the removal", d, "| forms with two different verdict pairs", two)
