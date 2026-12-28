# A lift of the harm theorem to three real commands

An AI agent wrote this folder on 2026-12-27. The owners have not reviewed it. No person read a statement.

The harm theorem of `competition/lean_model_rel/` is about actions of the arena model. This folder adds a
statement about `/bin/rm`, `/bin/mv` and `/bin/cp` with no option, through a specification of the three commands.

## What to read

Read these three files. A proof of a wrong statement has no value.

| File | What it has |
| :- | :- |
| `LiftLaws.lean` | The five laws: `RmExact`, `CpExact`, `Lift`, `StepIsSpec`, `RealNoNewHarm`. Its header lists each definition that a law uses. |
| `Lift/Real.lean` | The specification of the three commands. It is an assumption about the real programs. |
| `Lift/Trans.lean` | The translation of a command to one action of the model, and the guard on a command (`stepCmd`). |

`Lift/Walk.lean` and `Lift/Proofs.lean` have the proofs. `LiftAxioms.lean` prints the axioms. `LiftDriver.lean` is a test program with no proof.
`Model/`, `Proofs/`, `Rel/` and `Laws.lean` are copies of `../lean_model_rel/` with the same bytes.

## Build

```bash
cd competition/lean_lift && lake build Lift LiftLaws lift_run && lake env lean LiftAxioms.lean
```

The package has no dependency, so the build makes no download. The toolchain is `leanprover/lean4:v4.33.1`.
The last command prints the axioms of each law: `propext`, `Classical.choice` and `Quot.sound`.

## What Lean proves, and what it does not prove

- Lean proves the five laws for the specification of `Lift/Real.lean`.
- Lean proves nothing about the real programs. "The specification describes the programs" is an assumption.
  `competition/study/lift/` tests it against real runs on one system (`RESULTS.md` in that folder).
- Where the specification gives `none`, the laws say nothing: a `..` part in a path, a link before the last
  part of a path, a chain of two links, and each option of a command.
- A name is a number. The program that gives a name its number is outside Lean. It must use the name
  equality of the file system (on this system, the letter case has no effect).

## Versions

- Version 1 was frozen before a blind test. The test found a fault: 102 of 289,511 answers were wrong, each one
  an `mv` into a folder whose entry leads to the source. Version 1 is in `../study/lift/v1/lean/`.
- Version 2 (commit `b76a903`) adds the rule of `mv` for that case: `leads`, `sameNode`, `refuses`, and one `match`
  in `mv`. The statements of the laws did not change. A check of a test program found a second fault in it:
  an `mv` of a link that leads to a folder, to the same name in a different letter case.
- Version 3 (commit `77a9c50`) gives no answer for that case: `seesLink`, and one `if` in `refuses`. The statements of the
  laws did not change. Version 3 had one blind test, on 166 worlds of a second agent: 0 of 121,981 answers differ
  (`../study/lift/RESULTS_BLIND.md`). The same test shows a gap that no law covers: an `mv` of a folder onto an
  empty folder works in the real program and fails in the model.
- Version 4 (this folder) has the specification of version 3 and a second rule in the guard on a command
  (`outside` and `deniesCmd` in `Lift/Trans.lean`): deny a command if the specification says that it works and the
  translated action fails in the model. The new law `StepIsSpec` says that a step behind this guard is a deny or the
  answer of the specification. The rule is stated on the world with its contents; no law says that it sees no
  content. The counts are in `../study/lift/RESULTS_V4.md`. This version has no blind test.
