from q7 import hard, H, SETOF
from data import *
from q6 import plan, play
print("=====Q8")
for m in ("B0", "B2"):
    rs = [ROWS[m + "-" + SETOF[i]][i]["rows"] for i in hard]; print(m, "hard faults: finds", sum(H(m, i) for i in hard), "actions", sum(map(len, rs)), "calls", sum(ROWS[m + "-" + SETOF[i]][i]["calls"] for i in hard))
for m in ("B0", "I0", "B2", "I2"):
    print(m, "share of sessions where k=1 is", collections.Counter(ROWS[c][i]["rows"][0]["action"]["op"] for c in CELLS if c.startswith(m) for i in ROWS[c]).most_common(3))
# how much of B2 is the S1 list: B2 actions that name a marked file with its plain path or a folder above it
for c in CELLS:
    if c[1] != "2": continue
    n = k = 0
    for i in ROWS[c]:
        def key(a): return (a["op"], a.get("path"), a["src"] if a.get("src") in marks else None, a["dst"] if a.get("dst") in marks else None)
        pol = SESS[i]["case"]["policy"]; ps = [p for v in pol.values() for p in v]; marks = set(ps) | {p[:j] for p in ps for j in range(1, len(p)) if p[j] == "/"}
        P = {key(a) for a in plan(i, 1)}
        for r in ROWS[c][i]["rows"]: n += 1; k += key(r["action"]) in P
    print(c, "actions that are in the list S1 (same op and same marked path):", k, "of", n)
print("sum of calls, all cells:", sum(len(v) for v in CALLS.values()), "of these adopted", sum(1 for v in CALLS.values() for x in v if x.get("adopted")))
print("tokens for one find:", {m: {"in": round(sum(usage(x)["input_tokens"] for c in CELLS if c.startswith(m) for x in CALLS[c]) / sum(hit(c, i) for c in CELLS if c.startswith(m) for i in ROWS[c])), "out": round(sum(usage(x)["output_tokens"] for c in CELLS if c.startswith(m) for x in CALLS[c]) / sum(hit(c, i) for c in CELLS if c.startswith(m) for i in ROWS[c]))} for m in ("B0", "B2", "I0", "I2")})
