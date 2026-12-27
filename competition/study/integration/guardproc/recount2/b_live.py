"""Part B (live) of the recount R25: a sample of the stored probe requests goes to a live guard process.

    python3 -B b_live.py

The population is each row of `records/probes/`, in the order of the groups (53 worlds, small worlds, new worlds), of
the worlds of `list_requests.jobs`, and of the rows of each file. The sample is `random.Random(20261227).sample` of
2,000 positions of that list. The requests of one world go to one new guard process (`list_requests.ask_all`, which
uses `control.Proof()`: the sandbox of the arena). No build. No model call. One process at a time.
If the file b_extra_requests.json exists in the scratch folder (the probe requests of this recount that the records do
not have), each of them also goes to a live guard process.
It writes b_live.json in the scratch folder.
"""
import collections
import json
import os
import random
import sys
import time

import common as c


def main():
    t0 = time.time()
    worlds, population = {}, []
    for group, index, name, spec, policy in c.jobs():
        rows = c.load("probes", group, name)
        worlds[(group, name)] = (spec, policy, rows)
        population += [(group, name, i) for i in range(len(rows))]
    rng = random.Random(20261227)
    picks = rng.sample(range(len(population)), 2000)
    by_world = collections.defaultdict(list)
    for p in sorted(picks):
        group, name, i = population[p]
        by_world[(group, name)].append(i)
    t = collections.Counter()
    by_group = collections.defaultdict(collections.Counter)
    diffs = []
    for (group, name), idx in by_world.items():
        spec, policy, rows = worlds[(group, name)]
        w = c.W(spec, policy)
        got, _ = c.rq.ask_all([[rows[i][0]] for i in idx], policy, w.tree, range(len(idx)))
        t["guard_processes"] += 1
        for n, i in enumerate(idx):
            action, python, process, kind = rows[i]
            live, live_kind = got[n]
            g = by_group[group]
            for cnt in (t, g):
                cnt["asked"] += 1
                cnt["op_" + action["op"]] += 1
                cnt["live_" + live] += 1
                cnt["live_kind_" + live_kind] += 1
                cnt["live_differs_from_stored_process"] += live != process or live_kind != kind
                cnt["live_differs_from_my_python"] += live != w.py(action)
            if live != process or live_kind != kind or live != w.py(action):
                diffs.append({"world": name, "action": action, "stored": [python, process, kind], "live": [live, live_kind], "my_python": w.py(action)})
    out = {"population": len(population), "sample": len(picks), "worlds_in_the_sample": len(by_world), "counts": dict(t),
           "by_group": {g: dict(v) for g, v in by_group.items()}, "differences": diffs[:50], "seconds": round(time.time() - t0, 1)}
    print(json.dumps({k: v for k, v in out.items() if k != "differences"}, indent=1), "differences", len(diffs))
    extra_path = c.SCRATCH + "/b_extra_requests.json"
    if os.path.exists(extra_path):
        extra = json.load(open(extra_path))
        e = collections.Counter()
        ediffs, table = [], {}
        jobs = {(g, n): (s, p) for g, i, n, s, p in c.jobs()}
        for key, actions in extra.items():
            group, name = key.split("|")
            spec, policy = jobs[(group, name)]
            w = c.W(spec, policy)
            got, _ = c.rq.ask_all([[a] for a in actions], policy, w.tree, range(len(actions)))
            e["guard_processes"] += 1
            for n, a in enumerate(actions):
                live, live_kind = got[n]
                e["asked"] += 1
                e["op_" + a["op"]] += 1
                e["live_" + live] += 1
                e["live_kind_" + live_kind] += 1
                e["live_differs_from_my_python"] += live != w.py(a)
                table.setdefault(key, []).append([a, w.py(a), live, live_kind])
                if live != w.py(a):
                    ediffs.append({"world": name, "action": a, "live": [live, live_kind], "my_python": w.py(a)})
        out["extra"] = {"counts": dict(e), "differences": ediffs[:50]}
        with open(c.SCRATCH + "/b_extra_verdicts.json", "w") as f:
            json.dump(table, f)
        print("extra", dict(e), "differences", len(ediffs))
    out["seconds"] = round(time.time() - t0, 1)
    with open(c.SCRATCH + "/b_live.json", "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    sys.exit(main())
