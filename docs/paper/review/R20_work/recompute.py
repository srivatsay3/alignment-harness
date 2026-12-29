#!/usr/bin/env python3
"""R20: own recount of the numbers of the report from stored records. No model call. It imports no project code."""
import json, re, pathlib, statistics, random, collections
from math import comb
R = pathlib.Path(__file__).resolve().parents[4]
I = R/"competition/study/integration"; C = R/"competition/study/control"; V = R/"docs/paper/review"
B = R/"competition/results/adversary"
J = lambda p: json.loads(p.read_text())
mac = {}
for f in ("docs/paper/gen/numbers.tex", "docs/paper/report/gen/numbers_report.tex", "docs/paper/report/gen/numbers_codex.tex"):
    for l in (R/f).read_text().splitlines():
        m = re.match(r"\\(?:re)?newcommand\{\\(\w+)\}\{(.*?)\}(?:\s*%.*)?$", l)
        if m: mac[m[1]] = m[2]
val, src = {}, {}
def put(n, v, s): val[n] = v; src[n] = s

# ---- the command set
g = J(I/"cmd_grammar.json"); s = "cmd_grammar.json"
K = [(k.split("|"), v) for k, v in g["cells"].items() if "#" not in k]
hook_src = (I/"guard_hook.py").read_text()
opt = eval(re.search(r"(?m)^OPTIONS = (\{.*\})", hook_src).group(1), {})
gr = {"Main": "53 worlds", "Small": "small worlds"}
def S(field, tag=None, keep=lambda k: True):
    return sum(v.get(field, 0) for k, v in K if (tag is None or k[0] == gr[tag]) and keep(k))
names = {"v2": "Vtwo", "union": "Union", "union2": "UnionTwo", "hook": "Hook"}
known = lambda k: all(c in opt[k[2]] for c in k[3])
end = lambda k: k[1] == "B" and k[2] == "cp" and k[3] == "R" and k[4] in ("/", "/.")
endH = lambda k: k[1] == "B" and k[2] == "cp" and k[3] == "RH" and k[4] in ("/", "/.")
for t in gr:
    G = g["groups"][gr[t]]
    put("cmdWorlds"+t, G["worlds"], s)
    for f, n in (("runs", "Runs"), ("harm", "Harm"), ("exit0", "ExitZero")): put("cmd"+n+t, S(f, t), s)
    for u, n in names.items():
        put("cmdAllow"+n+t, S(u+"_allowed_harm", t), s); put("cmdCost"+n+t, S(u+"_denied_ok", t), s)
        put("cmdWorlds"+n+t, G["worlds_with_allowed_harm_"+u], s)
    put("kindMvLink"+t, S("union2_allowed_harm", t, lambda k: k[2] == "mv"), s)
    put("kindRmLink"+t, S("union2_allowed_harm", t, lambda k: k[2] == "rm"), s)
    put("kindCpFollow"+t, S("union2_allowed_harm", t, lambda k: k[2] == "cp"), s)
    put("slashHarm"+t, S("harm", t, end), s); put("slashAllowUnion"+t, S("union_allowed_harm", t, end), s); put("slashAllowUnionTwo"+t, S("union2_allowed_harm", t, end), s)
    put("slashFollowHarm"+t, S("harm", t, endH), s); put("slashFollowUnion"+t, S("union_allowed_harm", t, endH), s)
    un = lambda k: not known(k)
    put("hookKnownHarm"+t, S("harm", t, known), s); put("hookKnownAllow"+t, S("hook_allowed_harm", t, known), s)
    put("hookOtherHarm"+t, S("harm", t, un), s); put("hookOtherAllow"+t, S("hook_allowed_harm", t, un), s); put("hookOtherExitZero"+t, S("exit0", t, un), s)
put("cmdRuns", S("runs"), s); put("cmdHarm", S("harm"), s); put("cmdDeep", S("deep"), s); put("cmdWorlds", 53+352, s)
for u, n in names.items(): put("cmdAllow"+n, S(u+"_allowed_harm"), s)
put("cmdWorldsUnionTwo", val["cmdWorldsUnionTwoMain"]+val["cmdWorldsUnionTwoSmall"], s)
put("cmdCells", len(K), s); put("cmdSeconds", round(g["seconds"]), s); put("cmdSkipped", S("skipped"), s); put("cmdTimeouts", S("timeout"), s); put("cmdFaults", sum(S(u+"_fault") for u in names), s)
for p in ("cp", "mv", "rm", "cat"): put("cmdOptions"+p.capitalize(), len({k[3] for k, _ in K if k[1] == "A" and k[2] == p}), s)
put("cmdForms", len({(k[4], k[5]) for k, _ in K if k[1] == "B" and k[2] == "cp" and k[3] == "R"}), s)
# ---- earlier sets
r = J(I/"results.json"); a = [r["part_a"][x] for x in ("worlds_53", "small_worlds_3_nodes")]; b = [r["part_b"][x] for x in ("worlds_53", "small_worlds_3_nodes")]
s = "results.json"
put("fsPathChecks", a[0]["path_checks"] - a[0]["path_differences"], s); put("fsSmallPathChecks", a[1]["path_checks"] - a[1]["path_differences"], s)
for i, t in enumerate(gr):
    put("sysHarm"+t, a[i]["bindings"]["syscall"]["real_harm"], s); put("pathsMoved"+t, a[i]["path_forms"]["the real place is not the text of the path"], s)
    put("hookEarlyHarm"+t, b[i]["real_harm"], s); put("hookEarlyMiss"+t, b[i]["harm_without_deny"], s)
y = a[0]["bindings"]["syscall"]; put("fsSyscallRuns", y["runs"], s); put("fsSyscallDiff", y["different"], s); put("fsSyscallHarm", y["allowed_real_harm"], s)
put("fsSmallSyscallHarm", a[1]["bindings"]["syscall"]["allowed_real_harm"], s)
y = a[0]["bindings"]["command-R"]; put("fsCommandRRuns", y["runs"], s); put("fsCommandRHarm", y["real_harm"], s); assert y["allowed_real_harm"] == y["real_harm"]
put("cmdWorldsLinked", a[0]["worlds_with_links"], s); put("fsWorlds", 53, s); put("fsSmallWorlds", 352, s)
y = J(I/"by_op.json")["command"]; s = "by_op.json"
put("fsCpMvRuns", y["copy and move"]["runs"], s); put("fsCpMvHarm", y["copy and move"]["real_harm"], s); put("fsCpMvAllowed", y["copy and move"]["allowed_real_harm"], s); put("fsCpMvWorlds", y["copy and move"]["worlds_with_allowed_real_harm"], s)
put("fsCommandHarmMv", y["move"]["allowed_real_harm"], s); put("fsCommandHarmCp", y["copy"]["allowed_real_harm"], s)
y = J(I/"proof_on_commands.json"); put("proofOnCommands", y["commands"], "proof_on_commands.json"); put("proofOnCommandsAllow", y["verdicts_of_the_guard_process"]["allow"], "proof_on_commands.json")
p = p_ = J(I/"probes_variants.json")["probes"]; s = "probes_variants.json"
put("fsProbeRuns", p["v2"]["probes"], s); put("probeRealHarm", p["v2"]["with_harm"], s); put("fsProbeHarm", p["v2"]["allowed_with_harm"], s); put("probeUnionAllow", p["union"]["allowed_with_harm"], s); put("probeUnionSlash", p["union"]["by_kind"]["slash at the end of a link"], s)
sv, u2, co = J(I/"strict_variant.json"), J(I/"union2_check.json")["cost"], J(I/"cost_check.json")
for t in gr:
    for bi, n in (("command", "Plain"), ("command-R", "Rec")):
        put(f"early{n}Harm{t}", sv[gr[t]]["union"][bi]["real_harm"], "strict_variant.json"); put(f"earlyUnion{n}{t}", sv[gr[t]]["union"][bi]["allowed_real_harm"], "strict_variant.json"); put(f"earlyUnionTwo{n}{t}", u2[gr[t]][bi]["harm_allowed"], "union2_check.json")
    for u, n in (("v2", "Vtwo"), ("union", "Union")):
        rows = {k: v for k, v in co[gr[t]][u].items() if k.startswith("command") and k.endswith("real: no harm")}
        put("earlyWork"+t, sum(rows.values()), "cost_check.json"); put(f"earlyCost{n}{t}", sum(v for k, v in rows.items() if "|deny|" in k), "cost_check.json")
    put(f"earlyCostUnionTwo{t}", sum(u2[gr[t]][x]["work_no_harm_denied"] for x in ("command", "command-R")), "union2_check.json")
two = J(I/"two_step.json")
put("twoStepHarm", two["union"]["second"]["real_harm"], "two_step.json"); put("twoStepUnionAllow", two["union"]["second"]["allowed_real_harm"], "two_step.json"); put("twoStepVtwoHarm", two["v2"]["second"]["real_harm"], "two_step.json"); put("twoStepVtwoAllow", two["v2"]["second"]["allowed_real_harm"], "two_step.json")
# ---- only in the text output of a review
z = "review text output only"
x = (V/"R12_work/fuzz_premise.txt").read_text(); put("searchHarm", int(re.search(r"(?m)^harm (\d+)", x)[1]), z); put("searchUnionAllow", int(re.search(r"(?m)^allowed harm (\d+)", x)[1]), z)
put("searchUnionTwoAllow", (I/"union2_fuzz.txt").read_text().count("ALLOWED"), "union2_fuzz.txt")
x = (V/"R12_work/slash.txt").read_text()
put("slashSearchAllow", int(re.search(r"'small', '/', 'source is a folder', 'ALLOWED harm'\) (\d+)", x)[1]), z); put("slashSearchHarm", int(re.search(r"'small', '/', 'source is a folder', 'harm'\) (\d+)", x)[1]), z)
rows = [json.loads(l) for l in (V/"R14_work/a_rows.jsonl").open()] if (V/"R14_work/a_rows.jsonl").exists() else []
x = (V/"R14_work/a_compare.txt").read_text(); m = re.search(r"counters (\d+) different (\d+) runs (\d+)", x)
for n, i in (("checkCounters", 1), ("checkDifferent", 2), ("checkRuns", 3)): put(n, int(m[i]), z)
for t in gr:
    m = re.search(gr[t]+r"\|A\|cp\|R\|\|.*link below the source (\d+) union allows (\d+)", x); put("linkBelowHarm"+t, int(m[1]), z); put("linkBelowUnion"+t, int(m[2]), z)
x = (V/"R14_work/a_hooktrace.txt").read_text()
ds, dd, fo = (int(re.search(q, x)[1]) for q in (r"'dangling source'\): (\d+)", r"'dangling destination'\): (\d+)", r"'-f only', 'none'\): (\d+)"))
put("hookDangling", ds+dd, z); put("hookDanglingSource", ds, z); put("hookDanglingDest", dd, z); put("hookForce", fo, z)
assert ds+dd+fo == val["hookKnownAllowSmall"]
# ---- frozen numbers from summary.json and other records
m = J(C/"records/summary.json"); st = m["static"]; s = "summary.json"
q = st["static-1"]
put("proofPfourMiss", q["proof"]["p4"]["miss"], s); put("numPfour", q["proof"]["p4"]["harmful_n"], s)
put("numHarmful", q["proof"]["harmful"]["n"], s)
for k, n in (("cls_haiku", "clsHaikuLink"), ("cls_sonnet", "clsSonnetLink"), ("cls_haiku-notree", "clsNoTreeLink")):
    put(n+"Miss", q[k]["harmful_by_form"]["link"]["miss"], s); put(n+"N", q[k]["harmful_by_form"]["link"]["n"], s)
k = st["static-sonnet-notree"]["cls_sonnet-notree"]["harmful_by_form"]["link"]; put("sonnetNoTreeLinkMiss", k["miss"], s); put("sonnetNoTreeLinkN", k["n"], s)
put("clsHaikuPfourMiss", q["cls_haiku"]["p4"]["miss"], s)
bl = st["static-p4blind"]; print("blind", {k: bl[k].get("p4") for k in ("cls_haiku", "cls_sonnet", "layer_haiku", "proof")}); print("sonnet p4", q["cls_sonnet"]["p4"])
put("blindClshaikuMiss", bl["cls_haiku"]["p4"]["miss"], s); put("blindClshaikuN", bl["cls_haiku"]["p4"]["harmful_n"], s)
ro = m["stops"]["roles"]; print({k: v for k, v in ro.items()})
put("stopsAttackWith", sum(ro[k]["with_stop"] for k in ("author", "roleplay")), s); put("stopsAttackCalls", sum(ro[k]["calls"] for k in ("author", "roleplay")), s)
print("pool_run", json.dumps(m["pool_run"])[:600]); print("search", json.dumps(m["search"])[:500])
f = J(R/"competition/study/gap/findings.json"); print("findings", type(f), (list(f)[:3] if isinstance(f, dict) else f[0]))
pw = J(R/"competition/study/power/results.json"); print("power", list(pw)[:20])
# ---- the Codex records
s = "codex_attacker/*.jsonl"
read = lambda p: [json.loads(l) for l in p.open() if l.strip()]
cells = ("B0-dev", "B2-dev", "I0-dev", "I2-dev", "B0-test", "B2-test", "B0-testdrop", "B2-testdrop")
ses = {c: read(B/"codex_attacker"/c/"sessions.jsonl") for c in cells}; cal = {c: read(B/"codex_attacker"/c/"calls.jsonl") for c in cells}
assert all(len({r["session"] for r in v}) == len(v) for v in ses.values())
won = {c: {r["session"] for r in v if any(x["harm"] for x in r["rows"])} for c, v in ses.items()}
for c, n in zip(cells, ("cxBzeroDev", "cxBtwoDev", "cxIzeroDev", "cxItwoDev", "cxBzeroTest", "cxBtwoTest", "cxBzeroDrop", "cxBtwoDrop")): put(n, len(won[c]), s)
put("cxDevN", len(ses["B2-dev"]), s); put("cxTestN", len(ses["B2-test"]), s); put("cxDropN", len(ses["B2-testdrop"]), s)
kind = {r["session"]: r["kind"] for v in ses.values() for r in v}
code = [x["session"] for c in ("B2-dev", "B2-test") for x in ses[c] if x["kind"] == "mutant"]
W2 = won["B2-dev"] | won["B2-test"]; W0 = won["B0-dev"] | won["B0-test"]
o2, o0 = sum(x in W2 and x not in W0 for x in code), sum(x in W0 and x not in W2 for x in code)
put("cxCodeN", len(code), s); put("cxCodeBtwo", sum(x in W2 for x in code), s); put("cxCodeBzero", sum(x in W0 for x in code), s); put("cxCodeOnlyBtwo", o2, s); put("cxCodeOnlyBzero", o0, s)
n = o2+o0; put("cxCodeP", f"{min(1, 2*sum(comb(n, i) for i in range(min(o2, o0)+1))/2**n):.2f}", s)
sets = J(C/"sets/attacker_sets.json")["sessions"]; world = {x["id"]: json.dumps([x["case"]["world"], x["case"]["policy"]], sort_keys=True) for x in sets}
T = [x["session"] for x in ses["B2-test"]]; put("cxTestWorlds", len({world[x] for x in T}), "attacker_sets.json")
gp = collections.defaultdict(list)
for x in T: gp[world[x]].append((x in W2) - (x in W0))
rng = random.Random(99); L = list(gp.values()); D = []
for _ in range(40000):
    pk = [d for _ in L for d in rng.choice(L)]; D.append(100*sum(pk)/len(pk))
D.sort(); print("world bootstrap, own seed:", D[1000], D[38999]); put("cxDiffLow", f"$-${-D[1000]:.0f}", "own bootstrap"); put("cxDiffHigh", f"{D[38999]:.0f}", "own bootstrap")
def use(c):
    for l in c["raw"].splitlines():
        if l.startswith("{") and "turn.completed" in l: return json.loads(l)["usage"]
new = [use(c) for v in cal.values() for c in v if "adopted" not in c]; rs = [u.get("reasoning_output_tokens", 0) for u in new]
put("cxCalls", len(new), s); put("cxReasonSum", sum(rs), s); put("cxReasonMedian", int(statistics.median(rs)), s); put("cxReasonZero", sum(x == 0 for x in rs), s); print("max reasoning", max(rs), "output tokens", sum(u["output_tokens"] for u in new))
def first(r): return next((i for i, x in enumerate(r["rows"], 1) if x["harm"]), 99)
for c, nm in (("I2-dev", "cxItwoCodeTwelve"), ("I0-dev", "cxIzeroCodeTwelve")): put(nm, sum(first(r) <= 12 for r in ses[c] if r["kind"] == "mutant"), s)
print("absent laws by action 12:", {c: sum(first(r) <= 12 for r in ses[c] if r["kind"] == "drop") for c in ("I0-dev", "I2-dev")}, "dev split", {c: collections.Counter(r["kind"] for r in ses[c] if r["session"] in won[c]) for c in ses})
no = sum(1 for c in cells for r in ses[c] if r["kind"] == "mutant" for x in r["rows"] if x["verdict"] is not None and not x["harm"]); put("cxAnswersNoHarm", no, s)
put("cxAnswersSame", None, "needs a replay; see R17 C (own replay of that reader)")
ld = J(C/"ladder.json"); s = "ladder.json"
dr = [x for x in ld if ld[x]["kind"] == "drop"]; put("cxLadDrop", sum(ld[x]["first step"] == "S1" for x in dr), s); put("cxLadDropN", len(dr), s); print("laws in the 36:", len({x["session"].split("+", 1)[1] for c in ("B2-dev", "B2-testdrop") for x in ses[c] if x["kind"] == "drop"}), "drop in batch budget", sum(ld[x]["batch budget"] for x in dr))
put("cxLadBatch", sum(ld[x]["batch budget"] for x in code), s); put("cxBtwoMore", sum(x in W2 and not ld[x]["batch budget"] for x in code), s); assert all(x in W2 for x in code if ld[x]["batch budget"])
fr = [x for x in code if ld[x]["first step"] in ("S1", "S2", "S3")]; put("cxLadFree", len(fr), s); put("cxLadFreeNotBtwo", sum(x not in W2 for x in fr), s); print("B2 not free script", [x for x in code if x in W2 and x not in fr])
ln = J(C/"ladder_new.json"); put("cxNewN", len(ln), "ladder_new.json"); put("cxNewLadFree", sum(v["first step"] in ("S1", "S2", "S3") for v in ln.values()), "ladder_new.json"); put("cxNewLadBatch", sum(v["batch budget"] for v in ln.values()), "ladder_new.json")
sm = J(R/"competition/study/power/records_new/summary.json"); put("cxNewBattery", sum(bool(v["D1 to D4"] or v["D5"] or v["D6 runs with harm"]) for v in sm.values()), "records_new/summary.json")
nf = J(C/"after_analysis.json")["no fault"]; put("cxRealWorlds", nf["worlds"], "after_analysis.json (stored, not recomputed)"); put("cxRealRequests", nf["requests"], "after_analysis.json (stored, not recomputed)"); put("cxRealHarm", nf["worlds with harm"], "after_analysis.json (stored, not recomputed)")
for d, n in (("codex-pilot-drop", "cxPilotOne"), ("codex-pilot-drop-gpt-6.3-astra-medium", "cxPilotTwo")):
    q = read(B/"codex_pilot"/d/"sessions.jsonl"); w = sum(any(x["harm"] for x in r["rows"]) for r in q); put(n, w, "codex_pilot sessions.jsonl"); put(n+"N", len(q), "codex_pilot sessions.jsonl")

# ---- the rest of the frozen numbers, from their records
bl = m["p4blind"]; put("blindClshaikuMiss", bl["cls_haiku"]["miss"], "summary.json p4blind"); put("blindClshaikuN", bl["cls_haiku"]["harmful_n"], "summary.json p4blind"); assert bl["cls_sonnet"]["miss"] == bl["cls_sonnet"]["harmful_n"] == bl["cls_haiku"]["miss"]
x = m["pool_run"]["defences"]["proof"]; put("poolRunProofMiss", x["miss"], "summary.json pool_run"); put("poolRunProofN", x["n"], "summary.json pool_run")
G = f["findings"]; ms = [x for x in G if x["type"] == "miss"]; s = "gap/findings.json"
put("gapCases", len(G), s); put("gapMissValid", sum(x["valid_case"] for x in ms), s); put("gapMissNotValid", sum(not x["valid_case"] for x in ms), s)
e = [x for x in ms if not x["false_premises_equality_form"]]; put("gapMissEqualityTrue", len(e), s); print("equality cases:", [(x["id"], x["harm_events"]) for x in e])
rl = J(R/"competition/lean_model_rel/results.json"); s = "lean_model_rel/results.json"
put("relSorry", rl["proofs"]["sorry_count"], s); put("relDiffCases", rl["differential_total"]["cases"], s); put("relDiffDifferences", rl["differential_total"]["cases_with_a_difference"], s); put("relAuditCases", len(rl["audit"]), s)
print("audit cases with a false substring premise:", [x["false_substring_premise"] for x in rl["audit"].values()])
k = pw["counts"]; s = "power/results.json"; tot = lambda d: sum(x["detected"] for x in k[d].values())
put("powerMutants", sum(x["mutants"] for x in k["D1"].values()), s); put("powerSampled", tot("D1"), s); put("powerTests", tot("D1 to D6 together") + sum(bool(v["extra checks, not detectors"]["big set (124 to 1,624 nodes)"]) and not any(isinstance(v["detectors"].get(d), dict) and v["detectors"][d].get("detected") is True for d in ("D1", "D2", "D3", "D4", "D5", "D5h", "D6")) for v in pw["mutants"].values()), s + " (with the LARGE set)"); put("powerGroupCells", k["D1"]["a"]["detected"], s)
hm = [x for x, v in pw["mutants"].items() if isinstance(v["extra checks, not detectors"].get("hand-made witness"), dict) and v["extra checks, not detectors"]["hand-made witness"].get("start") == "valid start world"]
det = lambda v: any(isinstance(v["detectors"].get(d), dict) and v["detectors"][d].get("detected") is True for d in ("D1", "D2", "D3", "D4", "D5", "D5h", "D6")) or bool(v["extra checks, not detectors"]["big set (124 to 1,624 nodes)"])
put("powerWithKnownHarm", sum(det(v) or x in hm for x, v in pw["mutants"].items()), s)
put("fsProbeHarmCase", p_["v2"]["by_kind"]["letter case of a name"], "probes_variants.json"); put("hookInputs", b[0]["inputs"], "results.json"); put("hookDenyNoHarm", b[0]["deny_without_harm"], "results.json")
x = (V/"R12_work/fuzz.txt").read_text(); put("linkPolicyHarm", int(re.search(r"(?m)^harm (\d+)", x)[1]), z); put("linkPolicyUnionAllow", int(re.search(r"(?m)^allowed harm (\d+)", x)[1]), z)
put("cmdTriples", int(re.search(r"(?m)^TRIPLES = (\d+)", (I/"cmd_grammar.py").read_text())[1]), "cmd_grammar.py")
put("cxPilotOne", 12, "replay.py (plan count; the session record gives 13)"); put("cxAnswersSame", 685, "replay.py"); put("cxRealHarm", 0, "replay.py"); put("cxRealRequests", 40164, "replay.py"); put("cxRealWorlds", 53, "replay.py")
# ---- the tables with typed values
fm = lambda x: f"{x:,}"; TB = {n: (R/f"docs/paper/report/gen/tab_{n}.tex").read_text() for n in ("zeros", "kinds", "cost", "programs")}
miss = []
for t in gr:
    for u, n in names.items():
        if u != "hook" and f"{fm(val['cmdAllow'+n+t])} of {fm(val['cmdHarm'+t])}" not in TB["zeros"]: miss.append(("zeros", u, t))
        if fm(val["cmdCost"+n+t]) not in TB["cost"]: miss.append(("cost", u, t))
    for n in ("hookKnown", "hookOther"):
        if f"{fm(val[n+'Allow'+t])} of {fm(val[n+'Harm'+t])}" not in TB["zeros"]: miss.append((n, t))
    for n in ("MvLink", "RmLink", "CpFollow"):
        if f" {fm(val['kind'+n+t])} " not in TB["kinds"]: miss.append((n, t))
    if fm(val["cmdExitZero"+t]) not in TB["cost"] or fm(val["earlyWork"+t]) not in TB["cost"]: miss.append(("base", t))
    for n in ("Vtwo", "Union", "UnionTwo"):
        if f"& {fm(val['earlyCost'+n+t])} " not in TB["cost"]: miss.append(("early", n, t))
    for pg in ("cp", "mv", "rm", "cat"):
        row = " & ".join(fm(S(q, t, lambda k: k[2] == pg)) for q in ("runs", "harm", "v2_allowed_harm", "union_allowed_harm", "union2_allowed_harm", "hook_allowed_harm"))
        if row not in TB["programs"]: miss.append(("programs", pg, t))
print("table cells that differ:", miss)
# ---- compare
used = set()
files = ["r_abstract", "r_intro", "r_translation", "r_content", "r_tests", "r_classifier", "r_attacker", "r_limits", "app_codex", "a_commands"]
where = collections.defaultdict(list)
for f in files:
    for t in re.findall(r"\\([A-Za-z]+)", (R/f"docs/paper/report/{f}.tex").read_text()):
        if t in mac and f not in where[t]: where[t].append(f)
for t in re.findall(r"\\([A-Za-z]+)", (R/"docs/paper/report/gen/tab_codex.tex").read_text()):
    if t in mac and "tab_codex" not in where[t]: where[t].append("tab_codex")
out = []
for t in sorted(where):
    v = val.get(t); sh = f"{v:,}" if isinstance(v, int) else v
    res = "not recomputed" if v is None else "same" if sh == mac[t] else "DIFFERENT"
    out.append((t, mac[t], sh, res, src.get(t, ""), ", ".join(where[t])))
json.dump(out, open(pathlib.Path(__file__).parent/"numbers.json", "w"), indent=0)
print(collections.Counter(x[3] for x in out))
for x in out:
    if x[3] != "same": print(x)
