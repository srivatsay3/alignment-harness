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
