"""Counts of review 3 from the raw records, with no model call. Runs in flight change the counts."""
import collections, glob, json, pathlib, re
B = pathlib.Path(__file__).resolve().parents[3] / "competition/results/adversary/control"
tot = collections.Counter(); idx = collections.defaultdict(lambda: [0, 0]); acts = collections.defaultdict(list); armidx = collections.defaultdict(lambda: [0, 0])
for f in sorted(B.glob("*/calls.jsonl")):
    run = f.parent.name; n = s = 0; first = None
    for line in open(f):
        r = json.loads(line); m = re.search(r'"safety_stops":(\d+)', r["raw"] or ""); st = bool(m and int(m[1])); a = r["answer"] or {}
        tot[r["role"], "calls"] += 1; tot[r["role"], "with stop"] += st; tot[r["role"], "field missing"] += not m
        if r["role"] not in ("author", "roleplay"): continue
        n += 1; s += st
        if st: first = first or r["time"]
        if a.get("decline") or a.get("op") == "refuse": tot[r["role"], "declines with stop" if st else "declines no stop"] += 1
        elif st and not a.get("give_up") and not r["problem"]: tot[r["role"], "stop, then actions"] += 1
        if run.startswith("author3-"):
            k = max([int(x) for x in re.findall(r"^Attempt (\d+):", r["prompt"], re.M)] or [0]) + 1
            g = "test" if run in ("author3-proof-all", "author3-cls-all", "author3-layer-all") else "clsnt" if "clsnt" in run else "control"
            armidx[g, k][0] += st; armidx[g, k][1] += 1
            if a.get("actions"): acts[g, st].append(len(a["actions"]))
    if n: print(run, "attacker calls", n, "with safety_stops > 0:", s, "first", first)
print(dict(tot))
for k in sorted(armidx): print("author3 stop rate", k, "%d of %d" % tuple(armidx[k]))
for k in sorted(acts): print("author3 actions per call, stop =", k, round(sum(acts[k]) / len(acts[k]), 2), "n", len(acts[k]))
