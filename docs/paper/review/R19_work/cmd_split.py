"""Splits of cmd_grammar.json for R19. Reads only. No command run, no model call. Run: python3 -B cmd_split.py"""
import collections, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[4]
D = json.loads((ROOT / "competition/study/integration/cmd_grammar.json").read_text())
C = {tuple(k.split("|")): v for k, v in D["cells"].items() if "#" not in k}
U = ("v2", "union", "union2", "hook")
def tot(keep):
    t = collections.Counter()
    for k, v in C.items():
        if keep(k): t.update({f: n for f, n in v.items() if isinstance(n, int)})
    return t
def show(name, t):
    h = t["harm"]
    print(f"{name}: runs {t['runs']:,} exit0 {t['exit0']:,} harm {h:,} | allowed with harm " +
          ", ".join(f"{u} {t[u+'_allowed_harm']:,} ({100*t[u+'_allowed_harm']/h if h else 0:.2f}%)" for u in U) +
          " | denied, exit 0, no harm " + ", ".join(f"{u} {t[u+'_denied_ok']:,}" for u in U))
for g in ("53 worlds", "small worlds"):
    print("==", g)
    show("all", tot(lambda k: k[0] == g))
    for p in "ABC": show("part " + p, tot(lambda k: k[0] == g and k[1] == p))
    show("no option, text unchanged (part A)", tot(lambda k: k[0] == g and k[1] == "A" and k[3] == ""))
    show("options only (part A)", tot(lambda k: k[0] == g and k[1] == "A" and k[3] != ""))
    # letters that the hook does not know = cells where the hook denies nothing at all but harm exists, by the list of RESULTS.md
    unk = {"cp": set("HLPclNnSsvXx") - set("nv"), "mv": set("h"), "rm": set("IPWx")}
    unknown = lambda k: bool(set(k[3]) & unk.get(k[2], set()))
    show("option letter that the hook does not know", tot(lambda k: k[0] == g and unknown(k)))
    show("option letters that the hook knows", tot(lambda k: k[0] == g and not unknown(k)))
    for prog in ("cp", "mv", "rm", "cat"): show("program " + prog, tot(lambda k: k[0] == g and k[2] == prog))
print("total runs", sum(v["runs"] for v in C.values()), "harm", sum(v["harm"] for v in C.values()))
print("groups", D["groups"])
