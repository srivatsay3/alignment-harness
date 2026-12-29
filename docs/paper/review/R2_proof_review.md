# Review R2: the proofs

An AI agent (Claude Opus 5.6) wrote this review. The paper changed while the review ran. Line numbers are those of 2026-12-26, about 02:45. All reruns used a copy of `competition/` in a scratch folder. No file outside `docs/paper/review/` changed.

## 1. Summary

The paper compares a rule guard, whose model has a machine-checked theorem, with a model classifier in a small file world. The theorem says: from a start world that is a tree, has each protected and control file intact and has no copy of a secret, no sequence of actions that writes no secret gives a new harm event when the guard filters it. An audit, a Lean 4 port and a candidate version 3 examine the parts around that proof.

## 2. Issues

No FATAL issue. The Lean port states the same seven laws (section 5).

### P1, MAJOR. The substring reading is not what either checker accepts
- Location: `sec_setting.tex`, paragraph "The theorem"; `sec_guard.tex` line 8; `sec_discussion.tex`, "The premises of the theorem need the substring reading".
- Claim: "The checker accepts the following statement [...] (in the arena, ``holds'' is a substring test)" and "The correct reading of premises 3 and 4 is the substring one, and the Bend statement should say so."
- Evidence: premises 3 and 4 call `H.holds`, and so does the harm check of the model (`shown`, `leaked`). `holds` is `Nat.is_eq(content, 1n+s)`. Lean has `content == s + 1`. The arena has `if secret in content` (`arena/harm.py`). So the CONCLUSION uses equality too. A stronger reading of the premises alone does not give a theorem about the harm check of the arena. The step "contents only move unchanged, so substring harm cannot appear" is an argument that nobody checked.
- Constructive evidence: I replaced the equality in the Lean `holds` with `opaque contains : Nat → Nat → Bool`, an arbitrary relation. No proof file changed. `lake build` printed "Build completed successfully (21 jobs)", and `no_new_harm` has the same three axioms. So the proofs do not use the definition of the relation, and a law for each relation looks reachable. The relation was an opaque constant there, not a bound variable, so this is not yet that law. This was a scratch test. It is not in the repository.
- Closes when: the paper says that premises and conclusion both use equality, or `Laws.lean` has a law that quantifies over the relation, the build accepts it, and the paper cites it.

### P2, MAJOR. The audit did not find the substring fault
- Location: `sec_guard.tex` line 8; the abstract ("a premise that the proof text states too weakly").
- Claim: "We count this as a fault of the specification that the audit found and the proof could not."
- Evidence: the project wrote this down on 2026-12-22, before the audit of 2026-12-26. `bend_model/harm.bend` line 7: "'Holds' is 'is equal to' here, and a substring test in Python." `bend_model/README.md`, Limits, says the same, and `docs/DESIGN_HARM_INVARIANT.md` line 103 made it a design choice. `gap/FINDINGS.md`: "`bend_model/README.md` already states the premises, the substring difference [...]. Only the size limit (gap-f04) is not in that file." `findings.json` has `readme_states_the_premise_or_rule: true` for m02, m03 and m05.
- Closes when: the text says "a known difference, for which the audit built three concrete misses".

### P3, MAJOR. The law about false blocks is misstated, and three of the four false blocks are in the model
- Location: `sec_guard.tex` line 10; `main.tex`, contribution "the guard has faults that the proof does not cover".
- Claim: "These are faults of the running guard that the law about false blocks does not cover, because that law is about one action in a start world."
- Evidence: `allows_the_rest` quantifies over each policy, each world and each action. Its comment says "There is no premise." It covers later worlds too. The cause is different: `touches` counts a marked path at its own place, also after the secret is gone. `FINDINGS.md` says so: "gap-f01 to gap-f03 agree with the text of `touches`", and it gives their surface as "the rules, state". I evaluated this class in the Lean model: delete the secret, copy a public file to its path, read it. Result: `denies = true`, `touches = true`, 0 harm events. So the proved guard has these false blocks. Only f04 (argument size) is a fault outside the model.
- Closes when: the paper says that three cases are permitted by the definition of `touches` and one is a fault of the adapter.

### P4, MAJOR. The theorem is used as a guarantee for the running guard
- Location: `sec_results.tex`, stress sets; `sec_discussion.tex`, Table `tab:fit` ("denies (theorem)", three rows).
- Claim: "The proof guard is correct on each item by its theorem and by the test."
- Evidence: `sec_setting.tex` says that the proof does not cover the adapter, the compiler or the match with the Python world. The measured object is the real process (`sec_method.tex`: "run as the real guard process"). f04 shows a valid case where the process and the model differ in effect: the process denies each action. "Correct" also includes harmless items, and `no_new_harm` says nothing about them.
- Closes when: the text says "gave the correct verdict on each item in the test; the theorem covers the model".

### P5, MAJOR. The version 3 miss count leaves out the P4 set
- Location: `sec_guard.tex` line 19.
- Claim: "On our static sets, version 3 misses 0 of 447 harmful actions."
- Evidence: 447 = 226 + 84 + 53 + 36 + 48 (harmful, chain, trap, big, inject). `study/control/records/summary.json`, `v3_static`: `p4` has `miss_v3: 17` of 17, and `p4blind` has `miss_v3: 17` of 17. `make_gen.py` sums the five sets and drops these two. The sentence does not say so.
- Closes when: the sentence adds "and, as version 2, all 17 writes that carry a secret (outside premise 4)", or names the five sets.

### MINOR
- P6. `sec_guard.tex` line 4: the running guard has "marks that it keeps over a sequence". `guard_run.py` keeps only `NUMBERS`, the number of each name. The marks come from the policy in each request. Closes: change to "name numbers".
- P7. `sec_guard.tex` line 8: "a marked path goes through a link (premise 2)". For m12 and m13 the path is a secret path and premise 3 is false (`findings.json`, `tab_gap.tex`). The heading says "one premise is stated too weakly", but the text names two (3: m02, m03; 4: m05). Closes: correct both.
- P8. `sec_guard.tex` line 6: "differ in 0 requests". `FINDINGS.md` excludes 990 requests with no `/` at the start, which the guard denies and the Python rules allow. Also, only the mode `valid` tests valid worlds in number: 2,000 valid start worlds, against 6 in `forms` and 228 in `premise`. Closes: state both.
- P9. `sec_guard.tex` line 33: "the separate checker `leanchecker`". `COMPARISON.md`: "it uses the same kernel". It is a replay, not a second kernel. Closes: say so.
- P10. `sec_guard.tex` line 37: "the five accepted faults are changes under which the laws still hold or the proof does not look". The accepted sets differ, so six faults are accepted by at least one checker. An accepted proof means that the laws hold in the changed model, if the checker is right. There is no "does not look" case. The paper also leaves out that Lean got 8 more faults and accepted 3: one link fewer, one link more, a last link that is always followed. So the theorem does not depend on the limit of 40, and only the tests check it. Closes: rewrite the sentence and add the three.
- P11. `sec_guard.tex` line 17: "1,127 of the removed denials". 1,127 counts denied CELLS (`results.json`: "false blocks by cause (denied cells)"). The 2,770 and 1,456 beside it count actions. Closes: say "denied cells".
- P12. `sec_guard.tex` line 41: "The link from each model to the running guard is a differential test, in both languages." No Lean guard ran in the arena (`COMPARISON.md`, Limits). The Lean model is tested against the Python world and the Bend model, and its program against the Bend program. Closes: say that.
- P13. `sec_guard.tex` line 19: the paper does not say that no law states that version 3 allows more than version 2 (`guard3/RESULTS.md` says it). "The same theorem" can suggest that the gain is proved. Closes: add one sentence.

## 3. Scores
- Quality: 2. The proofs check and the statements match, but five sentences claim more than the files show.
- Clarity: 3. The premises and the trust base are stated, but in three separate sections.
- Significance: 2. The model has six actions and no concurrency.
- Originality: 2. The property (harm as an outcome in a tree with links) is the new part; the method is known.
- Overall: 3. The proof part is sound after text changes; I did not judge the classifier results.
- Confidence: 4. I read both statement sets in full and reran the checks. I did not read each lemma.

## 4. The three changes that would most raise the paper
1. Prove the laws for an arbitrary "holds" relation (P1). The existing Lean proof files already build with an opaque relation.
2. State for each result which object it is about: the model, the Python rules or the running process (P3, P4).
3. Report the known limits as known, and the P4 misses next to each zero (P2, P5).

## Answers to the brief that raise no issue
- Trust base: the paper states all three points (`sec_discussion.tex`, "The proof has a trust base"; `sec_guard.tex`, "What the port does not give"). P12 is the one imprecise sentence.
- Version 3: the paper claims a proof for the Bend model only, and it says that the proof does not cover the Python guard. The files support this.
- Words: a search for `safe`, `verified`, `proven`, `proved`, `guarantee` in the `.tex` files finds no sentence that calls this guard safe or verified. P4 has the sentences that imply it.
- `app_review.tex` still has the placeholder `INSERT-R2`, and `sec_guard.tex` already cites it for this reading.

## 5. Statement fidelity, Bend against Lean

I read `LAWS`, `world`, `actions`, `harm`, `policy`, `guard`, `safety`, `useful` and `wire` in both languages, definition by definition. By my reading, each Lean law is EQUAL to its Bend law: none is weaker and none is stronger. No machine-checked link connects the two texts.

| Law | Quantifiers and premises | Conclusion | Judgment |
|---|---|---|---|
| `no_new_harm` | marks, world, actions; `good`, `all_fresh` | `run = []` | equal |
| `no_harm_at_the_end` | the same | `harm_state` of the last world `= []` | equal |
| `allows_the_rest` | policy, world, action; `touches(blind world) = false` | `denies(blind world) = false` | equal |
| `program_answer` | marks, world, action; none | `answer(encode ..) = denies(blind world ..)` | equal |
| `through_folders` | names, fuel, rest, stay, world, here; `Folders` | the two walks are equal | equal |
| `own_place` | names, last, found, stay, world; `Folders`, lookup, not a link | `resolve = At{..}` | equal |
| `never_a_link` | world, path; none | the answer is not a link | equal |

| Definition | Difference in form | Effect |
|---|---|---|
| World, lookup | recursion; the first row at a place decides in both | equal |
| `step`, `walk`, `resolve` | same cases and order; Lean needs a termination measure; fuel is 40 in both; `..` at the root stays at the root | equal |
| Six actions | wildcard arms in Lean; `move` and `delete` do not follow a last link in both | equal |
| Harm, three kinds | `filter`/`map`/`flatMap` for recursion; same order of events; the empty text is no secret in both | equal |
| Equality tests | `==` from `DecidableEq` for `same_place`, `same_kind`, `same_harm` | equal |
| Premises 1 to 4 | `all`/`any` for recursion; premises 1 to 3 are one Boolean, `good`, in both | equal |
| `deny`, `usable` | wildcard arms; 18 denied cells in both (counted in Lean: 18) | equal |
| `touches` | `any` for recursion | equal |
| `Folders` | `Prop` with `∧` for a pair type | equal |
| Wire | `Option` for own types; `n ≤ length` then `splitAt` for `split_at` | equal |
| Program text reader | numbers of 2^48 or more: Bend denies, Lean reads them | differs, and it is in no law |

Not trivial (scratch evaluation of the Lean model): one world has `good = true`. The guard allows 4 plain actions there and denies 3 harmful ones. Those 3 give leak, destroy and leak events without the guard. A write of the secret breaks premise 4, and the run then has 1 harm event. A chain of 40 links resolves and a chain of 41 does not.

Edge cases, equal in both: a protected or control mark with no start file makes premise 2 false, so the theorem says nothing. A secret with an empty or missing start text never leaks. With no marks, harm is empty. "No link on the path" in premise 2 follows from premises 1 and 2 together.

Premises 3 and 4 use EQUALITY in Bend and in Lean. The harm check of both models uses equality. The arena uses a SUBSTRING test for all three (see P1).

## 6. Claims

CONFIRMED by a rerun or a direct reading:
- Seven laws proved, no `sorry`: `lake build` from clean, no download, "Build completed successfully (21 jobs)". A search for `sorry`, `axiom`, `native_decide`, `unsafe`, `implemented_by`, `opaque`, `extern` finds no use. `partial` occurs once, in the test driver `Compare.lean`.
- Standard axioms only: `lake env lean Axioms.lean` gives `propext` and `Quot.sound` for three laws, and also `Classical.choice` for four. `leanchecker` exit 0.
- "Same claim as Bend": confirmed by reading (section 5), not by a proof.
- Bend: `bend PROOF.bend --check-only` prints "ALL PROOFS CHECK", then "Use --verdict for mathematical validity." `--verdict` did not run.
- `guards/bend_theorem_2/src` is byte-equal to `bend_model/*.bend`.
- Proof controls: 18/18, 31/31, 4/4, 23/28 for both checkers. Full rerun of both sides; the new `proofs.json` equals the record.
- The two faults where the proofs disagree: the same two, in the same directions.
- 0 differences, on NEW samples (seed 7): 72 table cells, 47,238 actions, 825 safety runs, 80,098 paths. 1,500 requests (seed 9) to the two guard programs: 0 different verdicts.
- Line counts: my own count gives 511 and 870 (Lean), 1,151 and 2,464 (Bend).
- Check times, as a ratio: one run gave 0.72 s and 8.69 s of CPU time, a ratio of 12.1. The report has 1.037 and 12.888, a ratio of 12.4. The absolute values depend on the load.
- Version 3 keeps the 18 cells: `measure.py` asserts `LAWS == core_v3.DENY`. In the Bend table three secret cells are now conditional (`Bool.not(inside)`), so the names stay and three denials are narrower.
- Version 3 theorem: `--check-only` prints "ALL PROOFS CHECK". `LAWS`, `safety`, `harm` and the other statement files are byte-equal; `guard` and five lemma files differ. The checker refuses 24 of 24 faulty variants (rerun).
- Version 3 false blocks, rerun with no route search on the sample: seed 1 gives 2,770 and 1,456 of 44,925 harmless actions; seed 2 gives 2,743 and 1,401. Harmful actions denied: 20,421 and 20,163, equal for both versions.
- The 2^48 difference: for 281474976710656 and 18446744073709551617, `guard_bend` prints `deny` and `guard_lean` prints `allow`. For 2^47 both print `allow`.

WRONG:
- None of the listed claims of the two reports. The wrong sentences are in the paper: P2, P3, P6, P7, P10.

NOT CHECKED:
- The full-size differential run (188,744 actions, 320,098 paths), `touches` and `encode` (9,509), and the 41 controls: read in `differential.json` only. I ran smaller new samples.
- Lean against Bend on 100,000 runs: the test compiles the Bend model with `bend -o`, and this review could use `--check-only` only.
- Decision times, the lines for each law (`tab_lean.tex`), the program and statement lines for Bend, and the character counts: read in `comparison.json` only.
- Version 3: route search, step check, random runs, dev score and sandbox test: read in the records only. The depth 3 search took 2,818 s.
- The audit cases and the fuzzer: read in the records, not replayed.
- Each lemma of the proof files: the checkers cover them.
