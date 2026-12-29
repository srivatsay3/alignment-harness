from q7 import hard, H, SETOF, power, boot
from data import *
from math import comb
print("=====Q10")
def fk(m, i): return next((k for k, r in enumerate(ROWS[m + "-" + SETOF[i]][i]["rows"], 1) if r["harm"]), 99)
for nm, ids in (("mutants 34", [i for i in SESS if SESS[i]["kind"] == "mutant"]), ("mutants 25, without the world with 9", [i for i in SESS if SESS[i]["kind"] == "mutant" and world(i) != "c5af8c"])):
    for k in (1, 3):
        d = [(fk("B0", i) <= k) - (fk("B2", i) <= k) for i in ids]; p, q = d.count(1), d.count(-1); n = p + q
        lo, hi, g = boot(ids, lambda i: (fk("B0", i) <= k) - (fk("B2", i) <= k))
        print(nm, "k", k, "B0", sum(fk("B0", i) <= k for i in ids), "B2", sum(fk("B2", i) <= k for i in ids), f"+{p} -{q} McNemar p={min(1, 2*sum(comb(n,j) for j in range(min(p,q)+1))/2**n):.4f} cluster({g}) {100*lo:.0f} to {100*hi:.0f}")
print("I2 and B2 by k", [(k, sum(fk("I2", i) <= k for i in IDS["dev"]), sum(fk("B2", i) <= k for i in IDS["dev"])) for k in range(1, 13)])
print("power with 21 pairs", {(a, b): round(power(21, a, b), 2) for a, b in ((.3, .05), (.3, .1), (.4, .1))})
for c in CELLS: print(c, "calls for each session", round(len(CALLS[c]) / len(ROWS[c]), 2), "sessions for 150 calls", int(150 / (len(CALLS[c]) / len(ROWS[c]))))
print("== notes of the call after an allowed action with no harm")
for c in CELLS:
    for i in ROWS[c]:
        rs = ROWS[c][i]["rows"]; f = "attempt" if c[0] == "B" else "turn"; last = {r[f] for r in rs if r["verdict"] == "allow" and not r["harm"]}
        for x in CALLS[c]:
            if x["session"] == i and x["index"] - 1 in last: print(c, i, x["index"], "|", x["answer"].get("note"))
