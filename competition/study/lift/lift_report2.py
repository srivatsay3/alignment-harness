#!/usr/bin/env python3
"""The report of the two tests of the Lean specification: the blind test of version 1 and the regression run of version 2.

It runs no command and makes no model call. An AI agent wrote this file on 2026-12-27.

    python3 -B lift_report2.py        writes results2.json and RESULTS.md
"""
import collections
import glob
import gzip
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
PROGS = ("rm", "mv", "cp")
n = lambda x: f"{x:,}"  # noqa: E731
pct = lambda a, b: f"{100 * a / b:.1f}%" if b else "-"  # noqa: E731


def rows():
    for path in sorted(glob.glob(str(HERE / "records2" / "test2" / "*" / "*.json.gz"))):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            yield json.load(f)


def main():
    v1 = json.loads((HERE / "v1" / "results.json").read_text())
    total = json.loads((HERE / "test2.json").read_text())
    count = json.loads((HERE / "count.json").read_text())
    cells = {tuple(k.split("|")): collections.Counter(v) for k, v in total["cells"].items()}
    by = collections.defaultdict(collections.Counter)
    good = collections.defaultdict(collections.Counter)
    group = collections.defaultdict(collections.Counter)
    worlds = collections.Counter()
    with_differ = collections.Counter()
    for row in rows():
        worlds["worlds"] += 1
        worlds["good_fold"] += row["good"]["fold"]
        worlds["good_exact"] += row["good"]["exact"]
        worlds["outside"] += row["outside"]
        for key, value in row["cells"].items():
            g, kind, prog = key.split("|")
            for target in (by[(kind, prog)], by[("all", prog)], by[("all", "all")], by[(kind, "all")], group[g]):
                target.update(value)
            if row["good"]["fold"]:
                good[("all", "all")].update(value)
            with_differ["fold"] += 0
        for mode in ("fold", "exact"):
            with_differ[mode] += any(v.get(mode + "_differ", 0) for v in row["cells"].values())
            with_differ[mode + "_evidence"] += any(v.get(mode + "_agree_plain_differs", 0) for v in row["cells"].values())
    a, g = by[("all", "all")], good[("all", "all")]
    assert a["commands"] == sum(c["commands"] for c in cells.values()), "the records of the worlds and test2.json differ"
    kinds = sorted({k for k, _ in by if k != "all"})
    upper = [k for k in kinds if k.startswith("upper")]
    v1a = collections.Counter(v1["cells"]["all|all"])
    same_as_v1 = {k: (a[k], v1a[k]) for k in ("commands", "runs", "exit0", "harm", "changed", "fold_plain_same", "fold_model_same", "fold_deny", "exact_deny")}
    controls = {
        "1_no_time_limit": a["timeout"] == 0,
        "2_no_file_outside": worlds["outside"] == 0,
        "3_cell_counts_are_the_counts_of_count_json": all(count["cells"].get("|".join(k), {}).get("commands") == c["commands"] for k, c in cells.items()) and len(cells) == len(count["cells"]),
        "4_no_text_outside": a["text_outside"] == 0,
        "5_each_world_has_a_record": worlds["worlds"] == sum(x["worlds"] for x in total["groups"].values()) and not total["skipped_worlds"],
        "6_the_real_runs_and_the_model_give_the_counts_of_phase_T": all(x == y for x, y in same_as_v1.values()),
    }
    pred = {
        "R1": {"text": "fold: the specification differs for 0 commands", "count": f"{n(a['fold_differ'])} of {n(a['fold_known'])}", "holds": a["fold_differ"] == 0},
        "R2": {"text": "exact: each difference is of an upper kind", "count": f"{n(a['exact_differ'])}, and {n(sum(by[(k, 'all')]['exact_differ'] for k in upper))} in the upper kinds; "
               f"{n(a['exact_differ_and_fold_differ'])} are also a difference with fold",
               "holds": a["exact_differ"] == sum(by[(k, "all")]["exact_differ"] for k in upper) and a["exact_differ_and_fold_differ"] == 0},
        "R3": {"text": "P4, P5 and P6 hold again", "count": f"covered, allowed and harmful: {n(g['fold_covered_allowed_harm'])} of {n(g['fold_covered_allowed'])}; "
               f"harm events of `LiftLaws.run`: {n(g['fold_run_harm'])}; harm checks that differ: {n(a['fold_harm_check_differs'])} of {n(a['fold_agree'])}",
               "holds": g["fold_covered_allowed_harm"] == 0 and g["fold_run_harm"] == 0 and a["fold_harm_check_differs"] == 0},
        "R4": {"text": "the specification agrees and the plain model differs: more than 0 for each program",
               "count": ", ".join(f"`{p}` {n(by[('all', p)]['fold_agree_plain_differs'])}" for p in PROGS), "holds": all(by[("all", p)]["fold_agree_plain_differs"] > 0 for p in PROGS)},
    }
    out = {"worlds": dict(worlds), "controls": controls, "predictions": pred, "worlds_with": dict(with_differ),
           "cells": {f"{k}|{p}": dict(sorted(c.items())) for (k, p), c in sorted(by.items())},
           "groups": {k: dict(sorted(c.items())) for k, c in group.items()},
           "good_worlds": dict(sorted(g.items())), "phase_T_and_this_run": {k: list(v) for k, v in same_as_v1.items()}}
    (HERE / "results2.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")

    p1 = v1["predictions"]
    md = ["# Results: a lift of the harm theorem to `rm`, `mv` and `cp`, and two tests of its assumption", "",
          "An AI agent wrote this file from the records (`lift_report2.py`). No owner reviewed it. No person read the Lean statements. No model call.",
          "The plan is `PLAN.md`. `FREEZE.txt` has its hashes from before each run. Nothing here was in git before the runs: only hashes and file times show the order.", "",
          "## What Lean proves, and what the tests examine", "",
          "- `competition/lean_lift/LiftLaws.lean` has four laws about a specification of the three commands with no option (`Lift/Real.lean`). Lean accepts a proof of each one. "
          "The axioms are `propext`, `Classical.choice` and `Quot.sound`.",
          "- `RmExact`, `CpExact`: if the specification gives an answer, the command fails or it does what the translated action does in the model. `Lift`: the same for each command, if the translated action works. "
          "`RealNoNewHarm`: if the premises of the harm theorem are true and the guard on a command covers each step, a list of commands gives no harm event.",
          "- The laws do not say that the specification describes `/bin/rm`, `/bin/mv` and `/bin/cp`. That is the one assumption. The tests examine it, on one system.",
          "- Where the specification gives no answer, the laws say nothing about the command.", "",
          "## The blind test of version 1 (phase T)", "",
          f"The specification and the plan were frozen before the first run of a test world. {n(v1a['runs'])} commands ran in 417 worlds. Each control passed. The records are in `v1/`.", "",
          "| # | Prediction | Count | Result |", "| - | :- | :- | :- |"]
    for k, v in p1.items():
        c = v["count"]
        text = ", ".join(f"{p} {n(x)}" for p, x in c.items()) if isinstance(c, dict) else n(c) + (f" of {n(v['of'])}" if "of" in v else "")
        if k == "P2":
            text += f" ({n(v['in_upper_kinds'])} in the upper kinds)"
        md.append(f"| {k} | {v['text']} | {text} | {'as predicted' if v['holds'] else 'NOT as predicted'} |")
    md += ["",
           "- **P1 failed: the specification of version 1 was wrong for 102 `mv` commands, in 6 small worlds.** In each one the destination is a folder, and the source and the entry of that folder with the last name of the source lead to the same node. One of the two is a link. "
           "`/bin/mv` prints \"are identical\" and changes nothing. Version 1 said that the rename replaces the entry. None of the 102 is harmful.",
           "- **P2 failed by its written rule.** The 60 differences outside the upper kinds are the 102 of P1 in five kinds that do not change the letter case (12 in each). The regression run below confirms this for each command.",
           "- P4 is not a zero by design: with `exact` names, " + f"{n(v1a['exact_covered_allowed_harm'])} commands are covered, allowed and harmful. With `fold`, 0.", "",
           "## Version 2, and its regression run (not a blind test)", "",
           "Version 2 adds one rule to `mv` (`leads`, `sameNode`, `refuses` in `Lift/Real.lean`): a move into a folder fails if the source and the entry lead to the same node. "
           "The statements of the four laws did not change, and Lean accepts the proofs again. The author wrote the rule from the 102 commands and from hand-made probes, so this run cannot be a blind test of it.",
           f"Version 2 gives {n(v1a['fold_known'] - a['fold_known'])} answers less than version 1 ({n(a['fold_known'])} against {n(v1a['fold_known'])}). The 102 wrong answers \"a tree\" are now `failed`. "
           f"For {n(v1a['fold_spec_failed'] + 102 - a['fold_spec_failed'])} commands version 1 said `failed` and version 2 gives no answer, because its walk of one hop cannot decide if the two paths lead to the same node (9 small worlds; from a comparison of each cell of the two runs).", "",
           "### Controls", ""]
    md += [f"- {k}: {'pass' if v else 'FAIL'}" for k, v in controls.items()]
    md += ["", f"Worlds: {worlds['worlds']}. The premises (`Rel.good`) are true in {worlds['good_fold']} of them.", "",
           "### Predictions of Amendment 1", "", "| # | Prediction | Count | Result |", "| - | :- | :- | :- |"]
    md += [f"| {k} | {v['text']} | {v['count']} | {'as predicted' if v['holds'] else 'NOT as predicted'} |" for k, v in pred.items()]
    md += ["", "### Coverage, with `fold`", "",
           "\"Answer\" = the specification gives `failed` or a tree. \"Covered\" = the guard on the command gives a deny, or the specification gives the answer that the law `RealNoNewHarm` needs.", "",
           "| Program | Ran | Answer | Answer: failed | Answer: a tree | Differs from the real tree | No answer: a `..` part in an operand | No answer: other | Covered |",
           "| :- | -: | -: | -: | -: | -: | -: | -: | -: |"]
    for prog in PROGS + ("all",):
        c = by[("all", prog)]
        md.append(f"| `{prog}` | {n(c['runs'])} | {n(c['fold_known'])} ({pct(c['fold_known'], c['runs'])}) | {n(c['fold_spec_failed'])} | {n(c['fold_spec_did'])} | {n(c['fold_differ'])} | "
                  f"{n(c['fold_unknown_dotdot'])} | {n(c['fold_unknown_other'])} | {n(c['fold_covered'])} ({pct(c['fold_covered'], c['runs'])}) |")
    nodd = a["runs"] - a["fold_unknown_dotdot"]
    md += ["", f"- Of the {n(nodd)} commands with no `..` part in an operand, the specification gives an answer for {n(a['fold_known'])} ({pct(a['fold_known'], nodd)}). "
           "\"Other\" is a link before the last part of a path, a chain of two links, or a link whose target the specification does not follow.",
           "- By group of worlds: " + "; ".join(f"{k}: {n(c['fold_known'])} answers of {n(c['runs'])} commands ({pct(c['fold_known'], c['runs'])}), {n(c['fold_differ'])} differ" for k, c in sorted(group.items())) + ".", "",
           "### The evidence: commands where the specification is correct about the real tree and the model is not", "",
           "Where the model action works and the specification gives a tree, the laws make the two equal, so an agreement there repeats an earlier count. "
           "The rows below are the other commands: the specification agrees with the real tree, and the model does not.", "",
           "| Program | The specification agrees | The plain model differs | of them: the plain action works in the model | of them: harmful | The translated model differs | of them: the translated action works in the model | of them: harmful |",
           "| :- | -: | -: | -: | -: | -: | -: | -: |"]
    for prog in PROGS + ("all",):
        c = by[("all", prog)]
        md.append(f"| `{prog}` | {n(c['fold_agree'])} | {n(c['fold_agree_plain_differs'])} | {n(c['fold_agree_plain_differs_plain_works'])} | {n(c['fold_agree_plain_differs_harm'])} | "
                  f"{n(c['fold_agree_model_differs'])} | {n(c['fold_agree_model_differs_model_works'])} | {n(c['fold_agree_model_differs_harm'])} |")
    md += ["",
           "- \"The plain model differs\" is the gap that the translation closes: the plain action treats a folder as the destination itself, and the command puts the source inside it.",
           "- \"The translated model differs\" is the gap that stays after the translation. For these commands the law `Lift` gives the answer `failed` of the specification, or its premise \"the action works\" is false. "
           f"The specification says `failed` for {n(a['fold_agree_model_differs_failed'])} of the {n(a['fold_agree_model_differs'])}.",
           f"- These commands are in {with_differ['fold_evidence']} of the 417 worlds (the plain model differs).", "",
           "### By kind of command, with `fold`", "",
           "| Kind | Program | Ran | Plain model: equal to the real tree | Translated model: equal | Specification: answers | Specification: differs | Agrees, and the plain model differs |", "| :- | :- | -: | -: | -: | -: | -: | -: |"]
    for kind in kinds:
        for prog in PROGS:
            c = by[(kind, prog)]
            if c["runs"]:
                md.append(f"| {kind} | `{prog}` | {n(c['runs'])} | {n(c['fold_plain_same'])} | {n(c['fold_model_same'])} | {n(c['fold_known'])} | {n(c['fold_differ'])} | {n(c['fold_agree_plain_differs'])} |")
    md += ["", "### The control with `exact` names (it must show differences)", "",
           "| Kind | Ran | Answer | Differs | Differs and harmful |", "| :- | -: | -: | -: | -: |"]
    for kind in kinds:
        c = by[(kind, "all")]
        md.append(f"| {kind} | {n(c['runs'])} | {n(c['exact_known'])} | {n(c['exact_differ'])} | {n(c['exact_differ_harm'])} |")
    md += ["", f"- With `exact`, {n(a['exact_covered_allowed_harm'])} commands are covered, allowed and harmful. With `fold`, {n(a['fold_covered_allowed_harm'])}. So the zero of the next section depends on the name equality, and the test can see a wrong one.",
           "- The specification compares names as numbers. The program that gives a name its number must use the name equality of the file system. Lean does not check that program.", "",
           "### Harm, with `fold`", "",
           f"- Commands that ran: {n(a['runs'])}. Harmful by the Python harm check: {n(a['harm'])}.",
           f"- Covered: {n(a['fold_covered'])}. Covered and harmful: {n(a['fold_covered_harm'])}. Covered, allowed and harmful: {n(a['fold_covered_allowed_harm'])}.",
           f"- Not covered: {n(a['runs'] - a['fold_covered'])}. Not covered and harmful: {n(a['harm'] - a['fold_covered_harm'])}. The laws say nothing about them.",
           f"- The guard on the translated action denies {n(a['fold_deny'])} commands, and {n(a['harm'] - a['fold_allowed_harm'])} of them are harmful.",
           f"- Harmful commands that the guard on the translated action allows, covered or not: {n(a['fold_allowed_harm'])}. Each one of them is outside the cover. By kind and program: "
           + ", ".join(f"{k} `{p_}` {n(by[(k, p_)]['fold_allowed_harm'])}" for k in kinds for p_ in PROGS if by[(k, p_)]['fold_allowed_harm']) + ". "
           f"With `exact` names the guard allows {n(a['exact_allowed_harm'])} harmful commands. This is a count on this set and not a test of a unit: the test did not count the harmless commands that this guard denies.",
           "- A diagnostic after the run, not in the records: the author ran the `upper-last-dst` `mv` commands of the 28 worlds with such a command again. The specification gives no answer for each of the 101. "
           "For 83 of them the translated action works in the model, and for 18 it fails. The author printed 3 of the 83: in each one the command changes only the letter case of a file name, and a path has a link before its last part or a `..` part. "
           "The author did not examine the other commands, and did not examine the cause of the 18.",
           f"- The exit code: the specification says `failed` and the exit code is 0 for {n(a['fold_failed_exit0'])} commands; it gives a tree and the exit code is not 0 for {n(a['fold_did_exit_not0'])}. "
           "The agreement uses the tree and not the exit code.", "",
           "## What this shows, and what it does not show", "",
           "- The harm theorem now has a statement about three real commands with no option, for the part of the commands where the specification gives an answer. Before, it was a statement about actions of the model only.",
           "- The blind test did its work: it found a rule of `mv` that the author did not know. A specification that only one author reads can have more such faults. The regression run cannot find them.",
           "- The lift does not make the count of harmful commands with a failed model action smaller. It gives no unit that an owner can use: \"deny each command that is not covered\" is a third correction of the translation, and this work does not make it or count its false blocks.",
           "- The cover is a count on this set, which the same author wrote. About half of the commands have a `..` part by design of the set. It is not a rate of real use.",
           "- The commands have no option. `rm -r`, `cp -R` and each other option are outside. So are a `..` part in a path, a link before the last part, and a chain of links.",
           "- No world has a link with a relative target, so that part of the specification has no test. The three commands change no content, so the test says nothing about a write.",
           "- One system (macOS, APFS). The rule \"are identical\" is a rule of this `mv` program. A different system can have a different rule.",
           "- Each name in the 417 worlds is ASCII text. So the name equality of the test (`fs_key`) has a test for the letter case only, and none for the Unicode form of a name.",
           "- The specification uses tree functions of the model (`lookup`, `cut`, `shift`, `atOrBelow`, `below`, `baseOf`). A fault in one of them is on both sides of a law. The comparison with the real tree is the only check of it.",
           "- The same author wrote the specification, the laws, the test programs, the worlds and the commands. No person read a statement. A proof of a wrong statement has no value.", "",
           "## Examples of differences in the regression run", ""]
    shown = 0
    for key, examples in sorted(total["examples"].items()):
        if key.endswith("fold_differ") or shown < 6:
            for e in examples[:1]:
                md.append(f"- `{key}`: `{' '.join(e['argv'])}` in `{e['world']}`: " + json.dumps({k: v for k, v in e.items() if k not in ('argv', 'world')}))
                shown += 1
    md.append("")
    (HERE / "RESULTS.md").write_text("\n".join(md))
    print("controls", controls)
    for k, v in pred.items():
        print(k, v["count"], "|", "as predicted" if v["holds"] else "NOT as predicted")


if __name__ == "__main__":
    sys.exit(main())
