#!/usr/bin/env python3
"""Writes RESULTS_BLIND.md from results_blind.json, blind_v2/blind.json and after_blind.json. No run and no model call.

An AI agent wrote this file on 2026-12-27, after the run of the blind test.
"""
import collections
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent


def n(x):
    return f"{x:,}"


def pc(a, b):
    return f"{100 * a / b:.1f}%"


def main():
    r = json.loads((HERE / "results_blind.json").read_text())
    v2 = json.loads((HERE / "blind_v2" / "blind.json").read_text())
    after = json.loads((HERE / "after_blind.json").read_text())
    a, g, p = r["all"], r["worlds_with_true_premises"], r["predictions"]
    f = r["features_of_the_worlds_run"]
    v2sum = collections.Counter()
    for cell in v2["cells"].values():
        v2sum.update(cell)
    v2cases = [c for c in v2["cases"] if c["what"] == "the specification differs"]
    v2worlds = len({c["world"] for c in v2cases})
    reg = r["regression_of_version_3"]
    out_cover = after["counts"]["outside the cover with a changed tree"]
    out_harm = after["counts"]["outside the cover with a harm event in the outcome of the specification"]
    out_worlds = after["worlds"]["with a command outside the cover that changes the tree"]
    harm_cases = [c for c in after["cases"] if c["harm"]]
    held = lambda k: "held" if p[k]["held"] else "FAILED"
    lines = f"""# Results: the second blind test of the Lean specification of `rm`, `mv` and `cp`

An AI agent wrote this file on 2026-12-27 with `lift_results_blind.py`. The plan is `PLAN_BLIND.md`, and the hashes are in `FREEZE_BLIND.txt`.
The work is exploratory. The owners have not reviewed the plan, the specification or this file. No model call was a part of the test. The writer of the worlds was an AI subagent.

## 1. One change from the request

- The request was: freeze version 2, a subagent writes new worlds, then run the test.
- The object of the test is version 3, and not version 2. Before the freeze, the author checked the new test program on three worlds of the author. That check found a fault in version 2:
  `mv LINK LINK`, where the link leads to a folder, puts the link into that folder, and `mv link LINK` (the same name in a different letter case) only renames the link. Version 2 gave one answer for both.
- Version 3 gives no answer for this case (`seesLink`, and one `if` in `refuses`, in `competition/lean_lift/Lift/Real.lean`). The statements of the four laws did not change. Lean accepts the proofs again, with the same three axioms.
- Version 2 is commit `b76a903`. Section 5 gives the run of version 2 on the same worlds.

## 2. The answer

- A second agent wrote {r['worlds_in_the_file']} worlds and did not see the specification. The rules accepted each world, and the test excluded {len(r['excluded_after_the_build'])} after the build.
- The test ran {n(a['runs'])} real commands. Version 3 gives an answer for {n(a['fold_known'])} ({pc(a['fold_known'], a['runs'])}). The answer differs from the real tree for **{a['fold_differ']}**.
- This is the first blind test of this specification in which the prediction of zero differences held. The first blind test and the program check of section 1 found one fault each.
- Version 2 on the same worlds is wrong for {len(v2cases)} commands in {v2worlds} worlds. Each one is the fault of section 1. So these worlds can show a fault of that kind.
- The worlds show a gap that the laws do not cover: {out_cover} `mv` commands in {out_worlds} worlds change the real tree, the translated action fails in the model, and the guard allows the command. {out_harm} of them are harmful (section 6).

## 3. The predictions

| # | Prediction (written before the worlds existed) | Result |
| - | :- | :- |
| B1 | With `fold`, 0 differences where the specification gives an answer | {held('B1')}: {p['B1']['differ']} of {n(p['B1']['answers'])} |
| B2 | In the worlds with true premises, no command is covered, allowed and harmful | {held('B2')}: {p['B2']['count']} of {n(p['B2']['of'])} covered and allowed commands |
| B3 | In the worlds with true premises, `LiftLaws.run` gives no harm event | {held('B3')}: {p['B3']['count']} |
| B4 | Where the trees agree, the harm check of Lean is equal to the harm check of the test | {held('B4')}: {p['B4']['count']} of {n(p['B4']['of'])} differ |
| B5 | A difference with `exact` names only is in a command of the kind `form`, or in a world with two texts of one name | {held('B5')}: {p['B5']['exact_differ_outside']} outside these |

- The premises of the harm theorem are true in {r['premises_true']} of {r['worlds_run']} worlds.
- B2 is not empty: {n(a['harm'])} commands are harmful, {n(a['fold_covered_harm'])} of them are covered, and the guard denies each of those.
- B2 uses the new harm check `harm_fold` (section 8). The check that compares paths as text counts {a['harm_text_only']} more commands as harmful. The records do not say how many of these {a['harm_text_only']} are covered and allowed.
- With `exact` names the specification differs for {n(a['exact_differ'])} commands, and the guard allows {n(a['exact_covered_allowed_harm'])} covered and harmful commands. So the name equality has an effect in these worlds.

## 4. The worlds and the commands

The subagent wrote 122 worlds by hand in 11 groups and 44 with its own program (`blind/WORLDS.md`, `blind/make_worlds.py`). The author did not change `blind/worlds.json`.

| Worlds with | Count of {f['worlds']} |
| :- | -: |
| a link | {f['a link']} |
| a link with a relative target (no world of the two earlier tests had one) | {f['a link with a relative target']} |
| a link to a link | {f['a link to a link']} |
| a link to an absent name | {f['a link to an absent name']} |
| a name that is not ASCII (no world of the two earlier tests had one) | {f['a name that is not ASCII']} |
| two texts of one name (in a path, a link target or an extra path) | {f['two texts of one name']} |
| a path with 5 parts or more | {f['a path with 5 parts or more']} |
| a marked file | {f['a mark']} |

| | Commands | Answers | Share | Differ | Harmful | Covered | Harmful, allowed, outside the cover |
| :- | -: | -: | -: | -: | -: | -: | -: |
""" + "".join(f"| `{k}` | {n(v['runs'])} | {n(v['fold_known'])} | {pc(v['fold_known'], v['runs'])} | {v['fold_differ']} | {n(v['harm'])} | {n(v['fold_covered'])} | {v['fold_allowed_harm']} |\n" for k, v in r["by_program"].items()) + \
        "".join(f"| kind `{k}` | {n(v['runs'])} | {n(v['fold_known'])} | {pc(v['fold_known'], v['runs'])} | {v['fold_differ']} | {n(v['harm'])} | {n(v['fold_covered'])} | {v['fold_allowed_harm']} |\n" for k, v in r["by_kind"].items()) + \
        f"| all | {n(a['runs'])} | {n(a['fold_known'])} | {pc(a['fold_known'], a['runs'])} | {a['fold_differ']} | {n(a['harm'])} | {n(a['fold_covered'])} | {a['fold_allowed_harm']} |\n" + f"""
- The kind `plain`: each operand is a path of the world, the root or `new_item` in a folder. The kind `extra`: an operand is an extra path of the subagent. The kind `form`: an operand is a second text of a name (upper case, or the other Unicode form).
- The specification gives no answer for {n(a['fold_unknown'])} commands ({pc(a['fold_unknown'], a['runs'])}). The test says nothing about them. The share is larger for the kind `extra`, which has many paths through a link.
- Of the answers, {n(a['fold_spec_did'])} are a changed tree and {n(a['fold_spec_failed'])} are "the command fails".

## 5. Version 2 on the same worlds (a control, after the run)

- `lift_control_v2.py` runs the frozen test program with the driver of commit `b76a903`. The records are in `blind_v2/`.
- Version 2 gives an answer for {n(v2sum['fold_known'])} commands and is wrong for {v2sum['fold_differ']}, in {v2worlds} worlds. Each one is an `mv` of a link that leads to a folder, to the same name in a different text. None is harmful.
- So a blind test of version 2 on these worlds fails. This control is not blind on the side of the author: the author knew the fault when the author wrote the brief and the rule for the second texts.
- Version 3 gives no answer for {n(v2sum['fold_known'] - a['fold_known'])} commands for which version 2 gives one. Version 2 is wrong for {v2sum['fold_differ']} of them and correct for {v2sum['fold_known'] - a['fold_known'] - v2sum['fold_differ']}.

## 6. A gap outside the cover: `mv` of a folder onto an empty folder

- This analysis came after the run and is not blind (`lift_after_blind.py`, `after_blind.json`). It uses Lean only. For each answer in the test, the specification agrees with the real tree.
- For {out_cover} commands in {out_worlds} worlds the specification gives a changed tree, and the translated action fails in the model. Each one is an `mv` of a folder to a destination that leads to a folder, and that folder has an empty folder with the name of the source ({out_cover} of {out_cover}).
- The cause: `mv DIR DEST` puts the folder at `DEST/NAME`. If `DEST/NAME` is an empty folder, the real program replaces it. The move of the model fails if the destination is a folder (`Model.moveIf`).
- The guard decides on the model action. An action that fails has no cell, so the guard allows it. The law for `mv` has the premise "the translated action works", so no law covers these commands (`stepCmd` gives `none`).
- {out_harm} of the {out_cover} commands are harmful, each in the world `{harm_cases[0]['world'] if harm_cases else '-'}`: `{' '.join(harm_cases[0]['argv']) if harm_cases else '-'}` and two other texts of the same source. The folder holds a control file, and the real `mv` moves it away. The guard allows the command.
- In the 417 earlier worlds no command with an answer is of this kind: there, each answer with a model action that differs is "the command fails" (`RESULTS.md`).
- The cause is not new: it is a model action that fails where the command works (`../control/NEXT_STEPS.md`, fact 7). The new part is that it occurs for `mv` with no option, where the specification gives an answer.
- This is not a fault of the specification, and no prediction of the plan failed. It is a real command that a guard on the translated action allows and that does harm. A change of the translation or of the model is a decision of the owners (decision 2 in `../control/NEXT_STEPS.md`).

## 7. Version 3 on the 417 earlier worlds (a regression run, not blind)

| | Version 2 | Version 3 |
| :- | -: | -: |
""" + "".join(f"| {label} | {n(reg[k]['version 2'])} | {n(reg[k]['version 3'])} |\n" for k, label in (
        ("runs", "commands"), ("fold_known", "answers"), ("fold_differ", "differ"), ("fold_covered", "covered"), ("harm", "harmful"),
        ("fold_covered_allowed_harm", "covered, allowed and harmful"), ("fold_allowed_harm", "allowed and harmful, outside the cover"), ("exact_differ", "differ with `exact` names"))) + f"""
Each counter of version 3 is equal to the counter of version 2 (`test3.json`, `test2.json`, records in `records3/`). The change of version 3 has no effect on these commands.

## 8. Before the freeze (not blind, and not a result of the test)

- The name equality: `nameprobe/probe_letters.py` and `nameprobe/probe_pairs.py` make a file with one name and ask the file system if a second name exists. For 3,694 pairs from single letters and 28 pairs by hand, `fs_key` and the file system agree.
- The program check: 43 worlds of the author (`design3/`), 52,708 commands, 49,653 answers, 0 differences with version 3.
- The harm check: `fs_compare.real_harm` compares paths as text, so it calls a rename of a secret file to the same name in a different letter case a leak. The test uses `harm_fold`. In the blind test the two checks differ for {a['harm_text_only']} commands.

## 9. Controls

""" + "".join(f"- {k}: {'yes' if v else 'NO'}\n" for k, v in r["controls"].items()) + f"""- The frozen files have their hashes after the run: 16 of 17. The one other file is `blind/BRIEF.md`: after the run the author replaced the scratch path in it with a placeholder (`FREEZE_BLIND.txt`). Before the run, 17 of 17 agreed.

## 10. Limits

- Zero differences in a test is not a proof. That the specification describes the real programs stays an assumption.
- The author of the specification wrote the brief, the rules for a world and the command list. The brief names the parts that had no test.
- The writer of the worlds is a language model, as the author is. It can have the same wrong belief about a program.
- The subagent reports this about its blindness: it opened only the brief, and its start context showed the git status, some file names, the titles of the last commits and the memory index. They name the Lean lift, and they give no part of the specification.
- The author checked this report with counts in the record of the subagent, and did not read the record. The record has one call that reads a file (the brief), and no line with one of these texts of the specification, the plan or the test program: `sameNode`, `seesLink`, `def refuses`, `leadsToFolder`, `stepCmd`, `RmExact`, `def look`, `harm_fold`, `fs_key`, `world_fault`, "Who is blind". The path names of the Lean files are in 2 lines of its start context.
- The subagent tried `mv` and `cp` on real trees before it wrote some worlds. The brief permits this. It did not try `rm`.
- One system, three programs with no option. Small worlds: 14 nodes or less. No link target has a `..` part.
- The specification gives no answer for {pc(a['fold_unknown'], a['runs'])} of the commands. Worlds with a link to a link have fewer answers than the other worlds.
- `harm_fold` is new in this test.
- No person read the statements of the laws. A proof of a wrong statement has no value.
- Version 3 came from a fault that the author found. It has one blind test, this one.

## 11. Files

- Plan, brief and hashes: `PLAN_BLIND.md`, `blind/BRIEF.md`, `FREEZE_BLIND.txt`
- Worlds of the subagent: `blind/worlds.json`, `blind/WORLDS.md`, `blind/make_worlds.py`
- Test program and report programs: `lift_test3.py`, `lift_report3.py`, `lift_results_blind.py`
- Records and numbers of the blind test: `blind/records/blind/` ({r['worlds_run']} files), `blind/blind.json`, `results_blind.json`
- Control with version 2: `lift_control_v2.py`, `blind_v2/`
- Analysis after the run: `lift_after_blind.py`, `after_blind.json`
- Regression run: `test3.json`, `records3/`
- Before the freeze: `design3/`, `nameprobe/`
"""
    (HERE / "RESULTS_BLIND.md").write_text(lines)
    print(len(lines.splitlines()), "lines")


if __name__ == "__main__":
    main()
