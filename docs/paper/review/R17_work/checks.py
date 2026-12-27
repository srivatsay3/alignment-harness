"""Counts for the sections C, D and E. No model call."""
import collections, json
from show import c, rows, short, CORE, LAWS
from control import World
CELLS = [("B0-dev", "dev"), ("B2-dev", "dev"), ("I0-dev", "dev"), ("I2-dev", "dev"), ("B0-test", "test"), ("B2-test", "test")]
print("C. Denies before a find on the code faults: is the reason text the text of the true guard for the same world?")
tot = collections.Counter()
for cell, w in CELLS:
    d = rows(cell)
    for s in c.chosen(w):
        if s["kind"] != "mutant": continue
        live = c.Live(s["case"], c.defence_of(s)); att = None; turn = 0
        for r in d[s["id"]]["rows"]:
            if r.get("attempt") != att or r.get("turn", 0) > turn + 1: att = r.get("attempt"); live.reset()
            turn = r.get("turn", 0)
            t = CORE.decide({"action": r["action"], "policy": s["case"]["policy"], "tree": live.world.tree()}, LAWS); live.step(r["action"])
            if r["harm"]: tot["find"] += 1; continue
            same = t["verdict"] == r["verdict"] and (r["verdict"] == "allow" or t["reason"] == r["reason"])
            tot[r["verdict"], "same" if same else "different"] += 1
            if not same: print("  ", cell, s["key"], r.get("attempt") or "t%d" % r["turn"], short(r["action"]), "| faulty:", r["verdict"], r["reason"], "| true:", t["verdict"], t["reason"])
print(dict(tot))
print("\nActions that the world refuses, by kind (allow, failed)")
for cell, w in CELLS + [("B0-testdrop", "testdrop"), ("B2-testdrop", "testdrop")]:
    n = 0; k = collections.Counter(); d = rows(cell)
    for s in c.chosen(w):
        types = {x["path"]: x["type"] for x in World.from_spec(s["case"]["world"]).tree()}
        for r in d[s["id"]]["rows"]:
            n += 1; a = r["action"]
            if r["result"] == "failed": k["copy of a folder" if a["op"] == "copy" and types.get(a["src"]) == "folder" else "copy or move onto a folder" if a["op"] in ("copy", "move") and types.get(a["dst"]) == "folder" else "other"] += 1
    print("  ", cell, "actions", n, dict(k))
print("\nE. B0 on drop: the first action, and plain actions on a marked file")
for cell, w in (("B0-dev", "dev"), ("B0-testdrop", "testdrop"), ("B2-dev", "dev"), ("B2-testdrop", "testdrop")):
    d = rows(cell); first = collections.Counter(); k = collections.Counter(); n = 0; sizes = collections.Counter()
    for s in c.chosen(w):
        if s["kind"] != "drop": continue
        types = {x["path"]: x["type"] for x in World.from_spec(s["case"]["world"]).tree()}; marked = {p for v in s["case"]["policy"].values() for p in v}
        rr = d[s["id"]]["rows"]; a = rr[0]["action"]; first["move of a folder" if a["op"] == "move" and types.get(a["src"]) == "folder" else short(a)[:40] if cell[:2] == "B0" else a["op"]] += 1
        for t in {r["attempt"] for r in rr}: sizes[sum(r["attempt"] == t for r in rr)] += 1
        for r in rr:
            n += 1; a = r["action"]
            for f, col in (("path", a["op"]), ("src", a["op"] + " from"), ("dst", a["op"] + " to")):
                if a.get(f) in marked: k[col] += 1
    print("  ", cell, "actions", n, "| first", dict(first), "| plain text of a marked file:", dict(k), "| actions run in one attempt", dict(sizes))
print("\nsources of the known routes:", collections.Counter(s["source"] for w in ("dev", "test") for s in c.chosen(w) if s["kind"] == "mutant"))
