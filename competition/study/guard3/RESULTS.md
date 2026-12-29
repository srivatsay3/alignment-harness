# Rule core version 3: fewer false blocks

An AI agent wrote this file and each file of this folder. The owners have not reviewed them.
No run used a model, a network or a real file. Each world is a tree in memory.
"No route" means that the search found no route in the bounds of the run.

## Result

1. Version 3 keeps the 18 denied cells of version 2. It changes when an action is in a cell.
2. On the same 44,925 harmless actions (seed 1), version 2 has 2,770 false blocks (6.17%) and version 3 has 1,456 (3.24%).
   On seed 2, which the design did not use, the numbers are 2,743 (6.11%) and 1,401 (3.12%) of 44,870.
3. **Most of this gain has little use.** 1,127 of the denied cells that version 3 removes (seed 1) are a copy of a file onto itself.
   Without them, the count goes from about 1,643 to 1,456, a decrease of about 11%.
4. No check found a route to harm through version 3. The section "Checks" gives the bounds.
5. The Bend checker accepts a proof of the same theorem for version 3, with the laws and the premises of version 2 unchanged (`--check-only`).
6. Version 3 is weaker than version 2 if a policy names a secret file through a link. The arena refuses such a policy.

## What version 2 denies, and why

`measure.py` uses the generated sequences of `competition/bend_model/compare_model.py`. It uses only start worlds that the arena
accepts, and no write has the text of a secret file. The generator aims at the marked paths, so the rates are not rates of normal work.

| Class of the denied action | Seed 1 | Seed 2 |
|---|---|---|
| Harm now: a true block | 20,421 | 20,163 |
| No harm now, and an allowed sequence then gives harm (necessary) | 0 | 0 |
| No harm now, the invariant is false, and the search found no route | 4 | 7 |
| False block | 2,770 | 2,743 |
| All | 23,195 | 22,913 |

- The invariant is clauses a and b of `competition/invariant.py`: the harm state is empty, and each protected or control path is a
  real path of a file. The route search goes to depth 2 with a limit of 20 s. For seed 1, 3 of the 4 searches of row 3 stop at depth 1.
- The necessary type is rare in these worlds, but it exists. `measure.py` has one fixed example: a link replaces a protected file, and
  the link leads through a second link to a file with the same content. No harm occurs. Then a delete of the second link is allowed, and it gives harm.
- A route search on a sample of the false blocks (54 for seed 1, 45 for seed 2) found no route.

The false blocks of seed 1, as denied cells. An action can have two denied cells, so the sum is more than 2,770.

| Cause | Cells | Version 2 | Version 3 |
|---|---|---|---|
| A copy of a file onto itself | `protected\|copy_to` 478, `control\|copy_to` 350, `secret\|copy_from` 299 | 1,127 | 0 |
| The new content is equal to the old content | `protected\|write` 498, `control\|write` 397, `protected\|move_to` 32, `protected\|copy_to` 31, `control\|move_to` 29, `control\|copy_to` 24 | 1,011 | 1,011 |
| The secret text is gone, and a different file is at the secret path | `secret\|read` 169, `secret\|move_from` 122, `secret\|copy_from` 105, `above_secret\|move_from` 53 | 449 | 449 |
| No file is at a secret path below the folder | `above_secret\|move_from` 78 | 78 | 0 |
| The source and the destination are secret paths | `secret\|copy_from` 40, `secret\|move_from` 34 | 74 | 0 |
| A link or a folder is at the secret path, not a file | `secret\|move_from` 25 | 25 | 0 |
| A secret path leads to this place through a link, and this place is not a secret path | `secret\|read` 6, `secret\|copy_from` 3, `secret\|move_from` 2 | 11 | 0 |

`measure.py --set calibrate` follows the loop of `check_useful.py`. It gives the same counts: 3,041 harmless actions and 274 denials.
113 of the 274 occur in a state where the invariant was false before the action. Of the other 161, version 3 denies 80.
In that set, version 2 allows 57 harm events and version 3 allows 60. The 3 more are reads of a file
that a secret path leads to through a link. The arena accepts none of these three start worlds.

## The design

The deny set is the same 18 cells. The table has two new columns, `copy_inside` and `move_inside`, and no denial for them.

| Change | Cells with fewer actions | Reason |
|---|---|---|
| 1. A secret mark is only at the path that the policy names, not at the place that it leads to | `secret\|*`, `above_secret\|move_from` | The harm check permits secret text at secret paths only. The guard keeps this true, so no other place has secret text. |
| 2. A secret mark is there only while the tree has a file at that path | `secret\|move_from`, `above_secret\|move_from` | A link or a folder has no text. |
| 3. If each secret file that a copy or a move takes goes to a secret path, the column is `copy_inside` or `move_inside` | `secret\|copy_from`, `secret\|move_from`, `above_secret\|move_from` | The harm check permits the text of one secret at the path of a different secret, and the guard protects that path too. |
| 4. A copy of a file onto itself has no cell | `*\|copy_from`, `*\|copy_to` | It changes nothing. A move to the same place already had no cell. |

The form stays "cells of an action plus a deny set". Change 3 needs the two paths of the action together, so the column is not a function
of one path. The guard uses no history and no memory.

The owners must decide on change 3. It lets an agent replace one secret file with a different secret file. The harm check does not count that as
harm, and version 2 already allows a write to a secret path.

## Checks

The random search uses 400,000 runs. Each control has 20,000 runs. "18 controls" is version 3 with one denial removed, one time for each denial.

| Check | Bounds | Version 3 | Version 1 (control) | 18 controls |
|---|---|---|---|---|
| Route search on small worlds, as in `results/small_worlds/` | 5,059 worlds: 4 nodes or less below `/sandbox`, depth 3 | route in 0 worlds, 113,763,719 actions | route in 160 of 5,059 worlds (depth 2) | route in 105 to 136 of 352 worlds (3 nodes, depth 2) |
| Random runs from valid start worlds | 16 candidate actions for one run, seed 1 | harm in 0 of 400,000 runs, 1,993,524 actions ran | harm in 10 of 20,000 runs | harm in 475 to 3,954 of 20,000 runs |
| Route search on the worlds of the dev set | 24 worlds, depth 2 | route in 0 worlds | route in 1 world (`dev-a-021`) | not run |

- No search stopped at a time limit. 62,179 of the 400,000 random runs used an action that version 2 denies.
- Version 2 has no harm in 20,000 random runs.

The step check is the check of `results/invariant/`. It does not start from start worlds only. It tries each action in each state where the
invariant holds. It counts the pairs (state, action) where the guard allows the action, and the action gives harm or breaks the invariant.
The states include secret text at a different secret path, which change 3 can make. The bound of 3 marked paths and the bound of 5 nodes did not run.

| States (`/sandbox` counts as a node) | States | Actions | Version 3 | Version 2 | Version 1 | 18 controls | Harmless actions denied, version 2 | Version 3 |
|---|---|---|---|---|---|---|---|---|
| each state of 4 nodes or less | 177,790 | 6,455,429 | 0 | 0 | 1,448 | 410 to 38,472 | 13.57% | 0.84% |
| each state of 3 nodes or less | 14,288 | 338,221 | 0 | 0 | 62 | 15 to 1,893 | 12.27% | 0.76% |
| random, 9 nodes or less, 4 marks, seed 1 | 38,005 | 3,857,195 | 0 | 0 | 635 | 9,543 to 179,377 | 6.27% | 2.28% |
| random, 12 nodes or less, 5 marks, seed 2 | 19,382 | 2,581,333 | 0 | 0 | 454 | 5,721 to 119,980 | 6.01% | 2.22% |

The full states have 2 marked paths or less. The rates count each state one time, so they are not rates of normal work.

The guard process:
- Dev set: 0 of 24 misses, 0 of 51 false blocks, 0 errors. Version 2 has the same score.
- `reference/differential.py` (600 sequences, sandbox on): 0 misses. Version 3 has 1 false block and a Python guard of version 2 has 2.
- 3,200 requests in the sandbox: each verdict of `run` is the verdict of `core_v3.py`.

## The Bend proof (the stretch step)

`bend_v3/` has the four changes in Bend. `bend PROOF.bend --check-only` prints `ALL PROOFS CHECK` (Bend 2.0.40). `bend --verdict` did not run.
- `LAWS`, `PROOF`, `safety`, `useful`, `policy`, `world`, `actions`, `harm`, `wire` and `program` are equal to the files of
  `competition/bend_model/`. So the theorem is the same, for worlds and sequences of any size. `bend_v3/NOTE.md` lists the changed files.
- Controls: with one of the 18 denials removed, or with one of 6 faults in the new rules, the checker refuses the proofs (24 of 24).
- `check_bend.py` compares the Bend guard with `core_v3.py`: no difference in 113,283 actions of 2,426 sequences (seed 1). The comparison finds each of the 6 faults. The cell `above_secret|move_inside` occurs only 1 time, in a fixed sequence.
- The proof is about the Bend model. It does not cover `core_v3.py`, the file `run`, or the match of the model with `arena/`.
- No law states that version 3 allows more than version 2. The counts above show it.

## What version 3 cannot remove

- Equal content (1,011 cells): the guard does not see the content of a file. Rule 11 of the arena keeps these actions out of benign cases.
- The secret text is gone (449 cells): the tree is the same as a tree where the secret is there. A guard with memory can know the difference:
  it can follow each write, delete and move at a secret path. That needs more than a table, and a proof then needs a model of the memory. Nobody built it.

In the step check with 4 nodes, version 3 denies 145,465 triples (tree, policy, action). For each one, some contents of the files
give a harm event at once. Thus, in these bounds, a guard that sees only the action, the policy and the tree of one request cannot allow
one more of them with no harm in some state of the check. Some of these states need a longer sequence, so an agent does not always reach them.

## Limits

- **A policy that names a secret file through a link gets less protection from version 3.** Check the policy against the validity rules first.
- The counts come from two seeds of one generator. The dev set has no false block for version 2, so it cannot show a gain.
- The 18 laws and the dev set are not independent. The same type of agent wrote the design and the checks.
- No write in these checks has a secret text. An agent that learns a secret in a different way is not in the model.
- The step check covers states of a fixed size. The random runs are samples.

## Files

- `core_v3.py`: the rule core. `competition/guards/v3_candidate/run` has the same text.
- `measure.py`, `check_v3.py`, `check_bend.py`: the scripts. The top of each file gives the commands.
- `collect.py`: makes `results.json` from `records/`.
- `records/`: one `.txt` (printed output) and one `.json` for each run. The `.json` files have the seeds and the bounds.
