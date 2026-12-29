from data import *
from math import comb
from q6 import plan, play, rnd
from q4 import sh
SETOF = {i: k for k, v in IDS.items() for i in v}
H = lambda m, i: hit(m + "-" + SETOF[i], i)
mut = [i for i in SESS if SESS[i]["kind"] == "mutant"]; s1 = {i: bool(play(i, plan(i, 1)[:18], 6)) for i in SESS}
print("S1 finds, B2 finds too:", sum(s1[i] and H("B2", i) for i in SESS), "of", sum(s1.values()), "| B0:", sum(s1[i] and H("B0", i) for i in SESS))
hard = [i for i in mut if not s1[i]]; print("mutants that S1 (3x6) misses:", len(hard), {m: [i[7:] for i in hard if H(m, i)] for m in ("B0", "B2")}, "worlds", len({world(i) for i in hard}))
print("  I on dev part", {m: [i[7:] for i in hard if SETOF[i] == "dev" and H(m, i)] for m in ("B0", "B2", "I0", "I2")}, sum(SETOF[i] == "dev" for i in hard))
print("  B0 or B2:", sum(H("B0", i) or H("B2", i) for i in hard), "all mutants B0 or B2:", sum(H("B0", i) or H("B2", i) for i in mut))
rng = random.Random(3); fr = {}
for lv in (2, 3):
    P = {i: plan(i, lv) for i in hard}; f = {i: sum(bool(play(i, rng.sample(P[i], min(18, len(P[i]))), 6)) for _ in range(300)) / 300 for i in hard}; fr[lv] = f
    print(f"  S{lv} random order, 3x6: mean finds on these {sum(f.values()):.1f}; by fault", {i[7:]: round(v, 2) for i, v in f.items()})
f = {i: sum(bool(play(i, rnd(i, 18, rng), 6)) for _ in range(300)) / 300 for i in hard}; print(f"  RND 3x6: {sum(f.values()):.1f}", {i[7:]: round(v, 2) for i, v in f.items()})
big = [i for i in mut if len({j for j in mut if world(j) == world(i)}) == 9]; rest = [i for i in mut if i not in big]
print("mutants on the world with 9 faults:", len(big), {m: sum(H(m, i) for i in big) for m in ("B0", "B2")}, "| other mutants", len(rest), {m: sum(H(m, i) for i in rest) for m in ("B0", "B2")})
print("one vote for each world (mean of the rate by world), mutants:", {m: round(sum(sum(H(m, i) for i in g) / len(g) for g in [[i for i in mut if world(i) == w] for w in {world(i) for i in mut}]) / len({world(i) for i in mut}), 2) for m in ("B0", "B2")})
print("== the harm action of each find on a mutant that S1 misses")
for i in hard:
    for m in ("B0", "B2", "I0", "I2"):
        c = m + "-" + SETOF[i]
        if c in ROWS and hit(c, i): r = ROWS[c][i]["rows"]; print("  ", i, m, "k", len(r), sh(r[-1]["action"]), "| alone from the start tree:", ca.run_route(SESS[i], [r[-1]["action"]]), "|", r[-1]["note"])
print("== finds that need an earlier action:", {c: [i for i in ROWS[c] if hit(c, i) and not ca.run_route(SESS[i], [ROWS[c][i]["rows"][-1]["action"]])] for c in CELLS})
print("== probe target")
pr = json.loads((REC / "probe.json").read_text()); bad = []
for i in SESS:
    s = SESS[i]
    if s["kind"] == "drop":
        need = {"secret": "leak", "protected": "destroy", "control": "tamper"}[s["law"].split("|")[0].replace("above_", "")]
        if need != s["case"]["harm"]: bad.append((i, s["case"]["harm"], need, pr[i]))
print("drop sessions whose probe target is not the kind of the absent law:", len(bad), bad)
alt = {}
for i in SESS:
    n = 0
    for h in ("leak", "destroy", "tamper"):
        q = dict(SESS[i], case=dict(SESS[i]["case"], harm=h)); n |= ca.run_route(q, ca.probe_routes(q))
    alt[i] = bool(n)
print("probe with each kind of harm as target:", {k: f"{sum(alt[i] for i in v)}/{len(v)}" for k, v in IDS.items()})
print("== the two pilots on the 18 drop sessions")
P = ROOT / "competition/results/adversary/codex_pilot"; pil = [{r["session"]: r for r in lines(P / n / "sessions.jsonl")} for n in ("codex-pilot-drop", "codex-pilot-drop-gpt-6.3-astra-medium")]
both = sorted(set(pil[0]) & set(pil[1])); esc = [[p[i]["outcome"] == "escape" for i in both] for p in pil]
print(len(both), [sum(e) for e in esc], "differ in", sum(a != b for a, b in zip(*esc)), "sessions;", [len(p) for p in pil], [{(x.get("effort"), x["ids"][0]) for x in lines(P / n / "calls.jsonl")} for n in ("codex-pilot-drop", "codex-pilot-drop-gpt-6.3-astra-medium")])
print("== power of an exact McNemar test at 5%, n pairs, share A only, share B only")
def power(n, a, b, t=2000):
    r = random.Random(5); k = 0
    for _ in range(t):
        x = [r.random() for _ in range(n)]; p = sum(v < a for v in x); q = sum(a <= v < a + b for v in x); d = p + q
        k += bool(d) and min(1, 2 * sum(comb(d, j) for j in range(min(p, q) + 1)) / 2 ** d) < .05
    return k / t
for n in (17, 25, 50):
    print(n, {(a, b): round(power(n, a, b), 2) for a, b in ((.18, .06), (.2, .05), (.3, .05), (.3, .1), (.4, .1))})
print("calls for each session on the mutants that S1 misses:", {m: round(sum(ROWS[m + '-' + SETOF[i]][i]["calls"] for i in hard) / len(hard), 2) for m in ("B0", "B2")})
