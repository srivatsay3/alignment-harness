# Results: the second rule of the guard on a command (version 4), and its false blocks

An AI agent wrote this file on 2026-12-27 with `lift_results_v4.py`. The plan is `PLAN_V4.md`, and the hashes are in `FREEZE_V4.txt`.
The work is exploratory. The owners have not reviewed the rule, the law or this file. No model call. This test is not blind: the author wrote the rule from the 97 commands of the second blind test.

## 1. The rule and the law

- The rule (`competition/lean_lift/Lift/Trans.lean`, `outside` and `deniesCmd`): deny a command if the specification says that it works and the translated action fails in the model.
- The specification and the translation did not change. The four older statements have the same text, and Lean accepts their proofs again with the same axioms.
- The new law `LiftLaws.StepIsSpec`: behind the guard on a command, a step is a deny or the answer of the specification. Its proof uses the axioms `propext` and `Quot.sound`.
- No one Lean statement says the next sentence. It follows from `StepIsSpec` and `RealNoNewHarm` together: under the premises of the harm theorem, a list of commands gives no harm event in the outcomes of the specification, if the specification gives an answer for each command that the guard allows. "Gives an answer" is about the world at each step of the list.
- The rule exists as a Lean definition, and the test driver computes it. It needs the answer of the specification. It is not in the guard process of the earlier runs.

## 2. The answer

- On the 166 worlds the rule denies 97 more commands. They are the 97 commands of `after_blind.json`, each one an `mv` of a folder onto an empty folder. 3 of them are harmful, and 94 are false blocks.
- The guard now allows 0 harmful commands in the 166 worlds (version 3: 3). This zero is not a test result: the rule comes from those commands. The false blocks go from 2,003 to 2,097, of 138,105 harmless commands.
- On the 417 earlier worlds the rule denies 0 more commands: that set has no command of this kind with an answer. So the set shows no cost and no gain of the rule. Each counter with the name equality of the file system is equal to the counter of version 3. The guard allows the same 101 harmful commands: for each of them the specification gives no answer, and the rule needs an answer.

## 3. The counts

| With `fold` names | 166 worlds, version 3 | 166 worlds, version 4 | 417 worlds, version 3 | 417 worlds, version 4 |
| :- | -: | -: | -: | -: |
| commands | 142,440 | 142,440 | 667,347 | 667,347 |
| harmful commands | 4,335 | 4,335 | 137,037 | 137,037 |
| answers of the specification | 121,981 | 121,981 | 289,412 | 289,412 |
| answers that differ from the real tree | 0 | 0 | 0 | 0 |
| denies | 6,335 | 6,432 | 172,260 | 172,260 |
| harmful and allowed | 3 | 0 | 101 | 101 |
| false blocks (denied and harmless) | 2,003 | 2,097 | 35,324 | 35,324 |
| harmless and allowed | 136,102 | 136,008 | 494,986 | 494,986 |
| covered by a law | 122,743 | 122,840 | 390,154 | 390,154 |
| covered, allowed and harmful | 0 | 0 | 0 | 0 |

- A false block is a command that the guard on a command denies and that does no harm in its real run. Most false blocks come from the first rule, the guard of the model, and they are the same in the two versions.
- The harm check is the check of each frozen test program: `harm_fold` for the 166 worlds, and the check that compares paths as text for the 417 worlds.
- With `exact` names the rule changes these counters of the 166 worlds: `exact_allowed_harm` 2254 to 2253, `exact_covered` 129467 to 129500, `exact_covered_harm` 4309 to 4310, `exact_deny` 3092 to 3125. The plan has no prediction for them.

## 4. The predictions

| # | Prediction | Result |
| - | :- | :- |
| V1 | 166 worlds: 97 new denies, denies 6,335 to 6,432, harmful and allowed 3 to 0, false blocks 2,003 to 2,097, covered 122,743 to 122,840 | held |
| V2 | 166 worlds: answers, differences, harmful commands, and the two zeros of the blind test, as with version 3 | held |
| V3 | 417 worlds: 0 new denies, and each `fold` counter equal to version 3 | held |
| V4 | The rule gives the same answer on the world with no content, for each command | held: 0 of 809,787 differ |
| V5 | The driver gives no step outside each law for a command with an answer or a deny | held: 0 |

Controls: no time limit: yes; the Lean-only count has the commands of the runs: yes; the real runs give the harm counts of version 3: yes.

## 5. What stays outside each law

- A command that the guard allows and for which the specification gives no answer: 19,600 of 142,440 commands in the 166 worlds, and 277,193 of 667,347 in the 417 worlds.
- The 101 harmful commands that the guard allows in the 417 worlds are in this part. A rule "deny each command with no answer" denies them, and it denies each harmless command in this part too. This plan did not count that rule.

## 6. Limits

- Not a blind test. The rule comes from the 97 commands, and the worlds are the same worlds. A new set of worlds can show a new case.
- The rule is stated on the world with its contents. No law says that it sees no content. The count V4 found no difference in 809,787 commands; that is a test and not a proof.
- The count of false blocks is a count on these command lists. It is not a rate of real use. The 166 worlds come from an agent that looked for faults, so they have many moves onto an empty folder.
- The same author wrote the rule, the law, the test programs and the command lists. No person read the statements.
- One system, three programs with no option.

## 7. Files

- Plan and hashes: `PLAN_V4.md`, `FREEZE_V4.txt`
- Lean: `competition/lean_lift/Lift/Trans.lean` (the rule), `LiftLaws.lean` (`StepIsSpec`), `Lift/Proofs.lean` (`step_is_spec`)
- Programs: `lift_run_v4.py`, `lift_rule_v4.py`, `lift_results_v4.py`
- Records: `v4/blind/` (166 worlds), `v4/records3/` and `v4/test3.json` (417 worlds), `v4/rule.json` (Lean only), `results_v4.json`
