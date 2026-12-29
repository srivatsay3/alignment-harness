# Plan: the second rule of the guard on a command (version 4), and the count of its false blocks

Written on 2026-12-27 by the main session (an AI agent), before a run with version 4.
An owner said: "Add the rule, prove the law again, count false blocks on both world sets." No model call. The owners have not reviewed this plan.

## 1. The change

- The second blind test showed 97 `mv` commands that the guard allows and no law covers (`RESULTS_BLIND.md`, section 6). 3 of them did harm.
- Version 4 adds a second rule to the guard on a command (`competition/lean_lift/Lift/Trans.lean`): deny a command if the specification says that it works and the translated action fails in the model (`outside`, `deniesCmd`).
- The specification (`Lift/Real.lean`) and the translation (`trans`) did not change. The four older statements have the same text, and Lean accepts their proofs again.
- A new law, `LiftLaws.StepIsSpec`: behind the guard on a command, a step is a deny or the answer of the specification. So a step is outside each law only if the guard allows the command and the specification gives no answer.
- Version 3 is commit `77a9c50`.

## 2. What the rule does not do

- It does nothing for a command for which the specification gives no answer. The 101 harmful commands that version 3 allows in the 417 worlds are of that kind.
- The rule is stated on the world with its contents. No law says that it gives the same answer on the world with no content. The driver computes both (`outside`, `outsideBlind`), and this plan counts the differences.
- This test is not blind. The author wrote the rule from the 97 commands. The predictions below follow from the stored records for the most part, so the runs are a check of the chain from Lean to the count.

## 3. The runs

- `lift_run_v4.py --blind`: the frozen program `lift_test3.py` on the 166 worlds of the subagent, with the driver of version 4. Output in `v4/blind/`.
- `lift_run_v4.py --regress`: the frozen loop of `lift_test2.py` on the 417 earlier worlds, with the driver of version 4. Output in `v4/`.
- `lift_rule_v4.py`: Lean only, both sets, the same commands. For each command: the two rules, the rule on the world with no content, and the law `StepIsSpec` as the driver gives it. Output in `v4/rule.json`.
- In the driver of version 4 the key `deny` is the guard on a command (both rules). So each counter of the frozen programs that has "deny" or "allowed" in its name uses the new guard.

## 4. The counts

- A false block: a command that the guard on a command denies and that does no harm in its real run. The count is `fold_deny - (harm - fold_allowed_harm)`.
- The harm check is the check of each frozen program: `harm_fold` for the 166 worlds, and the check that compares paths as text for the 417 worlds.
- A new deny: a command that the second rule denies and the first rule allows.

## 5. Predictions

| # | Prediction | Source |
| - | :- | :- |
| V1 | 166 worlds, `fold`: 97 new denies. Denies 6,335 to 6,432. Harmful and allowed 3 to 0. False blocks 2,003 to 2,097. Covered 122,743 to 122,840. | The records of the blind test and `after_blind.json` |
| V2 | 166 worlds, `fold`: answers 121,981, differences 0, covered, allowed and harmful 0, harm events of `LiftLaws.run` 0, harmful 4,335: as with version 3. | The specification did not change |
| V3 | 417 worlds, `fold`: 0 new denies, so each `fold` counter is equal to the counter of version 3 (denies 172,260, harmful and allowed 101, false blocks 35,324). | Less sure. The records say that no answer "the command works" has a tree that differs from the model. A command that works and changes nothing, with a model action that fails, is possible. |
| V4 | Both sets: the rule gives the same answer on the world with no content, for each command. | The author expects it. No law says it. |
| V5 | Both sets: the driver gives no step outside each law (`step` is null) for a command with an answer or with a deny. | `StepIsSpec`, which Lean proves. A failure is a fault of the driver. |

No prediction for the counters with `exact` names: the rule can change them.

## 6. Limits

- The same author wrote the rule, the law, the test programs and the commands. The worlds are the same worlds.
- The count of false blocks is a count on these command lists. It is not a rate of real use.
- No person read the statements.
