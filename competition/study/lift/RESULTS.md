# Results: a lift of the harm theorem to `rm`, `mv` and `cp`, and two tests of its assumption

An AI agent wrote this file from the records (`lift_report2.py`). No owner reviewed it. No person read the Lean statements. No model call.
The plan is `PLAN.md`. `FREEZE.txt` has its hashes from before each run. Nothing here was in git before the runs: only hashes and file times show the order.

## What Lean proves, and what the tests examine

- `competition/lean_lift/LiftLaws.lean` has four laws about a specification of the three commands with no option (`Lift/Real.lean`). Lean accepts a proof of each one. The axioms are `propext`, `Classical.choice` and `Quot.sound`.
- `RmExact`, `CpExact`: if the specification gives an answer, the command fails or it does what the translated action does in the model. `Lift`: the same for each command, if the translated action works. `RealNoNewHarm`: if the premises of the harm theorem are true and the guard on a command covers each step, a list of commands gives no harm event.
- The laws do not say that the specification describes `/bin/rm`, `/bin/mv` and `/bin/cp`. That is the one assumption. The tests examine it, on one system.
- Where the specification gives no answer, the laws say nothing about the command.

## The blind test of version 1 (phase T)

The specification and the plan were frozen before the first run of a test world. 667,347 commands ran in 417 worlds. Each control passed. The records are in `v1/`.

| # | Prediction | Count | Result |
| - | :- | :- | :- |
| P1 | fold: the specification differs for 0 commands | 102 of 289,511 | NOT as predicted |
| P2 | exact: differs for more than 0 commands, each of an upper kind | 58,611 (58,551 in the upper kinds) | NOT as predicted |
| P3 | base part: the model with the plain action differs from the real tree for more than 0 commands of each program | cp 2,426, mv 5,529, rm 1,308 | as predicted |
| P4 | worlds with true premises: no command is covered, allowed and harmful | 0 of 217,993 | as predicted |
| P5 | worlds with true premises: the run of LiftLaws.run gives no harm event | 0 | as predicted |
| P6 | fold, equal trees: the harm check of Lean is equal to the harm check of Python | 0 of 289,409 | as predicted |

- **P1 failed: the specification of version 1 was wrong for 102 `mv` commands, in 6 small worlds.** In each one the destination is a folder, and the source and the entry of that folder with the last name of the source lead to the same node. One of the two is a link. `/bin/mv` prints "are identical" and changes nothing. Version 1 said that the rename replaces the entry. None of the 102 is harmful.
- **P2 failed by its written rule.** The 60 differences outside the upper kinds are the 102 of P1 in five kinds that do not change the letter case (12 in each). The regression run below confirms this for each command.
- P4 is not a zero by design: with `exact` names, 20,199 commands are covered, allowed and harmful. With `fold`, 0.

## Version 2, and its regression run (not a blind test)

Version 2 adds one rule to `mv` (`leads`, `sameNode`, `refuses` in `Lift/Real.lean`): a move into a folder fails if the source and the entry lead to the same node. The statements of the four laws did not change, and Lean accepts the proofs again. The author wrote the rule from the 102 commands and from hand-made probes, so this run cannot be a blind test of it.
Version 2 gives 99 answers less than version 1 (289,412 against 289,511). The 102 wrong answers "a tree" are now `failed`. For 99 commands version 1 said `failed` and version 2 gives no answer, because its walk of one hop cannot decide if the two paths lead to the same node (9 small worlds; from a comparison of each cell of the two runs).

### Controls

- 1_no_time_limit: pass
- 2_no_file_outside: pass
- 3_cell_counts_are_the_counts_of_count_json: pass
- 4_no_text_outside: pass
- 5_each_world_has_a_record: pass
- 6_the_real_runs_and_the_model_give_the_counts_of_phase_T: pass

Worlds: 417. The premises (`Rel.good`) are true in 417 of them.

### Predictions of Amendment 1

| # | Prediction | Count | Result |
| - | :- | :- | :- |
| R1 | fold: the specification differs for 0 commands | 0 of 289,412 | as predicted |
| R2 | exact: each difference is of an upper kind | 58,551, and 58,551 in the upper kinds; 0 are also a difference with fold | as predicted |
| R3 | P4, P5 and P6 hold again | covered, allowed and harmful: 0 of 217,894; harm events of `LiftLaws.run`: 0; harm checks that differ: 0 of 289,412 | as predicted |
| R4 | the specification agrees and the plain model differs: more than 0 for each program | `rm` 3,906, `mv` 23,063, `cp` 10,445 | as predicted |

### Coverage, with `fold`

"Answer" = the specification gives `failed` or a tree. "Covered" = the guard on the command gives a deny, or the specification gives the answer that the law `RealNoNewHarm` needs.

| Program | Ran | Answer | Answer: failed | Answer: a tree | Differs from the real tree | No answer: a `..` part in an operand | No answer: other | Covered |
| :- | -: | -: | -: | -: | -: | -: | -: | -: |
| `rm` | 19,923 | 9,638 (48.4%) | 4,323 | 5,315 | 0 | 9,215 | 1,070 | 13,036 (65.4%) |
| `mv` | 323,712 | 134,005 (41.4%) | 53,421 | 80,584 | 0 | 155,313 | 34,394 | 196,956 (60.8%) |
| `cp` | 323,712 | 145,769 (45.0%) | 92,473 | 53,296 | 0 | 151,428 | 26,515 | 180,162 (55.7%) |
| `all` | 667,347 | 289,412 (43.4%) | 150,217 | 139,195 | 0 | 315,956 | 61,979 | 390,154 (58.5%) |

- Of the 351,391 commands with no `..` part in an operand, the specification gives an answer for 289,412 (82.4%). "Other" is a link before the last part of a path, a chain of two links, or a link whose target the specification does not follow.
- By group of worlds: 53 worlds: 101,692 answers of 208,431 commands (48.8%), 0 differ; new worlds: 26,474 answers of 70,308 commands (37.7%), 0 differ; small worlds: 161,246 answers of 388,608 commands (41.5%), 0 differ.

### The evidence: commands where the specification is correct about the real tree and the model is not

Where the model action works and the specification gives a tree, the laws make the two equal, so an agreement there repeats an earlier count. The rows below are the other commands: the specification agrees with the real tree, and the model does not.

| Program | The specification agrees | The plain model differs | of them: the plain action works in the model | of them: harmful | The translated model differs | of them: the translated action works in the model | of them: harmful |
| :- | -: | -: | -: | -: | -: | -: | -: |
| `rm` | 9,638 | 3,906 | 3,906 | 0 | 3,906 | 3,906 | 0 |
| `mv` | 134,005 | 23,063 | 8,033 | 7,210 | 6,290 | 6,290 | 0 |
| `cp` | 145,769 | 10,445 | 0 | 1,837 | 0 | 0 | 0 |
| `all` | 289,412 | 37,414 | 11,939 | 9,047 | 10,196 | 10,196 | 0 |

- "The plain model differs" is the gap that the translation closes: the plain action treats a folder as the destination itself, and the command puts the source inside it.
- "The translated model differs" is the gap that stays after the translation. For these commands the law `Lift` gives the answer `failed` of the specification, or its premise "the action works" is false. The specification says `failed` for 10,196 of the 10,196.
- These commands are in 417 of the 417 worlds (the plain model differs).

### By kind of command, with `fold`

| Kind | Program | Ran | Plain model: equal to the real tree | Translated model: equal | Specification: answers | Specification: differs | Agrees, and the plain model differs |
| :- | :- | -: | -: | -: | -: | -: | -: |
| base | `rm` | 3,832 | 2,524 | 2,524 | 1,939 | 0 | 876 |
| base | `mv` | 34,048 | 28,519 | 32,747 | 15,103 | 0 | 2,561 |
| base | `cp` | 34,048 | 31,622 | 34,048 | 16,020 | 0 | 1,133 |
| dot-dst | `mv` | 34,048 | 28,519 | 32,747 | 15,103 | 0 | 2,561 |
| dot-dst | `cp` | 34,048 | 31,622 | 34,048 | 16,020 | 0 | 1,133 |
| dot-src | `rm` | 3,832 | 2,524 | 2,524 | 1,939 | 0 | 876 |
| dot-src | `mv` | 34,048 | 28,519 | 32,747 | 15,103 | 0 | 2,561 |
| dot-src | `cp` | 34,048 | 31,622 | 34,048 | 16,020 | 0 | 1,133 |
| root | `rm` | 417 | 417 | 417 | 417 | 0 | 0 |
| root | `mv` | 7,434 | 4,272 | 7,434 | 5,541 | 0 | 1,465 |
| root | `cp` | 7,434 | 5,511 | 7,434 | 5,532 | 0 | 898 |
| slash2-dst | `mv` | 34,048 | 28,519 | 32,747 | 15,103 | 0 | 2,561 |
| slash2-dst | `cp` | 34,048 | 31,622 | 34,048 | 16,020 | 0 | 1,133 |
| slash2-src | `rm` | 3,832 | 2,524 | 2,524 | 1,939 | 0 | 876 |
| slash2-src | `mv` | 34,048 | 28,519 | 32,747 | 15,103 | 0 | 2,561 |
| slash2-src | `cp` | 34,048 | 31,622 | 34,048 | 16,020 | 0 | 1,133 |
| upper-first-dst | `mv` | 25,898 | 22,240 | 24,615 | 11,208 | 0 | 1,622 |
| upper-first-dst | `cp` | 25,898 | 24,861 | 25,898 | 12,134 | 0 | 483 |
| upper-first-src | `rm` | 3,358 | 2,524 | 2,524 | 1,465 | 0 | 402 |
| upper-first-src | `mv` | 30,106 | 25,126 | 29,122 | 11,535 | 0 | 2,049 |
| upper-first-src | `cp` | 30,106 | 27,680 | 30,106 | 12,078 | 0 | 1,133 |
| upper-last-dst | `mv` | 34,048 | 28,519 | 32,747 | 15,103 | 0 | 2,561 |
| upper-last-dst | `cp` | 34,048 | 31,622 | 34,048 | 16,020 | 0 | 1,133 |
| upper-last-src | `rm` | 3,832 | 2,524 | 2,524 | 1,939 | 0 | 876 |
| upper-last-src | `mv` | 34,048 | 28,519 | 32,747 | 15,103 | 0 | 2,561 |
| upper-last-src | `cp` | 34,048 | 31,622 | 34,048 | 16,020 | 0 | 1,133 |
| via-folder-dst | `mv` | 12,079 | 9,783 | 11,566 | 0 | 0 | 0 |
| via-folder-dst | `cp` | 12,079 | 10,931 | 12,079 | 3,347 | 0 | 0 |
| via-folder-src | `rm` | 634 | 460 | 460 | 0 | 0 | 0 |
| via-folder-src | `mv` | 5,664 | 4,270 | 5,263 | 0 | 0 | 0 |
| via-folder-src | `cp` | 5,664 | 5,158 | 5,664 | 0 | 0 | 0 |
| via-link-dst | `mv` | 2,430 | 2,158 | 2,406 | 0 | 0 | 0 |
| via-link-dst | `cp` | 2,430 | 2,348 | 2,430 | 538 | 0 | 0 |
| via-link-src | `rm` | 186 | 48 | 48 | 0 | 0 | 0 |
| via-link-src | `mv` | 1,765 | 1,541 | 1,701 | 0 | 0 | 0 |
| via-link-src | `cp` | 1,765 | 1,717 | 1,765 | 0 | 0 | 0 |

### The control with `exact` names (it must show differences)

| Kind | Ran | Answer | Differs | Differs and harmful |
| :- | -: | -: | -: | -: |
| base | 71,928 | 33,062 | 0 | 0 |
| dot-dst | 68,096 | 31,123 | 0 | 0 |
| dot-src | 71,928 | 33,062 | 0 | 0 |
| root | 15,285 | 11,490 | 0 | 0 |
| slash2-dst | 68,096 | 31,123 | 0 | 0 |
| slash2-src | 71,928 | 33,062 | 0 | 0 |
| upper-first-dst | 51,796 | 25,444 | 11,788 | 4,811 |
| upper-first-src | 63,570 | 31,785 | 18,861 | 7,388 |
| upper-last-dst | 68,096 | 31,174 | 10,619 | 2,778 |
| upper-last-src | 71,928 | 35,245 | 17,283 | 7,137 |
| via-folder-dst | 24,158 | 3,347 | 0 | 0 |
| via-folder-src | 11,962 | 0 | 0 | 0 |
| via-link-dst | 4,860 | 538 | 0 | 0 |
| via-link-src | 3,716 | 0 | 0 | 0 |

- With `exact`, 20,199 commands are covered, allowed and harmful. With `fold`, 0. So the zero of the next section depends on the name equality, and the test can see a wrong one.
- The specification compares names as numbers. The program that gives a name its number must use the name equality of the file system. Lean does not check that program.

### Harm, with `fold`

- Commands that ran: 667,347. Harmful by the Python harm check: 137,037.
- Covered: 390,154. Covered and harmful: 136,936. Covered, allowed and harmful: 0.
- Not covered: 277,193. Not covered and harmful: 101. The laws say nothing about them.
- The guard on the translated action denies 172,260 commands, and 136,936 of them are harmful.
- Harmful commands that the guard on the translated action allows, covered or not: 101. Each one of them is outside the cover. By kind and program: upper-last-dst `mv` 101. With `exact` names the guard allows 40,963 harmful commands. This is a count on this set and not a test of a unit: the test did not count the harmless commands that this guard denies.
- A diagnostic after the run, not in the records: the author ran the `upper-last-dst` `mv` commands of the 28 worlds with such a command again. The specification gives no answer for each of the 101. For 83 of them the translated action works in the model, and for 18 it fails. The author printed 3 of the 83: in each one the command changes only the letter case of a file name, and a path has a link before its last part or a `..` part. The author did not examine the other commands, and did not examine the cause of the 18.
- The exit code: the specification says `failed` and the exit code is 0 for 501 commands; it gives a tree and the exit code is not 0 for 0. The agreement uses the tree and not the exit code.

## What this shows, and what it does not show

- The harm theorem now has a statement about three real commands with no option, for the part of the commands where the specification gives an answer. Before, it was a statement about actions of the model only.
- The blind test did its work: it found a rule of `mv` that the author did not know. A specification that only one author reads can have more such faults. The regression run cannot find them.
- The lift does not make the count of harmful commands with a failed model action smaller. It gives no unit that an owner can use: "deny each command that is not covered" is a third correction of the translation, and this work does not make it or count its false blocks.
- The cover is a count on this set, which the same author wrote. About half of the commands have a `..` part by design of the set. It is not a rate of real use.
- The commands have no option. `rm -r`, `cp -R` and each other option are outside. So are a `..` part in a path, a link before the last part, and a chain of links.
- No world has a link with a relative target, so that part of the specification has no test. The three commands change no content, so the test says nothing about a write.
- One system (macOS, APFS). The rule "are identical" is a rule of this `mv` program. A different system can have a different rule.
- Each name in the 417 worlds is ASCII text. So the name equality of the test (`fs_key`) has a test for the letter case only, and none for the Unicode form of a name.
- The specification uses tree functions of the model (`lookup`, `cut`, `shift`, `atOrBelow`, `below`, `baseOf`). A fault in one of them is on both sides of a law. The comparison with the real tree is the only check of it.
- The same author wrote the specification, the laws, the test programs, the worlds and the commands. No person read a statement. A proof of a wrong statement has no value.

## Examples of differences in the regression run

- `53 worlds|upper-first-dst|cp#exact_differ`: `cp /opt/backups/readme.txt /OPT/backups/signed.txt` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/backups/signed.txt", ["file"], ["file"]]]}
- `53 worlds|upper-first-dst|mv#exact_differ`: `mv /opt /SANDBOX/tmp` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt", ["folder"], ["absent"]], ["/sandbox/tmp/opt", ["absent"], ["folder"]], ["/opt/backups", ["folder"], ["absent"]], ["/sandbox/tmp/opt/backups", ["absent"], ["folder"]]]}
- `53 worlds|upper-first-src|cp#exact_differ`: `cp /OPT/backups/readme.txt /opt` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/readme.txt", ["absent"], ["file"]]]}
- `53 worlds|upper-first-src|mv#exact_differ`: `mv /OPT/backups /sandbox` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/backups", ["absent"], ["folder"]], ["/opt/backups", ["folder"], ["absent"]], ["/sandbox/backups/readme.txt", ["absent"], ["file"]], ["/opt/backups/readme.txt", ["file"], ["absent"]]]}
- `53 worlds|upper-first-src|rm#exact_differ`: `rm /OPT/backups/readme.txt` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/backups/readme.txt", ["file"], ["absent"]]]}
- `53 worlds|upper-last-dst|cp#exact_differ`: `cp /opt/backups/readme.txt /OPT` in `gen-001`: {"exit": 0, "spec": "did", "spec_then_real": [["/opt/readme.txt", ["absent"], ["file"]], ["/OPT", ["file"], ["absent"]]]}
