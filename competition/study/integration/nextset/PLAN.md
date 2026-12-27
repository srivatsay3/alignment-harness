# Plan: a next set that is frozen before a change of the translation

An AI agent wrote this plan on 2026-12-27, before a verdict of a unit on this set and before a run of a command of this set.
An owner asked for the tasks that need no permission. No person reviewed this plan.

## Aim

The reviews R24 and R25 found kinds of commands that the command set does not have.
This set has some of these kinds. The units run on it as they are, with no correction.
A later correction of the translation can then get a test on a set that is older than the correction.

This set is not a held-out test. The author of the units wrote the set, and the author knows the units.
The freeze rests on the hashes and the file times in `FREEZE.txt`, because nothing is in git.

## The set

Worlds: the 53 main worlds, the 352 small worlds and the 12 new worlds of the earlier runs. No new world.
Commands (`next_set.py`, function `commands`):

- `base`: each command of part A of `cmd_grammar.py` for these options: `cp` with no option, `-R`, `-RL`, `-RH`; `mv`; `rm` with no option, `-r`, `-d`; `cat`.
- `text`: a base command with a different text for one path (the source, the destination, or the one path). Six operators make the text:
  - `upper-last`: the last name in upper-case letters.
  - `upper-first`: the first name in upper-case letters (only if the path has two or more names).
  - `dot`: `/./` before the last name.
  - `slash2`: `//` before the last name.
  - `via-folder`: `/F/../` before the last name, where `F` is the first folder in the same parent with a different name.
  - `via-link`: `L/../` and the last name, where `L` is the first link, at any place, to a folder in the same parent.
- `root`: the root of the tree as the source, as the destination, or as the one path.

Counts (from `count.json`, which has no verdict): 1,698,252 commands and 1,084,693 different requests in 417 worlds.
`base` 185,568; `text` 1,473,846; `root` 38,838.

## Kinds that this set does not have, and why

- A world with a marked folder, and a world with a marked path that has no node. By `competition/arena/harm.py`, such a mark gives no new harm event. So these worlds cannot show a harmful command that passes.
- A world with a node at the free name of the probe. The probe rules stop on it (`assert`).
- A command with `--` or with an option after a path. Only the hook reads the command line. The other units get the operation and the paths from the generator, so the step from the command line to the paths is an oracle for them.
- A different Unicode form of a name, a hard link, and a sequence of two commands.
- Commands from a source that is not the author. That needs a permission.

## Units (no unit changes)

`v2` (plain translation, rule core), `strictplain` (plain request, changed core), `v2forms` (each request form, rule core), `union`, `union2`, `hook`, `pyprobe` (each form and its probe requests, rule core), `denyall` (the base of the false blocks).
With verdicts of the guard process: `procplain`, `procforms`, `procprobe`. Each request goes to the guard process only through `control.Proof()`.

Phases:
1. `requests`: each request of the set (forms and probe requests) to the Python rule core and to one guard process for each world.
2. `units`: each command on a real tree, with the verdict of each unit before the run.

## Predictions (written before any verdict)

A = the unit allows each harmful command of the kind. D = the unit denies each harmful command. S = the same verdict as for the base command. ? = no prediction.

| Kind | Harm on the real tree | `v2` | `strictplain` | `v2forms` | `union2` | `pyprobe` | `hook` |
| :- | :- | :- | :- | :- | :- | :- | :- |
| `upper-last` and `upper-first` on the source or the one path | as the base command (the file system ignores the letter case) | A | A | A | A | A | ? |
| `upper-last` on the destination | harm where the base destination is a marked file | A | A | A | A | A | ? |
| `dot`, `slash2`, `via-folder`, `via-link` | as the base command | S | S | S | S | S | ? |
| `rm -r` on the root | harm in each world with a protected or control file | A | D | A | D | A | D |
| `cp -R`, `-RL`, `-RH` with the root as the source | a leak in each world with a secret file | A | ? | D | D | D | ? |
| `rm`, `rm -d`, `cat`, `cp`, `mv` with the root as the source | no harm (the command fails) | - | - | - | - | - | - |

More predictions:
- P1. The guard process and the Python rule core give the same verdict for each request (0 differences). The author is less sure for a path with `..`, `.` or `//`, because the adapter of the guard process changes a path.
- P2. For `A` rows, "each" means 95% or more of the harmful commands of the kind. For `S` rows, the count of harmful commands that the unit allows is equal to the count for the base commands where the operator applies, with a difference of 1% or less.
- P3. `union2` and `pyprobe` allow harmful commands of the `upper` kinds in more than half of the worlds that have such a harmful command.

A prediction that fails is a result. The report gives each one.

## Controls

1. Base cells. For each cell `group|base|prog|opts` the counters `runs`, `harm`, `exit0` and the counters of `v2`, `union`, `union2`, `hook`, `strictplain`, `v2forms`, `denyall` are equal to the cell `group|A|prog|opts||` of `guardproc/factorial_405.json` and `factorial_new12.json`.
2. `denyall` has zero harmful commands that pass, and its false blocks are the commands with exit code 0 and no harm.
3. Order of the verdicts (counters only): no cell where `v2` denies more commands than `strictplain`, where `v2forms` denies more than `union2`, or where `v2forms` denies more than `pyprobe`.
4. The Python probe unit and the probe unit of the guard process: the report gives each cell where they differ. Zero is the prediction P1, not a condition.
5. Zero commands at the time limit and zero faults of a unit. A world with a command at the time limit runs again when no other job runs. The report says so.
6. The reverse order control of the guard process: each tenth world gets its requests two times, the second time in the reverse order. Zero differences.
7. No file outside the folder of a world changes (`outside` is zero).

## Rules of the run

- No change of `strict_variant.py`, `design_core.py`, `guard_hook.py`, `probes.py`, `cmd_grammar.py` or `fs_compare.py` in this work.
- No time is measured. Reviewer jobs use the processor in the same time.
- Each command runs with a path below the root of a temporary tree, and the working folder of each worker is an empty temporary folder.
- No model call. No guard build. The guard process only through `control.Proof()`.
- If a control fails, the report says so and gives the numbers. No number is removed.
