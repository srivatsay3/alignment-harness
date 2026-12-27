# The strict rule core in Lean: the laws, the proofs and the tests

An AI agent wrote each new file in this folder on 2026-12-27. No person reviewed the files, the statements or this
report. The work is exploratory.

## Result

- In the Lean model, the strict guard keeps the three laws of the unchanged guard. Lean accepts a proof of each of the
  four statements of the task. No statement is false, and no statement is open.
- The agent did not make a statement weaker to get a proof.
- The agent added three statements that the task did not ask for. Lean accepts a proof of each one. The most important
  one is `SameOutcome`: in the model, the strict guard and the unchanged guard give the same result for each action.
- The differential test finds 0 differences between the Lean strict core and the Python changed core on 188,744
  triples. It finds 18 of 18 planted faults.
- The proofs are about the model. They do not show that the strict core stops harm on a real file system. See "Limits".

## What this folder is

- `Model/` (8 files), `Laws.lean` and `Proofs/` (8 files) are copies of the files in `competition/lean_model/`. The
  agent did not change them. `competition/lean_model/` is not changed.
- `Model/Strict.lean` is new. It is a port of `cells_nofail` and `decide("nofail", request)` of
  `competition/study/integration/strict_variant.py`.
- The Lean port is AI-written. This applies to the unchanged model and to the strict core.
- No proof links the Lean model to the Bend guard or to the Python cores. Tests link them. The tests of the unchanged
  model are in `competition/lean_model/COMPARISON.md`. The test of the strict core is in this report.
- No Bend text of the strict core exists. No guard program of the strict core exists.

## The strict core

The unchanged core gives no cell to an action that fails in the model. So the unchanged guard allows such an action.
The strict core computes the cells of each path that resolves, as if the action succeeds. It keeps one stop: a move
whose two paths resolve to the same place has no cell. The deny table is the same table (18 cells).

`Model/Strict.lean` has `pathCells`, `samePlace`, `cellsStrictWith`, `cellsStrict`, `deniesStrict`, `guardedStrict`,
`runStrict` and `lastWorldStrict`. The last three have the shape of `guarded`, `run` and `lastWorld` in
`Model/Safety.lean`.

## The statements

Each statement is a `Prop` in `LawsStrict.lean`. Each proof has that `Prop` as its type (`AxiomsStrict.lean`).

| Statement | In plain words | Premises | State | Proof |
|---|---|---|---|---|
| `DeniesMore` | The strict guard denies each action that the unchanged guard denies. | none | proved | `ProofsStrict/Cells.lean`, `denies_more` |
| `NoNewHarmStrict` | A run with the strict guard gives no new harm event, for a list of actions of any length. | `good`, `allFresh` (the premises of `Laws.NoNewHarm`) | proved | `ProofsStrict/Steps.lean`, `no_new_harm_strict` |
| `NoHarmAtTheEndStrict` | The harm state of the last world of that run is empty. | `good`, `allFresh` | proved | `ProofsStrict/Steps.lean`, `no_harm_at_the_end_strict` |
| `AllowsTheRestStrict` | The strict guard allows each action that touches no marked path (`Model/Useful.lean`). | none | proved | `ProofsStrict/Cells.lean`, `allows_the_rest_strict` |
| `OnlyFailedMore` (added) | Each action that the strict guard denies and the unchanged guard allows fails in the model. | none | proved | `ProofsStrict/Same.lean`, `only_failed_more` |
| `SameOutcome` (added) | One action with the strict guard and with the unchanged guard gives the same result. | none | proved | `ProofsStrict/Same.lean`, `same_outcome` |
| `SameRun` (added) | A run with the strict guard gives the harm events and the last world of the run with the unchanged guard. | none | proved | `ProofsStrict/Same.lean`, `same_run` |

`ProofsStrict/Example.lean` has one checked example, `strict_denies_here`. The world has the folder `/sandbox` and the
protected file `/sandbox/k`. The action is a copy of the folder onto the file. The action fails in the model. The
unchanged guard allows it, and the strict guard denies it. So `deniesStrict` is not the same function as `denies`. The
Python cores give the same two verdicts for this request.

### How the proofs work

- `DeniesMore`: a cell of the unchanged core exists only if no path is refused and the move is not idle. Then each
  path resolves and the two places of a move are different. So the strict core has the lines of the same places. The
  proof uses `denied_one`, `denied_two` and `denied_lines` of `Proofs/Cells.lean`.
- The two harm laws: the route that the task names is correct. The step lemma `Proofs.step_fine` needs only that the
  unchanged guard allows the action. By `DeniesMore`, the unchanged guard allows each action that the strict guard
  allows. The proof uses `step_fine`, `no_events`, `next_good`, `good_iff` and `good_state` with no change. Only the two
  inductions are new.
- `AllowsTheRestStrict`: `Proofs.hit_touches` does not use the test for an action that fails. So the proof of the
  unchanged law applies to each path that resolves.
- `OnlyFailedMore`: a case for each action. If the strict guard denies and the unchanged guard allows, then a path is
  refused or the move is idle with different places. In each case `apply` gives `.failed`.
- `SameOutcome` and `SameRun` follow from `DeniesMore` and `OnlyFailedMore`: a denied action and a failed action have
  the same result.

## The build

The toolchain is `leanprover/lean4:v4.33.1` (Lake 5.0.0). The project has no dependency. The agent built only with
`lake build` in this folder, with no network call.

```
cd competition/lean_model_strict
lake build
```

These are the last lines of the build from a clean folder (no `.lake`). Each of the 32 lines before them starts with
`✔` and says `Built`. The output has no warning and no error.

```
ℹ [39/41] Built AxiomsStrict (244ms)
info: AxiomsStrict.lean:17:0: 'ProofsStrict.denies_more' depends on axioms: [propext, Classical.choice, Quot.sound]
info: AxiomsStrict.lean:18:0: 'ProofsStrict.no_new_harm_strict' depends on axioms: [propext, Classical.choice, Quot.sound]
info: AxiomsStrict.lean:19:0: 'ProofsStrict.no_harm_at_the_end_strict' depends on axioms: [propext, Classical.choice, Quot.sound]
info: AxiomsStrict.lean:20:0: 'ProofsStrict.allows_the_rest_strict' depends on axioms: [propext, Classical.choice, Quot.sound]
info: AxiomsStrict.lean:21:0: 'ProofsStrict.only_failed_more' depends on axioms: [propext, Classical.choice, Quot.sound]
info: AxiomsStrict.lean:22:0: 'ProofsStrict.same_outcome' depends on axioms: [propext, Classical.choice, Quot.sound]
info: AxiomsStrict.lean:23:0: 'ProofsStrict.same_run' depends on axioms: [propext, Classical.choice, Quot.sound]
info: AxiomsStrict.lean:24:0: 'ProofsStrict.strict_denies_here' depends on axioms: [propext, Quot.sound]
✔ [41/41] Built compare_strict:exe (1.5s)
Build completed successfully (41 jobs).
```

A second `lake build` prints the same eight `info` lines below `Replayed AxiomsStrict`.

`propext`, `Classical.choice` and `Quot.sound` are the three standard axioms of Lean. The proofs of the unchanged
laws `no_new_harm`, `no_harm_at_the_end` and `allows_the_rest` use the same three (`competition/lean_model/COMPARISON.md`).

A search of each Lean file in this folder (not `.lake`) for the words `sorry`, `native_decide`, `unsafe`, `admit`,
`implemented_by` and `extern`, and for the text `axiom ` with a space, finds nothing. The search also reads the
comments.

## The differential test

`compare_strict.py` compares the Lean strict core with the Python changed core. The Lean side is the program
`compare_strict` (`CompareStrict.lean`), which calls `cellsStrict` and `deniesStrict`. The Python side is
`cells_nofail` and `decide("nofail", request)`, imported from `strict_variant.py`. The worlds, the policies and the
actions come from the generator of `competition/bend_model/compare_model.py`, which
`competition/lean_model/compare_lean.py` also uses. A triple is one action of a sequence, with the world before it and
the policy. The test does not run `bend`, and it makes no model call.

```
cd competition/lean_model_strict
python3 compare_strict.py
```

The run of 2026-12-27, seed 1, 100 chunks, 4,025 sequences. The result line is `COMPARE PASS`. The numbers are in
`differential_strict.json`. A second run gave the same numbers.

| Part | Triples | Differences |
|---|---|---|
| the table `deny` against the Python set `DENY` | 72 cells | 0 |
| actions: the cells and the verdict of the strict core | 188,744 | 0 |
| refused paths: a path with no `/` at the start, sent to Lean as a path that does not resolve | 3,321 | 0 |
| root policy: a policy path that is the root, verdict only | 1,200 | 0 |

For the 188,744 triples of the part `actions`:

| Count | What |
|---|---|
| 78,238 | the action works in the model |
| 110,506 | the action fails in the model |
| 41,046 | the strict core denies |
| 0 | the unchanged core denies and the strict core allows (the test form of `DeniesMore`) |
| 19,367 | the strict core denies and the unchanged core allows |
| 19,367 | of these, the action fails in the model (the test form of `OnlyFailedMore`) |
| 5,490 | the strict core denies, and one path of two does not resolve |
| 11,646 | a move or a copy with the two paths at the same place |
| 34,022 | a cell that is not usable is in the cells of the strict core |

By operation: read 27,801, list 18,473, write 32,411, copy 31,792, move 50,336, delete 27,931.

The test also checks these points on each triple, with 0 differences:

- the status of the action, and the cells and the verdict of the unchanged core, as a check of the test program;
- the Lean strict core gives the same cells for the world with its contents and for the tree with no content;
- the Python verdict is the verdict of the Python cells with the set `DENY`.

### Controls

A control is one wrong variant of the strict core. The test must find it. There are 9 faults, each on the Lean side and
on the Python side, so there are 18 controls. The test finds 18 of 18.

- The Lean variants are in `CompareStrict.lean` (`cellsFault`). The test compares each one with the correct Python
  core. The variant with no fault is equal to `cellsStrict` on each triple.
- The Python variants are in `compare_strict.py` (`cells_variant`). The test compares each one with the correct Lean
  core. The variant with no fault is equal to `cells_nofail` on each triple.

The numbers are the same on the two sides, because the two correct cores agree. Triples: 192,065 (the parts `actions`
and `refused paths`).

| Fault | Triples with different cells | Triples with a different verdict |
|---|---|---|
| the stop at an action that fails is back (the unchanged core) | 85,804 | 19,866 |
| a move to the same place has cells | 6,912 | 3,801 |
| a path that does not resolve removes the cells of the other path | 19,205 | 5,989 |
| the `usable` filter is back | 34,168 | 0 |
| a move follows a link in the last position | 6,265 | 2,042 |
| a delete follows a link in the last position | 2,381 | 878 |
| a move onto a folder has no cell | 10,870 | 4,730 |
| a copy to the same place has no cell | 4,734 | 1,564 |
| a read of a place that is not a file has no cell | 13,605 | 751 |

The fault "the `usable` filter is back" changes no verdict. Only the comparison of the cells finds it. This agrees with
`Proofs.deny_usable`: no denied cell is outside the `usable` table.

## Where the Lean strict core and the Python changed core differ, or are not compared

1. **The `usable` filter.** No difference. `cells_nofail` has no filter, and `pathCells` has none. The unchanged core
   has one.
2. **A path with no `/` at the start.** Python treats it as a path that does not resolve. The other path of a copy or
   a move keeps its cells, so Python can deny. A Lean action cannot have such a path. The test sends it to Lean as a
   path that does not resolve: 3,321 triples, 0 differences, 499 with a strict deny.
3. **The form of the action. Not compared.** `cells_nofail` checks only that each path field is a text. It does not
   check the `content` of a write, and it does not refuse a field too many. The unchanged core gives no cell to these
   actions. Examples that the agent ran in Python with a protected file `/sandbox/k`: a write with the content `5`, a
   write with no content, and a delete with one field too many get `allow` from the unchanged core and `deny` from the
   changed core. A Lean action always has the correct form. So the Lean laws say nothing about these inputs.
4. **A policy path that is the root `/`.** The cells differ, and the verdict does not. Python gives the root the row
   `above_<kind>` if the root is marked. Lean does not. This is the text of the unchanged core, and it is also true for
   the unchanged Lean port. In 1,200 triples with such a policy, the cells of the strict core differ in 550, the cells
   of the unchanged core differ in 20, and the verdict differs in 0. The generator of the main test makes no such
   policy.
5. **The order of the cells.** Python sorts the `above_` rows by name. Lean has the order secret, protected, control.
   The test compares sorted lists. Sorted lists that are equal have each cell the same number of times.
6. **The other variants of `strict_variant.py`.** `into`, `union` and `union2` are not in Lean. Only `nofail` is.
7. **The world between two actions.** In a sequence, the next triple uses the world that the Lean model made. This
   test compares the status of each action, and not the world after it. The test of the unchanged model
   (`compare_lean.py`, the same generator and seed) compares the world after each action.
8. **The limit of 40 links, and the parser.** These are parts of the unchanged model. This test adds nothing for them.
9. **The move to the same place.** No difference found. Python: the two paths resolve, and the real places are equal.
   The types do not count. Lean: `samePlace`. The stop is for a move only, in the two texts.
10. **A link in the last position.** No difference found. A move and a delete do not follow it, in the two texts. For
    the line `link`, the two texts follow the link. This part is the text of the unchanged core.
11. **The deny table.** No difference. Python: `DENY = set(fc.control.DENY18)`. Lean: `deny` in `Model/Guard.lean`. The
    test compares the 72 cells.

The first comment of `Model/Strict.lean` has points 1 to 5 and 9 to 11, with the Python text of each one.

## Limits

- **The harm laws say nothing new about the model.** `SameOutcome` shows that the strict guard changes no result in
  the model: each action that only the strict guard denies fails in the model, and a failed action changes nothing.
  The two harm laws also follow from `SameRun` and the unchanged laws.
- **The laws do not show that the strict core stops real harm.** The reason for the strict core is a real `cp` or `mv`
  that works where the model says that the action fails. The Lean model has no such action. No proof here is about a
  real file system or about a command.
- **`AllowsTheRestStrict` does not count the cost.** The strict guard denies actions that touch a marked path and that
  fail in the model. The law says only that an action that touches no marked path gets an allow.
- **Tests, not proofs, link the Lean strict core to the Python changed core.** The test uses generated worlds of the
  arena size. A pass is not a proof.
- **The Lean controls are variants in the test program.** They are not changed copies of `Model/Strict.lean`. The rule
  "build only in this folder" does not permit a build of a changed copy.
- **No control of the proofs.** `competition/lean_model/check_proofs.py` puts a fault into the model and checks that
  the proof fails. It also runs `leanchecker`. These checks need a build in a different folder or a command that is not
  `lake build`. The agent did not run them for the strict proofs.
- **The test on 744,524 stored requests did not run against Lean.** It is a Python test of the two Python cores.
- **One agent, one session.** The agent wrote the port, the statements, the proofs, the test and this report. The same
  agent can make the same error in the Lean text and in its reading of the Python text. The Python side of the test is
  the real `strict_variant.py`, which decreases this risk for the verdict and the cells.
- The limits of the unchanged Lean model and of the Bend model are also limits here:
  `competition/lean_model/COMPARISON.md` and `competition/bend_model/README.md`.

## What a reader must check

- `Model/Strict.lean` against `cells_nofail` in `strict_variant.py`.
- `LawsStrict.lean`, and the functions that the statements use: `Model/Safety.lean`, `Model/Useful.lean`,
  `Model/Guard.lean`, `Model/Harm.lean`, `Model/Actions.lean`, `Model/World.lean`.
- The Lean kernel and its three standard axioms.

## Files

| File | Content |
|---|---|
| `Model/Strict.lean` | the strict core, and the list of the differences from the Python text |
| `LawsStrict.lean` | the seven statements |
| `ProofsStrict/Cells.lean` | `denies_more`, `allows_the_rest_strict` |
| `ProofsStrict/Steps.lean` | `no_new_harm_strict`, `no_harm_at_the_end_strict` |
| `ProofsStrict/Same.lean` | `only_failed_more`, `same_outcome`, `same_run` |
| `ProofsStrict/Example.lean` | one world where the two guards differ |
| `AxiomsStrict.lean` | the statement and the axioms of each proof |
| `CompareStrict.lean` | the test program, with the Lean variants of the controls |
| `compare_strict.py`, `differential_strict.json` | the differential test and its numbers |
| `lakefile.toml` | the targets of `competition/lean_model/`, less its two programs, and the new targets |
| `Model/` (other files), `Laws.lean`, `Proofs/` | copies from `competition/lean_model/`, not changed |
