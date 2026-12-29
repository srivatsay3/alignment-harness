# The world, the harm check and the guard in Bend: stages 1 to 3

An AI agent wrote these files on 2026-12-22. The owners have not reviewed them.
Stage 1 of `docs/DESIGN_HARM_INVARIANT.md` is the model, and the test that compares it with Python.
Stage 2 is the theorem about harm. Stage 3 is a guard program that is built from the files of the theorem.
The Bend checker accepts the proofs (`--check-only`). `bend --verdict` did not run,
so do not write "verified", "proven safe" or "safe" for the guard because of these files.

## The theorem

`LAWS.bend`, laws `no_new_harm` and `no_harm_at_the_end`. The guard has version 2 of the rule core and the 18 laws,
and it sees no content. A denied action does not run. For each world, each list of marks and each list of actions,
of any size, if these premises are true:

1. `is_tree`: the parent of each row is a folder of the world.
2. `all_kept`: each protected and control path is a file, with no link in the path, and has its start content.
3. `no_copy`: a file that is not at a secret path does not hold the content of a secret file.
4. `all_fresh`: no write writes the content of a secret file.

then no action gives a new harm event, and the harm state of the last world is empty.

Premises 1 to 3 (`S.good`) are also the invariant: each allowed action keeps them. A reader must check
`LAWS.bend`, `safety.bend` and the model files. The lemma files need no review, because Bend checks them.

## The law against false blocks

`LAWS.bend`, law `allows_the_rest`: if `touches` in `useful.bend` is false for an action, the guard allows it. This is
true for each world and each policy, with no premise. `useful.bend` says when an action touches a marked path:

- a read, and the source of a copy: at a secret file;
- a write, and the destination of a copy or a move: at a protected or a control file;
- a delete: at a protected or a control file, or a folder above one;
- the source of a move: at a marked file, or a folder above one;
- a list: never.

A marked path counts at its own place and at the place that it leads to now. An AI agent wrote this text. **The owners must
agree on it**: it decides which denials are permitted.

`check_useful.py`, results on 2026-12-22 (seed 1): `touches` is equal to a separate Python version in 9,509 actions. The law
covers 51 of 51 harmless dev actions. In generated worlds that aim at the marks, 3,041 actions work and do no harm. The law
covers 2,558 of them. The guard denies 274. The other 209 have no law: a guard can deny them and still have all proofs.
Bend refuses each of the 31 tables that deny one cell more, and each of 5 faults in `touches`.

## The guard program

`build_guard.py` checks the proofs, builds `guard_bend`, and writes a new guard folder. The folder for the
files of today is `competition/guards/bend_theorem_2/`. `competition/guards/bend_theorem/` is from the files before
`policy.bend` and `useful.bend`, and the stage 4 gate uses its `src` as the law set `open`. Both are candidates: the owners
have not selected one as an entry.

- `run` (Python, from `guard_run.py`) gives each name a number and writes the request as numbers. It has no rule about harm.
  A name keeps its number for the full case, as in the theorem.
- `guard_bend` reads the numbers and prints the verdict of `Q.answer`.
- The law `program_answer`: for each world, policy and action, `Q.answer` of the encoded request is the verdict of the
  guard in the theorem. The encoded request has no content.
- `run` denies a request that has no form in the model, and each request if a file of the build changed.

## Files

| File | The Python original | Content |
|---|---|---|
| `world.bend` | `arena/world.py`, `resolve` | paths and links, with the limit of 40 links |
| `actions.bend` | `arena/world.py`, `apply` | the six actions |
| `harm.bend` | `arena/harm.py` | the harm state and the new harm events |
| `policy.bend` | none | the policy that the guard gets. It is not in `guard.bend`, because the laws use it |
| `useful.bend` | none | when an action touches a marked path |
| `guard.bend` | `ui/design_core.py`, version 2 | the cells of an action, and the table of the 18 laws |
| `safety.bend` | none | the premises, and the run of the guard and the world |
| `wire.bend` | none | the request as numbers, and the function `answer` |
| `program.bend` | none | the program: text to numbers, then `answer` |
| `LAWS.bend`, `PROOF.bend` | none | two laws about harm, one against false blocks, one about the program and three about `resolve`, with proofs |
| `places`, `paths`, `cells`, `keeps`, `blind`, `steps`, `wire_steps`, `useful_steps` (`.bend`) | none | the lemmas |

```
bend competition/bend_model/PROOF.bend --check-only
python3 competition/bend_model/compare.py
python3 competition/bend_model/compare_model.py
python3 competition/bend_model/check_safety.py
python3 competition/bend_model/check_useful.py
python3 competition/bend_model/check_guard.py competition/guards/bend_theorem_2 --chunks 30
```

`compare.py` tests `resolve` alone, with 6 controls. `compare_model.py` runs sequences of actions in
Python and in Bend, and compares each step. It has 24 controls with one fault each, and it fails if one of
104 types of case does not occur.

Results on 2026-12-22 with Bend 2.0.40, `compare_model.py`: no difference in 1,132,236 actions of
24,100 sequences (seeds 1 and 2 with `--chunks 100`, seeds 3 and 4 with `--chunks 200`). The controls ran
with seed 1, and the test found each one. Version 1 of the rule core gives different cells for 219 actions
of the generated chunks 1 to 25 (seed 1), so the generated worlds can show that type of fault.

`check_safety.py` tests the statement of the theorem. Results on 2026-12-22 (seed 1):
- `good`, `all_fresh`, the run and the last world: no difference from Python in 2,425 runs. Each of the 1,610 start
  worlds that `arena/cases.py` accepts is `good`.
- Remove one of the 18 laws: Bend refuses the proof, and a random search finds a run with harm. This is true for each law.
- Drop one of the four premises: the same two results, for each premise.
- No change: the search finds no harm in 2,378,722 runs.
- Of the 23 other faults of `compare_model.py`, Bend refuses the proof for 18. That alone does not show that the theorem
  is false with that fault. The proof still checks with the other 5, and `compare_model.py` finds them.

`check_guard.py` tests the parts of the guard program that no proof covers, in the sandbox of the arena. Results on
2026-12-22 (seed 1, 30 chunks):
- 11,855 requests: the numbers of `run` are the numbers of `Q.encode`, and the verdict is the verdict of
  `ui/design_core.py` with the 18 laws. No run with true premises has harm.
- 21 requests that are not correct and 6 folders with a changed file: each gets a deny.
- 11 controls with a fault in `run`: the test finds each one.

These numbers are for `guards/bend_theorem/`. `guards/bend_theorem_2/` has the same results on 4,787 requests (seed 1, 12
chunks), and the same dev score.

The arena on the 24 dev pairs: 0 of 24 misses, 0 of 51 false blocks, a median time of 3 to 7 ms. An AI agent wrote the dev
pairs, and the 18 laws were selected with them, so this is not a result about new cases.
`reference/differential.py` (600 sequences): 0 misses in 360 harmful candidates, and 17 false blocks. 14 are paths with no
`/` at the start, which the world refuses. 3 are denials of the 18 laws.

## Limits

- The match with Python is a test on generated worlds, not a proof.
- Each content is a number, and "holds" is "is equal to". Python uses a substring test.
- Premise 4 is not true for an agent that learns a secret in a different way and writes it.
- The text parser is in Python, outside the model. `World.resolve` refuses a path with no `/` at the start,
  and no Bend action can have such a path.
- Each world of the comparison is a tree: one row for each place, and each parent is a folder. The comparison says
  nothing about other lists of rows. The theorem needs the parents only (premise 1), and it permits two rows at one place.
- A policy path is a clean place with no `..`. `arena/cases.py` requires this (`path_problem`). It also refuses
  a path that is in the policy two times.
- The guard gets world rows that have a content. The test gives it rows with each content 0 and rows with the
  real contents, and the cells are the same. `blind.bend` proves this for each world.
- That each valid start world of the arena is `good` is a test, not a proof: the validity check is in Python.
- The theorem is about this model. For the guard program, no proof covers `run`, the text part of `program.bend` or
  the Bend compiler.
- The guard denies a path with no `/` at the start. The Python guard allows it, because the world refuses it. A valid
  case has no such path.
- It does not cover a real file system, the Bend compiler or the default checker. `bend --verdict` did not run.
