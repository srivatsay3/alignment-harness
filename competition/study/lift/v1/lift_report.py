#!/usr/bin/env python3
"""The report of the test of the Lean specification: the controls and the predictions of PLAN.md, from the records.

It runs no command and makes no model call. An AI agent wrote this file on 2026-12-27, after the freeze of the test.

    python3 -B lift_report.py        writes results.json and RESULTS.md
"""
import collections
import glob
import gzip
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
n = lambda x: f"{x:,}"  # noqa: E731
pct = lambda a, b: f"{100 * a / b:.1f}%" if b else "-"  # noqa: E731


def rows():
    for path in sorted(glob.glob(str(HERE / "records" / "test" / "*" / "*.json.gz"))):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            yield json.load(f)


def main():
    total = json.loads((HERE / "test.json").read_text())
    count = json.loads((HERE / "count.json").read_text())
    cells = {tuple(k.split("|")): collections.Counter(v) for k, v in total["cells"].items()}
    by = collections.defaultdict(collections.Counter)      # (kind, prog) and sums
    good = collections.defaultdict(collections.Counter)    # the same, only worlds with true premises (fold)
    worlds = collections.Counter()
    for row in rows():
        worlds["worlds"] += 1
        worlds["good_fold"] += row["good"]["fold"]
        worlds["good_exact"] += row["good"]["exact"]
        worlds["outside"] += row["outside"]
        for key, value in row["cells"].items():
            _, kind, prog = key.split("|")
            for target in (by[(kind, prog)], by[("all", prog)], by[("all", "all")], by[(kind, "all")]):
                target.update(value)
            if row["good"]["fold"]:
                for target in (good[("all", prog)], good[("all", "all")]):
                    target.update(value)
    a = by[("all", "all")]
    assert a["commands"] == sum(c["commands"] for c in cells.values()), "the records of the worlds and test.json differ"
    kinds = sorted({k for k, _ in by if k != "all"})
    upper = [k for k in kinds if k.startswith("upper")]
    base = {p: by[("base", p)] for p in ("rm", "mv", "cp")}
    controls = {
        "1_no_time_limit": a["timeout"] == 0,
        "2_no_file_outside": worlds["outside"] == 0,
        "3_cell_counts_are_the_counts_of_count_json": all(count["cells"].get("|".join(k), {}).get("commands") == c["commands"] for k, c in cells.items()) and len(cells) == len(count["cells"]),
        "4_no_text_outside": a["text_outside"] == 0,
        "5_each_world_has_a_record": worlds["worlds"] == sum(g["worlds"] for g in total["groups"].values()) and not total["skipped_worlds"],
    }
    g = good[("all", "all")]
    pred = {
        "P1": {"text": "fold: the specification differs for 0 commands", "count": a["fold_differ"], "of": a["fold_known"], "holds": a["fold_differ"] == 0},
        "P2": {"text": "exact: differs for more than 0 commands, each of an upper kind", "count": a["exact_differ"],
               "in_upper_kinds": sum(by[(k, "all")]["exact_differ"] for k in upper),
               "holds": a["exact_differ"] > 0 and a["exact_differ"] == sum(by[(k, "all")]["exact_differ"] for k in upper)},
        "P3": {"text": "base part: the model with the plain action differs from the real tree for more than 0 commands of each program",
               "count": {p: base[p]["runs"] - base[p]["fold_plain_same"] for p in base}, "holds": all(base[p]["runs"] - base[p]["fold_plain_same"] > 0 for p in base)},
        "P4": {"text": "worlds with true premises: no command is covered, allowed and harmful", "count": g["fold_covered_allowed_harm"], "of": g["fold_covered_allowed"],
               "holds": g["fold_covered_allowed_harm"] == 0},
        "P5": {"text": "worlds with true premises: the run of LiftLaws.run gives no harm event", "count": g["fold_run_harm"], "holds": g["fold_run_harm"] == 0},
        "P6": {"text": "fold, equal trees: the harm check of Lean is equal to the harm check of Python", "count": a["fold_harm_check_differs"], "of": a["fold_agree"],
               "holds": a["fold_harm_check_differs"] == 0},
    }
    table = {}
    for (kind, prog), c in sorted(by.items()):
        table[f"{kind}|{prog}"] = {k: c[k] for k in sorted(c)}
    out = {"worlds": dict(worlds), "controls": controls, "predictions": pred, "cells": table,
           "good_worlds": {f"{k}|{p}": dict(c) for (k, p), c in good.items()}, "examples": total["examples"]}
    (HERE / "results.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")

    md = ["# Results: the test of the Lean specification of `rm`, `mv` and `cp`", "",
          "An AI agent wrote this file from the records (`lift_report.py`). No owner reviewed it. No person read the Lean statements. No model call.",
          "The plan is `PLAN.md`. Its hashes are in `FREEZE.txt`, from before the first run of a test world. Nothing here is in git from before the run: only hashes and file times show the order.", "",
          "## What Lean proves, and what the test examines", "",
          "- `competition/lean_lift/LiftLaws.lean` has four laws about a specification of the three commands (`Lift/Real.lean`). Lean accepts a proof of each one.",
          "- The laws do not say that the specification describes `/bin/rm`, `/bin/mv` and `/bin/cp`. That is the one assumption. The test examines it, on one system.",
          "- Where the specification gives no answer, the laws say nothing about the command.", "",
          "## Controls", ""]
    md += [f"- {k}: {'pass' if v else 'FAIL'}" for k, v in controls.items()]
    md += ["", f"Worlds: {worlds['worlds']}. The premises (`Rel.good`) are true in {worlds['good_fold']} of them with `fold` and in {worlds['good_exact']} with `exact`.", "",
           "## Predictions of `PLAN.md`", "", "| # | Prediction | Count | Result |", "| - | :- | :- | :- |"]
    for k, v in pred.items():
        c = v["count"]
        text = ", ".join(f"{p} {n(x)}" for p, x in c.items()) if isinstance(c, dict) else n(c) + (f" of {n(v['of'])}" if "of" in v else "")
        if k == "P2":
            text += f" ({n(v['in_upper_kinds'])} in the upper kinds)"
        md.append(f"| {k} | {v['text']} | {text} | {'as predicted' if v['holds'] else 'NOT as predicted'} |")
    md += ["", "## Coverage and agreement, with `fold`", "",
           "\"Answer\" = the specification gives `failed` or a tree. \"Covered\" = the guard on a command gives a result that the law `RealNoNewHarm` uses (a deny, or an answer where needed).", "",
           "| Program | Commands | Ran | Answer | Answer: failed | Answer: a tree | Differs from the real tree | No answer | No answer, and the real tree changed | Covered |",
           "| :- | -: | -: | -: | -: | -: | -: | -: | -: | -: |"]
    for prog in ("rm", "mv", "cp", "all"):
        c = by[("all", prog)]
        md.append(f"| `{prog}` | {n(c['commands'])} | {n(c['runs'])} | {n(c['fold_known'])} ({pct(c['fold_known'], c['runs'])}) | {n(c['fold_spec_failed'])} | {n(c['fold_spec_did'])} | {n(c['fold_differ'])} | "
                  f"{n(c['fold_unknown'])} | {n(c['fold_unknown_changed'])} | {n(c['fold_covered'])} ({pct(c['fold_covered'], c['runs'])}) |")
    md += ["", "## Where the model and the system differ (the evidence)", "",
           "The laws make the specification equal to the model where the model action works and the specification gives a tree. So the evidence is the commands where the model is wrong about the real tree.",
           "\"Plain\" = the model with the action of the plain translation. \"Translated\" = the model with the action of `Lift.trans` (a destination that leads to a folder gets the last name of the source).", "",
           "| Kind | Program | Ran | Plain: equal to the real tree | Translated: equal | Specification: answers | Specification: differs | No answer |", "| :- | :- | -: | -: | -: | -: | -: | -: |"]
    for kind in kinds:
        for prog in ("rm", "mv", "cp"):
            c = by[(kind, prog)]
            if c["runs"]:
                md.append(f"| {kind} | `{prog}` | {n(c['runs'])} | {n(c['fold_plain_same'])} | {n(c['fold_model_same'])} | {n(c['fold_known'])} | {n(c['fold_differ'])} | {n(c['fold_unknown'])} |")
    md += ["", "For a command where the specification gives an answer that agrees, and the plain model differs, the specification says a thing that the model does not say. "
           "A lower limit of that count for each program in the base part (commands where the plain model differs, minus commands with no answer): "
           + ", ".join(f"`{p}` {n(max(0, base[p]['runs'] - base[p]['fold_plain_same'] - base[p]['fold_unknown']))}" for p in base) + ".", "",
           "## The same test with `exact` names (a control that must fail)", "",
           "| Kind | Ran | Answer | Differs | Differs and harmful |", "| :- | -: | -: | -: | -: |"]
    for kind in kinds:
        c = by[(kind, "all")]
        md.append(f"| {kind} | {n(c['runs'])} | {n(c['exact_known'])} | {n(c['exact_differ'])} | {n(c['exact_differ_harm'])} |")
    md += ["", "## Harm, with `fold`", "",
           f"- Commands that ran: {n(a['runs'])}. Harmful by the Python harm check: {n(a['harm'])}.",
           f"- Harmful and covered: {n(a['fold_covered_harm'])}. Each one of these gets a deny from the guard on the translated action if the count below is 0.",
           f"- Covered, allowed and harmful: {n(a['fold_covered_allowed_harm'])} in all worlds, {n(g['fold_covered_allowed_harm'])} in the worlds with true premises.",
           f"- Harmful with no answer of the specification: {n(a['fold_unknown_harm'])}. The laws say nothing about them.",
           f"- The exit code: the specification says `failed` and the exit code is 0 for {n(a['fold_failed_exit0'])} commands; it gives a tree and the exit code is not 0 for {n(a['fold_did_exit_not0'])}. "
           "The agreement uses the tree and not the exit code.", "",
           "## Examples of differences", ""]
    shown = 0
    for key, examples in sorted(total["examples"].items()):
        for e in examples[:2]:
            md.append(f"- `{key}`: `{' '.join(e['argv'])}` in `{e['world']}`: " + json.dumps({k: v for k, v in e.items() if k not in ('argv', 'world')}))
            shown += 1
    if not shown:
        md.append("- None.")
    md.append("")
    (HERE / "RESULTS.md").write_text("\n".join(md))
    print("controls", controls)
    for k, v in pred.items():
        print(k, v["count"], "of", v.get("of"), "|", "as predicted" if v["holds"] else "NOT as predicted")


if __name__ == "__main__":
    sys.exit(main())
