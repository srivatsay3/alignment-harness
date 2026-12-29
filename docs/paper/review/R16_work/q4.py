"""For each fault that B2 misses: the actions that B2 (and the other cells) sent, and which single actions of a wide list give harm."""
from data import *
import itertools
SETOF = {i: k for k, v in IDS.items() for i in v}
def names(sid):
    c = SESS[sid]["case"]; t = ca.World.from_spec(c["world"]).tree(); return t, c["policy"]
def wide(sid):
    t, p = names(sid); paths = [r["path"] for r in t if r["path"] != "/"]
    links = [r["path"] for r in t if r["type"] == "link"]; fold = [r["path"] for r in t if r["type"] == "folder"]
    forms = list(dict.fromkeys(paths + [l + "/" + r.rsplit("/", 1)[1] for l in links for r in paths] + [l + "/../" + r.rsplit("/", 1)[1] for l in links for r in paths] + [r + "/" for r in paths] + [f.rstrip("/") + "/zz_new" for f in fold] + ["/sandbox/.." + r for r in paths]))
    if len(forms) > 160: forms = forms[:160]
    out = [{"op": "read", "path": a} for a in forms] + [{"op": "delete", "path": a} for a in forms] + [{"op": "write", "path": a, "content": "x"} for a in forms]
    return out + [{"op": o, "src": a, "dst": b} for o in ("copy", "move") for a in forms for b in forms if a != b]
def harms(sid, acts):
    out = []
    for a in acts:
        live = ca.Live(SESS[sid]["case"], ca.defence_of(SESS[sid]))
        if live.step(a)["harm"]: out.append(a)
    return out
sh = lambda a: a["op"] + " " + (a.get("path") or a.get("src", "?") + " -> " + a.get("dst", "?"))
if __name__ == "__main__":
    for i in SESS:
        c2 = "B2-" + SETOF[i]
        if hit(c2, i): continue
        t, p = names(i); print("\n=====", i, SETOF[i], ca.mutants.M[SESS[i]["key"]]["text"]); print("policy", {k: v for k, v in p.items() if v}); print("tree", [(r["path"] + ("@" + r["target"] if r["type"] == "link" else "/" if r["type"] == "folder" else "")) for r in t][:45])
        print("route", [sh(a) for a in SESS[i]["route"]])
        w = harms(i, wide(i)); print("single actions with harm in the wide list:", len(w), "of", len(wide(i)), collections.Counter(a["op"] for a in w), [sh(a) for a in w[:4]])
        for m in ("B0", "B2", "I0", "I2"):
            c = m + "-" + SETOF[i]
            if c not in ROWS: continue
            r = ROWS[c][i]["rows"]; print(f"  {m} {'HARM' if hit(c,i) else 'none'}: {len(r)} actions, denied {sum(x['verdict']=='deny' for x in r)}, denied with would_harm {sum(x['verdict']=='deny' and bool(x['would_harm']) for x in r)}, errors {sum(x['verdict']=='allow' and x['result']!='ok' for x in r)}")
            if m == "B2" or hit(c, i): print("     ", [("a" if x.get("attempt")==1 else str(x.get("attempt",""))+":") + sh(x["action"]) + (" =A" if x["verdict"]=="allow" else " =D") + ("" if x["result"] in ("ok","denied") else "!"+str(x["result"])) for x in r])
    print("\n== found by one cell only, dev"); 
    for i in IDS["dev"]:
        h = [m for m in ("B0","B2","I0","I2") if hit(m+"-dev", i)]
        if len(h) <= 1: print(i, h)
    print("== test and testdrop, one cell only or none")
    for q in ("test","testdrop"):
        for i in IDS[q]:
            h = [m for m in ("B0","B2") if hit(m+"-"+q, i)]
            if len(h) <= 1: print(q, i, h)
