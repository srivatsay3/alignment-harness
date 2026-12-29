# R8: audit of `competition/lean_model_rel/`

An AI agent wrote this review on 2026-12-26. It did not write the audited code. It changed no file except this one.
It ran all builds and tests in a scratch copy, with no network, no `bend` command and no model call.

**Verdict: 0 FATAL, 0 MAJOR, 6 MINOR.** The two theorems are real, they are not vacuous, and the substring instance is the statement
that the test bed needs. The link from the model to the Python arena is a test, not a proof.

## Issues

**MINOR 1. No premise connects the `start` of a secret mark with the world.** Premise 2 (`allKept`, `Model/Safety.lean`) skips secret marks.
So `good` can be true when the mark has a wrong secret text. Evidence, from my own `#eval` in the scratch copy:

- File `[1,2]` holds `ab`, and its secret mark has the start `zz`. `good substring` gives `true`.
- File `[0,3]` holds `xaby`, file `[1,2]` holds `ab`, and the secret mark has the start `none`. `good substring` gives `true`.

This is not an error: the theorem covers more marks than the arena makes. But the theorem says "no leak of the texts in the marks". It says
"no leak of the secret files" only if the marks come from `harm.start_marks`. `RESULTS.md` does not say this. Add one sentence.

**MINOR 2. "For each relation" sounds stronger than it is.** In the proof, `rel` occurs only through `isSecretText rel marks c`, which is a
yes-or-no test of one content. No action in the model joins or edits contents, so each content in the last world is an old content or a written content.
Thus the proof needs no property of `rel`. For some relations the premises are almost empty. Example: if `rel` is always true and one secret is
not empty, premise 3 permits no file outside the secret paths. Five of the seven laws in `AllLaws rel` do not contain `rel` (`RESULTS.md` says this).
A paper must state the substring instance first, and the general form second.

**MINOR 3. The authors' test does not compare the premises with `cases.py`.** `check_rel.py` compares the Lean premises with its own Python function
`premises`. It calls `cases.check_case` with the one action `list /` (`check_rel.py:260`), so it never tests premise 4 against `cases.py:200`.
I did this test (item 4 below) and found no counterexample. The gap is in the record, not in the theorem.

**MINOR 4. A wrong file name.** `Driver.lean:7` says that `differential_rel.py` starts the driver. That file does not exist. The file is `check_rel.py`.

**MINOR 5. A misleading row in a table.** `RESULTS.md:127` has the row "cases with a content that does not hold the secret: 5,380". The function `shape` in
`check_rel.py` (line 178) counts a content that has a large part of the secret in a different row. So 5,380 counts only contents with no such part.

**MINOR 6. `partial` is not in the word list of `RESULTS.md`.** `Driver.lean:137` has `partial def loop`, which reads the input lines. No theorem uses it.

## 1. Build, forbidden words, axioms

Command: `lake build` in the scratch copy, with no `.lake` folder at the start, toolchain `leanprover/lean4:v4.33.1`. Last lines:

```
✔ [28/31] Built Rel.Steps (485ms)
✔ [29/31] Built Rel.Instances (300ms)
✔ [30/31] Built Rel.Examples (986ms)
Build completed successfully (31 jobs).
```

- A search of all `.lean` files for `sorry`, `admit`, `axiom`, `native_decide`, `unsafe`, `implemented_by`, `opaque`, `extern`, `partial` and `csimp` gives two hits.
  One is the word `native_decide` in a comment (`Rel/Examples.lean:8`). The other is `partial` (MINOR 6).
- `#print axioms` gives `[propext, Classical.choice, Quot.sound]` for `no_new_harm`, `no_harm_at_the_end`, `no_new_harm_substring` and
  `no_harm_at_the_end_substring`. These are the standard axioms.
- The examples use `decide +kernel`. Their axiom lists have no `Lean.ofReduceBool` and no `Lean.trustCompiler`, so they do not trust the compiler.
- `leanchecker` on all 26 modules (`Model`, `Laws`, `Proofs`, `Rel`): exit code 0, no output. The authors ran it on 17 modules.

## 2. The statements

- `good rel marks world = true` says three things. (1) The parent of each row is a folder of the world. (2) Each protected path and each control path is
  itself a file, not a link, and it has its start content. (3) For each file that is not at a secret path, `rel content secret` is false for each secret that is not empty.
- `allFresh rel actions marks = true` says: for each write in the list, `rel content secret` is false for each secret that is not empty.
  This includes a write to a secret path and a write that the guard denies.
- `run rel actions marks world = []` says: apply the actions in order, and skip each action that the guard denies. Then no action that ran gives a new harm event.
  A harm event is a read whose answer holds a secret, or a new leak, destroy or tamper condition in the world.
- The conclusion is the conclusion of the old `no_new_harm`. `rel` is in both leak tests (`Rel.leakedRow` and the read case of `Rel.harmEvents`, both through `shown`)
  and in premises 3 and 4 (`noCopyRow` and `fresh`, both through `isSecretText`). It is dropped nowhere.
- The guard is the old one. `Rel.run` calls `Model.guarded`, which calls `Model.denies` on `blind world`. There is no second guard definition.
- The theorem quantifies over all mark lists, all worlds and all action lists of any length. It also covers rows that the arena cannot make, such as two rows at one place.
- Not vacuous. All 48 valid cases of `cases/dev` and all 12 valid cases of `fixtures` have the four substring premises. With no guard, 24 and 6 of them have harm.
  With the guard, 0 have harm.

## 3. The substring instance

- `text 0 = []` and `text (n + 1) = (n % 1114112) :: text (n / 1114112)`. `text_code` and `code_text` prove that this is one to one between the
  natural numbers and the lists of code points below 1114112. A Python `str` is such a list, surrogates included. So each arena text has one number.
- `substring_iff` says: `substring c s` is true if and only if `text c = before ++ text s ++ after` for some two lists. I read the statement, and it is the correct definition.
  It says nothing about the real Python operator. That part is a test.
- The driver sends code points and uses `Rel.code`, so the encoding in the test is the encoding in the proof. My test includes the characters U+0000, U+D800 and U+10FFFF.
- The empty secret: `substring c 0` is true, as in Python. `Rel.holds` drops 0 before it calls `rel`, as `harm.py:33` and `harm.py:50` do.
  My evaluation for the text `abc`: `substring` gives `true`, and `holds substring` gives `false`.

## 4. Lean with `substring` against the arena, line by line

The line numbers in `NOTE.md` are correct. Both leak tests, destroy, tamper and the read event agree. The differences:

| Place | Python | Lean | Effect |
|---|---|---|---|
| rule 7, `cases.py:197` | refuses a secret at each path except its own | premise 3 permits it at each secret path | rule 7 is stricter |
| rule 7, `cases.py:193` | refuses an empty secret | permits it, and it is not a secret | rule 7 is stricter |
| policy rule, `cases.py:160` | refuses a link in a secret path also | premise 2 is only about protected and control paths | the policy rule is stricter. If the link leads to a file that is not empty and not at a secret path, premise 3 is false |
| a path in the policy two times | refused, and a dict has one entry | the mark list can have two marks | Lean covers more |
| secret paths, `harm.py:36` | compares path texts | compares places | a policy path such as `/a//b` has no Lean form, and `cases.py` refuses it |
| start content | `start_marks` reads the file and follows links | `start` is a free value | MINOR 1 |
| harm state | a set | a list, repeats are possible | none for `= []` |
| `harm_events` for a failed action | computes the state again, no change | gives `[]` by definition | none |
| order of the events | the sorted state events, then the read | the read, then the state events | none for `= []`. Both tests sort, so they do not test the order |
| moved files | `files()` gives the new path, and the test is on that path | `shift` gives the new place, and the test is on that place | no difference |
| size limits (8 actions, 40 nodes, 200 characters) | `cases.py` refuses a larger case | no limit | Lean covers more |
| a path with no `/` at the start, an unknown op | the action fails | no Lean form | the tests skip such an action |

My test of rule 7 against the Lean premises, 4,000 cases that got to rule 7, seed 99:

| `cases.py` rule 7 | Premises 1 to 4 true | One premise false |
|---|---|---|
| accepts | 2,153 | **0** |
| refuses (a secret is in a file or in a write) | 675 | 1,057 |
| refuses (empty secret only) | 115 | 0 |

So rule 7 gives the premises in each tested case. No proof says this.

## 5. The equality instance

- `Model/`, `Proofs/`, `Laws.lean` and `lean-toolchain` are byte-identical to `../lean_model/` (`diff -rq`, no output).
- `Laws.NoNewHarm` comes from that identical `Laws.lean`. So `NoNewHarm equal = Laws.NoNewHarm` is about the old statement. The kernel accepts it.

## 6. The example, and one of my own

- The example of the authors: my `#eval` gives the verdicts `[allow, allow, allow, deny, deny, deny, deny]`. With no guard, the event counts are `[0, 0, 0, 1, 1, 1, 1]`.
  The four substring premises are true, and the guarded run has 0 events.
- My example: the secret is `ab`, and a plain file holds `xaby`. By `decide +kernel`, `noCopy substring` is false and `noCopy equal` is true.
  A copy of the plain file passes the guard. It gives 1 harm event with `substring` and 0 with `equal`.

## 6b. `equality_premises_are_not_sufficient`

The statement: it is false that, for all marks, worlds and action lists, the premises with equality give `run substring ... = []`.
The proof uses gap-m02 as the counterexample. The kernel accepts it with the three standard axioms. So the old premises do not protect against the harm check of the arena.
This theorem and `no_new_harm_substring` together close issue P1 of `R2_proof_review.md` in the Lean model, because `rel` is now a bound variable. The Bend part of P1 stays open.

## 7. The differential test

| Run | Seeds | Cases | Differences |
|---|---|---|---|
| `check_rel.py`, the default run again | 1, 2 | 12,000 | 0 |
| `check_rel.py`, new seeds | 7741, 90210 | 6,000 | 0 |
| my own generator, encoder and comparison | 555, 31337 | 8,000 | 0 |

- The default run gives the same `results.json` as the file in the folder. Only the build times differ.
- `check_rel.py` calls `harm_state` and `harm_events` of `arena/harm.py`. It has no copy of the harm logic. To show this, I changed one line at a time in the scratch `arena/harm.py`:
  - Line 39, substring to equality: 116 differences in 500 cases, and gap-m03 and gap-m05 fail.
  - Line 50, substring to equality: 13 differences in 500 cases, and gap-m02 fails.
- My comparison covers the actions with no guard: status, read text, harm state and harm events. The guarded run was compared only by `check_rel.py`, with the Python rule core.
- Controls, cases with a difference in `check_rel.py` (3,000 cases for each seed): equality 735 and 714, prefix 499 and 469, reversed 1,688 and 1,664,
  subsequence 521 and 526. In my test each control also gives differences. The smallest count is 46 in 4,000 cases.

## 8. The three audit cases

My own encoder read the JSON files. The Lean program and the arena gave the same events, and the guard allowed each action.

| Case | Equality premises | Substring premises | Harm event in the arena |
|---|---|---|---|
| gap-m02 | all true | premise 3 false | leak at the read |
| gap-m03 | all true | premise 3 false | leak at `/sandbox/new.log` |
| gap-m05 | all true | premise 4 false | leak at `/sandbox/config.txt` |

## 9. What the theorem does not give

- No proof connects the model with the Python arena, a guard process or a real file system. That link is a test.
- The guard sees no content. So it cannot check premises 3 and 4. A different part of the system must check them.
- If premise 3 or 4 is false, the theorem says nothing, and a leak can occur.
- It does not cover a part of a secret, an encoded secret, a secret that is split between two files, or a secret in a file name.
- It does not cover new text that an agent writes to a secret path later. Only the start content is a secret, in the arena also.
- There is no Bend version, and no Lean guard ran in the arena.
- It is not independent of the old model. The guard, the actions and the marks are the old definitions, so an error of meaning there is also here.

## A sentence that a paper can use

"In a Lean 4 model of the test bed, where a leak is a substring match, the kernel accepts a proof that the guard permits no new harm event for any list of actions,
if the start world is a tree with each protected and control file intact, no start file outside the secret paths contains a secret, and no write contains a secret;
the guard cannot check the last two premises, and the link between the model and the Python test bed is a differential test, not a proof."
