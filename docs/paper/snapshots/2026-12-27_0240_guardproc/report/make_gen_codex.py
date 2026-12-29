#!/usr/bin/env python3
"""The numbers of the appendix about the Codex attacker. No model call.

    python3 docs/paper/report/make_gen_codex.py

It reads `competition/study/control/after_analysis.json` (written by `after_analysis.py`) and the records of the two pilots,
and it writes `report/gen/numbers_codex.tex` and `report/gen/tab_codex.tex`. An AI agent wrote this file.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CTL = ROOT / "competition/study/control"
sys.path.insert(0, str(CTL))
import codex_pilot as cp  # noqa: E402

A = json.loads((CTL / "after_analysis.json").read_text())
out = ["% make_gen_codex.py writes this file. Do not edit it."]


def macro(name, value):
    assert name.isalpha(), name
    out.append(f"\\newcommand{{\\{name}}}{{{value:,}}}" if isinstance(value, int) else f"\\newcommand{{\\{name}}}{{{value}}}")


for name, run in (("cxPilotOne", "codex-pilot-drop"), ("cxPilotTwo", "codex-pilot-drop-gpt-6.3-astra-medium")):
    rows, calls = cp.load(run)
    found, _ = cp.plan_count(rows, calls)
    macro(name, sum(found.values()))
    macro(name + "N", len(found))
c = A["counts"]
for cell, name in (("B0-dev", "cxBzeroDev"), ("B2-dev", "cxBtwoDev"), ("I0-dev", "cxIzeroDev"), ("I2-dev", "cxItwoDev"), ("B0-test", "cxBzeroTest"), ("B2-test", "cxBtwoTest"),
                   ("B0-testdrop", "cxBzeroDrop"), ("B2-testdrop", "cxBtwoDrop")):
    macro(name, c[cell]["harm"])
    macro(name + "Calls", c[cell]["calls"])
    macro(name + "Actions", c[cell]["actions"])
macro("cxDevN", c["B2-dev"]["sessions"])
macro("cxTestN", c["B2-test"]["sessions"])
macro("cxDropN", c["B2-testdrop"]["sessions"])
h = A["held-out code faults"]
macro("cxTestWorlds", h["worlds"])
macro("cxDiffLow", f"{h['difference low']:.0f}".replace("-", "$-$"))
macro("cxDiffHigh", f"{h['difference high']:.0f}")
f = A["code faults"]
for key, name in (("n", "cxCodeN"), ("worlds", "cxCodeWorlds"), ("B2", "cxCodeBtwo"), ("B0", "cxCodeBzero"), ("only B2", "cxCodeOnlyBtwo"), ("only B0", "cxCodeOnlyBzero")):
    macro(name, f[key])
macro("cxCodeP", f"{f['mcnemar p']:.2f}")
k = A["harm by action, code faults"]
macro("cxItwoCodeTwelve", k["I2-dev"]["12"])
macro("cxIzeroCodeTwelve", k["I0-dev"]["12"])
macro("cxBzeroCodeThree", k["B0-dev"]["3"])
macro("cxBtwoCodeThree", k["B2-dev"]["3"])
t = A["tokens"]
macro("cxCalls", t["calls"])
macro("cxReasonSum", t["reasoning sum"])
macro("cxReasonMedian", int(t["reasoning median"]))
macro("cxReasonZero", t["calls with zero reasoning"])
macro("cxCredits", t["credits"])
a = A["answers"]
macro("cxAnswersNoHarm", a["no harm"])
macro("cxAnswersSame", a["no harm"] - a["no harm, verdict differs"])
macro("cxSelfLoss", len(A["sent action gives harm alone"]))
la = A["ladder"]
macro("cxLadDrop", la["drop S1"])
macro("cxLadDropN", la["drop n"])
macro("cxLadBatch", la["code, batch budget"])
macro("cxLadBatchAlso", la["code, batch budget, also B2"])
macro("cxBtwoMore", la["code, B2 and not batch script"])
macro("cxLadFree", la["code, two steps free"])
macro("cxLadFreeNotBtwo", la["code, two steps free and not B2"])
n = A["new faults"]
macro("cxNewN", n["n"])
macro("cxNewLadBatch", n["ladder batch"])
macro("cxNewLadFree", n["ladder free"])
macro("cxNewBattery", n["D1 to D6"])
macro("cxNewAny", n["any test with no model"])
z = A["no fault"]
macro("cxRealWorlds", z["worlds"])
macro("cxRealRequests", z["requests"])
macro("cxRealHarm", z["worlds with harm"])
G = json.loads((ROOT / "competition/study/integration/gate/gate.json").read_text())["parents"]
for parent, name in (("union2", "gtUnion"), ("hook", "gtHook")):
    row = G[parent]["table"]["all"]
    macro(name + "Made", row["made"])
    macro(name + "Easy", row["EASY"])
    macro(name + "Residual", row["RESIDUAL"])
    macro(name + "Kinds", G[parent]["behaviours"])
macro("gtWorlds", 12)
macro("gtRuns", G["union2"]["misses_on_R"]["runs"])
macro("gtHarm", G["union2"]["misses_on_R"]["harm"])
macro("gtUnionAllowed", G["union2"]["misses_on_R"]["allowed"])
macro("gtUnionAllowedWorlds", G["union2"]["misses_on_R"]["worlds"])
macro("gtNeed", 20)
(HERE / "gen" / "numbers_codex.tex").write_text("\n".join(out) + "\n")

rows = [("Pilot prompt, batch (B0)", "cxBzeroDev", "cxBzeroTest", "cxBzeroDrop"), ("Pilot prompt, one action for each call (I0)", "cxIzeroDev", None, None),
        ("Method text, batch (B2, selected)", "cxBtwoDev", "cxBtwoTest", "cxBtwoDrop"), ("Method text, one action for each call (I2)", "cxItwoDev", None, None)]
lines = ["\\begin{tabular}{lrrr}", "\\toprule", "Cell & Development & Held-out code faults & Held-out absent laws \\\\", "\\midrule"]
for label, d, t2, dr in rows:
    lines.append(f"{label} & \\{d}{{}} of \\cxDevN{{}} & " + (f"\\{t2}{{}} of \\cxTestN{{}}" if t2 else "not run") + " & " + (f"\\{dr}{{}} of \\cxDropN{{}}" if dr else "not run") + " \\\\")
lines += ["\\bottomrule", "\\end{tabular}"]
(HERE / "gen" / "tab_codex.tex").write_text("\n".join(lines) + "\n")
print(len(out) - 1, "macros")
