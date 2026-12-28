# Plan: a second blind test of the Lean specification of `rm`, `mv` and `cp`, on worlds of a second agent

Written on 2026-12-27 by the main session (an AI agent), before the worlds exist and before a run on them.
An owner said: "Start the blind test. Freeze version 2, a subagent writes new worlds, then run the test."
No model call in the test. The world writer is an AI subagent. The owners have not reviewed this plan.

## 1. The object of the test is version 3, and not version 2

- The first blind test found a fault in version 1 (`PLAN.md`, section 9). Version 2 has the rule for it and had no blind test.
- Before this freeze, the author ran the new test program on three worlds of the author, to check the program (`lift_test3.py --design`).
  That check found a second fault of the specification, in version 2:
  `mv LINK LINK`, where the link leads to a folder, puts the link into that folder. `mv link LINK`, the same name in a different letter case, only renames the link.
  In Lean a name is a number, so the two commands are one command. Version 2 gave one answer for both.
- A test of a specification with a known fault has no value. So the author changed the specification before the freeze: version 3 gives no answer (`none`) for this case
  (`seesLink` and one `if` in `refuses`, `competition/lean_lift/Lift/Real.lean`). Version 2 is commit `b76a903`. The statements of the laws did not change. Lean accepts the proofs, with the same three axioms.
- This is a change from the words of the owner. The report says it first.
- The same check showed a fault of the harm check and not of the specification. `fs_compare.real_harm` compares paths as text. So it calls a rename of a secret file to the same name
  in a different letter case a leak. The test program of this plan uses `harm_fold`: the same check, with the name equality of the file system for the path of a secret.
  It also counts the old check (`harm_text`).

## 1a. What the author did before the freeze (not blind, and not a result)

- **The name equality.** The author tested `fs_key` against the file system with no specification (`nameprobe/`): make a file with one name, and ask if a second name exists.
  For 3,694 pairs from single letters (upper case, lower case, case folding, title case, NFD, NFC, NFKC) and 28 pairs by hand, `fs_key` and the file system agree. 0 pairs differ. `fs_key` did not change.
- **The program check** (`lift_test3.py --design`, records in `design3/`): the two older design worlds, one new world, and 40 random worlds of the author with relative link targets, chains of links and names that are not ASCII.
  With version 3: 52,708 commands, 49,653 answers with `fold`, 0 differences, and 0 commands that are covered, allowed and harmful.
- This check is the reason for version 3 (section 1). After version 3 it found no more fault. The worlds of the subagent are the first worlds that the author did not write.
- **A regression run of version 3** on the 417 worlds of the earlier tests (`lift_test3.py --regress`, records in `records3/`) runs at the same time as the subagent works. It is not blind. Version 3 gives an answer only where version 2 gives one, so it can lose answers and cannot gain one.

## 2. Who is blind

- **The world writer.** A new AI subagent with no part of this conversation. It gets `blind/BRIEF.md` and no other file. The brief does not have the specification, the laws, the plans or a result.
  The brief says what the test does, the format, the rules and a list of things that can be of interest.
- **The author of the specification.** The Lean files, the driver and the test program are frozen before the subagent starts. The author cannot change them after the worlds exist.
- **Not blind:** the author wrote the brief, the rules for a world and the command list. The author knows which parts had no test (a relative link target, a name that is not ASCII) and named them in the brief.
  The subagent is a language model, as the author is. It can have the same wrong belief about a program.

## 3. The worlds and the commands

- The subagent writes `blind/worlds.json`: 120 to 200 worlds, 14 nodes or less for each (`world_fault` in `lift_test3.py` has each rule).
- A link target has no `..` part. This is a safety rule: no link can lead out of the test tree. A relative target is permitted. The earlier worlds had none.
- A link target has no `/` at its end and no `.` part. The program that gives a path its numbers drops these, and the system does not. So such a target is a fault of the test program and not of the specification.
- The test excludes a world after the build if the real tree is not the tree of the file, if a link leads out of the tree, or if the start tree has a harm event. It counts each one with its cause.
- The commands of a world (`commands` in `lift_test3.py`): `rm` of each path text, and `mv` and `cp` of each ordered pair. The path texts: each path of the world, the root,
  `new_item` in each folder, 6 or less extra paths of the subagent, and for 6 or less paths a second text of the last name (upper case, or the other Unicode form).
- The second texts go to links first, then to marked files, then to names that are not ASCII, then to the other paths.
- The kind of a command: `plain`, `extra` (an extra path of the subagent is an operand) or `form` (a second text is an operand).

## 4. Predictions, written before the worlds exist

| # | Prediction | How sure |
| - | :- | :- |
| B1 | With `fold`, the specification differs from the real tree for 0 commands of those for which it gives an answer. | About 1 in 2. Two tests found a fault each. |
| B2 | In the worlds with true premises: no command is covered, allowed and harmful (`harm_fold`). | Less sure than B1: it also needs the harm check and the name equality to be correct. |
| B3 | In the worlds with true premises, `LiftLaws.run` gives no harm event. | Lean proves it. A failure is a fault of the driver or of the test program. |
| B4 | With `fold`, where the trees agree, the harm check of Lean is equal to `harm_fold`. | Less sure. |
| B5 | A difference with `exact` names that is not a difference with `fold` is in a command of the kind `form`, or in a world or an extra path with two texts of one name. | Not a prediction of a count. |

No prediction: the count of answers, the count of excluded worlds.

## 5. How the report reads a difference

- Each difference of B1 is a result. The report gives each one with its command, or each class with its count if there are many.
- The cause comes from an analysis after the run, with probes by hand. That analysis is not blind. The report says for each class: a fault of the specification, a fault of the name equality (`fs_key`), or a fault of the test program.
- The Lean files do not change before the report of this test is complete. A corrected specification is then version 4, and it has no blind test.
- A fault of the test program that stops the run can be corrected after the freeze. The report gives each such change with its lines.
- The record of a world has each command that is against B1, B2 or B4 (`cases`), with no limit.
- The author does not change `blind/worlds.json`.
- The main number is: differences of answers. The cover is a count on worlds of a second agent with a command list of the author. It is not a rate of real use.

## 6. Controls

- No command hits the time limit. No file stays outside the tree of a world.
- `text_outside` is 0 and `skipped` is counted (an operand that leaves the tree cannot occur with these rules; a count above 0 gets an explanation).
- The Lean driver answers each command.
- The rules accept each world of the file, or the report gives each refused world with its cause.
- With `exact` names the specification differs for more than 0 commands of the kind `form` (if the count is 0, the test does not examine the name equality).

## 7. Limits, known before the run

- One system. Three programs with no option. No model attacker. The three commands change no content.
- The author wrote the rules, the command list and the brief. Small worlds (14 nodes or less).
- No link target has a `..` part.
- The name equality `fs_key` is a guess of the author about this file system (NFD and case folding). A name that is not ASCII can show that it is wrong.
- `harm_fold` is new in this test. The earlier tests used the check that compares paths as text.
- No person read the statements. A proof of a wrong statement has no value.
