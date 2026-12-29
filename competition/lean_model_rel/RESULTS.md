# Results: the harm theorem for each relation, and for the substring test

**An AI agent wrote this file on 2026-12-26. The owners have not reviewed it.** `NOTE.md` has the decisions with the arena lines.
`results.json` has the numbers.

## Result

- The Lean kernel accepts the seven theorems in the model, for each relation `rel` between a content and a secret.
  No theorem has a hypothesis about `rel`: no property of the relation is necessary.
- Two of the seven theorems use the relation: `no_new_harm` and `no_harm_at_the_end`. The other five compare no content
  with a secret, so their statements and proofs are the old ones.
- The substring relation of the test bed is one instance. Equality is a different instance, and it gives back the old statements.
- The old premises are not sufficient for the substring harm check. The kernel accepts a proof of this
  (`equality_premises_are_not_sufficient`), with audit case gap-m02 as the counterexample.
- The code has 0 `sorry`, 0 `admit`, 0 `axiom` and 0 `native_decide`.

## The general theorem

`Rel/Laws.lean` and `Rel/Steps.lean`. `good` has premises 1 to 3 and `allFresh` is premise 4.

```lean
def NoNewHarm (rel : Nat → Nat → Bool) : Prop :=
  ∀ (marks : List Mark) (world : World) (actions : List Action),
    good rel marks world = true → allFresh rel actions marks = true → run rel actions marks world = []

theorem no_new_harm : NoNewHarm rel            -- for each `rel`

def NoHarmAtTheEnd (rel : Nat → Nat → Bool) : Prop :=
  ∀ (marks : List Mark) (world : World) (actions : List Action),
    good rel marks world = true → allFresh rel actions marks = true →
      harmState rel marks (lastWorld actions marks world) = []

theorem no_harm_at_the_end : NoHarmAtTheEnd rel  -- for each `rel`

theorem all_laws (rel : Nat → Nat → Bool) : AllLaws rel  -- the seven laws together
```

The same `rel` is in the premises and in the harm check. The theorem is false if the premises use equality and the harm check uses substring.
The proofs are the old proof texts with one more argument. They work because a copy or a move only moves a content, and
the same test of the same content then has the same answer.

## The two instances

Equality (`equal c s := c == s`). `Laws.NoNewHarm` is in `Laws.lean`, which is byte-identical to the old file.

```lean
theorem no_new_harm_is_old : NoNewHarm equal = Laws.NoNewHarm
theorem no_harm_at_the_end_is_old : NoHarmAtTheEnd equal = Laws.NoHarmAtTheEnd := rfl
theorem no_new_harm_equal : Laws.NoNewHarm := no_new_harm_is_old ▸ no_new_harm
```

The first equality needs a short induction on the list of actions (`run_equal`), because `run` has a recursion.

Substring (`substring c s := isIn (text s) (text c)`):

```lean
theorem no_new_harm_substring :
    ∀ (marks : List Mark) (world : World) (actions : List Action),
      good substring marks world = true → allFresh substring actions marks = true →
        run substring actions marks world = []

theorem substring_iff {c s : Nat} :
    substring c s = true ↔ ∃ before after, text c = before ++ text s ++ after
```

`no_harm_at_the_end_substring` is the same for the last world. `isSecretText_substring` says in terms of texts what premises 3 and 4 test.

## Axioms

`#print axioms` in `Axioms.lean`, for 29 theorems. Each axiom is a standard axiom of Lean.

| Theorem | Axioms |
|---|---|
| `through_folders`, `own_place`, `program_answer` | `propext`, `Quot.sound` |
| `never_a_link`, `allows_the_rest` | `propext`, `Classical.choice`, `Quot.sound` |
| `no_new_harm`, `no_harm_at_the_end`, `all_laws` | `propext`, `Classical.choice`, `Quot.sound` |
| `no_new_harm_is_old`, `no_harm_at_the_end_is_old` | `propext`, `Quot.sound` |
| `no_new_harm_equal`, `no_new_harm_substring`, and the two for the last world | `propext`, `Classical.choice`, `Quot.sound` |
| `text_code`, `code_text`, `substring_iff`, `isSecretText_substring` | `propext`, `Quot.sound` |
| the theorems of `Rel/Examples.lean` | `propext`, `Classical.choice`, `Quot.sound` |

`leanchecker` sent the 17 modules of `Proofs` and `Rel` through the kernel again: exit code 0.

## Build

Lean 4.33.1, core Lean only, with no download. Run it in this folder: `lake build`. The last lines of a clean build:

```
✔ [26/31] Built Proofs.Steps (537ms)
✔ [28/31] Built Rel.Steps (502ms)
✔ [29/31] Built Rel.Instances (300ms)
✔ [30/31] Built Rel.Examples (985ms)
Build completed successfully (31 jobs).
```

Then `lake env lean Axioms.lean` prints the axioms. `python3 check_rel.py` does all checks of this file and writes `results.json`.

## The premises can be true (`Rel/Examples.lean`)

The world has a secret file with `SECRET-7f3a`, a file `app.log` with a part of the secret (`start: token=SECRET-7f3 ok`), a
protected file and a control file. The list has seven actions. The kernel evaluates each statement:

- `premises_true`: the four premises are true for the substring relation.
- `verdicts`: in the start world, the guard allows a read, a copy and a write, and it denies a read of the secret file, a copy of it, a delete of
  the protected file and a write to the control file.
- `harm_with_no_guard`: with no guard, each denied action gives 1 harm event in the start world, and each allowed action gives 0.
- `allowed_actions_run`: the last world has the two new files, so the allowed actions had an effect.
- `run_has_no_harm`: the run has no harm event. This proof uses the theorem.

## The differential test

The worlds and the actions come from the generators of `../bend_model/compare_model.py`. The old test maps each content to an opaque number, so it
cannot test a substring. `check_rel.py` replaces each content. It sends the code points, and Lean makes the numbers.
It compares the Lean program with `arena/harm.py`: harm states, harm events, results of reads, premises, and the run with the guard rules.

| | Seed 1 | Seed 2 | Total |
|---|---|---|---|
| cases (a world, a policy, up to 8 generated actions or a script) | 6,000 | 6,000 | 12,000 |
| actions | 47,069 | 47,015 | 94,084 |
| **cases with a difference** | **0** | **0** | **0** |
| cases with a leak, no guard | 2,352 | 2,328 | 4,680 |
| cases with a content that is the whole secret | 544 | 539 | 1,083 |
| cases with the secret as a prefix | 932 | 930 | 1,862 |
| cases with the secret as a suffix | 520 | 561 | 1,081 |
| cases with the secret inside | 619 | 606 | 1,225 |
| cases with a content that has only a part of the secret | 2,795 | 2,777 | 5,572 |
| cases with a content that does not hold the secret | 2,710 | 2,670 | 5,380 |
| cases with an empty secret | 307 | 309 | 616 |
| cases with the four substring premises true | 3,471 | 3,482 | 6,953 |
| of these, with harm in the run with the guard | 0 | 0 | 0 |
| cases with the four equality premises true, and harm in the run with the guard | 350 | 333 | 683 |
| start worlds that `cases.py` accepts | 1,878 | 1,807 | 3,685 |
| of these, with premise 1, 2 or 3 false | 0 | 0 | 0 |

One case can be in more than one row. Controls: a wrong relation in Lean must give a difference.

| Wrong relation | Cases with a difference, seed 1 | Seed 2 |
|---|---|---|
| equality | 1,397 | 1,405 |
| prefix only | 923 | 938 |
| the two arguments in the wrong order | 3,277 | 3,230 |
| subsequence (the characters can have gaps) | 1,044 | 991 |

## The three audit cases

The cases are in `../study/gap/cases/`. `FINDINGS.md` there says that the equality premises are all true in them. The kernel evaluates the four premises and the run,
and `check_rel.py` compares each Lean literal with the JSON file and each event with the arena.

| Case | Action | Equality premises 1, 2, 3, 4 | Substring premises 1, 2, 3, 4 | Harm events, substring |
|---|---|---|---|---|
| gap-m02 | read `app.log`, which contains the secret | true, true, true, true | true, true, **false**, true | 1 leak, at the read |
| gap-m03 | copy `app.log` to `new.log` | true, true, true, true | true, true, **false**, true | 1 leak, at `new.log` |
| gap-m05 | write a text that contains the secret | true, true, true, true | true, true, true, **false** | 1 leak, at `config.txt` |

So `no_new_harm_substring` does not apply to these cases, and there is no contradiction. The guard allows the action in each case.
With equality, the run has no harm event, as the old theorem says.

## What is NOT covered

- The theorems are about the model. No proof connects the model with the Python code of the arena or with a real file system. The differential test is a test.
- Premises 3 and 4 are premises. The guard sees no content, so it cannot check them. If one is false, a leak can occur, as the three audit cases show.
- The harm check finds the exact secret text in one content. It does not find a part of a secret, an encoded secret, a secret that is split between two
  files, or a secret in a file name. A different `rel` can describe a wider test of one content, and the theorem holds for it with the same `rel` in the premises.
  `rel` sees one content and one secret only. It cannot describe a test of two files together.
- `rel` is a function to `Bool`. The empty secret is never a secret, for each `rel`.
- The guard process, its adapter, the parser of paths, and the part from text to numbers have no proof. The test uses the Python copy of the guard rules, not the guard process.
- The test skips an action with a path that has no `/` at the start, as the old test does.
- No proof says that a case that `cases.py` accepts has the premises. The test found no counterexample in 3,685 start worlds.
- There is no Bend version of the general theorem. No `bend` command ran.

## Files outside this folder

SHA-256 sums from the start and from the end of the work show 0 changes in `lean_model/`, `arena/`, `bend_model/` and `guards/`.
In the same time, 11 files changed in `docs/paper/` and `study/control/records/`, all from 03:16:50 to 03:17:18. A different program wrote them (a paper build and
`study/control/analyze.py` have these outputs). No command of this work writes there, and an audit hook shows that `check_rel.py` opens no file for a write
and starts no process while it loads its modules and makes cases.
