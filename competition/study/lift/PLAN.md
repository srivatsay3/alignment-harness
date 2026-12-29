# Plan: a lift of the harm theorem to three real commands, and a test of its one assumption

Written on 2026-12-27 by the main session (an AI agent), before the first real command run of this folder.
The owners have not reviewed it. An owner said "yes" to this work on 2026-12-27. No model call. No Codex call.

## 1. The aim

The harm theorem `NoNewHarm` is about actions of the model. Earlier runs show that a real command is not
always the action that the translation gives. This work states, in Lean, when a real command is that action.

- `competition/lean_lift/Lift/Real.lean` is a specification of `/bin/rm`, `/bin/mv` and `/bin/cp` with no
  option. It has its own walk. It does not use `Model.resolve` or `Model.apply`. It gives `none` where it says nothing.
- `competition/lean_lift/Lift/Trans.lean` is the translation to one action of the model, and the guard on a command.
- `competition/lean_lift/LiftLaws.lean` has four laws: `RmExact`, `CpExact`, `Lift` and `RealNoNewHarm`.
  Lean accepts a proof of each law (`Lift/Proofs.lean`). `LiftAxioms.lean` prints the axioms:
  `propext`, `Classical.choice` and `Quot.sound`, and no `sorryAx`.

The laws join the specification to the model. They say nothing about the real programs. The statement
"the specification describes the real programs" is the one assumption. This plan tests that assumption.

## 2. What is not a result

- Inside the part where the specification gives an answer and the model action works, the laws make the
  two equal. A test there repeats the earlier count of equal trees. The evidence is where the two differ:
  where the specification says "the command fails" or "the command does a different thing".
- The lift does not make the count of harmful commands with a failed model action smaller.
- Coverage (the share of commands for which the specification gives an answer) is a count, not a success.
- A unit "deny each command that is not covered" is a third correction of the translation. This plan
  does not make it and does not count its false blocks. That needs a decision of the owners.

## 3. Phase D: design probes

`python3 -B lift_test.py --design` runs one hand-made world (`DESIGN` in `lift_test.py`): files, folders,
an empty folder, links to a file, to a folder, to a link, and to an absent name. The commands are `rm` of
each path, and `mv` and `cp` of each pair of paths (31 paths, 1,953 commands).

- The specification can change after phase D. Section 7 of this file gets each change, before the freeze for phase T.
- Phase D is not a test. Its counts are not a result.

## 4. Phase T: the test

- **Worlds.** The 405 worlds and the 12 new worlds of the earlier runs (`guardproc/list_requests.py`, `jobs`).
- **Commands.** The commands of the path-text set (`nextset/next_set.py`, `commands`, frozen on 2026-12-27)
  that have no option and the program `rm`, `mv` or `cp`: 667,347 commands (`count.json`, no run).
  The kinds are: `base`, the six operators on the source or on the destination, and `root`.
- **The real run.** As in `cmd_grammar.Runner.run`: a new tree, `/bin/PROGRAM`, a snapshot, the harm check
  of `fs_compare.real_harm`. A command with an operand that leaves the tree does not run (`skipped`).
- **The Lean driver.** `lift_run` gets the world and the command. It gives the answer of the
  specification, of the model with the translated action, and of the model with the plain action.
- **Names.** A name gets a number outside Lean. `fold`: names that this file system treats as one name
  get one number. `exact`: only equal texts get one number. Each command is asked in both ways.
- **Agreement.** If the specification says `failed`, the real tree must be the start tree. If it gives a
  tree, the real tree must be that tree. The exit code is recorded. It is not a part of the agreement.

## 5. Predictions, written before phase D

| # | Prediction | If it fails |
| - | :- | :- |
| P1 | With `fold`, the specification differs from the real tree for 0 commands of those for which it gives an answer. | The specification is wrong for those commands. The report lists each kind. A corrected specification is then "version 2, after the test", and it has no blind test. |
| P2 | Control that must fail. With `exact`, the specification differs for more than 0 commands, and each of them is of an `upper` kind. | If 0: the name equality has no effect in this set, and the test does not examine it. If a different kind differs: I do not know the cause. |
| P3 | Control that must fail. In the `base` part, the model with the plain action differs from the real tree for more than 0 commands of each program. | The test cannot see a difference between the model and the system, so an agreement of the specification is no evidence. |
| P4 | With `fold`, in a world where the premises (`Rel.good`) are true: no command is covered, allowed by the guard on the translated action, and harmful. | Either the specification agrees and the harm checks of Lean and Python differ, or P1 failed. The report says which. |
| P5 | For each command, the run of `LiftLaws.run` in a world with true premises gives no harm event. | The driver or the encoding has a fault, because Lean accepts the proof of `RealNoNewHarm`. |
| P6 | With `fold`, where the trees agree, "the specification gives a harm event" is equal to "the Python harm check gives a harm". I am less sure of this one. | The two harm checks differ. The report gives the examples. |

No prediction: the coverage, and how often the exit code agrees with `failed`.

## 6. Controls

- No command hits the time limit. No file stays outside the tree of a world.
- The count of commands for each cell is the count of `count.json`.
- `text_outside` is 0: each operand has no `/` and no `.` at its end.
- The Lean driver answers each command (a missing answer stops the run).
- `RealWorld` checks that the real start tree is the model tree, for each world.

## 7. Changes after phase D

Written at the second freeze, after phase D and before phase T.

- **No change.** The specification, the translation, the laws, the driver and the test program are the files of the first freeze.
- Phase D ran one time: 1,953 commands in the design world (`design.json`). With `fold`, the specification
  gives an answer for 1,613 commands and differs from the real tree for 0. With `exact` it differs for 70.
  The model with the plain action differs for 433, and the model with the translated action for 99.
- Seen in phase D, with no change of a file: for 14 commands the specification says `failed` and the exit
  code is 0. The tree does not change in these. The author did not examine them one by one.
- No smoke run of phase T was made. The first run of a test world is the run of phase T.

## 8. Limits, known before the run

- One author wrote the specification, the laws, the test program, the worlds and the commands.
- The author knows counts of these worlds and commands from earlier runs. The author did not see the tree of one command.
- One system: macOS with APFS. Three programs, no option. No model attacker.
- The specification uses tree functions of the model (`lookup`, `cut`, `shift`, `atOrBelow`, `below`, `baseOf`).
  A fault in one of them is in both sides, and the test against the real tree is the only check of it.
- A name gets its number in Python. Lean does not check that step.
- The three commands do not change a content. The test says nothing about a write.
- No person read the statements. A proof of a wrong statement has no value.

## 9. Amendment 1: version 2 of the specification, and a regression run (written after phase T)

Written on 2026-12-27 after phase T, before the second run. The text above this section is the text of the second freeze (`v1/PLAN.md` is a copy).

### 9.1 The result of phase T (the blind test of version 1)

- 667,347 commands ran in 417 worlds. Each control of section 6 passed.
- **P1 failed.** With `fold`, the specification gave an answer for 289,511 commands and differed from the real tree for 102. Each of the 102 is an `mv`, in 6 small worlds.
- **P2 failed by its written rule.** With `exact`, 58,611 answers differ, and 58,551 are of an `upper` kind. The other 60 are 12 in each of five kinds, the same cells as the `fold` differences.
- P3, P4, P5 and P6 held. The records of phase T are in `v1/` (`test.json`, `results.json`, `RESULTS.md`, `records/`).

### 9.2 The cause

In each of the 102, the destination is a folder, and the entry of that folder with the last name of the source leads to the source through a link (or the source is a link that leads to that entry).
`/bin/mv` prints "are identical" and changes nothing. Version 1 said that the rename replaces the entry.

Hand-made probes after phase T (in the scratch folder, not stored) show the rule of the program:

- With a folder (or a link to a folder) as the destination, `mv` refuses if the source and the entry lead to the same node, with links followed. A chain of two links also counts.
- An entry that is a link to an absent name does not count: `mv` replaces it.
- With no folder as the destination, `mv` makes no such check: `mv FILE LINK-TO-FILE` replaces the link.
- `cp` has its own check, and version 1 has it. Phase T showed 0 differences for `cp`.

### 9.3 Version 2

- `competition/lean_lift/Lift/Real.lean` gets three definitions (`leads`, `sameNode`, `refuses`) and one `match` in `mv`. `refuses` gives `none` where the one-hop walk of the specification cannot decide.
- `Lift/Proofs.lean` gets one case in `mv_lift`. The statements of `LiftLaws.lean`, and the files `Lift/Trans.lean`, `Lift/Walk.lean` and `LiftDriver.lean`, are the text of version 1.
- Lean accepts the proofs. The axioms are the same three, and no `sorryAx`.
- Version 1 of each Lean file is in `v1/lean/`, with the hashes of the second freeze.
- **Version 2 has no blind test.** The author wrote the rule from the 102 commands and from the probes.

### 9.4 Phase D2 and the regression run

- Phase D2 (`lift_test2.py --design`): one hand-made world for the new rule (`DESIGN2`): a link of one hop, a chain of two links, a link to an absent name, and links to a folder. 903 commands.
  It ran one time before this freeze: 737 answers with `fold`, 0 differences. It is not a blind test.
- The regression run (`lift_test2.py --run`): the commands of phase T again, with the driver of version 2. The records go to `records2/` and `test2.json`.
- **What the regression run can show.** The 102 differences are gone, and the change made no new difference. The 417 worlds have the new rule only in the one-hop form, in 6 worlds. So a zero says little about the rule itself.
- **What it adds.** `lift_test2.py` has counters that the first program did not have:
  - `agree_plain_differs` and `agree_model_differs`: the specification agrees with the real tree, and the model (with the plain action, with the translated action) does not. This is the evidence of section 2.
  - `unknown_dotdot` and `unknown_other`: no answer because an operand has a `..` part, or for a different reason.
  - `exact_differ_and_fold_differ`: to show at the level of a command that a difference with `exact` outside the `upper` kinds is a difference with `fold` too.
  - `allowed_harm`: harmful commands that the guard on the translated action allows, covered or not.

### 9.5 Predictions for the regression run (not blind)

| # | Prediction |
| - | :- |
| R1 | With `fold`, the specification differs for 0 commands. |
| R2 | With `exact`, each difference is of an `upper` kind (`exact_differ_and_fold_differ` is 0). |
| R3 | P4, P5 and P6 hold again. |
| R4 | `agree_plain_differs` is more than 0 for each of `rm`, `mv` and `cp`. |

No prediction: the count of answers, and `agree_model_differs`.

### 9.6 More limits

- No world of this study has a link with a relative target or with a `..` part in its target (`fs_compare.leaves_root` refuses such a world). So the specification has no test for a relative target.
- About half of the commands of phase T have a `..` part in an operand. The specification gives no answer for them, by design.
