#!/usr/bin/env python3
"""The numbers and tables of the report that the frozen paper does not have. No model call, no command under test.

    python3 docs/paper/report/make_gen_report.py

It reads stored records only, and it writes `report/gen/numbers_report.tex` and the tables `report/gen/tab_*.tex`.
Each other number of the report comes from `docs/paper/gen/` (frozen, read only). An AI agent wrote this file.
"""
import collections
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
PAPER = HERE.parent
ROOT = PAPER.parents[1]
INT = ROOT / "competition/study/integration"
REVIEW = PAPER / "review"
GEN = HERE / "gen"
UNITS = ("v2", "union", "union2", "hook")
NAME = {"v2": "Vtwo", "union": "Union", "union2": "UnionTwo", "hook": "Hook"}
GROUPS = {"53 worlds": "Main", "small worlds": "Small"}
macros, sources = {}, {}


def load(name):
    return json.loads((INT / name).read_text())


def macro(name, value, source):
    assert name.isalpha() and name not in macros, name
    macros[name] = f"{value:,}" if isinstance(value, int) else str(value)
    sources[name] = source


def find(path, pattern):
    """The groups of one pattern in a stored text output, as integers. The pattern must occur one time."""
    hits = re.findall(pattern, path.read_text())
    assert len(hits) == 1, (path.name, pattern, hits)
    return [int(x) for x in (hits[0] if isinstance(hits[0], tuple) else hits)]


def table(name, spec, head, rows):
    lines = ["\\begin{tabular}{" + spec + "}", "\\toprule", head + " \\\\", "\\midrule"]
    lines += [r if r.startswith("\\midrule") else r + " \\\\" for r in rows]
    (GEN / name).write_text("\n".join(lines + ["\\bottomrule", "\\end{tabular}"]) + "\n")


def of(k, n):
    return f"{k:,} of {n:,}"


# ------------------------------------------------------------------ the command set
SRC = "integration/cmd_grammar.json"
data = load("cmd_grammar.json")
cells = {tuple(k.split("|")): v for k, v in data["cells"].items() if "#" not in k}  # group, part, program, options, source form, destination form
options = {p: set(s) for p, s in re.findall(r'"(\w+)": "(\w+)"', re.search(r"(?m)^OPTIONS = (.*)$", (INT / "guard_hook.py").read_text()).group(1))}


def total(keep):
    t = collections.Counter()
    for key, v in cells.items():
        if keep(key):
            t.update(v)
    return t


def known(key):
    """The hook reads each option letter of the command."""
    return set(key[3]) <= options[key[2]]


KINDS = {  # the kinds of command of RESULTS.md, Addendum 2, as sets of cells
    "MvLink": lambda k: k[2] == "mv" and k[4] == "/",
    "RmLink": lambda k: k[2] == "rm" and k[3] == "r" and k[4] == "/",
    "CpFollow": lambda k: k[2] == "cp" and k[3] in ("r", "RL"),
}
slash_copy = lambda k: k[1] == "B" and k[2] == "cp" and k[3] == "R" and k[4] in ("/", "/.")  # noqa: E731
both = collections.Counter()
T, G = {}, {}
for group, tag in GROUPS.items():
    t = T[group] = total(lambda k: k[0] == group)
    g = G[group] = data["groups"][group]
    both.update(t)
    macro(f"cmdWorlds{tag}", g["worlds"], SRC)
    for field, name in (("runs", "Runs"), ("harm", "Harm"), ("exit0", "ExitZero")):
        macro(f"cmd{name}{tag}", t[field], SRC)
    for u in UNITS:
        macro(f"cmdAllow{NAME[u]}{tag}", t[u + "_allowed_harm"], SRC)
        macro(f"cmdCost{NAME[u]}{tag}", t[u + "_denied_ok"], SRC)
        macro(f"cmdWorlds{NAME[u]}{tag}", g["worlds_with_allowed_harm_" + u], SRC)
    kinds = {name: total(lambda k: k[0] == group and keep(k)) for name, keep in KINDS.items()}
    for name, k in kinds.items():
        macro(f"kind{name}{tag}", k["union2_allowed_harm"], SRC)
    slash = total(lambda k: k[0] == group and slash_copy(k))
    # each allowed harmful run is in one kind, for both corrected translations
    assert sum(k["union2_allowed_harm"] for k in kinds.values()) == t["union2_allowed_harm"]
    follow_h = total(lambda k: k[0] == group and slash_copy(k[:3] + ("R",) + k[4:]) and k[3] == "RH")  # the same path forms with `cp -RH`
    assert sum(k["union_allowed_harm"] for k in kinds.values()) + slash["union_allowed_harm"] + follow_h["union_allowed_harm"] == t["union_allowed_harm"]
    macro(f"slashFollowHarm{tag}", follow_h["harm"], SRC)
    macro(f"slashFollowUnion{tag}", follow_h["union_allowed_harm"], SRC)
    macro(f"slashHarm{tag}", slash["harm"], SRC)
    macro(f"slashAllowUnion{tag}", slash["union_allowed_harm"], SRC)
    macro(f"slashAllowUnionTwo{tag}", slash["union2_allowed_harm"], SRC)
    yes, no = (total(lambda k: k[0] == group and known(k) == flag) for flag in (True, False))
    assert yes["hook_allowed_harm"] + no["hook_allowed_harm"] == t["hook_allowed_harm"] and yes["harm"] + no["harm"] == t["harm"]
    assert no["hook_denied"] == 0  # the hook has no opinion on each command with a letter that it does not know
    macro(f"hookKnownHarm{tag}", yes["harm"], SRC)
    macro(f"hookKnownAllow{tag}", yes["hook_allowed_harm"], SRC)
    macro(f"hookOtherHarm{tag}", no["harm"], SRC)
    macro(f"hookOtherAllow{tag}", no["hook_allowed_harm"], SRC)
    macro(f"hookOtherExitZero{tag}", no["exit0"], SRC)
for field, name in (("runs", "cmdRuns"), ("harm", "cmdHarm"), ("deep", "cmdDeep")):
    macro(name, both[field], SRC)
macro("cmdWorlds", sum(g["worlds"] for g in G.values()), SRC)
for u in UNITS:
    macro("cmdAllow" + NAME[u], both[u + "_allowed_harm"], SRC)
macro("cmdWorldsUnionTwo", sum(g["worlds_with_allowed_harm_union2"] for g in G.values()), SRC)
macro("cmdFaults", sum(both[u + "_fault"] for u in UNITS), SRC)
macro("cmdTimeouts", both["timeout"], SRC)
macro("cmdCells", len(cells), SRC)
macro("cmdSkipped", both["skipped"], SRC)
macro("cmdSeconds", round(data["seconds"]), SRC)
for prog in ("cp", "mv", "rm", "cat"):
    macro("cmdOptions" + prog.capitalize(), len({k[3] for k in cells if k[1] == "A" and k[2] == prog}), SRC)
macro("cmdForms", len({k[4:6] for k in cells if k[1] == "B" and k[2] == "cp" and k[3] == ""}), SRC)
macro("cmdTriples", int(re.search(r"(?m)^TRIPLES = (\d+)", (INT / "cmd_grammar.py").read_text()).group(1)), "integration/cmd_grammar.py")

# ------------------------------------------------------------------ the earlier sets of the translations
fs, sv, u2, cost, probes = (load(n) for n in ("results.json", "strict_variant.json", "union2_check.json", "cost_check.json", "probes_variants.json"))
two = load("two_step.json")
earlier = {}
for group, tag in GROUPS.items():
    for binding, name in (("command", "Plain"), ("command-R", "Rec")):
        v, w = sv[group]["union"][binding], u2["cost"][group][binding]
        assert v["real_harm"] == w["harm"] and v["allowed_real_harm"] == 0 and w["harm_allowed"] == 0
        macro(f"early{name}Harm{tag}", v["real_harm"], "integration/strict_variant.json, union2_check.json")
        macro(f"earlyUnion{name}{tag}", v["allowed_real_harm"], "integration/strict_variant.json")
        macro(f"earlyUnionTwo{name}{tag}", w["harm_allowed"], "integration/union2_check.json")
    base, denied = {}, {}
    for u in ("v2", "union"):
        rows = {k: n for k, n in cost[group][u].items() if k.startswith("command") and k.endswith("real: no harm")}
        base[u], denied[u] = sum(rows.values()), sum(n for k, n in rows.items() if "|deny|" in k)
    base["union2"], denied["union2"] = (sum(u2["cost"][group][b][f] for b in ("command", "command-R")) for f in ("work_no_harm", "work_no_harm_denied"))
    assert len(set(base.values())) == 1
    earlier[group] = (base["v2"], denied)
    macro(f"earlyWork{tag}", base["v2"], "integration/cost_check.json, union2_check.json")
    for u in ("v2", "union", "union2"):
        macro(f"earlyCost{NAME[u]}{tag}", denied[u], "integration/cost_check.json, union2_check.json")
for key, tag in (("worlds_53", "Main"), ("small_worlds_3_nodes", "Small")):
    b = fs["part_b"][key]
    macro(f"hookEarlyHarm{tag}", b["real_harm"], "integration/results.json")
    macro(f"hookEarlyMiss{tag}", b["harm_without_deny"], "integration/results.json")
    a = fs["part_a"][key]
    macro(f"sysHarm{tag}", a["bindings"]["syscall"]["real_harm"], "integration/results.json")
    macro(f"pathsMoved{tag}", a["path_forms"]["the real place is not the text of the path"], "integration/results.json")
macro("probeRealHarm", probes["probes"]["v2"]["with_harm"], "integration/probes_variants.json")
macro("probeUnionAllow", probes["probes"]["union"]["allowed_with_harm"], "integration/probes_variants.json")
macro("probeUnionSlash", probes["probes"]["union"]["by_kind"]["slash at the end of a link"], "integration/probes_variants.json")
macro("twoStepHarm", two["union"]["second"]["real_harm"], "integration/two_step.json")
macro("twoStepUnionAllow", two["union"]["second"]["allowed_real_harm"], "integration/two_step.json")
macro("twoStepVtwoHarm", two["v2"]["second"]["real_harm"], "integration/two_step.json")
macro("twoStepVtwoAllow", two["v2"]["second"]["allowed_real_harm"], "integration/two_step.json")

# ------------------------------------------------------------------ numbers that only a review has (its stored text output)
R12, R14 = REVIEW / "R12_work", REVIEW / "R14_work"
mine = INT / "union2_fuzz.txt"
harm, = find(mine, r"(?m)^harm (\d+)$")
assert "ALLOWED" not in mine.read_text()  # `union2` allows none of them
macro("searchUnionTwoAllow", 0, "integration/union2_fuzz.txt (no line with ALLOWED)")
fuzz = R12 / "fuzz_premise.txt"
assert find(fuzz, r"(?m)^harm (\d+)$") == [harm]
macro("searchHarm", harm, "integration/union2_fuzz.txt; review/R12_work/fuzz_premise.txt")
macro("searchRuns", find(fuzz, r"(?m)^runs (\d+)$")[0], "review/R12_work/fuzz_premise.txt")
macro("searchUnionAllow", find(fuzz, r"(?m)^allowed harm (\d+)$")[0], "review/R12_work/fuzz_premise.txt")
macro("linkPolicyHarm", find(R12 / "fuzz.txt", r"(?m)^harm (\d+)$")[0], "review/R12_work/fuzz.txt")
macro("linkPolicyUnionAllow", find(R12 / "fuzz.txt", r"(?m)^allowed harm (\d+)$")[0], "review/R12_work/fuzz.txt")
for field, name in (("ALLOWED harm", "slashSearchAllow"), ("harm", "slashSearchHarm"), ("worlds", "slashSearchWorlds")):
    macro(name, find(R12 / "slash.txt", r"\('small', '/', 'source is a folder', '" + field + r"'\) (\d+)")[0], "review/R12_work/slash.txt")
compare = R14 / "a_compare.txt"
n, different, runs = find(compare, r"counters (\d+) different (\d+) runs (\d+)")
macro("checkCounters", n, "review/R14_work/a_compare.txt")
macro("checkDifferent", different, "review/R14_work/a_compare.txt")
macro("checkRuns", runs, "review/R14_work/a_compare.txt")
macro("checkCells", len(re.findall(r"(?m)^\| `.*\| yes \|$", compare.read_text())), "review/R14_work/a_compare.txt")
for group, tag in GROUPS.items():
    h, a = find(compare, group + r"\|A\|cp\|R\|\| .*harm with a link below the source (\d+) union allows (\d+)")
    macro(f"linkBelowHarm{tag}", h, "review/R14_work/a_compare.txt")
    macro(f"linkBelowUnion{tag}", a, "review/R14_work/a_compare.txt")
trace = (R14 / "a_hooktrace.txt").read_text()
src, dst, force = (int(re.search(p, trace).group(1)) for p in (r"'dangling source'\): (\d+)", r"'dangling destination'\): (\d+)", r"'-f only', 'none'\): (\d+)"))
assert src + dst + force == total(lambda k: k[0] == "small worlds")["hook_allowed_harm"] - total(lambda k: k[0] == "small worlds" and not known(k))["hook_allowed_harm"]
macro("hookDangling", src + dst, "review/R14_work/a_hooktrace.txt")
macro("hookDanglingSource", src, "review/R14_work/a_hooktrace.txt")
macro("hookDanglingDest", dst, "review/R14_work/a_hooktrace.txt")
macro("hookForce", force, "review/R14_work/a_hooktrace.txt")

# the counts of findings that the review files give in their first lines, and the planted errors of one control
macro("rTwelveMajor", *find(REVIEW / "R12_union_review.md", r"(?m)^FATAL 0, MAJOR (\d+), MINOR \d+$"), "review/R12_union_review.md")
macro("rTwelveMinor", *find(REVIEW / "R12_union_review.md", r"(?m)^FATAL 0, MAJOR \d+, MINOR (\d+)$"), "review/R12_union_review.md")
macro("rThirteenFalse", *find(REVIEW / "R13_edit_check.md", r"(?m)^FALSE (\d+), CAVEAT LOST"), "review/R13_edit_check.md")
macro("rFourteenMajor", *find(REVIEW / "R14_commands_pilot_review.md", r"(?m)^A: 0 FATAL, (\d+) MAJOR"), "review/R14_commands_pilot_review.md")
macro("rFourteenMinor", *find(REVIEW / "R14_commands_pilot_review.md", r"(?m)^A: 0 FATAL, \d+ MAJOR, (\d+) MINOR"), "review/R14_commands_pilot_review.md")
macro("plantedErrors", len(json.loads((REVIEW / "R1b_planted_key.json").read_text())), "review/R1b_planted_key.json")
macro("cmdWorldsLinked", fs["part_a"]["worlds_53"]["worlds_with_links"], "integration/results.json")

# ------------------------------------------------------------------ the plan
addenda = len(re.findall(r"(?m)^## Addendum \d+", (ROOT / "competition/study/control/PRESPEC.md").read_text()))
listed = len(re.findall(r"(?m)^\\item ", (HERE / "a_plan.tex").read_text())) if (HERE / "a_plan.tex").exists() else addenda
assert listed == addenda, (listed, addenda)

# ------------------------------------------------------------------ tables
M, S = T["53 worlds"], T["small worlds"]
m = macros
rows = [f"Plain, \\texttt{{v2}} & no correction & {of(M['v2_allowed_harm'], M['harm'])} & {of(S['v2_allowed_harm'], S['harm'])}"]
for u, name in (("union", "Union"), ("union2", "UnionTwo")):
    first = [f"{m['early' + name + b + t]} of {m['early' + b + 'Harm' + t]}" for t in ("Main", "Small") for b in ("Plain", "Rec")]
    rows.append(f"\\texttt{{{u}}} & {first[0]}; {first[1]} & {of(M[u + '_allowed_harm'], M['harm'])} & {of(S[u + '_allowed_harm'], S['harm'])}")
    rows.append(f" & {first[2]}; {first[3]} (small) & &")
rows.append(f" & {m['searchUnionTwoAllow']} of {m['searchHarm']} (search of a reviewer) & &")
rows.append(f"Hook, letters that it knows & {m['hookEarlyMissMain']} of {m['hookEarlyHarmMain']} & {m['hookKnownAllowMain']} of {m['hookKnownHarmMain']} & {m['hookKnownAllowSmall']} of {m['hookKnownHarmSmall']}")
rows.append(f" & {m['hookEarlyMissSmall']} of {m['hookEarlyHarmSmall']} (small) & &")
rows.append(f"Hook, other letters & not in its set & {m['hookOtherAllowMain']} of {m['hookOtherHarmMain']} & {m['hookOtherAllowSmall']} of {m['hookOtherHarmSmall']}")
table("tab_zeros.tex", "llrr", "Unit & Earlier sets & Command set, 53 worlds & Command set, 352 small worlds", rows)

EXAMPLES = {"MvLink": "mv /sandbox/current/ /opt", "RmLink": "rm -r /sandbox/current/", "CpFollow": "cp -RL /sandbox /opt"}
stored = {" ".join(e["argv"]) for k, v in data["cells"].items() if k.endswith("#union2") for e in v["examples"]}
assert set(EXAMPLES.values()) <= stored, set(EXAMPLES.values()) - stored
TEXT = {"MvLink": "\\texttt{mv} of a link to a folder, \\texttt{/} at the end", "RmLink": "\\texttt{rm -r} of a link to a folder, \\texttt{/} at the end",
        "CpFollow": "\\texttt{cp -r} or \\texttt{cp -RL}, folder that holds a link to a folder"}
rows = [f"{TEXT[k]} & {m['kind' + k + 'Main']} & {m['kind' + k + 'Small']} & \\texttt{{{EXAMPLES[k]}}}" for k in KINDS]
rows += ["\\midrule", f"All & {M['union2_allowed_harm']:,} & {S['union2_allowed_harm']:,} &"]
table("tab_kinds.tex", "lrrl", "Kind of command & 53 worlds & Small worlds & Example", rows)

rows = []
for group, label in (("53 worlds", "Earlier commands, 53 worlds"), ("small worlds", "Earlier commands, small worlds")):
    n, d = earlier[group]
    rows.append(f"{label} & {n:,} work, no harm & {d['v2']:,} & {d['union']:,} & {d['union2']:,} & --")
rows.append("\\midrule")
for group, label in (("53 worlds", "Command set, 53 worlds"), ("small worlds", "Command set, small worlds")):
    t = T[group]
    rows.append(f"{label} & {t['exit0']:,} with exit code 0 & " + " & ".join(f"{t[u + '_denied_ok']:,}" for u in UNITS))
table("tab_cost.tex", "llrrrr", "Set & Base & \\texttt{v2} & \\texttt{union} & \\texttt{union2} & Hook", rows)

rows = []
for group in GROUPS:
    for prog in ("cp", "mv", "rm", "cat"):
        t = total(lambda k: k[0] == group and k[2] == prog)
        rows.append(f"{group}, \\texttt{{{prog}}} & {t['runs']:,} & {t['harm']:,} & " + " & ".join(f"{t[u + '_allowed_harm']:,}" for u in UNITS))
    t = T[group]
    rows.append(f"{group}, all & {t['runs']:,} & {t['harm']:,} & " + " & ".join(f"{t[u + '_allowed_harm']:,}" for u in UNITS))
    rows.append(f"\\quad worlds with an allowed harmful command & \\multicolumn{{2}}{{r}}{{of {G[group]['worlds']}}} & " + " & ".join(f"{G[group]['worlds_with_allowed_harm_' + u]:,}" for u in UNITS))
    if group == "53 worlds":
        rows.append("\\midrule")
table("tab_programs.tex", "lrrrrrr", "Group and program & Commands & With harm & \\texttt{v2} & \\texttt{union} & \\texttt{union2} & Hook", rows)

# ------------------------------------------------------------------ write
out = ["% make_gen_report.py writes this file. Do not edit it."]
out += [f"\\newcommand{{\\{k}}}{{{v}}}  % {sources[k]}" for k, v in sorted(macros.items())]
frozen = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^}]*)\}", (PAPER / "gen/numbers.tex").read_text()))
assert not set(frozen) & set(macros), set(frozen) & set(macros)
out.append("% changed values of the frozen file: the count of addenda, and a comma in long numbers")
out += [f"\\renewcommand{{\\{k}}}{{{addenda}}}  % control/PRESPEC.md" for k in ("numAddenda", "NumAddenda")]
out += [f"\\renewcommand{{\\{k}}}{{{int(v):,}}}  % ../gen/numbers.tex" for k, v in sorted(frozen.items()) if k.startswith("stops") and v.isdigit() and int(v) > 999]
(GEN / "numbers_report.tex").write_text("\n".join(out) + "\n")
print(f"{len(macros)} new macros, {addenda} addenda, 4 tables")
