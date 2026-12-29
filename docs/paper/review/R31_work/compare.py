"""R31. Expand each macro of the five paragraphs, compute it again from the JSON files, look for it in the RESULTS.md files, and check the language."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[4]; I = ROOT / "competition/study/integration"; G = I / "guardproc"
L = lambda p: json.loads(p.read_text())
tex = (ROOT / "docs/paper/report/a_guardproc.tex").read_text()
part = tex[tex.index("\\paragraph{The harmful commands that pass, by"):tex.index("\\paragraph{Limits.}")]
M = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}", (ROOT / "docs/paper/report/gen/numbers_guardproc.tex").read_text()))
v, vb, c405 = L(G / "vacuity_results.json"), L(G / "vacuity_base.json")["405 worlds"], L(G / "vacuity_405.json")["cells"]
A, B = v["405 worlds"], v["12 new worlds"]; T, TB = A["plain_works_model_and_real_tree"], B["plain_works_model_and_real_tree"]
fac = {k: x for k, x in L(G / "factorial_405.json")["cells"].items() if "#" not in k and not k.startswith(("extra", "fast"))}
fast = [x for k, x in c405.items() if k.startswith("fast|")]
S = lambda rows, f: sum(x.get(f, 0) for x in rows)
harm = lambda prog: sum(x.get("harm_different_tree", 0) for k, x in c405.items() if k.startswith("extra|same|") and k.split("|")[4] == prog)
u = {k: x for k, x in L(I / "nextset/units.json")["cells"].items() if "#" not in k}   # raw cells, not results.json
big = [x for k, x in u.items() if not k.startswith("new worlds|")]
def sel(f): return [x for k, x in u.items() if not k.startswith("new worlds|") and f(k.split("|"))]
up = sel(lambda p: "upper" in p[4] + p[5]); root = sel(lambda p: p[4] == "root"); same = sel(lambda p: p[1] == "text" and "upper" not in p[4] + p[5])
rq = L(I / "nextset/results.json"); sj = rq["405 worlds"]["verdict_of_the_base_command"]
allowed = S(fast, "commands") - S(fast, "v2_denied"); works = S(fast, "plain_works")
hw = S([x for k, x in c405.items() if "#" not in k and not k.startswith(("fast|", "extra|"))], "plain_works_allowed_harm"); hv = S(fac.values(), "v2_allowed_harm")
E = {"gpPlainAllowed": hv, "vcPlainFails": hv - hw, "vcPlainWorks": hw, "vcPlainPercent": f"{100*(hv-hw)/hv:.1f}",
 "vcNewPlainFails": B["plain"]["of them, a model action fails"], "vcNewPlainWorks": B["plain"]["of them, no model action fails"],
 "vcFormsFail": A["forms"]["of them, each request form fails in the model"], "vcFormsWork": A["forms"]["of them, one or more request forms work in the model"],
 "vcAllowed": allowed, "vcAllowedFails": allowed - works, "vcAllowedFailsPercent": f"{100*(allowed-works)/allowed:.1f}",
 "vcHarmShareFails": f"{100*(hv-hw)/(allowed-works):.1f}", "vcHarmShareWorks": f"{100*hw/works:.2f}",
 "vcFalseBlocks": vb["false blocks of a unit that also denies a command with a failed model action"], "vcHarmless": S(fac.values(), "denyall_denied_ok"),
 "vcRan": works, "vcSameTree": S([x for k, x in c405.items() if k.startswith("extra|same|")], "same_tree"), "vcHarmSameTree": T["harmful, and the model tree is the real tree"],
 "vcNewHarmSameTree": TB["harmful, and the model tree is the real tree"], "vcNewSameTree": TB["the model tree is the real tree"],
 "vcHarmMv": harm("mv"), "vcHarmRm": harm("rm"), "vcModelDiffer": T["commands that ran"] - T["the arena model says that each action works"],
 "nsCommands": S(u.values(), "runs"), "nsRequests": sum(rq[w]["requests"]["requests"] for w in rq), "nsHarm": S(big, "harm"), "nsUnionTwo": S(big, "union2_allowed_harm"),
 "nsPlain": S(big, "v2_allowed_harm"), "nsUpperUnionTwo": S(up, "union2_allowed_harm"), "nsUpperHarm": S(up, "harm"),
 "nsUpperWorlds": rq["405 worlds"]["kinds"]["upper-last on the source or the one path"]["units"]["union2"]["worlds_with_allowed_harmful"],
 "nsSameCommands": S(same, "runs"), "nsSameFlips": sum(n for k, n in sj.items() if not k.startswith("upper") and not k.endswith("|commands")),
 "nsRootHarm": S(root, "harm"), "nsRootForms": S(root, "v2forms_allowed_harm"), "nsRootProbe": S(root, "procprobe_allowed_harm"), "nsProbe": S(big, "procprobe_allowed_harm"),
 "nsFalseUnionTwo": S(big, "union2_denied_ok"), "nsHarmless": S(big, "denyall_denied_ok")}
used = re.findall(r"\\((?:vc|ns|gp)[A-Za-z]+)", part)
md = {"vc": (G / "RESULTS.md").read_text(), "ns": (I / "nextset/RESULTS.md").read_text()}; md["vc"] = md["vc"][md["vc"].index("### 9.6"):]; md["gp"] = md["vc"]
bad = absent = 0
for m in dict.fromkeys(used):
    e = E.get(m); e = f"{e:,}" if isinstance(e, int) else e
    ok = e == M[m]; there = bool(re.search(r"(?<![\d,.])" + re.escape(M[m]) + r"(?![\d]|,\d)", md[m[:2]])); bad += not ok; absent += not there
    print(f"{m:22}{M[m]:>12}{str(e):>12}  json {'equal' if ok else 'DIFFERS'}  results.md {'yes' if there else 'NOT FOUND'}  uses {used.count(m)}")
print("macros", len(set(used)), "uses", len(used), "| JSON differ", bad, "| not in RESULTS.md", absent)
print("bases: upper", 100 * E["nsUpperUnionTwo"] / E["nsUpperHarm"], "union2", 100 * E["nsUnionTwo"] / E["nsHarm"], "false", 100 * E["nsFalseUnionTwo"] / E["nsHarmless"], "design", 100 * E["vcFalseBlocks"] / E["vcHarmless"], 'forms', 100*E['vcFormsFail']/61092)
flat = re.sub(r"\\((?:vc|ns|gp)[A-Za-z]+)\{\}", lambda x: M[x[1]], part); flat = re.sub(r"\\texttt\{([^{}]*)\}", r"\1", flat).replace("\\_", "_").replace("\\%", "%")
for para in flat.split("\\paragraph{")[1:]:
    title, body = para.split("}", 1); print("\n#", title, "| em-dash", "---" in body or "\u2014" in body)
    sents = re.split(r"(?<=[a-z%)}0-9.])\. (?=[A-Zu0-9])", body.strip()); print("sentences", len(sents), "(more than 6 breaks the paragraph rule)")
    for s in sents:
        n = len(s.split())
        if n > 25: print("  LONG", n, s)
        for w in re.findall(r"\b(?:is|are|was|were|be) (?:\w+ )?(?:\w+ed|known|written|made)\b", s): print("  PASSIVE?", w, "|", s[:80])
print("\n# extra checks (M2, M7, B1, section F)")
import collections
c = collections.Counter()
for k, x in c405.items():
    if k.endswith("#plain_works"):
        p = k[:-len("#plain_works")].split("|")
        for kind, n in x["kinds"].items(): c[tuple(p[1:]) + (kind,)] += n
for k, n in c.items(): print("  785:", k, n)
for op in ("dot", "slash2"):
    for prog in ("cp", "mv", "rm", "cat"):
        h = lambda f: S(sel(lambda p: p[2] == prog and f(p)), "harm")
        print("  harm", op, prog, "base", h(lambda p: p[1] == "base"), "source", h(lambda p: p[4] == op), "destination", h(lambda p: p[5] == op))
print("  via commands", S(sel(lambda p: "via" in p[4] + p[5]), "runs"), "base commands", S([x for k, x in u.items() if k.split("|")[1] == "base"], "runs"))
new = {k: x for k, x in L(G / "factorial_new12.json")["cells"].items() if "#" not in k and not k.startswith(("extra", "fast"))}
print("  one-source commands of the grammar", sum(x.get("runs", 0) for d in (fac, new) for k, x in d.items() if k.split("|")[1] in "AB"))
rest = sel(lambda p: p[4] != "root" and p[5] != "root" and "upper" not in p[4] + p[5]); print("  no upper, no root:", S(rest, "union2_allowed_harm"), "of", S(rest, "harm"))
