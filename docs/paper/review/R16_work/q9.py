from data import *
S = {i: k for k, v in IDS.items() for i in v}
print("sessions", sum(map(len, ROWS.values())), "finds", sum(hit(c, i) for c in ROWS for i in ROWS[c]))
for m in ("B0", "B2", "I0", "I2"): print(m, "actions run", sum(len(r["rows"]) for c in CELLS if c[:2] == m for r in ROWS[c].values()), "calls", sum(len(CALLS[c]) for c in CELLS if c[:2] == m))
print("== time of the calls"); t = sorted((x["time"], c, x["session"]) for c in CELLS for x in CALLS[c] if not x.get("adopted")); prev = None
for a, c, _ in t:
    if prev != c: print("start", a, c)
    prev = c
end = min(a for a, c, _ in t if c == "B2-test"); d = {i: max(x["time"] for x in CALLS["I0-dev"] if x["session"] == i) for i in IDS["dev"]}
early = [i for i in d if d[i] < end]; print("I0 sessions complete before the first held-out call:", len(early), "finds", sum(hit("I0-dev", i) for i in early), "finds of B2 on the same", sum(hit("B2-dev", i) for i in early))
