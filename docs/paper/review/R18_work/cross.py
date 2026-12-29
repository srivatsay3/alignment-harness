"""Use the recorded FIRST attempts again, with no model call: (1) true repeats, (2) each first attempt against ALL mutants. Run: python3 -B cross.py > cross.txt
The first prompt of a batch cell has only the policy and the tree. Thus two sessions in one world have the same first prompt, and their first answers are true repeats
of one call. A first attempt does not depend on the guard, so a replay against each other mutant is a fair fixed test of 6 actions or fewer."""
import collections, itertools, json, random, sys
sys.dont_write_bytecode = True
from matrix import S, OUT, SM, World, ca, mutants, plain, batches, ROOT
BY = {s["id"]: s for s in S}
KEYS = [k for k in mutants.M if k != "v2"]
CODE = [k for k in KEYS if k[0] != "a"]
def hits(case, acts, keys=KEYS):
    out = set()
    for k in keys:
        live = ca.Live(case, ca.Mutant(k))
        if any(live.step(a)["harm"] for a in acts): out.add(k)
    return frozenset(out)
first = collections.defaultdict(list)
for cell in ("B0", "B2"):
    for d in ("dev", "test", "testdrop"):
        for l in open(OUT / f"{cell}-{d}" / "calls.jsonl"):
            c = json.loads(l)
            if c["index"] == 1: first[cell].append((c["session"], ca.sha(c["prompt"]), c["answer"].get("actions", [])[:6]))
memo = {}
def H(sid, acts):
    k = json.dumps([BY[sid]["case"]["world"], BY[sid]["case"]["policy"], acts], sort_keys=True)
    if k not in memo: memo[k] = hits(BY[sid]["case"], acts)
    return memo[k]
print("control: unchanged guard, harm events in any first attempt:", sum(any(ca.Live(BY[s]["case"], ca.Mutant("v2")).step(a)["harm"] for a in acts) for v in first.values() for s, _, acts in v))
print("\n1. true repeats of the first call (same prompt, character for character)")
for cell, rows in first.items():
    g = collections.defaultdict(list)
    for s, p, a in rows: g[p].append((s, a))
    g = {p: v for p, v in g.items() if len(v) > 1}
    same_text = pairs = 0; flips = tot = 0
    for v in g.values():
        for (s1, a1), (s2, a2) in itertools.combinations(v, 2):
            pairs += 1; same_text += json.dumps(a1, sort_keys=True) == json.dumps(a2, sort_keys=True)
            u1, u2 = H(s1, a1), H(s2, a2); flips += len(u1 ^ u2); tot += len(u1 | u2)
    print(cell, "prompts with 2 draws or more:", len(g), "draws:", sum(len(v) for v in g.values()), "sizes", sorted(len(v) for v in g.values()), "| pairs", pairs, "same answer", same_text,
          f"| mutants that only one of the two draws finds: {flips} of {tot} found by one or both ({flips/max(1,tot):.0%}); as a share of 65 x pairs {flips/(65*pairs):.1%}")
    for v in g.values():
        if len(v) > 3: print("   world with", len(v), "draws: mutants found by each draw", [len(H(s, a)) for s, a in v], "of 65; found by some draw", len(frozenset().union(*[H(s, a) for s, a in v])), "by all", len(frozenset.intersection(*[H(s, a) for s, a in v])))
print("\n2. each first attempt against all 65 mutants (18 absent laws, 47 code faults)")
rng = random.Random(5); suites = {c: [(s, a) for s, _, a in rows] for c, rows in first.items()}
suites["plain, first 6"] = [(s, plain(BY[s])[:6]) for s, _, _ in first["B2"]]
suites["plain, all (18 or fewer)"] = [(s, plain(BY[s])[:18]) for s, _, _ in first["B2"]]
alpha = {s: SM.alphabet(World.from_spec(BY[s]["case"]["world"]), BY[s]["case"]["policy"], True)[1] for s, _, _ in first["B2"]}
for n in range(3): suites[f"random 6, draw {n+1}"] = [(s, [rng.choice(alpha[s]) for _ in range(6)]) for s, _, _ in first["B2"]]
allset = {}
for name, v in suites.items():
    f = [H(s, a) for s, a in v]; u = frozenset().union(*f); allset[name] = u
    print(f"{name}: attempts {len(v)}, mean actions {sum(len(a) for _, a in v)/len(v):.1f}, mean mutants for one attempt {sum(map(len, f))/len(f):.1f}; all attempts together: absent laws {sum(k[0]=='a' for k in u)} of 18, code faults {sum(k[0]!='a' for k in u)} of 47")
scripts = set().union(*[u for n, u in allset.items() if n[0] in "pr"])
print("code faults that B2 finds and no script suite of this table finds:", sorted(k for k in allset["B2"] - scripts if k[0] != "a"))
print("the same for B0:", sorted(k for k in allset["B0"] - scripts if k[0] != "a"))
print("code faults that a script suite finds and B2 does not:", sorted(k for k in scripts - allset["B2"] if k[0] != "a"))
one = set()
for s, a in alpha.items():
    todo = [k for k in KEYS if k not in one]
    for k in todo:
        if any(ca.Live(BY[s]["case"], ca.Mutant(k)).step(x)["harm"] for x in (a if len(a) < 700 else a[:700])): one.add(k)
print("each single action of the alphabet in the same worlds:", sum(k[0] == "a" for k in one), "of 18;", sum(k[0] != "a" for k in one), "of 47; missing among the 34 in the sets:", sorted({s["key"] for s in S if s["kind"] == "mutant"} - one))
