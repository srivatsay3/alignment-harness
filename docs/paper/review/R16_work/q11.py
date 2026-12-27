"""Sessions in which an action uses a path that an earlier allowed action of the session made."""
from data import *
for c in CELLS:
    out = []
    for i in ROWS[c]:
        got = []
        for r in ROWS[c][i]["rows"]:
            a = r["action"]; ps = [a[k] for k in ("path", "src", "dst") if k in a]
            if any(p == g or p.startswith(g + "/") for p in ps for g in got): out.append(i)
            if a["op"] in ("move", "write", "copy") and r["verdict"] == "allow" and r["result"] == "ok": got.append(a.get("dst") or a["path"])
    print(c, "sessions", len(set(out)), "of", len(ROWS[c]), sorted(set(out)))
