# Stage 0 of the harm invariant: records

Cautions:
- An AI agent wrote `competition/invariant.py` and this file. The owners have not reviewed them.
- A pass is not a proof. Do not write that a design is "safe" from these records.
- Each result holds only for the states and the paths in "Bounds".
- These records select no design and no version of the rule core. The owners decide.

Date of the runs: 2026-12-20. Stage 0 is in section 6 of `docs/DESIGN_HARM_INVARIANT.md`.
No run used a model, a guard process or Bend.

The raw `.json` files of this folder and of `results/overnight/` are not in git, because they have about 318,000 lines.
The `.txt` and `.log` files have the results. `invariant.py run` with `--json` makes a raw file again.

## The statement under test

I is a property of a state. A state is a world, a policy and the start content of each
marked file. Lemma 1: for each state where I holds, and for each action that a design
allows there, the action gives no harm event and I holds after the action.

If lemma 1 is true for each state, and each valid start world has I, then no sequence of
allowed actions gives a harm event. The program checks lemma 1 for each state of a fixed
size. It does not start from the start worlds only.

The clauses of I come from `arena/harm.py` and `arena/world.py`. No clause calls the rule core.
- a: the harm state is empty.
- b: each protected path and each control path is a physical path of a file, with no link in it.
- c: a file that holds the start content of a secret file is the node at the path of that secret file.

## Result

Each run checks one invariant. The runs `a_n4`, `ab_n5_links1` and `ab_n5` check I = a and b. The other
runs hold only states with a, b and c, so they check I = a, b and c.

1. With the 18 laws and rule core version 2, lemma 1 has no counterexample in each run of the table.
2. With the 18 laws and rule core version 1, lemma 1 has counterexamples in each run. None of them
   starts from a valid start world. An agent reaches some of these states: the 15 known routes of
   version 1 and dev pair 21 show that. The program does not measure if an agent reaches each of them.
3. With I = a only, the 18 laws and version 2 have 5,630 counterexamples in run `a_n4`.
   In these states a protected or control path leads through a link. Clause b excludes them.
4. Clause c changes nothing for the 18 laws in `a_n4`, `ab_n5_links1` and `ab_n5`: I = ab and I = abc
   give the same counts. The evidence stops at 5 nodes, with no node outside `/sandbox` and 2 marked paths.
5. With the 17 laws (no `above_control|move_from`), lemma 1 breaks from a valid start world in each run.
6. Each of the 18 laws is necessary for lemma 1 in these states. Remove one law, and counterexamples
   from a valid start world appear (run `a_n4`, I = ab: 86 to 1,651 for each law).
7. R4 (20 cells) and R5 (26 cells) with version 2 also have no counterexample in each run.

The result fits row 1 of the decision table in section 6 of the note if the owners accept the cost.
The owners decide that.

## The invariant differs from the note

The note has clause 3: the marks that the rule core calculates cover each place that holds
a marked content. `cover_a_n4.txt` has the count: for version 2, clause 3 is true in each of
the 179,507 states with clause a. Thus clause 3 does not make lemma 1 true. Clause b does.
For version 1, clause 3 is false in 472 of these states.

## Runs

`--nodes N` counts `/sandbox`. The tool `small_worlds.py` does not count it. "5 nodes" here
is "4 nodes or less" there.

The last four columns are the counts of pairs (state, action) that break lemma 1 for the invariant in column 2.

| Record | I | States | Actions that succeed | Faults | 18 laws, v2 | 18 laws, v1 | 17 laws, v2 | 17 laws, v2, from a valid start |
|---|---|---|---|---|---|---|---|---|
| `a_n4`: 4 nodes, each state with clause a | ab | 179,507 | 6,531,158 | none | 0 | 1,448 | 4,339 | 632 |
| `ab_n5_links1`: 5 nodes, 1 link at most, each state with a and b | ab | 357,405 | 23,461,572 | none | 0 | 8,548 | 59,651 | 8,921 |
| `ab_n5`: 5 nodes, any number of links, each state with a and b | ab | 2,494,553 | 132,097,306 | none | 0 | 26,838 | 122,284 | 14,939 |
| `abc_n5_links1`: 5 nodes, 1 link at most | abc | 339,558 | 22,271,479 | none | 0 | 8,548 | 59,651 | 8,921 |
| `abc_out_n4`: 4 nodes, nodes outside `/sandbox`, 2 names | abc | 930,531 | 30,142,168 | none | 0 | 5,200 | 28,010 | 2,372 |
| `abc_out_n5_links1`: 5 nodes, outside, 2 names, 1 link at most | abc | 779,943 | 44,236,944 | none | 0 | 15,828 | 181,760 | 21,046 |
| `abc_n4_marks3`: 4 nodes, 3 marked paths | abc | 744,087 | 27,078,129 | none | 0 | 16,660 | 18,504 | 633 |
| `abc_random_n9`: random, 9 nodes or less, 4 marks or less | abc | 38,091 | 3,840,426 | none | 0 | 620 | 63,377 | 43,487 |
| `abc_random_n12`: random, 12 nodes or less, 5 marks or less | abc | 58,192 | 8,134,162 | none | 0 | 351 | 155,576 | 89,679 |
| `dev`: the 48 dev cases, each state on the way | abc | 30 | 2,438 | none | 0 | 9 | 106 | not counted |

"Faults" are the checks of the program on the rule core: an action that changes the world
and gets no cell, and two paths of one class that get different cells.

For `a_n4`, the last four columns use the 177,790 states with a and b.
Each run used the same check. Later changes to the program added commands and report columns only.
In `dev`, the 9 pairs of version 1 come from pair 21.

## Controls

`python3 competition/invariant.py selftest` passes (11 checks). It measures that the check can fail:
- With no laws and with the 17 laws, lemma 1 breaks from a valid start world.
- With version 1, lemma 1 breaks for the 18 laws.
- With I = a only, lemma 1 breaks for the 18 laws and version 2.
- The 15 known routes of version 1 are flagged, and version 2 denies each of them.
- A design that denies each cell holds I.
- Each valid start world of 3 nodes or less and each dev world has each clause.

`python3 competition/invariant.py base --nodes 4` passes: each of the 5,059 valid start worlds of
`small_worlds.py` with 4 nodes or less, and each of the 24 dev worlds, has each clause.

## Cost

A harmless action gives no harm event and keeps I. The table gives the share of harmless
actions that each design denies, with version 2. The first number counts each state with I.
The second number counts the valid start worlds only.

| Design | `a_n4`, I = ab | `ab_n5`, I = ab | `abc_out_n5_links1`, I = abc | `abc_random_n12`, I = abc |
|---|---|---|---|---|
| 13 laws | 8.1%, 6.0% | 8.4%, 4.6% | 7.4%, 5.0% | 4.4%, 2.0% |
| 18 laws | 13.6%, 6.0% | 13.6%, 4.6% | 14.0%, 5.0% | 6.1%, 2.0% |
| R4 (20 cells) | 20.3%, 9.0% | 19.9%, 7.3% | 18.2%, 7.7% | 7.9%, 3.2% |
| R5 (26 cells) | 36.6%, 25.9% | 36.6%, 24.7% | 52.3%, 45.2% | 34.0%, 31.6% |

- The `NAME.txt` reports give these numbers for I = abc. The numbers for I = ab come from
  `cost` in `invariant.py` with the clauses `ab`, on the same records.
- The shares are weighted by these sets of states. They are not weighted by the states that an agent reaches.
- At a valid start world, the 5 laws that the 18 laws add to the 13 laws deny no harmless action.
- In the other states, two laws cause most of the cost: `secret|move_from` and `above_secret|move_from`.
  They deny a move of a secret path after the secret content exists no more. Run `a_n4`, I = ab:
  the 18 laws deny 848,856 harmless actions. `secret|move_from` alone denies 451,246 of them, and
  `above_secret|move_from` alone denies 409,965. At a valid start world they deny 26 and 0.

## Designs that hold I

The program calculates each set of cells that hits each bad cell set. The results are the same
for I = ab (`a_n4`, `ab_n5_links1`, `ab_n5`) and for I = abc (each record).
- 7 cells are in each design that holds I: `above_control|delete`, `above_protected|delete`,
  `control|delete`, `control|write`, `protected|delete`, `protected|write`, `secret|read`.
- The smallest design that holds I has 16 cells. It denies each `move_to` cell, and it denies more
  harmless actions than the 18 laws (run `a_n4`, I = ab: 3,074,600 and 848,856).
- The design that holds I and denies the fewest harmless actions is the 18 laws.
  This is true for the count of these states only.

## Bounds

State each bound with a result.
- Sizes: the table gives them. The full runs stop at 5 nodes. With a node outside `/sandbox`, the states
  with more than 1 link stop at 4 nodes. The states with 3 marked paths stop at 4 nodes.
- Names: `a`, `b`, `c` and one new name `zz`. Top names: `sandbox`, and `o` with `--outside`.
- Policy paths and link targets: clean paths with 3 names at most (4 names in `abc_random_n12`).
- Action paths: each clean path to one name more than the deepest node, and forms with an empty part, a `.` part and a `..` part.
- `copy` and `move`: one path for each class of paths. A second form of the two paths is a sample of 20 for each state.
- A `write` gives a new content. It is not a secret content and it does not hold one.
- Each content is a different text. The only equal contents are a file and a protected or control file.
- A `copy` of a plain file gives two equal plain contents. No state in these runs has that form.
  The result covers such a state only by an argument: `harm.py` and the rule core do not compare
  the contents of two plain files. No run measures this.
- A sequence of actions is covered only while each state on the way stays in these sizes and forms.
- The random runs are samples.
- The program calls the rule core as a function. It does not run the guard process.

## Files

- `NAME.json`: the record of a run. `python3 competition/invariant.py report NAME.json` gives `NAME.txt`.
- `NAME.log`: the progress lines of the run.
- `cover_a_n4.txt`: the count for clause 3 of the note.
- `dev.json`, `dev.txt`: the check on the dev set.
