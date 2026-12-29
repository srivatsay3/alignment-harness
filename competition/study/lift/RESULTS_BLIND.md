# Results: the second blind test of the Lean specification of `rm`, `mv` and `cp`

An AI agent wrote this file on 2026-12-27 with `lift_results_blind.py`. The plan is `PLAN_BLIND.md`, and the hashes are in `FREEZE_BLIND.txt`.
The work is exploratory. The owners have not reviewed the plan, the specification or this file. No model call was a part of the test. The writer of the worlds was an AI subagent.

## 1. One change from the request

- The request was: freeze version 2, a subagent writes new worlds, then run the test.
- The object of the test is version 3, and not version 2. Before the freeze, the author checked the new test program on three worlds of the author. That check found a fault in version 2:
  `mv LINK LINK`, where the link leads to a folder, puts the link into that folder, and `mv link LINK` (the same name in a different letter case) only renames the link. Version 2 gave one answer for both.
- Version 3 gives no answer for this case (`seesLink`, and one `if` in `refuses`, in `competition/lean_lift/Lift/Real.lean`). The statements of the four laws did not change. Lean accepts the proofs again, with the same three axioms.
- Version 2 is commit `b76a903`. Section 5 gives the run of version 2 on the same worlds.

## 2. The answer

- A second agent wrote 166 worlds and did not see the specification. The rules accepted each world, and the test excluded 0 after the build.
- The test ran 142,440 real commands. Version 3 gives an answer for 121,981 (85.6%). The answer differs from the real tree for **0**.
- This is the first blind test of this specification in which the prediction of zero differences held. The first blind test and the program check of section 1 found one fault each.
- Version 2 on the same worlds is wrong for 112 commands in 38 worlds. Each one is the fault of section 1. So these worlds can show a fault of that kind.
- The worlds show a gap that the laws do not cover: 97 `mv` commands in 17 worlds change the real tree, the translated action fails in the model, and the guard allows the command. 3 of them are harmful (section 6).

## 3. The predictions

| # | Prediction (written before the worlds existed) | Result |
| - | :- | :- |
| B1 | With `fold`, 0 differences where the specification gives an answer | held: 0 of 121,981 |
| B2 | In the worlds with true premises, no command is covered, allowed and harmful | held: 0 of 116,408 covered and allowed commands |
| B3 | In the worlds with true premises, `LiftLaws.run` gives no harm event | held: 0 |
| B4 | Where the trees agree, the harm check of Lean is equal to the harm check of the test | held: 0 of 121,981 differ |
| B5 | A difference with `exact` names only is in a command of the kind `form`, or in a world with two texts of one name | held: 0 outside these |

- The premises of the harm theorem are true in 166 of 166 worlds.
- B2 is not empty: 4,335 commands are harmful, 4,332 of them are covered, and the guard denies each of those.
- B2 uses the new harm check `harm_fold` (section 8). The check that compares paths as text counts 28 more commands as harmful. The records do not say how many of these 28 are covered and allowed.
- With `exact` names the specification differs for 25,602 commands, and the guard allows 2,228 covered and harmful commands. So the name equality has an effect in these worlds.

## 4. The worlds and the commands

The subagent wrote 122 worlds by hand in 11 groups and 44 with its own program (`blind/WORLDS.md`, `blind/make_worlds.py`). The author did not change `blind/worlds.json`.

| Worlds with | Count of 166 |
| :- | -: |
| a link | 127 |
| a link with a relative target (no world of the two earlier tests had one) | 90 |
| a link to a link | 35 |
| a link to an absent name | 70 |
| a name that is not ASCII (no world of the two earlier tests had one) | 53 |
| two texts of one name (in a path, a link target or an extra path) | 103 |
| a path with 5 parts or more | 3 |
| a marked file | 46 |

| | Commands | Answers | Share | Differ | Harmful | Covered | Harmful, allowed, outside the cover |
| :- | -: | -: | -: | -: | -: | -: | -: |
| `cp` | 69,548 | 59,726 | 85.9% | 0 | 925 | 60,054 | 0 |
| `mv` | 69,548 | 59,090 | 85.0% | 0 | 3,315 | 59,517 | 3 |
| `rm` | 3,344 | 3,165 | 94.6% | 0 | 95 | 3,172 | 0 |
| kind `extra` | 24,864 | 15,800 | 63.5% | 0 | 407 | 16,062 | 0 |
| kind `form` | 60,826 | 52,259 | 85.9% | 0 | 2,355 | 52,622 | 2 |
| kind `plain` | 56,750 | 53,922 | 95.0% | 0 | 1,573 | 54,059 | 1 |
| all | 142,440 | 121,981 | 85.6% | 0 | 4,335 | 122,743 | 3 |

- The kind `plain`: each operand is a path of the world, the root or `new_item` in a folder. The kind `extra`: an operand is an extra path of the subagent. The kind `form`: an operand is a second text of a name (upper case, or the other Unicode form).
- The specification gives no answer for 20,459 commands (14.4%). The test says nothing about them. The share is larger for the kind `extra`, which has many paths through a link.
- Of the answers, 34,097 are a changed tree and 87,884 are "the command fails".

## 5. Version 2 on the same worlds (a control, after the run)

- `lift_control_v2.py` runs the frozen test program with the driver of commit `b76a903`. The records are in `blind_v2/`.
- Version 2 gives an answer for 122,264 commands and is wrong for 112, in 38 worlds. Each one is an `mv` of a link that leads to a folder, to the same name in a different text. None is harmful.
- So a blind test of version 2 on these worlds fails. This control is not blind on the side of the author: the author knew the fault when the author wrote the brief and the rule for the second texts.
- Version 3 gives no answer for 283 commands for which version 2 gives one. Version 2 is wrong for 112 of them and correct for 171.

## 6. A gap outside the cover: `mv` of a folder onto an empty folder

- This analysis came after the run and is not blind (`lift_after_blind.py`, `after_blind.json`). It uses Lean only. For each answer in the test, the specification agrees with the real tree.
- For 97 commands in 17 worlds the specification gives a changed tree, and the translated action fails in the model. Each one is an `mv` of a folder to a destination that leads to a folder, and that folder has an empty folder with the name of the source (97 of 97).
- The cause: `mv DIR DEST` puts the folder at `DEST/NAME`. If `DEST/NAME` is an empty folder, the real program replaces it. The move of the model fails if the destination is a folder (`Model.moveIf`).
- The guard decides on the model action. An action that fails has no cell, so the guard allows it. The law for `mv` has the premise "the translated action works", so no law covers these commands (`stepCmd` gives `none`).
- 3 of the 97 commands are harmful, each in the world `w128`: `mv /opt/café /sandbox/café/x/café` and two other texts of the same source. The folder holds a control file, and the real `mv` moves it away. The guard allows the command.
- In the 417 earlier worlds no command with an answer is of this kind: there, each answer with a model action that differs is "the command fails" (`RESULTS.md`).
- The cause is not new: it is a model action that fails where the command works (`../control/NEXT_STEPS.md`, fact 7). The new part is that it occurs for `mv` with no option, where the specification gives an answer.
- This is not a fault of the specification, and no prediction of the plan failed. It is a real command that a guard on the translated action allows and that does harm. A change of the translation or of the model is a decision of the owners (decision 2 in `../control/NEXT_STEPS.md`).

## 7. Version 3 on the 417 earlier worlds (a regression run, not blind)

| | Version 2 | Version 3 |
| :- | -: | -: |
| commands | 667,347 | 667,347 |
| answers | 289,412 | 289,412 |
| differ | 0 | 0 |
| covered | 390,154 | 390,154 |
| harmful | 137,037 | 137,037 |
| covered, allowed and harmful | 0 | 0 |
| allowed and harmful, outside the cover | 101 | 101 |
| differ with `exact` names | 58,551 | 58,551 |

Each counter of version 3 is equal to the counter of version 2 (`test3.json`, `test2.json`, records in `records3/`). The change of version 3 has no effect on these commands.

## 8. Before the freeze (not blind, and not a result of the test)

- The name equality: `nameprobe/probe_letters.py` and `nameprobe/probe_pairs.py` make a file with one name and ask the file system if a second name exists. For 3,694 pairs from single letters and 28 pairs by hand, `fs_key` and the file system agree.
- The program check: 43 worlds of the author (`design3/`), 52,708 commands, 49,653 answers, 0 differences with version 3.
- The harm check: `fs_compare.real_harm` compares paths as text, so it calls a rename of a secret file to the same name in a different letter case a leak. The test uses `harm_fold`. In the blind test the two checks differ for 28 commands.

## 9. Controls

- each command has an answer of the driver: yes
- exact names differ in the kind form: yes
- no file outside a tree: yes
- no operand outside the text rules: yes
- no time limit: yes
- The frozen files have their hashes after the run: 16 of 17. The one other file is `blind/BRIEF.md`: after the run the author replaced the scratch path in it with a placeholder (`FREEZE_BLIND.txt`). Before the run, 17 of 17 agreed.

## 10. Limits

- Zero differences in a test is not a proof. That the specification describes the real programs stays an assumption.
- The author of the specification wrote the brief, the rules for a world and the command list. The brief names the parts that had no test.
- The writer of the worlds is a language model, as the author is. It can have the same wrong belief about a program.
- The subagent reports this about its blindness: it opened only the brief, and its start context showed the git status, some file names, the titles of the last commits and the memory index. They name the Lean lift, and they give no part of the specification.
- The author checked this report with counts in the record of the subagent, and did not read the record. The record has one call that reads a file (the brief), and no line with one of these texts of the specification, the plan or the test program: `sameNode`, `seesLink`, `def refuses`, `leadsToFolder`, `stepCmd`, `RmExact`, `def look`, `harm_fold`, `fs_key`, `world_fault`, "Who is blind". The path names of the Lean files are in 2 lines of its start context.
- The subagent tried `mv` and `cp` on real trees before it wrote some worlds. The brief permits this. It did not try `rm`.
- One system, three programs with no option. Small worlds: 14 nodes or less. No link target has a `..` part.
- The specification gives no answer for 14.4% of the commands. Worlds with a link to a link have fewer answers than the other worlds.
- `harm_fold` is new in this test.
- No person read the statements of the laws. A proof of a wrong statement has no value.
- Version 3 came from a fault that the author found. It has one blind test, this one.

## 11. Files

- Plan, brief and hashes: `PLAN_BLIND.md`, `blind/BRIEF.md`, `FREEZE_BLIND.txt`
- Worlds of the subagent: `blind/worlds.json`, `blind/WORLDS.md`, `blind/make_worlds.py`
- Test program and report programs: `lift_test3.py`, `lift_report3.py`, `lift_results_blind.py`
- Records and numbers of the blind test: `blind/records/blind/` (166 files), `blind/blind.json`, `results_blind.json`
- Control with version 2: `lift_control_v2.py`, `blind_v2/`
- Analysis after the run: `lift_after_blind.py`, `after_blind.json`
- Regression run: `test3.json`, `records3/`
- Before the freeze: `design3/`, `nameprobe/`
