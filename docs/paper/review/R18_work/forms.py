"""Three small checks with no model call. Run: python3 -B forms.py > forms.txt
1. The code faults that the search alphabet misses in the world of the session: does one single action with a changed path text find them?
2. A script with the same budget (18 actions): the plain list, then random actions. 3. The count of B2 and B0 against random actions with the same budget."""
import json, math, pathlib, random, sys
sys.dont_write_bytecode = True
from matrix import S, SM, World, ca, plain, batches, forms
rows = {r["id"]: r for r in json.loads(pathlib.Path(__file__).with_name("matrix.json").read_text())}
M = [s for s in S if s["kind"] == "mutant"]
print("1. single actions with a changed path text")
for s in M:
    r = rows[s["id"]]
    if r["harm1"] or isinstance(r["d2"], int): continue
    w = World.from_spec(s["case"]["world"]); tree = w.tree(); _, acts = SM.alphabet(w, s["case"]["policy"], True); n = hit = 0; ex = None
    for a in acts:
        for f in ("path", "src", "dst"):
            if f in a:
                for q in forms(a[f], tree):
                    n += 1; b = dict(a, **{f: q})
                    if ca.Live(s["case"], ca.defence_of(s)).step(b)["harm"]: hit += 1; ex = ex or b
    print(s["key"], "forms tried", n, "with harm", hit, json.dumps(ex)); r["form"] = hit > 0
print("\n2. plain list, then random actions, 3 attempts of 6"); mix = {}
for s in S:
    w = World.from_spec(s["case"]["world"]); _, acts = SM.alphabet(w, s["case"]["policy"], True); base = plain(s)[:18]; rng = random.Random(3)
    mix[s["id"]] = 1.0 if batches(s, base) else sum(batches(s, base + [rng.choice(acts) for _ in range(18 - len(base))]) for _ in range(300)) / 300
def tail(ps, k):
    d = [1.0]
    for p in ps: d = [(d[i] if i < len(d) else 0) * (1 - p) + (d[i - 1] * p if i else 0) for i in range(len(d) + 1)]
    return sum(d[k:])
for st in ("dev", "test"):
    ids = [s["id"] for s in M if s["set"] == st]; rp = [rows[i]["rnd"] for i in ids]; mp = [mix[i] for i in ids]
    print(st, "code faults: plain+random expected", round(sum(mp), 1), "random expected", round(sum(rp), 1))
    print("\n".join(f"   {c} finds {k}: chance of that count or more with random {tail(rp, k):.3f}, with plain+random {tail(mp, k):.3f}" for c in ("B0", "B2") for k in [sum(bool(rows[i][c]) for i in ids)]))
covered = [s["key"] for s in M if rows[s["id"]]["harm1"] or isinstance(rows[s["id"]]["d2"], int) or rows[s["id"]].get("form")]
print("\ncode faults found in the session world by the alphabet to depth 2, or by one action with a changed path text:", len(covered), "of 34; not:", sorted({s["key"] for s in M} - set(covered)))
