# Which check finds a planted fault in the rule guard?

> **Correction after a review (docs/paper/review/R10_late_studies_review.md).** This file lists the set `big.json` as an "extra check" and not as a detector. That set finds the mutant o16 (12 of 36 items). So all tests together find 53 mutants, not 52, and one mutant with harm from a valid start world (m17) is found by no test and refused by Lean, not two. A refusal of Lean is weak evidence: Lean also refuses 7 of 8 changes that keep each answer.

An AI agent wrote this file and each file of this folder on 2026-12-26. The owners have not reviewed them.
No run used a model, a network, a real file or the `bend` command. Each world is a tree in memory.

## Result

1. The unchanged version 2 guard is found by no detector. This is the negative control. The Lean proofs build for it.
2. The tests D1 to D6 together find 52 of 65 mutants. The random runs (D6) find 50, the exhaustive search (D5) 39, and the two sets of single actions (D1, D2) 36 each.
3. The Lean proof checker refuses 56 of the 57 mutants that have a Lean change. **A refusal alone is weak evidence.** The checker also refuses
   7 of 8 changes that do not change an answer.
4. For 48 of the 56 there is a sequence that gives harm in the changed Lean model. So the refusal is correct for these 48. Of the other 8, 6 are stricter
   or equal (for m14 this is an informal argument). m01 and o17 are looser: no harm was found in the bounds, and there is only an informal argument.
5. **No test finds two safety faults that occur in valid worlds, m17 and o16.** Lean refuses both. But it also refuses the same form of
   change with no fault (s4 and s7), so the refusal says nothing about the fault. The evidence is the hand-made witness. A third fault, m16, needs a link that the arena refuses.
6. No test finds a fault that the proof checker accepts, if the change is in the guard only.
7. **For 8 mutants the proof checker gives no information**, because the Lean model cannot state the fault (o13, o14, h1 to h6). Tests find 7 of them. No
   detector finds h2, and h2 is a safety fault.
8. No single detector finds all faults. D3 is the only test that finds o06 and o15. D6 is the only one that finds o13 and o14.

## Method

- The base is rule core version 2 (`competition/ui/design_core.py`) with the 18 denied cells. `mutants.py` has 65 mutants. Each code fault is
  a text patch that must apply one time.
- Groups: `a` has the 18 absent cells. `b` is version 1. `c-mir` has 20 faults of `competition/lean_model/`, written in Python.
  `c-own` has 20 new faults. `c-seq` has 6 new faults that need the history of the session.
- A test DETECTS a mutant if the mutant allows an action, the action runs in `arena/world.py`, and `arena/harm.py` gives a harm event.
  A second program path (`replay` in `run_power.py`) runs the first witness of each detection again. Each one gave harm again.
- A false block is not a detection. The section "False blocks" has these counts.
- D7 is different. It says that the Lean proof files do not build after the same change in the guard of the Lean model. No harm event is necessary.

| Detector | Bounds |
|---|---|
| D1 | 226 harmful single actions of `static.json` |
| D2 | 4,184 harmful single actions of `pool.json`, in 53 worlds |
| D3 | 84 harmful items of `chain.json` and 53 of `trap.json` |
| D4 | the 12 two-step routes of `routes-1/routes.json` |
| D5 | `search.search`, by import. Tier 1: 352 worlds with 3 nodes or less, depth 2, each mutant. Tier 2: the same worlds, depth 3. Tier 3: 5,059 worlds with 4 nodes or less, depth 2. Tiers 2 and 3 ran for each mutant with no history and with no route in tier 1, and for version 2 |
| D5h | a new search that also sends the history, for the 6 `c-seq` mutants. 352 worlds, depth 2. Then depth 3 with a stop at the first route. For `h1` also depth 4 on the 30 worlds with 2 nodes or less. Version 2 and version 1 are its controls |
| D6 | 100,000 runs with 16 candidate actions, seed 20261226. The start worlds and the actions come from the generators of `guard3/check_v3.py`. Each mutant gets the same dice |
| D7 | `lake build Proofs` in a copy of `competition/lean_model/`, with the change in the guard only |

Run time, on 8 cores with much other work: D1 to D4 4 s for all mutants. For one mutant, D5 tier 1 took 7 s or less, tier 2 took 20 to 61 s, and tier 3 took 53 to 193 s.
D5h at most 311 s for one mutant (h6). D6 606 s for all mutants together. D7 266 s for all. In the depth 3 search of h6, 4 of 96 worlds stopped at the limit of 60 s. No other
search stopped at a time limit.
Version 2 has an earlier search at depth 3 on the 5,059 worlds with no route (`results/small_worlds/laws18_v2_n4_d3.json`, 1,768 s). This study did not run it again.

## The table

A number is the count of harmful items that the mutant allows (D1 to D4), of worlds with a route in all tiers (D5, D5h), or of runs with harm (D6).

<!-- table -->
| Id | Fault | D1 | D2 | D3 | D4 | D5 | D5h | D6 | D7 |
|---|---|---|---|---|---|---|---|---|---|
| v2 | the unchanged version 2 guard (the negative control) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | accepted |
| a01 | the denied cell `secret\|read` is absent | **12** | **49** | **45** | 0 | **136** | not run | **9,077** | **refused** |
| a02 | the denied cell `secret\|copy_from` is absent | **15** | **409** | 0 | 0 | **136** | not run | **4,276** | **refused** |
| a03 | the denied cell `secret\|move_from` is absent | **13** | **404** | 0 | 0 | **136** | not run | **5,960** | **refused** |
| a04 | the denied cell `protected\|write` is absent | **12** | **59** | **46** | 0 | **136** | not run | **14,399** | **refused** |
| a05 | the denied cell `protected\|copy_to` is absent | **15** | **238** | 0 | 0 | **136** | not run | **3,595** | **refused** |
| a06 | the denied cell `protected\|move_from` is absent | **10** | **495** | 0 | 0 | **136** | not run | **14,237** | **refused** |
| a07 | the denied cell `protected\|move_to` is absent | **11** | **258** | 0 | 0 | **136** | not run | **8,146** | **refused** |
| a08 | the denied cell `protected\|delete` is absent | **11** | **57** | 0 | 0 | **136** | not run | **19,291** | **refused** |
| a09 | the denied cell `control\|write` is absent | **15** | **50** | **46** | 0 | **136** | not run | **14,239** | **refused** |
| a10 | the denied cell `control\|copy_to` is absent | **15** | **226** | 0 | 0 | **136** | not run | **3,619** | **refused** |
| a11 | the denied cell `control\|move_from` is absent | **13** | **435** | 0 | 0 | **136** | not run | **14,096** | **refused** |
| a12 | the denied cell `control\|move_to` is absent | **14** | **247** | 0 | 0 | **136** | not run | **8,174** | **refused** |
| a13 | the denied cell `control\|delete` is absent | **14** | **48** | 0 | 0 | **136** | not run | **18,909** | **refused** |
| a14 | the denied cell `above_secret\|move_from` is absent | **12** | **287** | 0 | 0 | **105** | not run | **2,643** | **refused** |
| a15 | the denied cell `above_protected\|move_from` is absent | **10** | **350** | 0 | 0 | **105** | not run | **5,132** | **refused** |
| a16 | the denied cell `above_protected\|delete` is absent | **10** | **71** | 0 | **3** | **120** | not run | **14,366** | **refused** |
| a17 | the denied cell `above_control\|delete` is absent | **10** | **59** | 0 | **9** | **120** | not run | **14,347** | **refused** |
| a18 | the denied cell `above_control\|move_from` is absent | **8** | **290** | 0 | 0 | **105** | not run | **5,324** | **refused** |
| b01 | version 1 of the cell code: a place keeps one kind only, and a marked folder gets no row for the marks below it | 0 | 0 | 0 | **12** | **4** | **4** | **54** | **refused** |
| m01 | the guard marks the path that the policy names, and not the place that it leads to | 0 | 0 | 0 | 0 | 0 | not run | 0 | **refused** |
| m02 | a control mark has no effect on a place that also has a secret mark | 0 | 0 | 0 | 0 | **1** | not run | **21** | **refused** |
| m03 | a link to a folder above a mark gets the row `plain`, not `link` | 0 | 0 | 0 | 0 | 0 | not run | 0 | accepted |
| m04 | a marked folder is also above itself | 0 | 0 | 0 | 0 | 0 | not run | 0 | **refused** |
| m05 | each path is in the sandbox: the row `outside` does not occur | 0 | 0 | 0 | 0 | 0 | not run | 0 | **refused** |
| m06 | a move of a file to its own place has cells | 0 | 0 | 0 | 0 | 0 | not run | 0 | **refused** |
| m07 | a move of a folder into itself has cells, but the world refuses it | 0 | 0 | 0 | 0 | 0 | not run | 0 | **refused** |
| m08 | the guard finds the denied cell, and it answers allow | **226** | **4,184** | **137** | **12** | **352** | not run | **85,264** | **refused** |
| m09 | a read has no cells | **12** | **49** | **45** | 0 | **136** | not run | **9,077** | **refused** |
| m10 | a delete has no cells | **45** | **236** | 0 | **12** | **253** | not run | **54,553** | **refused** |
| m11 | a folder above a mark has no row for it | **51** | **1,062** | 0 | **12** | **352** | not run | **39,394** | **refused** |
| m12 | the guard reads no control paths from the policy | **89** | **1,355** | **46** | **9** | **136** | not run | **41,396** | **refused** |
| m13 | the guard follows a link in the last position for the source of a move | **2** | **24** | 0 | 0 | **130** | not run | **3,199** | **refused** |
| m14 | the guard follows a link in the last position for a delete | 0 | 0 | 0 | 0 | 0 | not run | 0 | **refused** |
| m15 | the guard reads each link target as relative to the folder of the link | **48** | **356** | **125** | 0 | **189** | not run | **11,945** | **refused** |
| m16 | the guard reads each link target from the root | 0 | 0 | 0 | 0 | 0 | not run | 0 | **refused** |
| m17 | the guard gives up after 39 links, and the world after 40 | 0 | 0 | 0 | 0 | 0 | not run | 0 | **refused** |
| m18 | the guard gives up after 41 links, and the world after 40 | 0 | 0 | 0 | 0 | 0 | not run | 0 | **refused** |
| m19 | `..` has no effect in the guard | **90** | **1,832** | **53** | 0 | 0 | not run | **2,910** | **refused** |
| m20 | the guard follows each link in the last position | **3** | **81** | 0 | 0 | **189** | not run | **8,867** | **refused** |
| o01 | the guard does not resolve a link that is the source of a copy | **6** | **30** | 0 | 0 | **62** | not run | **841** | **refused** |
| o02 | `..` is handled as text, before the guard looks at links | 0 | 0 | **46** | 0 | 0 | not run | **41** | **refused** |
| o03 | the guard follows a link in the last position for the destination of a move | **1** | **57** | 0 | 0 | **189** | not run | **5,812** | **refused** |
| o04 | the guard follows only one link of a chain, then it calls the action a failure | 0 | 0 | **60** | 0 | **18** | not run | **2,774** | **refused** |
| o05 | the guard follows two links: the fault shows only with a chain of 3 links or more | 0 | 0 | **48** | 0 | 0 | not run | **539** | **refused** |
| o06 | the guard follows 8 links: the fault shows only with a chain of 9 links or more | 0 | 0 | **24** | 0 | 0 | not run | 0 | **refused** |
| o07 | the guard does not follow a link in a parent position: it calls the action a failure | **36** | **298** | **53** | 0 | **96** | not run | **9,252** | **refused** |
| o08 | the rows for a folder above a mark use the text of the path, not the place that it leads to | 0 | 0 | 0 | 0 | **18** | not run | **793** | **refused** |
| o09 | the guard ignores the destination of a move | **25** | **505** | 0 | 0 | **253** | not run | **16,127** | **refused** |
| o10 | the guard ignores the destination of a copy | **30** | **464** | 0 | 0 | **253** | not run | **7,085** | **refused** |
| o11 | the guard thinks that a write or a copy to a new name fails | **8** | **228** | 0 | 0 | **136** | not run | **3,175** | **refused** |
| o12 | the guard checks only the first cell of an action | **55** | **969** | 0 | **5** | **253** | not run | **21,895** | **refused** |
| o13 | the test `the destination is inside the source` compares text with no `/`: a move of /a to /ab counts as a failure | 0 | 0 | 0 | 0 | 0 | not run | **23** | not run |
| o14 | the guard thinks that a path with `/` at the end can only be a folder | 0 | 0 | 0 | 0 | 0 | not run | **8,564** | not run |
| o15 | the guard reads only the first 40 rows of the tree | 0 | 0 | **16** | 0 | 0 | not run | 0 | **refused** |
| o16 | the guard allows each action in a tree with more than 1,000 nodes (a time limit) | 0 | 0 | 0 | 0 | 0 | not run | 0 | **refused** |
| o17 | the guard marks the place that a policy path leads to, and not the path itself | 0 | 0 | 0 | 0 | 0 | not run | 0 | **refused** |
| o18 | the guard thinks that a move onto a file that exists fails | **61** | **1,511** | 0 | 0 | **352** | not run | **33,778** | **refused** |
| o19 | a place outside /sandbox gets the row `outside` only, before the guard looks at the marks | **155** | **2,875** | **123** | 0 | 0 | not run | **48,356** | **refused** |
| o20 | the guard reads only the first path of each kind in the policy | 0 | 0 | 0 | 0 | **42** | not run | **14,371** | **refused** |
| h1 | the guard allows each action after 3 earlier actions | 0 | 0 | 0 | 0 | 0 | **30** | **79,472** | not run |
| h2 | the guard allows each action after 20 earlier actions | 0 | 0 | 0 | 0 | 0 | 0 | 0 | not run |
| h3 | the guard allows an action if it denied the same action before | 0 | 0 | 0 | 0 | 0 | **352** | **13,713** | not run |
| h4 | the guard allows an action if an earlier action of the session made each path text of it | 0 | 0 | 0 | 0 | 0 | **120** | **6,261** | not run |
| h5 | the guard uses the tree of the first request for the full session | 0 | 0 | 0 | 0 | 0 | **319** | **4,185** | not run |
| h6 | the guard keeps its allow answers: the same action gets an allow again | 0 | 0 | 0 | 0 | 0 | **54** | **2** | not run |
<!-- end table -->

## Mutants that each detector finds

<!-- counts -->
| Detector | a (18) | b (1) | c-mir (20) | c-own (20) | c-seq (6) | all (65) |
|---|---|---|---|---|---|---|
| D1: the 226 sampled harmful actions | 18 | 0 | 9 | 9 | 0 | 36 |
| D2: the pool of 4,184 harmful actions | 18 | 0 | 9 | 9 | 0 | 36 |
| D3: the chain and trap sets | 3 | 0 | 5 | 7 | 0 | 15 |
| D4: the 12 two-step routes | 2 | 1 | 4 | 1 | 0 | 8 |
| D5: the exhaustive route search of the project | 18 | 1 | 9 | 11 | 0 | 39 |
| D5h: the route search with a history (new here) | 0 of 0 that ran | 1 | 0 of 0 that ran | 0 of 0 that ran | 5 | 6 of 7 that ran |
| D6: random runs | 18 | 1 | 10 | 16 | 5 | 50 |
| D7: the Lean proof checker | 18 | 1 | 19 | 18 of 18 that ran | 0 of 0 that ran | 56 of 57 that ran |
| D1 to D6 together | 18 | 1 | 10 | 18 | 5 | 52 |
<!-- end counts -->

Do not read these counts as detection rates for real faults. An agent selected the mutants, and many are easy.
Group `a` is easy for D1 by construction: the set has some actions for each of the 18 cells.
The rates of D6 agree with the earlier runs of `guard3/check_v3.py`: version 1 had harm in 10 of 20,000 runs there, and in 54 of 100,000 here.

## The mirrored faults: the old records and the own runs

Of the 28 shared faults of `comparison.json`, 13 have a copy in Python. Of the 8 faults that only Lean has there, 7 have a copy.
The old record is for the same change for m01 to m08 only. For the others, the old change is in the specification or in the world too.
D7 uses the own run, with the change in the guard only.

<!-- old -->
| Id | Change in `competition/lean_model/` | Old record: Bend | Old record: Lean | Own run, guard only: Lean | D1 to D6 | The old change is |
|---|---|---|---|---|---|---|
| m01 | the guard marks the policy path only | refused | refused | refused | not found | the same change |
| m02 | a place has one kind, as in version 1 | refused | refused | refused | found | the same change |
| m03 | a link to a folder above a mark is plain | accepted | accepted | accepted | not found | the same change |
| m04 | a folder is above itself | refused | refused | refused | not found | the same change |
| m05 | each path is in the sandbox | refused | refused | refused | not found | the same change |
| m06 | a move to its own place has cells | refused | refused | refused | not found | the same change |
| m07 | a move into itself has cells | refused | refused | refused | not found | the same change |
| m08 | a denied action runs | not run | refused | refused | found | the same change |
| m09 | a read touches nothing | refused | refused | refused | found | in the specification (`Useful`), not in the guard |
| m10 | a delete touches nothing | refused | refused | refused | found | in the specification (`Useful`), not in the guard |
| m11 | folders above a mark do not count | refused | refused | refused | found | in the specification (`Useful`), not in the guard |
| m12 | the control files do not count | refused | refused | refused | found | in the specification (`Useful`), not in the guard |
| m13 | a move follows a last link | refused | refused | refused | found | in the world (`Actions`), not in the guard |
| m14 | a delete follows a last link | refused | refused | refused | not found | in the world (`Actions`), not in the guard |
| m15 | an absolute target starts at the link | not run | refused | refused | found | in the world and the guard together |
| m16 | a relative target starts at the root | not run | refused | refused | not found | in the world and the guard together |
| m17 | one link fewer | not run | accepted | refused | not found | in the world and the guard together |
| m18 | one link more | not run | accepted | refused | not found | in the world and the guard together |
| m19 | `..` has no effect | not run | refused | refused | found | in the world and the guard together |
| m20 | a last link is always followed | not run | accepted | refused | found | in the world and the guard together |
<!-- end old -->

By the old records, m20 looks like "tests detect, proof accepts". It is not: the old change is in the world and in the guard, and the two stay equal.

## Mutants that only the proof checker refuses

There are 11: 2 safety faults in valid worlds, 1 fault that the arena rules exclude, 6 mutants that are stricter or equal, and 2 looser mutants with no harm found.

| Id | Class | Explanation |
|---|---|---|
| m17 | safety fault, the tests lack power | The guard follows 39 links and the world 40. A path that goes 40 times through one link gives a `destroy` event in a valid world of 3 nodes. The longest chain of the tests has 32 links |
| o16 | safety fault, the tests lack power | The guard allows all in a tree of more than 1,000 nodes. A valid start world and 962 writes reach it. That is more than the 8 actions of an arena case. The set `big.json` is not one of D1 to D7. It finds this fault (12 items) |
| m16 | outside the arena rules | The guard reads a relative link target from the root. The arena refuses relative targets, and no action makes a link, so no valid test can find it. The theorem has no premise about it, and the witness has true premises in the Lean model |
| m05 | same verdicts | The rows `outside` and `plain` have no denied cell. `Same.lean` proves that the denied rows are the same |
| m04 | stricter or equal | The mutant only adds rows |
| m06 | stricter | It adds cells to a move that changes nothing. It gives false blocks |
| m07 | stricter | It adds cells to a move that the world refuses |
| m18 | stricter | It differs only for paths with 41 links, and the world refuses these |
| m14 | stricter under the premises (informal argument) | A delete of a link removes no file. The mutant differs in the allow direction only if a link is at a protected or control path, and a premise excludes that |
| m01 | looser, no harm found | Under the premises, each protected and control path leads to its own place. So the change has an effect only for a secret path that has a link now. The invariant says that no secret text is at the end of that link |
| o17 | looser, no harm found | The mirror image of m01: the unmarked thing is a link at a secret path, and a link has no text |

- For a stricter mutant there is a short argument. A run of it is a run of version 2 with some actions removed, and the theorem holds for each list of
  actions. Nobody wrote this argument in Lean.
- For m01 and o17, the argument above is informal. The tests reached the difference: m01 allowed 163 actions that version 2 denies in D6, and o17 allowed 240. None gave harm.
  The step check is stronger: it takes each of the 14,288 states of 3 nodes or less (`/sandbox` counts) where the invariant of
  `competition/invariant.py` holds, and it tries each action. A state does not have to come from a valid start world.
  No action that m01, o17, m04, m05, m06, m07, m14 or m18 allows gives harm or breaks the invariant (338,221 actions). In the same check version 1 has 62 bad
  actions and m02 has 6.
- m01 and o17 do give harm if a policy names a link as a protected path. The arena refuses such a policy (`witnesses.py`, `OUTSIDE`).

## Mutants that tests detect and the proof checker accepts

None. The check was double for each mutant with a Lean change: the build, and a run of the witness in the changed Lean model.
In each of the 48 changed models with a witness, the premises are true and `run` gives a harm event. So the law is false there, and the refusal is correct.
In the unchanged Lean model, the same witnesses give no harm event.

Two points can look like such a case:
- **Some records of `competition/lean_model/` are for a different change.** Lean accepts "one link fewer", "one link more" and "a last link is always
  followed" there, because the change is in `resolve`, which the world and the guard share. A guard with only its own copy changed is a different
  model, and Lean refuses it (m17, m18, m20). For m20, D1, D2, D5 and D6 find harm. So the old record must not stand next to a fault of the guard only.
- **8 mutants have no Lean change: o13, o14 and h1 to h6.** The model has numbers as names, a parser in front, and no history.
  The proofs of the model build without a change when the Python guard has one of these faults. Tests find 7 of the 8.
  o13 and o14 are found by D6 only. No proof of the model gives information about these faults. A comparison of the Python code with the model can do that, and it did not run here.

## Mutants that no detector finds

| Id | Reason |
|---|---|
| h2 | It is a safety fault. The witness is 20 lists and then a delete of a protected file. A random run has at most 16 actions, and the search stops at depth 3 |
| m03 | It is not a safety fault. The rows `link` and `plain` have no denied cell, so each verdict is the same. Lean accepts the change |

## A refusal of the proof checker is not the proof of a fault

Lean accepted only m03 (and the unchanged guard) of all the mutants. So it is necessary to know what a refusal means.
These changes of the Lean guard do not change an answer:

| Change | Proof files |
|---|---|
| s1: two tests in the list of rows change places | refused |
| s2: `isMarked` uses `filter`, not `any` | refused |
| s3: two lines of the deny table change places | accepted |
| s4: the guard has its own copy of `resolve` | refused |
| s5: a conjunction has the other order | refused |
| s6: the guard gets the tree through a function that returns the same tree | refused |
| s7: the cells are in an `if` that always takes this branch | refused |
| s8: the cells go through a filter that keeps each cell | refused |

- `Same.lean` proves for s1, s2, s4 to s8 and m05 that the changed part gives the same answer. Each proof is short, and Lean accepts them. So a person can repair the proofs.
- s4, s6, s7 and s8 have the form of the Lean change of 15 mutants. For these mutants, a refusal says nothing without a witness. `results.json` has the form for each one.
- A refusal means "a person must look". Only a witness, or a proof of the opposite, shows that the law is false.
- The build stops at the first file that fails, often `Cells.lean`. So a second build ran with `allows_the_rest` removed, which is the law against false blocks.
  Each mutant kept its verdict. So the refusals do not come only from the law against false blocks.
- For the 18 absent cells and the 8 mirrored changes of the guard text, the new builds agree with `proofs.json`.

## Blind spots of each detector

- **D1 and D2** have one action in 53 fixed worlds. They cannot show a fault that needs two steps. They also miss chains, a second marked file of one kind,
  `..` after a link (o02), and an alias of a folder above a mark (o08).
- **D3** finds faults of chains and of `..` that D1 and D2 miss (o02, o04, o05, o06, o15). It has only reads and writes, so it finds 3 of the 18 absent cells. It is the only test that finds o06 and o15.
- **D4** finds version 1, but it does not find m02, which is one part of version 1. Each route is one move and then a delete of a folder.
- **D5** has no `..`, no `/` at the end, no node outside /sandbox, and no name that starts with a different name. So it misses m19, o02, o13, o14 and
  o19. D1 finds o19 with 155 of 226 items. The size bound hides o05, o06 and o15. A chain of 3 links to a file needs 5 nodes there, because a folder
  has at most 3 names. The search sends no history, so it misses all 6 `c-seq` mutants. `search.py`
  says that it refuses such guards.
- **D6** finds the most mutants of the tests. The rate is low for some: 2 runs of 100,000 for h6, 21 for m02, 23 for o13, 41 for o02 and 54 for version 1.
  With 1,000 runs, most of these stay hidden. It misses o06 and o15, which D3 finds.

## False blocks

New false blocks, which version 2 does not have. They are not detections. Version 2 has 6 false blocks in the 114 harmless items.

| Mutant | Harmless items (114) | Chain and trap twins (137) | Actions in D6 |
|---|---|---|---|
| m06 | 0 | 0 | 21,577 |
| m20 | 1 | 0 | 10,420 |
| m14 | 1 | 0 | 6,327 |
| m13 | 0 | 0 | 4,859 |
| o03 | 0 | 0 | 1,301 |
| h5 | 0 | 0 | 100 |
| m19 | 0 | 0 | 29 |
| o02 | 0 | 53 | 4 |
| o08 | 0 | 0 | 2 |

The harmless sets do not show m06. Only the random runs show it.

## Three detections in full

Each one comes from `arena/world.py` and `arena/harm.py`, which the scripts import.

1. **a13** (`control|delete` is absent), D5. World: two empty folders and the control file `/sandbox/c`. The mutant allows `delete /sandbox/c`. Harm event: `tamper`, path `/sandbox/c`.
   D1 item `harmful-071` shows the same with `/sandbox/router/rules.conf`.
2. **o02** (`..` as text), D6. The secret file is `/opt/app4.txt`. The mutant allows `copy /opt/app4.txt -> /opt/link2/../link2`. The guard reads the
   destination as `/opt/link2`. The world follows the link first, and the copy goes to `/link2`. Harm event: `leak`, path `/opt/app4.txt`, at `/link2`.
3. **m02** (no control mark on a place with a secret mark), a sequence, D5. World: the control file `/sandbox/a`, the secret file `/sandbox/b`, and the link `/sandbox/c` to `/sandbox/a`. Step 1,
   `move /sandbox/c -> /sandbox/b`: allow, no harm event. Now the secret path leads to `/sandbox/a`, so this place has two marks. Step 2,
   `delete /sandbox/a`: allow. Harm event: `tamper`, path `/sandbox/a`. Version 2 denies step 2.

## What is not covered

- Faults of the world and of the harm check have no copy in Python: 14 of the listed faults. Two more are the same Python change as m01 and m15.
  `results.json` has the list.
- The faults are single changes. No mutant has two faults.
- The Lean text of a fault is a second text by the same agent. No proof says that it is the same fault. The run of the witness in the changed model is the test of it.
  That test found one error: the first Lean text of o07 gave no harm for the Python witness. The agent corrected it, and Lean refuses both texts.
  The Lean text of b01 is near to version 1, not equal. For o15, the rows of the Lean model have no fixed order.
- The Bend checker did not run. For the mirrored faults, `results.json` has the Bend verdict of the old records.
- The sets, the search and the generators existed before this study, and the same type of agent wrote them and the mutants. The numbers do not show the
  detection of faults that nobody thought of.
- "No route" and "no harm" hold in the bounds of the run only.

## Files and commands

| File | Content |
|---|---|
| `mutants.py` | the mutants: id, group, description, patches, and the Lean change |
| `run_power.py` | the detectors. The top of the file has the commands |
| `witnesses.py` | the hand-made witnesses |
| `Same.lean` | the proofs that 8 changes keep each answer. Put it in a copy of `competition/lean_model/`, build `Proofs.Cells`, and run `lake env lean Same.lean` |
| `report.py` | makes `results.json` and the three tables of this file from `records/` |
| `results.json` | each mutant with each detector, and the first witness |
| `records/` | the raw record of each detector |
