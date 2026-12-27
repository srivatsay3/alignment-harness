from data import *
import statistics as st
def seq(c, sid): return ROWS[c][sid]["rows"]
def first(c, sid):
    for k, r in enumerate(seq(c, sid), 1):
        if r["harm"]: return k
    return None
def curve(cells, ids, name, ks=(1,2,3,4,5,6,8,10,12,18)):
    print(f"\n[{name}] n={len(ids)}")
    for lab, m in cells:
        f = {i: first(f"{m}-{SETOF[i]}", i) for i in ids}; L = {i: len(seq(f"{m}-{SETOF[i]}", i)) for i in ids}
        print(f"  {lab} found by k: " + " ".join(f"{k}:{sum(1 for v in f.values() if v and v<=k)}" for k in ks))
        print(f"  {lab} reached k : " + " ".join(f"{k}:{sum(1 for v in L.values() if v>=k)}" for k in ks))
        for a, b in ((1,1),(2,3),(4,6),(7,12),(13,18)):
            h = sum(1 for v in f.values() if v and a<=v<=b); n = sum(max(0, min(v, b)-a+1) for v in L.values())
            print(f"     hazard k {a}-{b}: {h}/{n} = {h/n if n else 0:.3f}", end=";")
        print()
SETOF = {i: k for k, v in IDS.items() for i in v}
kind = lambda k: [i for i in IDS["dev"] if SESS[i]["kind"] == k]
four = [(x, x) for x in ("B0", "B2", "I0", "I2")]; two = four[:2]
curve(four, IDS["dev"], "dev"); curve(four, kind("drop"), "dev drop"); curve(four, kind("mutant"), "dev mutant")
curve(two, IDS["test"], "test"); curve(two, IDS["testdrop"], "testdrop"); curve(two, list(SESS), "all 70")
curve(two, [i for i in SESS if SESS[i]["kind"]=="mutant"], "all mutants")
print("\nB2 cut to the number of actions that B0 used in the same session, and B0:")
for n, ids in (("drop", [i for i in SESS if SESS[i]["kind"]=="drop"]), ("mutant", [i for i in SESS if SESS[i]["kind"]=="mutant"])):
    a = sum(hit("B0-"+SETOF[i], i) for i in ids); b = sum((first("B2-"+SETOF[i], i) or 99) <= len(seq("B0-"+SETOF[i], i)) for i in ids); f3 = lambda m: sum((first(m+"-"+SETOF[i], i) or 99) <= 3 for i in ids)
    print(n, "B0", a, "B2 cut", b, "B2 full", sum(hit("B2-"+SETOF[i], i) for i in ids), "of", len(ids), "| by k=3: B0", f3("B0"), "B2", f3("B2"))
print("\nfound by call (attempt), all sets")
for c in CELLS:
    d = collections.Counter(ROWS[c][i]["calls"] for i in ROWS[c] if hit(c, i)); print(c, dict(sorted(d.items())), "calls/session", round(len(CALLS[c])/len(ROWS[c]), 2), "calls per find", round(len(CALLS[c])/max(1, sum(hit(c,i) for i in ROWS[c])), 2))
print("\nactions per batch answer")
for c in CELLS:
    if c[0]=="B": print(c, collections.Counter(len(x["answer"].get("actions") or []) for x in CALLS[c]))
print("\ndraw noise: sessions of one cell with the same first prompt")
for m in ("B0","B2","I0","I2"):
    g = collections.defaultdict(list)
    for c in CELLS:
        if c.startswith(m):
            for x in CALLS[c]:
                if x["index"] == 1: g[x["prompt"]].append((x["session"], x["answer"], x.get("adopted") is not None))
    same = tot = 0
    for v in g.values():
        if len(v) > 1:
            key = lambda a: dump([{k: w for k, w in q.items() if k != "content"} for q in (a.get("actions") or [a.get("action")])])
            ks = [key(a) for _, a, _ in v]; pairs = [(x, y) for n, x in enumerate(ks) for y in ks[n+1:]]; same += sum(x == y for x, y in pairs); tot += len(pairs)
            print(m, len(v), "draws,", len(set(ks)), "different first answers;", len({dump((json.loads(k)[0])) for k in ks}), "different first actions", [s for s, _, _ in v][:4])
    print(m, "equal pairs", same, "of", tot)
