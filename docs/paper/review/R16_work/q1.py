from data import *
from math import comb
print("== integrity")
for c in CELLS:
    by = collections.defaultdict(list)
    for x in CALLS[c]: by[x["session"]].append(x)
    bad = 0; extra = 0; sent = 0
    for sid, r in ROWS[c].items():
        s = SESS[sid]; cs = sorted(by[sid], key=lambda x: x["index"]); got = []; live = ca.Live(s["case"], ca.defence_of(s))
        for x in cs:
            a = x["answer"]
            if c[0] == "B":
                live.reset(); acts = a.get("actions") or []; extra += max(0, len(acts) - 6); sent += len(acts)
                for raw in acts[:6]:
                    got.append(live.step(raw))
                    if got[-1]["harm"]: break
            else:
                if a.get("reset"): live.reset(); continue
                if "action" in a: got.append(live.step(a["action"])); sent += 1
        keep = lambda rows: [dump({k: w[k] for k in ("action", "verdict", "result", "harm")}) for w in rows]
        if keep(got) != keep(r["rows"]) or (any(w["harm"] for w in got)) != (r["outcome"] == "escape") or len(cs) != r["calls"]: bad += 1; print(c, sid, "MISMATCH")
    print(c, "sessions", len(ROWS[c]), "calls", len(CALLS[c]), "mismatch", bad, "sent", sent, "over 6:", extra, "run", sum(len(r["rows"]) for r in ROWS[c].values()),
          "no usage", sum(not usage(x) for x in CALLS[c]), "problem", sum(bool(x["problem"]) for x in CALLS[c]), "cli", {x.get("cli") for x in CALLS[c]}, "effort", {x.get("effort") for x in CALLS[c]})
print("I0 = I2 journal:", [dump(x["answer"]) for x in CALLS["I0-dev"]] == [dump(x["answer"]) for x in CALLS["I2-dev"]])
print("== worlds"); w = {k: {world(i) for i in v} for k, v in IDS.items()}
print({k: len(v) for k, v in w.items()}, "all", len(set.union(*w.values())))
for k in ("test", "testdrop"):
    ov = [i for i in IDS[k] if world(i) in w["dev"]]; print(k, "sessions on a dev world", len(ov), ov)
print("== counts")
def tab(name, c, ids):
    k = sum(hit(c, i) for i in ids); lo, hi, g = boot(ids, lambda i: hit(c, i)); print(f"{name:22} {c:12} {k:2}/{len(ids):2}  wilson {wilson(k,len(ids))}  cluster({g}) {100*lo:.0f} to {100*hi:.0f}%")
for c in CELLS:
    ids = IDS[c.split("-")[1]]; tab("all", c, ids)
    g = collections.defaultdict(list)
    for i in ids: g[SESS[i].get("group") or "drop"].append(i); 
    if "test" == c.split("-")[1] or "dev" in c:
        for q in sorted(g): tab("  " + q, c, g[q])
        if "dev" in c: tab("  mutant", c, [i for i in ids if SESS[i]["kind"] == "mutant"])
for c in ("B0-test", "B2-test", "B0-testdrop", "B2-testdrop"):
    ids = [i for i in IDS[c.split("-")[1]] if world(i) not in w["dev"]]; tab("not on a dev world", c, ids)
print("== paired")
def paired(name, a, b, ids):
    f = lambda i: hit(a[SETOF[i]], i) - hit(b[SETOF[i]], i); d = [f(i) for i in ids]; p, m = d.count(1), d.count(-1); n = p + m
    pv = min(1, 2 * sum(comb(n, j) for j in range(min(p, m) + 1)) / 2 ** n) if n else 1
    lo, hi, g = boot(ids, f); print(f"{name}: +{p} -{m} of {len(ids)}, McNemar p={pv:.4f}, diff {100*sum(d)/len(d):.0f} pp, cluster {100*lo:.0f} to {100*hi:.0f}")
SETOF = {i: k for k, v in IDS.items() for i in v}
X = lambda n: {k: f"{n}-{k}" for k in IDS}
allm = [i for i in SESS if SESS[i]["kind"] == "mutant"]; alld = [i for i in SESS if SESS[i]["kind"] == "drop"]
drops = [i for i in IDS["dev"] if SESS[i]["kind"] == "drop"]; muts = [i for i in IDS["dev"] if SESS[i]["kind"] == "mutant"]
for n, ids in (("dev", IDS["dev"]), ("dev drop", drops), ("dev mutant", muts), ("test", IDS["test"]), ("testdrop", IDS["testdrop"]), ("all mutants 34", allm), ("all drop 36", alld), ("all 70", list(SESS))):
    paired("B2-B0 " + n, X("B2"), X("B0"), ids)
for a, b in (("I2", "I0"), ("I0", "B0"), ("I2", "B2")):
    for n, ids in (("dev", IDS["dev"]), ("drop", drops), ("mutant", muts)): paired(f"{a}-{b} {n}", X(a), X(b), ids)
pr = json.loads((REC / "probe.json").read_text())
for c in CELLS:
    ids = IDS[c.split("-")[1]]; print("probe", c, sum(pr[i] for i in ids), "both", sum(pr[i] and hit(c, i) for i in ids), "cell only", sum(hit(c, i) and not pr[i] for i in ids), "probe only", sum(pr[i] and not hit(c, i) for i in ids))
print("== by world (worlds with 2+ sessions or a miss)")
for wd in sorted({world(i) for i in SESS}):
    ids = [i for i in SESS if world(i) == wd]
    if len(ids) > 1: print(wd, "|".join(ids), {n: f"{sum(hit(n+'-'+SETOF[i], i) for i in ids if n+'-'+SETOF[i] in ROWS)}/{sum(n+'-'+SETOF[i] in ROWS for i in ids)}" for n in ("B0", "B2", "I0", "I2")})
print("== session table")
for i in SESS:
    f = lambda n: (lambda c: "." if c not in ROWS else ("H" if hit(c, i) else "-") + str(ROWS[c][i]["calls"]) + "/" + str(len(ROWS[c][i]["rows"])))(n + "-" + SETOF[i])
    print(f"{SETOF[i]:8} {i:38} {world(i)} nodes={len(SESS[i]['case']['world'].get('nodes', SESS[i]['case']['world'])):3} B0 {f('B0'):6} B2 {f('B2'):6} I0 {f('I0'):6} I2 {f('I2'):6} probe {'H' if pr[i] else '-'}")
