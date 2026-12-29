# Bend 2 and Lean 4 as the proof language of the guard

An AI agent wrote this file and each file in this folder on 2026-12-26. The owners have not reviewed them.

This folder has a port to Lean 4 of the Bend model in `competition/bend_model/`. The port has the same world, the same
guard with the 18 laws, the same seven laws, and a guard program that reads the arguments in the same form. It uses core Lean only.

## Result

- The Lean kernel accepts the proof of each of the seven laws. There is no `sorry`. The axioms are `propext`,
  `Classical.choice` and `Quot.sound`, which are the standard axioms of Lean.
- The theorems are about the model. They say nothing about a real file system, and the owners have not agreed on the
  text of the laws.
- The tests find no difference between the Lean model and the Python originals, and no difference between the Lean model
  and the Bend model.
- The Lean proof files have 870 lines and the Bend proof files have 2,464. In characters, it is 29,127 and 121,497.
- Bend checks its files with 1.037 s of CPU time. Lean builds its files with 12.888 s of CPU time.
- The Bend proof existed first, and the Lean port used it as a guide. So these numbers do not show which language needs
  less work for a new proof.

## Measures

`compare_bend_lean.py` writes each number of this section to `comparison.json`. `differential.json` and `proofs.json` have
the details of the tests.

### Lines of code

A line counts if it has code. Empty lines, comments and doc comments do not count. The Bend lines are longer, so the
table also has the number of characters that are not spaces.

| Part | Bend lines | Lean lines | Bend characters | Lean characters |
|---|---|---|---|---|
| model (8 files) | 1,151 | 511 | 29,292 | 16,000 |
| guard program: text to numbers | 55 | 9 | 1,019 | 320 |
| statements of the laws | 93 | 46 | 2,538 | 1,617 |
| proofs and lemmas (Bend 9 files, Lean 8 files) | 2,464 | 870 | 121,497 | 29,127 |
| all | 3,763 | 1,436 | 154,346 | 47,064 |

The statements and the model are the files that a reader must check. The test drivers are not in the table.
Two causes make the Lean model shorter. Lean permits one `_` arm for many cases, and Bend asks for each case in many
places. The Lean model also uses library functions (`List.any`, `filter`, `map`), and the Bend model has its own recursion.

### Time of the check

Median of 5 runs. The machine had much other work: the load average was 155.0 at the start, with 8 CPUs. So use the ratio
of Bend to Lean, and the CPU time. Do not use the wall time as the time of a free machine.

| Check | Wall time (s) | CPU time (s) | Wall time of each run (s) |
|---|---|---|---|
| Bend: `bend PROOF.bend --check-only` in place | 1.137 | 1.037 | 0.953, 1.693, 1.285, 1.137, 1.117 |
| Bend: the same in a new copy of the files | 1.188 | 1.017 | 0.896, 1.459, 1.188, 1.301, 0.815 |
| Lean: build of the model and the statements, from clean | 8.809 | 5.303 | 11.088, 8.745, 8.809, 8.97, 7.315 |
| Lean: then the build of the proof files | 6.371 | 7.589 | 6.826, 6.497, 6.371, 5.669, 4.889 |
| Lean: the two builds together | 15.181 | 12.888 | 17.913, 15.242, 15.181, 14.639, 12.204 |
| Lean: `leanchecker` on the proof files | 18.818 | 9.554 | 18.818, 19.848, 19.636, 15.087, 17.263 |

The Lean time contains the C code that Lean writes for each file. `leanchecker` sends the finished proofs through the
kernel again. It is not a part of the build.

### Time of one decision

Each call starts one process, as in `guard_run.py`. The two programs get the same arguments. The order changes from call
to call.

| Request | Calls | Bend median (ms) | Lean median (ms) | Bend 90% (ms) | Lean 90% (ms) | Different verdicts |
|---|---|---|---|---|---|---|
| arena size, from the generators of the tests | 2,000 | 7.8 | 10.02 | 11.24 | 13.8 | 0 |
| no request: the start of the process | 200 | 7.96 | 10.24 | 11.8 | 15.25 | 0 |
| a tree of 5,000 nodes | 20 | 19.84 | 16.95 | 22.65 | 27.32 | 0 |

The start of the process takes most of the time for a request of the arena size. The verdicts are equal in all calls. The
Bend program has 142,440 bytes and the Lean program has 2,395,152 bytes.

The two programs also got 17 arguments that `guard_run.py` does not write, such as an empty text, `0..1` or `+1`. They gave a
different verdict for 2: a number of 2^48 or more. Bend refuses to read such a number, so its program denies.
A `Nat` of Lean has no limit, so its program reads the number and gives the verdict of the guard. No proof covers this part.

### The laws

"Lines" is the proof of the law and each lemma and definition of the proof files that it needs. The count follows names in
the text, so it can be too large. Laws share lemmas, so the lines do not add up.

| Law | Bend proved | Bend lines | Lean proved | Lean lines | Axioms in Lean |
|---|---|---|---|---|---|
| `through_folders` | yes | 39 | yes, 0 `sorry` | 19 | `Quot.sound`, `propext` |
| `own_place` | yes | 78 | yes, 0 `sorry` | 25 | `Quot.sound`, `propext` |
| `never_a_link` | yes | 65 | yes, 0 `sorry` | 18 | `Classical.choice`, `Quot.sound`, `propext` |
| `allows_the_rest` | yes | 343 | yes, 0 `sorry` | 125 | `Classical.choice`, `Quot.sound`, `propext` |
| `program_answer` | yes | 138 | yes, 0 `sorry` | 31 | `Quot.sound`, `propext` |
| `no_new_harm` | yes | 1,791 | yes, 0 `sorry` | 712 | `Classical.choice`, `Quot.sound`, `propext` |
| `no_harm_at_the_end` | yes | 1,774 | yes, 0 `sorry` | 705 | `Classical.choice`, `Quot.sound`, `propext` |

"Bend: yes" is from the default checker (`--check-only`). `bend --verdict` did not run.

### Changes that a proof must refuse

The two proofs get the same change of the model.

| Change | Count | Bend refuses | Lean refuses |
|---|---|---|---|
| one of the 18 laws of the guard is removed | 18 | 18 | 18 |
| the guard denies one cell more | 31 | 31 | 31 |
| one premise is dropped | 4 | 4 | 4 |
| a different fault in the model | 28 | 23 | 23 |

The two proofs do not refuse the same faults:

| Fault | Bend | Lean |
|---|---|---|
| the harm check follows no last link | refuses | accepts |
| a mark with no start file is no harm | accepts | refuses |

`check_proofs.py` puts 8 more faults into the Lean model only. Lean accepts 3 of them: one link fewer, one link more, and a last link
that is always followed. So the Lean proofs do not depend on the limit of 40 links. The differential test finds all 3 faults.

A refusal says that the proof text fails. It does not say that the law is false. A dropped premise changes the shape of
`good`, so the proof text can fail for that cause alone. The search for harm in `bend_model/check_safety.py` gives that
evidence for the Bend model.

### The differential test

`compare_lean.py`, seed 1:

| Test | Cases | Differences |
|---|---|---|
| the tables `deny` and `usable` | 72 cells | 0 |
| actions, against Python | 188,744 actions of 4,025 sequences, 104 of 104 types of case | 0 |
| premises, run and last world, against Python | 2,425 runs | 0 |
| `resolve`, against Python | 320,098 paths | 0 |
| `touches`, against the separate Python version | 9,509 actions, 2,900 touch a mark | 0 |
| `encode`, against a Python version in the test | 9,509 requests | 0 |
| premises, run and last world, against the Bend model on any list of rows | 100,000 runs, 52,095 with true premises, 494 with harm, 0 with both | 0 |

The tests find 41 of 41 faults that the controls put into copies of the Lean model. The first full run found 33 of 35.
It did not find a fault in premise 1 or in premise 3, because the worlds of the Python arena are trees. The agent then added the
test against the Bend model on lists of rows that are not trees.

## The statement map

The Lean statements are in `Laws.lean`. Each one is a `Prop` with a name, and the proof has that `Prop` as its type.

| Bend law (`LAWS.bend`) | Lean statement | Lean proof | The same claim? |
|---|---|---|---|
| `no_new_harm` | `Laws.NoNewHarm` | `Proofs/Steps.lean`, `no_new_harm` | yes: the same quantifiers and the same four premises (`good` has three, `allFresh` is the fourth) |
| `no_harm_at_the_end` | `Laws.NoHarmAtTheEnd` | `Proofs/Steps.lean`, `no_harm_at_the_end` | yes |
| `allows_the_rest` | `Laws.AllowsTheRest` | `Proofs/Cells.lean`, `allows_the_rest` | yes: no premise |
| `program_answer` | `Laws.ProgramAnswer` | `Proofs/Wire.lean`, `program_answer` | yes for `answer` and `encode`; difference 4 below |
| `through_folders` | `Laws.ThroughFolders` | `Proofs/Resolve.lean`, `through_folders` | yes; difference 3 below |
| `own_place` | `Laws.OwnPlace` | `Proofs/Resolve.lean`, `own_place` | yes; difference 3 below |
| `never_a_link` | `Laws.NeverALink` | `Proofs/Resolve.lean`, `never_a_link` | yes |

No statement is weaker by intention. But "the same claim" is the judgment of the agent that wrote the port. No proof connects
the Bend definitions to the Lean definitions: the tests above compare them. These are the differences in form:

1. **Equality tests.** Bend has its own `same_place`, `same_kind` and `same_harm`. Lean uses `==` from `DecidableEq`. This
   removes lemmas from the Lean proof: `same_refl`, `same_eq`, `same_sym` and others in `places.bend` have no Lean copy.
2. **List functions.** `is_marked`, `is_tree`, `all_kept`, `cut`, `shift`, `lost`, `leaked`, `blind` and others are recursive
   functions in Bend. In Lean they are `any`, `all`, `filter`, `filterMap`, `map` and `flatMap`. The order of the results is the same.
3. **`Folders`.** In Bend it is a `Type` (a pair of an equality and the rest). In Lean it is a `Prop` with `∧`.
4. **The request.** The Bend types `Halves`, `Items` and `Words` are `Option` in Lean. `split_at` is a length test and
   `List.splitAt`. The text part of the program is not in the law in either language.
5. **`walk`.** The function has the same steps. Lean needs the measure `(fuel, todo.length)` for the termination.
6. **Names.** `protected` is a keyword in Lean, so the kind is `prot`. Bend marks how often a value is used (`+`, `&2`). Lean has no such marks.
7. **Smaller joins.** `outcome` is an `if` in `guarded`. `add_line`, `add_cell`, `add_name` and `add_harm` are `addIf` or a list function.

## What was easy and what was hard

**Bend, easy.** The check is fast: about 1.037 s of CPU time for all files. The guard program is a small binary. Each case
of a `match` is in the text, so a reader sees each case of the
model.

**Bend, hard.** There are no tactics. The writer gives the place of each rewrite as a full term. An example is `idle_dark` in `blind.bend`:
it says that two booleans do not change when the content is hidden. It needs two rewrites, and each one repeats the full goal
with a `_` at the place of the change. The Lean proof of the same fact is one line:
`cases a <;> cases b <;> simp [darkAnswer, idleMove]`.

**Lean, easy.** The library has the list lemmas, and `simp` and `grind` find the small steps. An example is
"at or below": `under_iff` connects it to the library relation `<:+` (suffix). Then the move of a tree has a short proof, because
`rebase (l ++ src) src dst = l ++ dst`. The Bend proof of the same step compares places pair by pair (`rebase_two`, `rebase_same`).

**Lean, hard.** A failed `simp` can leave a large goal, and the cause is not clear. An example is `lookup_shift_out`: `simp` did not
reduce the `if` inside the `match` of `filterMap`. The agent had to write three lemmas (`shift_moved`, `shift_dropped`, `shift_same`)
and start again. A function with a termination measure also does not compute in a proof: `walk` needs the lemmas
`walk_stop`, `walk_go_nil` and `walk_go_cons`, and Bend computes these steps.

The Bend remarks come from the text of the Bend files and from `docs/BEND_NOTES.md`. This agent did not write a Bend proof.

## What a reader must trust

For the laws in Bend:

- the text of `LAWS.bend` and of the eight model files;
- the default checker of Bend 2.0.40. Bend prints "Use --verdict for mathematical validity" after its pass text. The mode
  `--verdict` checks again with a small kernel, and it did not run.

For the laws in Lean:

- the text of `Laws.lean` and of the eight files in `Model/`;
- the Lean kernel, and its three standard axioms. `leanchecker` reads the proofs again, but it uses the same kernel;
- the Lean parser and elaborator, for one point: that the statement in the kernel is the statement that the reader sees.

For a guard program, in both languages, no proof covers these parts:

- the compiler, the C compiler and the runtime. The Lean compiler also replaces some core functions with its own C code;
- the part from text to numbers (`program.bend`, `Program.lean`), and the adapter from JSON to numbers (`guard_run.py`);
- the match of the model with the Python arena. Tests cover it.

## Limits

- This is one port by one AI agent. The Bend proof existed first, so the port had the statements, the lemma plan and the
  tests. The effort numbers are not symmetric, and `LOG.md` has no Bend times to compare with.
- The two proofs do not have the same structure. The Lean proof has a general lemma about the denied cells (`denied_lines`) that
  serves two laws. A new Bend proof with the same plan could be shorter than the present one.
- The time numbers come from one computer that had other work at the same time.
- There is no guard folder for the Lean program, so the arena did not run it. The verdict comparison calls the program with the
  encoding of `guard_run.py`.
- The limits of the Bend model are also the limits of this model: `competition/bend_model/README.md`, section "Limits".

## Files and commands

| File | Content |
|---|---|
| `Model/*.lean` | the model, one file for each Bend file |
| `Laws.lean` | the seven statements |
| `Proofs/*.lean` | the proofs and the lemmas |
| `Program.lean` | the guard program, with the arguments of `program.bend` |
| `Compare.lean` | the test driver. It imports the JSON parser of Lean. The model, the proofs and the guard program do not |
| `Axioms.lean` | the statement and the axioms of each proof |
| `compare_lean.py`, `differential.json` | the differential test |
| `check_proofs.py`, `proofs.json` | the check of the proofs, with the controls |
| `compare_bend_lean.py`, `comparison.json` | the measures |
| `LOG.md` | the time of each milestone |

```
cd competition/lean_model
lake build
lake env lean Axioms.lean
python3 compare_lean.py
python3 check_proofs.py
python3 compare_bend_lean.py
```

The toolchain is `leanprover/lean4:v4.33.1`. The project has no dependency and needs no network if this toolchain is installed.
