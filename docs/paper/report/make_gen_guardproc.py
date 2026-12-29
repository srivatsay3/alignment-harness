#!/usr/bin/env python3
"""The numbers of the run of the command set on the guard process. No model call.

    python3 docs/paper/report/make_gen_guardproc.py

It reads `competition/study/integration/guardproc/results.json` (written by `report.py` in that folder) and writes
`report/gen/numbers_guardproc.tex` and `report/gen/tab_guardproc.tex`. An AI agent wrote this file.
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
R = json.loads((ROOT / "competition/study/integration/guardproc/results.json").read_text())
out = ["% make_gen_guardproc.py writes this file. Do not edit it."]


def macro(name, value):
    assert name.isalpha(), name
    out.append(f"\\newcommand{{\\{name}}}{{{value:,}}}" if isinstance(value, int) else f"\\newcommand{{\\{name}}}{{{value}}}")


def both(res, field):
    return sum(g[field] for g in res["groups"].values())


def unit(res, u, field):
    return sum(g["units"][u][field] for g in res["groups"].values())


A = R["units_405.json"]
N = R["units_new12.json"]
rq = A["requests"]
macro("gpRequests", sum(g["requests"] for g in rq.values()))
macro("gpRequestsPlain", sum(g["plain"] for g in rq.values()))
macro("gpDifferences", sum(g["differences"] for g in rq.values()))
macro("gpNotBend", sum(v for g in rq.values() for k, v in g.items() if k.startswith("kinds: ") and k != "kinds: bend"))
macro("gpReverseAsked", sum(g["reverse_asked"] for g in rq.values()))
macro("gpReverseDifferences", sum(g["reverse_differences"] for g in rq.values()))
macro("gpCommands", both(A, "commands"))
macro("gpHarmful", both(A, "harmful"))
macro("gpExitZero", both(A, "exit0"))
macro("gpCountersCompared", A["control_1"]["counters_compared"])
macro("gpCountersDiffer", A["control_1"]["counters_that_differ"])
NAMES = {"v2": "Plain", "union2": "UnionTwo", "proc": "Proc", "procforms": "ProcForms", "vtwoforms": "PyForms", "unkopt": "UnkOpt", "unkall": "UnkAll",
         "trial": "Trial", "naive": "Naive"}
for u, name in NAMES.items():
    key = "v2forms" if u == "vtwoforms" else u
    macro("gp" + name + "Allowed", unit(A, key, "allowed_harmful"))
    macro("gp" + name + "Worlds", unit(A, key, "worlds_with_allowed_harmful"))
    macro("gp" + name + "Blocks", unit(A, key, "false_blocks"))
    macro("gp" + name + "Denied", unit(A, key, "denied"))
macro("gpWorlds", both(A, "worlds"))
macro("gpFormsRemove", unit(A, "proc", "allowed_harmful") - unit(A, "procforms", "allowed_harmful"))
macro("gpCoreRemove", unit(A, "procforms", "allowed_harmful") - unit(A, "union2", "allowed_harmful"))
macro("gpInputs", sum(g["inputs"]["different_after_the_adapter"] for g in A["groups"].values()))
macro("gpInputConflicts", sum(g["inputs"]["equal_inputs_with_different_verdicts"] for g in A["groups"].values()))
L = [g["naive_in_link_worlds"] for g in A["groups"].values()]
macro("gpLinkHarmful", sum(x.get("harmful", 0) for x in L))
macro("gpLinkCommands", sum(x.get("commands", 0) for x in L))
assert sum(x.get("allowed_harmful", 0) for x in L) == unit(A, "naive", "allowed_harmful") and sum(x.get("worlds", 0) for x in L) == sum(g["extra"]["worlds_with_a_link_into_the_tree"] for g in A["groups"].values())
macro("gpTimeouts", both(A, "timeout"))
macro("gpFaults", sum(unit(A, u, "fault") for u in ("v2", "union", "union2", "hook", "proc", "procforms", "v2forms", "unkopt", "unkall", "trial", "naive")))
macro("gpUnkAllDeniedPct", f"{100 * unit(A, 'unkall', 'denied') / both(A, 'commands'):.0f}")
macro("gpUnkOptDeniedPct", f"{100 * unit(A, 'unkopt', 'denied') / both(A, 'commands'):.0f}")
macro("gpUnionTwoDeniedPct", f"{100 * unit(A, 'union2', 'denied') / both(A, 'commands'):.0f}")
macro("gpTrialOnlyHarm", both(A, "trial_harm_and_no_harm_on_the_real_tree"))
x = {k: sum(g["extra"].get(k, 0) for g in A["groups"].values()) for k in ("naive_trials", "naive_changed_original", "naive_changed_original_and_showed_no_harm",
                                                                          "naive_operand_in_original", "worlds_with_a_link_into_the_tree", "trials", "trial_seconds", "hook_seconds", "hook_calls")}
macro("gpNaiveTrials", int(x["naive_trials"]))
macro("gpLinkWorlds", int(x["worlds_with_a_link_into_the_tree"]))
macro("gpNaiveChanged", int(x["naive_changed_original"]))
macro("gpNaiveChangedSilent", int(x["naive_changed_original_and_showed_no_harm"]))
macro("gpNaiveOperandInOriginal", int(x["naive_operand_in_original"]))
macro("gpNaiveOnlyHarm", both(A, "naive_harm_and_no_harm_on_the_real_tree"))
S = json.loads((ROOT / "competition/study/integration/guardproc/sleep_repair.json").read_text())
macro("gpSleepWorlds", S["worlds"])
macro("gpSleepCountersCompared", S["counters_compared"])
macro("gpSleepCountersDiffer", S["counters_that_differ"])
macro("gpSleepWorldsDiffer", S["worlds_that_differ"])
macro("gpMsPython", f"{1000 * sum(g['python_seconds'] for g in rq.values()) / sum(g['requests'] for g in rq.values()):.3f}")
macro("gpMsProcess", f"{1000 * sum(g['process_seconds'] for g in rq.values()) / sum(g['requests'] for g in rq.values()):.1f}")
M = A["groups"]["53 worlds"]["extra"]  # no other job ran in the time of the main worlds
macro("gpMsHook", f"{1000 * M['hook_seconds'] / M['hook_calls']:.1f}")
macro("gpMsTrial", f"{1000 * M['trial_seconds'] / M['trials']:.1f}")
assert A["control_1"]["pass"] and R["control_6"]["pass"], "a control did not pass: read the output of report.py"
c = R["control_2"]
macro("gpPlainMainAllowedProc", c["allowed_by_proc"])
macro("gpPlainMainAllowedPython", c["allowed_by_v2"])
if N:
    macro("gpNewWorlds", both(N, "worlds"))
    macro("gpNewReverseAsked", sum(g["reverse_asked"] for g in N["requests"].values()))
    macro("gpNewReverseDifferences", sum(g["reverse_differences"] for g in N["requests"].values()))
    macro("gpNewNotBend", sum(v for g in N["requests"].values() for k, v in g.items() if k.startswith("kinds: ") and k != "kinds: bend"))
    macro("gpNewCommands", both(N, "commands"))
    macro("gpNewHarmful", both(N, "harmful"))
    macro("gpNewDifferences", sum(g["differences"] for g in N["requests"].values()))
    macro("gpNewRequests", sum(g["requests"] for g in N["requests"].values()))
    for u, name in NAMES.items():
        key = "v2forms" if u == "vtwoforms" else u
        macro("gpNew" + name + "Allowed", unit(N, key, "allowed_harmful"))
        macro("gpNew" + name + "Blocks", unit(N, key, "false_blocks"))
LY = [json.loads((ROOT / "competition/study/integration/guardproc" / f).read_text())["groups"] for f in ("layers_405.json", "layers_new12.json")]
LG = [g for part in LY for g in part.values()]
macro("gpLayerRequests", sum(g["requests"] for g in LG))
macro("gpStrictLooser", sum(g["v2_denies_and_nofail_allows"] for g in LG))
macro("gpOnlyStrict", sum(g["plain_denied_by_union2_only"] for g in LG))
macro("gpOnlyForms", sum(g["plain_denied_by_v2forms_only"] for g in LG))
macro("gpOnlyStrictNotFailed", sum(n for g in LG for label, n in g["classes"].items() if any(part.split(" | ")[2] != "failed" for part in label.split(" ;; "))))
assert sum(g["requests"] for g in LG) == sum(g["requests"] for g in rq.values()) + sum(g["requests"] for g in N["requests"].values())
# ---- the two later runs, the request analyses and the Lean test (2026-12-27)
GP = ROOT / "competition/study/integration/guardproc"
load = lambda name: json.loads((GP / name).read_text())  # noqa: E731
F = load("factorial.json")
FA, FN = F["405 worlds"], F["12 new worlds"]
assert FA["pass"] and FN["pass"], "a control of the factorial run did not pass: read the output of factorial_report.py"
assert FA["commands"] == both(A, "commands") and FA["harmful"] == both(A, "harmful") and FN["harmful"] == both(N, "harmful")
macro("gpStrictPlainAllowed", FA["units"]["strictplain"]["allowed_harmful"])
macro("gpStrictPlainWorlds", FA["units"]["strictplain"]["worlds_with_allowed_harmful"])
macro("gpStrictPlainBlocks", FA["units"]["strictplain"]["false_blocks"])
macro("gpNewStrictPlainAllowed", FN["units"]["strictplain"]["allowed_harmful"])
macro("gpCoreFirstCore", FA["two_parts"]["changed_core_first"]["changed_core"])
macro("gpCoreFirstForms", FA["two_parts"]["changed_core_first"]["then_forms"])
assert FA["two_parts"]["forms_first"]["forms"] == unit(A, "proc", "allowed_harmful") - unit(A, "procforms", "allowed_harmful")
macro("gpHarmless", FA["harmless_exit0"])
macro("gpNewHarmless", FN["harmless_exit0"])
macro("gpUnionWorlds", sum(g["worlds_with_allowed_harm_union"] for g in load("units_405.json")["groups"].values()))
macro("gpUnionAllowed", FA["units"]["union"]["allowed_harmful"])
P = load("probe_results.json")
PA, PN = P["405 worlds"], P["12 new worlds"]
assert PA["pass"] and PN["pass"], "a control of the probe run did not pass: read the output of probes_report.py"
assert PA["harmful"] == both(A, "harmful") and PN["harmful"] == both(N, "harmful")
macro("gpProbeAllowed", PA["units"]["procprobe"]["allowed_harmful"])
macro("gpProbeWorlds", PA["units"]["procprobe"]["worlds_with_allowed_harmful"])
macro("gpProbeBlocks", PA["units"]["procprobe"]["false_blocks"])
macro("gpProbeDenied", PA["units"]["procprobe"]["denied"])
macro("gpNewProbeAllowed", PN["units"]["procprobe"]["allowed_harmful"])
macro("gpNewProbeBlocks", PN["units"]["procprobe"]["false_blocks"])
macro("gpProbeAsked", PA["controls"]["3_guard_process_and_python"]["probe_requests"])
macro("gpNewProbeAsked", PN["controls"]["3_guard_process_and_python"]["probe_requests"])
macro("gpProbeAskedDiff", PA["controls"]["3_guard_process_and_python"]["differences"] + PN["controls"]["3_guard_process_and_python"]["differences"])
macro("gpProbeLooser", PA["requests"]["looser"] + PN["requests"]["looser"])
macro("gpProbeStricter", PA["requests"]["stricter"] + PN["requests"]["stricter"])
assert PA["requests"]["requests"] + PN["requests"]["requests"] == sum(g["requests"] for g in LG)
macro("gpProbeMore", PA["commands_that_differ_and_ran_again"])
macro("gpProbeMoreHarmful", PA["of_them"]["harmful"])
macro("gpNewProbeMore", PN["commands_that_differ_and_ran_again"])
ROOTC = json.loads((GP / "root_check.json").read_text())
assert all(v["harmful"] == v["harmful_and_only_the_changed_core_denies"] == v["hook_denies"] and v["rule_core_denies"] == 0 for v in ROOTC.values())
assert ROOTC["405 worlds"]["worlds"] == 405 and ROOTC["12 new worlds"]["worlds"] == 12
macro("gpRootHarmful", ROOTC["405 worlds"]["harmful"])
macro("gpNewRootHarmful", ROOTC["12 new worlds"]["harmful"])
R25 = (ROOT / "docs/paper/review/R25_probes_recount.md").read_text()
assert "542 of 542 policy paths are files" in R25 and "`delete /` gets an allow of kind `bend` in 417 of 417 worlds" in R25
assert "differs from the stored process verdict or kind: 0 of 2,000" in R25
macro("gpPolicyPaths", 542)
CL = json.loads((GP / "class_results.json").read_text())  # class_run.py --report: the harmful commands by the part of union2 that denies them
assert all(v["pass"] for v in CL.values())
for prefix, key in (("gp", "405 worlds"), ("gpNew", "12 new worlds")):
    c = CL[key]["classes"]
    macro(prefix + "SplitBoth", c["of them, only the two parts together deny"])
    macro(prefix + "SplitForms", c["only the forms deny"])
    macro(prefix + "SplitCore", c["only the changed core denies"])
    macro(prefix + "SplitEach", c["each single part denies, and the plain translation with the rule core allows"])
    assert sum(c[k] for k in ("of them, only the two parts together deny", "of them, union2 allows", "only the forms deny", "only the changed core denies",
                              "each single part denies, and the plain translation with the rule core allows")) == CL[key]["allowed_harmful"]["v2"]
small = [v for k, v in json.loads((GP / "units_405.json").read_text())["cells"].items() if k.startswith("small worlds|") and "#" not in k]
macro("gpProbeSmallAllowed", sum(v.get("union2_allowed_harm", 0) for v in small))
R26 = (ROOT / "docs/paper/review/R26_factorial_recount.md").read_text()
assert "5,946 commands in 40 (world, cell) pairs ran again. Each of the 1,400 counters is the stored counter." in R26
macro("gpRecountTwoCommands", 5946)
macro("gpRecountOneCommands", P["405 worlds"]["commands_that_differ_and_ran_again"] + P["12 new worlds"]["commands_that_differ_and_ran_again"])  # R25 ran these again
for prefix, key in (("gp", "405 worlds"), ("gpNew", "12 new worlds")):
    macro(prefix + "SplitRan", CL[key]["of_them_ran"])
macro("gpSmallSyscallHarm", json.loads((ROOT / "competition/study/integration/results.json").read_text())["part_a"]["small_worlds_3_nodes"]["bindings"]["syscall"]["allowed_real_harm"])
SAME = json.loads((GP / "probe_same_place.json").read_text())
assert sum(v["differ"] for k, v in SAME.items() if k != "new worlds") == PA["commands_that_differ_and_ran_again"]
assert all(v["differ"] == v["a form is a move of a path to the same place"] == v["program mv"] for v in SAME.values())
macro("gpProbeMoreBlocks", PA["of_them"]["procprobe_false_blocks_more"])
assert PA["units"]["procprobe"]["denied"] - PA["units"]["union2"]["denied"] == PA["commands_that_differ_and_ran_again"]
assert PA["units"]["procprobe"]["allowed_harmful"] == PA["units"]["union2"]["allowed_harmful"] and PN["units"]["procprobe"]["allowed_harmful"] == PN["units"]["union2"]["allowed_harmful"]
full = [x["controls"].get("2_full_method") for x in (PA, PN)]
if all(full):
    assert all(c["pass"] for c in full)
    macro("gpProbeFullCompared", sum(c["counters_compared"] for c in full))
    macro("gpProbeFullDiffer", sum(c["counters_that_differ"] for c in full))
else:  # the full method did not run yet: the report is not final
    print("WARNING: control 2' of the probe unit is not in probe_results.json; the two macros are PENDING")
    out.append("\\newcommand{\\gpProbeFullCompared}{PENDING}")
    out.append("\\newcommand{\\gpProbeFullDiffer}{PENDING}")
later = [x["controls"][k] for x, k in ((FA, "1b_run_units"), (FN, "1b_run_units"), (PA, "1_verdicts_of_the_first_run"), (PN, "1_verdicts_of_the_first_run"))]
macro("gpLaterCountersCompared", sum(c["counters_compared"] for c in later))
macro("gpLaterCountersDiffer", sum(c["counters_that_differ"] for c in later))
W = [load("fail_reasons_405.json"), load("fail_reasons_new12.json")]
why = lambda test: sum(n for w in W for label, n in w["plain"].items() if test(label))  # noqa: E731
macro("gpPlainStrictOnly", sum(w["plain_strict_only"] for w in W))
assert sum(w["plain_strict_only_not_failed"] for w in W) == 0
macro("gpWhyDstFolder", why(lambda t: "dst is a folder" in t))
macro("gpWhySrcFolder", why(lambda t: "src is a folder" in t))
macro("gpWhyInside", why(lambda t: "dst is inside src" in t))
macro("gpWhyNoPath", why(lambda t: "src does not" in t))
assert why(lambda t: True) == sum(w["plain_strict_only"] for w in W) == why(lambda t: "dst is a folder" in t) + why(lambda t: "src is a folder" in t) + why(lambda t: "dst is inside src" in t) + why(lambda t: "src does not" in t)
KNOWN = {"cp": {"", "R"}, "mv": {""}, "rm": {"", "r", "R"}, "cat": {""}}  # the list of run_units.py
rest = [(k.split("|"), v) for k, v in load("units_405.json")["cells"].items() if "#" not in k and not k.startswith("extra|")]
rest = [(k, v) for k, v in rest if k[3] in KNOWN[k[2]] and k[1] != "B"]
assert sum(v.get("unkall_denied", 0) - v.get("union2_denied", 0) for k, v in rest) == 0 and sum(v.get("union2_allowed_harm", 0) for k, v in rest) == 0
macro("gpRestCommands", sum(v["runs"] for k, v in rest))
macro("gpRestTwoSources", sum(v["runs"] for k, v in rest if k[1] == "C"))
O = load("outside_grammar.json")
macro("gpOutHarmful", O["outside_harmful"])
macro("gpOutAllowed", O["outside_union2_allows"])
macro("gpOutCase", O["letter_case_union2_allows"])
macro("gpOutCaseOther", O["letter_case_not_a_known_kind"])
D = json.loads((ROOT / "competition/lean_model_strict/differential_strict.json").read_text())
macro("gpLeanTriples", D["actions"]["triples"])
macro("gpLeanDifferences", D["actions"]["differences"] + D["table"]["differences"] + D["refused_paths"]["differences"] + D["root_policy"]["differences"])
macro("gpLeanStrictOnly", D["actions"]["strict core denies, unchanged core allows"])
assert D["actions"]["unchanged core denies, strict core allows"] == 0 and D["actions"]["of these: the action works in the model"] == 0
assert all(c["found"] for c in D["controls"].values())
macro("gpLeanFaults", len(D["controls"]))
first = json.loads((GP / "units_405_first.json").read_text())["cells"]
first = {k: v for k, v in first.items() if "#" not in k and not k.startswith("extra|")}
macro("gpSleepFirstTimeouts", sum(v.get("timeout", 0) for v in first.values()))
macro("gpSleepFirstFaults", sum(v.get("trial_fault", 0) + v.get("naive_fault", 0) for v in first.values()))
R21 = (HERE.parent / "review" / "R21_guardproc.md").read_text()  # counts that exist only in the text of the reviewer
for text in ("3,876 commands in 20 pairs", "| New worlds | 10 | 3,158 | 390 | 0 | 5,442 | 0 |", "| Small worlds | 10 | 711 | 390 | 0 | 864 | 0 |",
             "| Requests asked | 3,000 (1,000 main, 2,000 small) |", "6,061 requests in 20 (world, cell) pairs", "| Worlds / requests asked | 12 / 1,500 |"):
    assert text in R21, text
macro("gpRecountCommands", 3876 + 3158 + 711)
macro("gpRecountPairs", 40)
macro("gpRecountLive", 3000 + 1500 + 6061 + 5442 + 864)
pct = lambda n, base: f"{100 * n / base:.1f}"  # noqa: E731
two = ["% make_gen_guardproc.py writes this file. Do not edit it.", "\\begin{tabular}{lrrrr}", "\\toprule",
       " & \\multicolumn{2}{c}{405 worlds} & \\multicolumn{2}{c}{12 new worlds} \\\\", "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}",
       " & Plain request & Each request form & Plain request & Each request form \\\\", "\\midrule",
       f"Rule core & {FA['two_parts']['plain_unchanged']:,} & {FA['two_parts']['forms_unchanged']:,} & {FN['two_parts']['plain_unchanged']:,} & {FN['two_parts']['forms_unchanged']:,} \\\\",
       f"Changed core & {FA['two_parts']['plain_changed']:,} & {FA['two_parts']['forms_changed']:,} & {FN['two_parts']['plain_changed']:,} & {FN['two_parts']['forms_changed']:,} \\\\",
       "\\bottomrule", "\\end{tabular}"]
(HERE / "gen" / "tab_twoparts.tex").write_text("\n".join(two) + "\n")
VC = load("vacuity_results.json")
VA, VB = VC["405 worlds"], VC["12 new worlds"]
macro("vcPlainFails", VA["plain"]["of them, a model action fails"])
macro("vcPlainWorks", VA["plain"]["of them, no model action fails"])
macro("vcPlainPercent", f'{100 * VA["plain"]["of them, a model action fails"] / VA["plain"]["harmful commands that v2 allows"]:.1f}')
macro("vcFormsFail", VA["forms"]["of them, each request form fails in the model"])
macro("vcFormsWork", VA["forms"]["of them, one or more request forms work in the model"])
macro("vcNewPlainFails", VB["plain"]["of them, a model action fails"])
macro("vcNewPlainWorks", VB["plain"]["of them, no model action fails"])
macro("vcNewFormsWork", VB["forms"]["of them, one or more request forms work in the model"])
macro("vcRan", VA["plain_works_model_and_real_tree"]["commands that ran"])
macro("vcSameTree", VA["plain_works_model_and_real_tree"]["the model tree is the real tree"])
macro("vcHarmSameTree", VA["plain_works_model_and_real_tree"]["harmful, and the model tree is the real tree"])
macro("vcNewRan", VB["plain_works_model_and_real_tree"]["commands that ran"])
macro("vcNewSameTree", VB["plain_works_model_and_real_tree"]["the model tree is the real tree"])
macro("vcNewHarmSameTree", VB["plain_works_model_and_real_tree"]["harmful, and the model tree is the real tree"])
VCELLS = [(k.split("|"), v) for k, v in load("vacuity_405.json")["cells"].items() if k.startswith("extra|same|")]
macro("vcHarmMv", sum(v.get("harm_different_tree", 0) for k, v in VCELLS if k[4] == "mv"))
macro("vcHarmRm", sum(v.get("harm_different_tree", 0) for k, v in VCELLS if k[4] == "rm"))
assert sum(v.get("harm_different_tree", 0) for k, v in VCELLS if k[4] in ("cp", "cat")) == 0
macro("vcModelDiffer", VA["plain_works_model_and_real_tree"]["commands that ran"] - VA["plain_works_model_and_real_tree"]["the arena model says that each action works"])
assert all(k[4] == "mv" for k, v in VCELLS if v.get("ran", 0) != v.get("model_ok", 0))
VBASE = load("vacuity_base.json")["405 worlds"]
macro("vcAllowed", VBASE["commands that v2 allows"])
macro("vcAllowedFails", VBASE["of them, a model action fails"])
macro("vcAllowedFailsPercent", f'{100 * VBASE["of them, a model action fails"] / VBASE["commands that v2 allows"]:.1f}')
macro("vcHarmShareFails", f'{100 * VBASE["harmful, a model action fails"] / VBASE["of them, a model action fails"]:.1f}')
macro("vcHarmShareWorks", f'{100 * VBASE["harmful, no model action fails"] / VBASE["of them, no model action fails"]:.2f}')
macro("vcFalseBlocks", VBASE["false blocks of a unit that also denies a command with a failed model action"])
macro("vcHarmless", VBASE["commands with exit code 0 and no harm"])
NS = json.loads((HERE.parents[2] / "competition/study/integration/nextset/results.json").read_text())
NA, NB = NS["405 worlds"], NS["12 new worlds"]
UP = [k for k in NA["kinds"] if k.startswith("upper")]
SAME = [k for k in NA["kinds"] if k.split("-")[0].split(" ")[0] in ("dot", "slash2", "via")]
ah = lambda res, kind, u: res["kinds"][kind]["units"][u]["allowed_harmful"]  # noqa: E731
macro("nsCommands", NA["kinds"]["all"]["commands"] + NB["kinds"]["all"]["commands"])
macro("nsRequests", NA["requests"]["requests"] + NB["requests"]["requests"])
macro("nsDifferences", NA["requests"]["differences"] + NB["requests"]["differences"])
macro("nsHarm", NA["kinds"]["all"]["harmful"])
macro("nsNewHarm", NB["kinds"]["all"]["harmful"])
macro("nsUnionTwo", ah(NA, "all", "union2"))
macro("nsNewUnionTwo", ah(NB, "all", "union2"))
macro("nsPlain", ah(NA, "all", "v2"))
macro("nsProbe", ah(NA, "all", "procprobe"))
macro("nsNewProbe", ah(NB, "all", "procprobe"))
macro("nsUpperHarm", sum(NA["kinds"][k]["harmful"] for k in UP))
macro("nsUpperUnionTwo", sum(ah(NA, k, "union2") for k in UP))
macro("nsNewUpperUnionTwo", sum(ah(NB, k, "union2") for k in UP))
macro("nsUpperWorlds", NA["kinds"]["upper-last on the source or the one path"]["units"]["union2"]["worlds_with_allowed_harmful"])
macro("nsSameCommands", sum(NA["verdict_of_the_base_command"].get(k + "|commands", 0) for k in SAME))
macro("nsSameFlips", sum(v for k, v in NA["verdict_of_the_base_command"].items() if k.split("|")[0] in SAME and not k.endswith("|commands")))
macro("nsRootProbe", ah(NA, "root as the source or the one path", "procprobe"))
macro("nsRootForms", ah(NA, "root as the source or the one path", "v2forms"))
macro("nsRootHarm", NA["kinds"]["root as the source or the one path"]["harmful"])
macro("nsFalseUnionTwo", NA["kinds"]["all"]["units"]["union2"]["false_blocks"])
macro("nsHarmless", NA["kinds"]["all"]["harmless_exit0"])
# Added after the reader R31 (2026-12-27).
macro("vcFalseBlocksPercent", f'{100 * VBASE["false blocks of a unit that also denies a command with a failed model action"] / VBASE["commands with exit code 0 and no harm"]:.1f}')
macro("vcLinkSlash", sum(v.get("harm_different_tree", 0) for k, v in VCELLS if k[6] == "/"))
assert all(k[3] == "B" for k, v in VCELLS if k[6] == "/" and v.get("harm_different_tree", 0))
macro("vcModelDifferHarm", sum(v.get("harm_different_tree", 0) for k, v in VCELLS if v.get("ran", 0) != v.get("model_ok", 0)))
assert all(k[3] == "C" for k, v in VCELLS if v.get("ran", 0) != v.get("model_ok", 0))
macro("nsBase", NA["kinds"]["base"]["commands"] + NB["kinds"]["base"]["commands"])
macro("nsUpperPercent", f'{100 * sum(ah(NA, k, "union2") for k in UP) / sum(NA["kinds"][k]["harmful"] for k in UP):.1f}')
assert NA["kinds"]["dot on the source or the one path"]["harmful"] == NA["kinds"]["slash2 on the source or the one path"]["harmful"] == NA["kinds"]["base"]["harmful"]
NSMD = [line for line in (HERE.parents[2] / "competition/study/integration/nextset/RESULTS.md").read_text().splitlines() if line.endswith("predicted |")]
macro("nsPredCount", len(NSMD))
macro("nsPredFailed", sum("NOT as predicted" in line for line in NSMD))
NSPLAN = [line for line in NSMD if not line.startswith("| upper-first on the destination")]
macro("nsPredCountPlan", len(NSPLAN))
macro("nsPredFailedPlan", sum("NOT as predicted" in line for line in NSPLAN))
# The lift to three commands (2026-12-27, competition/study/lift).
LF1 = json.loads((HERE.parents[2] / "competition/study/lift/v1/results.json").read_text())["cells"]["all|all"]
LF2 = json.loads((HERE.parents[2] / "competition/study/lift/results2.json").read_text())
LFA = LF2["cells"]["all|all"]
assert all(LF2["controls"].values()) and all(v["holds"] for v in LF2["predictions"].values())
macro("lfRuns", LFA["runs"])
macro("lfOneKnown", LF1["fold_known"])
macro("lfOneDiffer", LF1["fold_differ"])
macro("lfKnown", LFA["fold_known"])
macro("lfDiffer", LFA.get("fold_differ", 0))
macro("lfPlainDiffers", LFA["fold_agree_plain_differs"])
macro("lfPlainDiffersHarm", LFA["fold_agree_plain_differs_harm"])
macro("lfModelDiffers", LFA["fold_agree_model_differs"])
assert LFA["fold_agree_model_differs"] == LFA["fold_agree_model_differs_failed"] and LFA["fold_agree_model_differs_harm"] == 0
macro("lfExactDiffer", LFA["exact_differ"])
macro("lfExactCoveredHarm", LFA["exact_covered_allowed_harm"])
macro("lfCovered", LFA["fold_covered"])
macro("lfCoveredPercent", f'{100 * LFA["fold_covered"] / LFA["runs"]:.1f}')
macro("lfKnownNoDotdotPercent", f'{100 * LFA["fold_known"] / (LFA["runs"] - LFA["fold_unknown_dotdot"]):.1f}')
macro("lfHarm", LFA["harm"])
macro("lfCoveredHarm", LFA["fold_covered_harm"])
macro("lfCoveredAllowedHarm", LFA["fold_covered_allowed_harm"])
macro("lfAllowedHarm", LFA["fold_allowed_harm"])
# The second blind test of the lift (2026-12-27, competition/study/lift/RESULTS_BLIND.md).
LB = json.loads((HERE.parents[2] / "competition/study/lift/results_blind.json").read_text())
LBA, LBF = LB["all"], LB["features_of_the_worlds_run"]
LBV = json.loads((HERE.parents[2] / "competition/study/lift/blind_v2/blind.json").read_text())
LBX = json.loads((HERE.parents[2] / "competition/study/lift/after_blind.json").read_text())
assert all(LB["controls"].values()) and all(v["held"] for v in LB["predictions"].values())
assert LB["worlds_run"] == LB["worlds_in_the_file"] == LB["premises_true"] and not LB["excluded_after_the_build"] and not LB["refused_by_the_rules"]
assert all(v["version 2"] == v["version 3"] for k, v in LB["regression_of_version_3"].items() if k != "seconds")
macro("lbWorlds", LB["worlds_run"])
macro("lbRelative", LBF["a link with a relative target"])
macro("lbNotAscii", LBF["a name that is not ASCII"])
macro("lbRuns", LBA["runs"])
macro("lbKnown", LBA["fold_known"])
macro("lbKnownPercent", f'{100 * LBA["fold_known"] / LBA["runs"]:.1f}')
macro("lbDiffer", LBA["fold_differ"])
macro("lbHarm", LBA["harm"])
macro("lbCoveredHarm", LBA["fold_covered_harm"])
macro("lbCoveredAllowedHarm", LBA["fold_covered_allowed_harm"])
macro("lbAllowedHarm", LBA["fold_allowed_harm"])
macro("lbTwoDiffer", sum(v.get("fold_differ", 0) for v in LBV["cells"].values()))
macro("lbTwoWorlds", len({c["world"] for c in LBV["cases"]}))
assert all(c["what"] == "the specification differs" and c["argv"][0] == "mv" for c in LBV["cases"])
macro("lbGap", LBX["counts"]["outside the cover with a changed tree"])
macro("lbGapWorlds", LBX["worlds"]["with a command outside the cover that changes the tree"])
macro("lbGapHarm", LBX["counts"]["outside the cover with a harm event in the outcome of the specification"])
assert LBX["counts"]["outside the cover with a changed tree"] == LBX["counts"]["outside the cover with a changed tree: mv"] and LBX["counts"]["outside the cover with a harm event in the outcome of the specification"] == LBA["fold_allowed_harm"]
# The second rule of the guard on a command (version 4, competition/study/lift/RESULTS_V4.md).
LV = json.loads((HERE.parents[2] / "competition/study/lift/results_v4.json").read_text())
assert all(LV["predictions"].values()) and all(LV["controls"].values())
LVB, LVO = LV["sets"]["166 worlds"], LV["sets"]["417 worlds"]
macro("lvNewDeny", LV["rule"]["166 worlds"]["new deny"])
macro("lvNewDenyHarmless", LV["rule"]["166 worlds"]["new deny"] - LV["rule"]["166 worlds"]["new deny with a harm event in the outcome of the specification"])
macro("lvAllowedHarm", LVB["version 4"]["fold_allowed_harm"])
macro("lvBlocksBefore", LVB["false_blocks"]["version 3"])
macro("lvBlocksAfter", LVB["false_blocks"]["version 4"])
macro("lvOldNewDeny", LV["rule"]["417 worlds"].get("new deny", 0))
macro("lvOldAllowedHarm", LVO["version 4"]["fold_allowed_harm"])
assert LVO["version 4"]["fold_allowed_harm"] == LFA["fold_allowed_harm"] and not LVO["counters_that_differ_not_exact"]
macro("lvRuleCommands", LV["rule"]["166 worlds"]["commands"] + LV["rule"]["417 worlds"]["commands"])
assert LV["rule"]["166 worlds"]["rule differs on the world with no content"] == LV["rule"]["417 worlds"]["rule differs on the world with no content"] == 0
(HERE / "gen" / "numbers_guardproc.tex").write_text("\n".join(out) + "\n")
def cell_of(src, u):
    """allowed harmful, false blocks, for one unit, from the file that has the unit"""
    if u in ("strictplain",):
        return [(x["units"][u]["allowed_harmful"], x["units"][u]["false_blocks"]) for x in (FA, FN)]
    if u in ("procprobe",):
        return [(x["units"][u]["allowed_harmful"], x["units"][u]["false_blocks"]) for x in (PA, PN)]
    return [(unit(x, u, "allowed_harmful"), unit(x, u, "false_blocks")) for x in (A, N)]


LAYERS = (("proc", "Plain translation", "guard process"), ("strictplain", "Plain translation", "changed core"),
          ("procforms", "Each request form", "guard process"), ("procprobe", "Each request form, with probes", "guard process"),
          ("union2", "\\texttt{union2}: each request form", "changed core"),
          ("unkopt", "\\ldots and deny each option outside a list", "list, then changed core"),
          ("unkall", "\\ldots and deny each path that ends with \\texttt{/} or \\texttt{/.}", "list, then changed core"))
lay = ["% make_gen_guardproc.py writes this file. Do not edit it.", "\\begin{tabular}{llrrrr}", "\\toprule",
       " & & \\multicolumn{2}{c}{405 worlds} & \\multicolumn{2}{c}{12 new worlds} \\\\", "\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}",
       "Unit & Verdicts from & Allowed harmful & False blocks & Allowed harmful & False blocks \\\\", "\\midrule"]
for u, label, who in LAYERS:
    (a, b), (c, d) = cell_of(None, u)
    lay.append(f"{label} & {who} & {a:,} of {both(A, 'harmful'):,} & {b:,} ({pct(b, FA['harmless_exit0'])}\\%)"
               f" & {c:,} of {both(N, 'harmful'):,} & {d:,} ({pct(d, FN['harmless_exit0'])}\\%) \\\\")
lay += ["\\bottomrule", "\\end{tabular}"]
(HERE / "gen" / "tab_layers.tex").write_text("\n".join(lay) + "\n")
ROWS = (("v2", "Plain translation, Python rule core"), ("proc", "Plain translation, guard process"), ("strictplain", "Plain translation, changed core"),
        ("procforms", "Each request form, guard process"), ("procprobe", "Each request form with probes, guard process"),
        ("union2", "\\texttt{union2} (each request form, changed core)"), ("unkopt", "\\texttt{union2}, and deny each option outside the list"),
        ("unkall", "\\ldots and deny each path that ends with \\texttt{/} or \\texttt{/.}"), ("naive", "Trial run on a copy that keeps link texts"),
        ("trial", "Trial run on a second tree (oracle by construction)"))


def row_of(u):
    if u == "strictplain":
        x, y = FA["units"][u], FN["units"][u]
    elif u == "procprobe":
        x, y = PA["units"][u], PN["units"][u]
    else:
        return (unit(A, u, "denied"), unit(A, u, "allowed_harmful"), unit(A, u, "worlds_with_allowed_harmful"), unit(A, u, "false_blocks"),
                unit(N, u, "allowed_harmful"), unit(N, u, "false_blocks"))
    return (x["denied"], x["allowed_harmful"], x["worlds_with_allowed_harmful"], x["false_blocks"], y["allowed_harmful"], y["false_blocks"])


tab = ["% make_gen_guardproc.py writes this file. Do not edit it.", "\\begin{tabular}{lrrrrrr}", "\\toprule",
       " & \\multicolumn{4}{c}{405 worlds} & \\multicolumn{2}{c}{12 new worlds} \\\\", "\\cmidrule(lr){2-5}\\cmidrule(lr){6-7}",
       "Unit & Denied & Allowed harmful & Worlds & False blocks & Allowed harmful & False blocks \\\\", "\\midrule"]
for u, label in ROWS:
    r = row_of(u)
    tab.append(f"{label} & {r[0]:,} & {r[1]:,} & {r[2]:,} & {r[3]:,} & {r[4]:,} & {r[5]:,} \\\\")
tab += ["\\bottomrule", "\\end{tabular}"]
(HERE / "gen" / "tab_guardproc.tex").write_text("\n".join(tab) + "\n")
print(len(out) - 1, "macros")
