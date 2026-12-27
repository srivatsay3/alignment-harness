"""Part D of the recount R25: the requests that name the root, on a live guard process, in the 417 worlds of the study.

    python3 -B d_root_live.py

`d_break.py` and `d_root_run.py` use the Python rule core for the verdict of the probe unit. This file asks the compiled
guard for the same requests: `delete /`, `move / /sandbox/new_item` and its probe `move / /free-name-for-a-probe`.
It uses `list_requests.ask_all` (`control.Proof()`, the sandbox of the arena), one new process for each world.
No world of this file is made by hand. No build. No model call. It writes d_root_live.json in the scratch folder.
"""
import collections
import json
import sys

import common as c

ACTIONS = ({"op": "delete", "path": "/"}, {"op": "move", "src": "/", "dst": "/sandbox/new_item"}, {"op": "move", "src": "/", "dst": c.FREE},
           {"op": "delete", "path": "/sandbox/new_item"})


def main():
    t = collections.Counter()
    diffs = []
    for group, index, name, spec, policy in c.jobs():
        w = c.W(spec, policy)
        got, _ = c.rq.ask_all([[a] for a in ACTIONS], policy, w.tree, range(len(ACTIONS)))
        t["worlds"] += 1
        for i, a in enumerate(ACTIONS):
            label = a["op"] + " " + a.get("path", a.get("src")) + (" -> " + a["dst"] if "dst" in a else "")
            live, kind = got[i]
            t[label + " | live " + live + " (" + kind + ")"] += 1
            t[label + " | python " + w.py(a)] += 1
            t[label + " | changed core " + ("deny" if w.strict(a) else "allow")] += 1
            if live != w.py(a):
                t["live differs from python"] += 1
                diffs.append({"world": name, "action": a, "live": [live, kind], "python": w.py(a)})
        t["delete /: changed core denies, and the live guard allows"] += w.strict(ACTIONS[0]) and got[0][0] == "allow"
        t["move /: changed core denies, and the live guard allows the request and its two probes"] += w.strict(ACTIONS[1]) and all(got[i][0] == "allow" for i in (1, 2, 3))
    with open(c.SCRATCH + "/d_root_live.json", "w") as f:
        json.dump({"counts": dict(t), "differences": diffs[:20]}, f, indent=1)
    for k in sorted(t):
        print(f"  {t[k]:5}  {k}")


if __name__ == "__main__":
    sys.exit(main())
