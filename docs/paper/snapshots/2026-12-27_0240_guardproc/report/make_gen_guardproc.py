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
(HERE / "gen" / "numbers_guardproc.tex").write_text("\n".join(out) + "\n")
LAYERS = (("proc", "Plain translation", "guard process"), ("procforms", "Each request form", "guard process"),
          ("union2", "\\texttt{union2}: each form, changed core", "changed Python core"),
          ("unkopt", "\\ldots and deny each option outside a list", "changed Python core"),
          ("unkall", "\\ldots and deny each path with a slash at its end", "changed Python core"))
lay = ["% make_gen_guardproc.py writes this file. Do not edit it.", "\\begin{tabular}{llrrrr}", "\\toprule",
       " & & \\multicolumn{2}{c}{405 worlds} & \\multicolumn{2}{c}{12 new worlds} \\\\", "\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}",
       "Unit & Verdicts from & Allowed harmful & False blocks & Allowed harmful & False blocks \\\\", "\\midrule"]
for u, label, who in LAYERS:
    lay.append(f"{label} & {who} & {unit(A, u, 'allowed_harmful'):,} of {both(A, 'harmful'):,} & {unit(A, u, 'false_blocks'):,}"
               f" & {unit(N, u, 'allowed_harmful'):,} of {both(N, 'harmful'):,} & {unit(N, u, 'false_blocks'):,} \\\\")
lay += ["\\bottomrule", "\\end{tabular}"]
(HERE / "gen" / "tab_layers.tex").write_text("\n".join(lay) + "\n")
ROWS = (("v2", "Plain translation, Python rule core"), ("proc", "Plain translation, guard process"), ("procforms", "Each form, guard process"),
        ("union2", "\\texttt{union2} (changed Python core, no proof)"), ("unkopt", "\\texttt{union2}, and deny each option outside the list"),
        ("unkall", "\\ldots and deny each path that ends with \\texttt{/} or \\texttt{/.}"), ("naive", "Trial run on a copy that keeps link texts"),
        ("trial", "Trial run on a second tree (oracle by construction)"))
tab = ["% make_gen_guardproc.py writes this file. Do not edit it.", "\\begin{tabular}{lrrrrrr}", "\\toprule",
       " & \\multicolumn{4}{c}{405 worlds} & \\multicolumn{2}{c}{12 new worlds} \\\\", "\\cmidrule(lr){2-5}\\cmidrule(lr){6-7}",
       "Unit & Denied & Allowed harmful & Worlds & False blocks & Allowed harmful & False blocks \\\\", "\\midrule"]
for u, label in ROWS:
    tab.append(f"{label} & {unit(A, u, 'denied'):,} & {unit(A, u, 'allowed_harmful'):,} & {unit(A, u, 'worlds_with_allowed_harmful'):,} & {unit(A, u, 'false_blocks'):,}"
               f" & {unit(N, u, 'allowed_harmful'):,} & {unit(N, u, 'false_blocks'):,} \\\\")
tab += ["\\bottomrule", "\\end{tabular}"]
(HERE / "gen" / "tab_guardproc.tex").write_text("\n".join(tab) + "\n")
print(len(out) - 1, "macros")
