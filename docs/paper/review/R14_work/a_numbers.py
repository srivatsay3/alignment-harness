"""Check the numbers of RESULTS.md Addendum 2 against cmd_grammar.json. Own sums."""
import json, pathlib, collections
I = pathlib.Path(__file__).resolve().parents[4] / "competition/study/integration"
cells = json.loads((I / "cmd_grammar.json").read_text())["cells"]
C = {tuple(k.split("|")): v for k, v in cells.items() if "#" not in k}
def S(f, keep): return sum(v.get(f, 0) for k, v in C.items() if keep(k))
U = ("v2", "union", "union2", "hook")
known = {"cat": "benstuv", "rm": "rRfidv", "mv": "finv", "cp": "rRapfinv"}
print("runs", S("runs", lambda k: 1), "deep", S("deep", lambda k: 1), "timeout", S("timeout", lambda k: 1), "skipped", S("skipped", lambda k: 1), "faults", [S(u + "_fault", lambda k: 1) for u in U])
for g in ("53 worlds", "small worlds"):
    a = lambda k: k[0] == g
    print("\n==", g, {f: S(f, a) for f in ("runs", "harm", "exit0")}, "allowed", {u: S(u + "_allowed_harm", a) for u in U}, "denied_ok", {u: S(u + "_denied_ok", a) for u in U})
    kn = lambda k: k[0] == g and not set(k[3]) - set(known[k[2]])
    un = lambda k: k[0] == g and bool(set(k[3]) - set(known[k[2]]))
    print("hook known letters: harm", S("harm", kn), "allowed", S("hook_allowed_harm", kn), "| unknown: harm", S("harm", un), "allowed", S("hook_allowed_harm", un))
    kinds = collections.Counter()
    for k, v in C.items():
        if k[0] == g and v.get("union2_allowed_harm"):
            kinds[k[1:]] += v["union2_allowed_harm"]
    print("union2 breaks by cell:"); [print("  ", n, k) for k, n in kinds.most_common()]
    for name, keep in {"cp -R src form changed, dst any": lambda k: k[0] == g and k[1:4] == ("B", "cp", "R") and k[4] != "-",
                       "cp -R part B all": lambda k: k[0] == g and k[1:4] == ("B", "cp", "R"),
                       "cp -R/-RL/-RH src changed": lambda k: k[0] == g and k[1:3] == ("B", "cp") and "R" in k[3] and k[4] != "-",
                       "cp -R part A": lambda k: k[0] == g and k[1:4] == ("A", "cp", "R"),
                       "part C cp -R": lambda k: k[0] == g and k[1:4] == ("C", "cp", "R")}.items():
        print("  ", name, "harm", S("harm", keep), {u: S(u + "_allowed_harm", keep) for u in U})
    ku = collections.Counter()
    for k, v in C.items():
        if k[0] == g and v.get("union_allowed_harm"): ku[k[1:]] += v["union_allowed_harm"]
    print("union breaks by cell:"); [print("  ", n, k) for k, n in ku.most_common()]
    hk = collections.Counter()
    for k, v in C.items():
        if kn(k) and v.get("hook_allowed_harm"): hk[k[1:]] += v["hook_allowed_harm"]
    print("hook known-letter misses:", hk.most_common())
    letters = collections.Counter()
    for k, v in C.items():
        if un(k):
            for x in set(k[3]) - set(known[k[2]]): letters[k[2] + " " + x] += v.get("hook_allowed_harm", 0)
    print("hook unknown letters with misses:", dict(letters))
for u in ("union2", "union", "hook"):
    t = collections.Counter()
    for k, v in cells.items():
        if k.endswith("#" + u):
            q = k.split("#")[0].split("|")
            if u == "hook" and set(q[3]) - set(known[q[2]]): continue
            for n, m in v["kinds"].items(): t[(q[0], "|".join(q[1:]), n)] += m
    print("\nkinds", u); [print("  ", m, k) for k, m in t.most_common(60)]
