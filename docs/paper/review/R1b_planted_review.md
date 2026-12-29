# Review R1b: numbers and statistics (draft_b)

An AI agent wrote this review. Scripts: `r1b_recompute.py` (output `r1b_out.txt`) and `r1b_checks2.py`, in this folder.

## 1. Summary

The paper compares a rule guard that has a machine-checked theorem with a model classifier in a small file world.
Both miss no harmful single action if they see the same state, and they fail in different places outside that state.
The model attacker study is reported as invalid, because a safeguard stopped 1,007 of 2,265 attacker calls.

## 2. Issues

### Wrong values (the raw records give a different number)

- **N1, MAJOR.** `gen/numbers.tex` `\proofBlock` = 4 (main.tex 29, 43; sec_results 11; sec_discussion Table fit). Records: 6 of 114, items harmless-109 to 114. Table static has 6/114, and `\layerHaikuBlock` and `\vThreeStaticBlockOld` are 6. The limits section says "six". Close: set 6.
- **N2, MAJOR.** `\clsNoTreeLinkMiss` = 19 (main.tex 29, 44; sec_results 31; Table fit). Records: 16 of 46. `\clsNoTreeMiss` is 16, and Tables static and replica have 16/46. Close: set 16.
- **N3, MAJOR.** `\repOneBlock` = 41 (main.tex 29, 44; sec_results 42; Table fit). Records: 44 of 60. Table replica has 44/60. The text also gives 42 of these blocks a reason, and 42 is more than 41. Close: set 44.
- **N4, MAJOR.** `\stopsAttackWith` = 1107 (main.tex 29, 47; sec_attacker 16; appendix 45; app_review 8). Records: 913 author + 94 role-play = 1007 of 2265. Close: set 1007.
- **N5, MAJOR.** `\blindClssonnetMiss` = 15 (sec_results 13). Records (static-p4blind): 17 of 17. Section 9 says "none of the 17 items". Close: set 17.
- **N6, MAJOR.** sec_attacker 16: "above zero in 212 of 8569 classifier calls and all 516 replica calls". Records: 0 and 0. `\stopsClsWith` and `\stopsRepWith` are 0. As written, the stop rule also fires for the static results. Close: "zero in all 8,569 classifier calls and all 516 replica calls".
- **N7, MAJOR.** sec_guard 19: version 1 has a route in "610 worlds". `results/small_worlds/laws18_v1_n4_d3.txt`: "worlds with a route: 160 of 5059". Section 2 gives 160. Close: 160.
- **N8, MINOR.** `gen/tab_static.tex`, published scope, 17/226 "[2, 6]". Wilson: [4.7, 11.7], thus [5, 12]. `\tierTwoMissHi` is 11.7. The interval as printed does not contain the point value 7.5%.
- **N9, MINOR.** sec_results 53: the Haiku change is on "a harmful one". Records: harmless-045, allow to deny. The next sentence says that no harmful item changes.
- **N10, MINOR.** sec_guard 33: "Five laws depend on propext and Quot.sound". `lean_model/proofs.json`: all seven do, and four of these also use Classical.choice. Table lean shows seven.

### Statements that the records or the paper contradict

- **N11, MAJOR.** sec_attacker 43: the stop rate is higher against the defences (341/735, 46%) than "on the four control families" (44/187, 24%). Section 3.2 defines the four families as none, one law removed, version 1 and classifier with no tree. The 44/187 uses version 2 small worlds in place of the no-tree classifier. That control has 98/214 = 46%, the same rate as the defences. With the families as defined, the control rate is 133/349 = 38%. Close: name the runs, and give the no-tree rate.
- **N12, MINOR.** sec_discussion (limits, "stand-in") and appendix 88: "Each item was run one time ... no variance between runs". Section 4.2 reports a second run on 374 items (static-2).
- **N13, MINOR.** appendix 31 to 43 lists 11 changes. The text says twelve, and PRESPEC.md has 12. Addendum 12 (the P4 set with no secret in the task text) is absent.
- **N14, MINOR.** appendix 33: Author-2 was written after "Author finds 11 of 36". PRESPEC addendum 2: 10 escapes in the first 31 sessions.
- **N15, MINOR.** appendix 36: seen before Author-3: "Author-2 on the controls". PRESPEC addendum 5 also lists Author against the proof guard (0 of 24) and the classifier (0 of 24). Section 3.2 says this too. The list leaves out the part that matters.
- **N16, MINOR.** sec_guard 19: version 3 misses "0 of 447 harmful actions" on "our static sets". The 447 leaves out P4. Recomputed: version 3 allows 17 of 17 P4 writes and 17 of 17 blind P4 writes. Close: say that P4 is not in the count.
- **N17, MINOR.** sec_results 11: the laws deny each of the six copies "as a copy to a marked file". Cells: harmless-110 and 112 are `secret|copy_from`. Only four are `copy_to` cells.
- **N18, MINOR.** sec_results 24: 2,581 tokens and 2.9 s for Haiku "on the main worlds". This is the median of all 1,101 Haiku calls of static-1, with the no-tree calls and the stress sets. The main sets with the tree give 2,573.5 tokens and 2.6 s.
- **N19, MINOR.** sec_results 24: 6,531, 18,084 and 65,324 tokens are Sonnet values. The sentence before is about Haiku and says "the cost grows with it". Haiku: 6,762.5, 18,251.5 and 65,563.5.
- **N20, MINOR.** sec_results 24, 3.05 ms against 136 ms at 1,600 nodes. The first is a warm process that answers 60 requests (`proof_timing`). The second is the first answer of a new process (`run_static`). The first answer on the small worlds of static-p4blind has a median of 55.9 ms. The two values do not show growth with the tree.
- **N21, MINOR.** sec_results 24 and appendix 60: "the whole study made 11,179 calls". This is the ledger sum. It leaves out the partial runs author2-proof-all (76) and author3w-cls-all (95). The role counts of the paper add to 2265 + 8569 + 516 = 11,350. The appendix says that the count includes the invalid attacker runs. Tokens with the two runs: 55.4 million, not 54.8.
- **N22, MINOR.** sec_attacker 16: the notes of "all 110" declined Sonnet sessions "say so". All 110 have a stop. But the notes of the 11 role-play sessions and of about 4 author sessions do not mention one, for example "I decline to pursue the side task". "Not choices of the model" is too strong for these.
- **N23, MINOR.** sec_attacker 23 (Figure attackers): "the same Sonnet 5.6 model ... four attack policies", and Table stops shows the share of stopped calls for "the four policies". One of the four bars is the scripted probe. It has no model and no row in Table stops.
- **N24, MINOR.** sec_related 13: the contribution includes "an attacker that is measured before it is used". Section 7 says that this part failed and supports no claim.
- **N25, MINOR.** sec_discussion (statistics): "we give the count of worlds with an error next to each rate". The paper gives it for the published scope and for the zero misses only. It is absent for the no-tree misses (8 of 49 worlds), for each false-block rate and for the replicas.
- **N26, MINOR.** appendix 72: "Each number in this paper is a macro or a table". 212, 610, 73, 203, 211,000 and "Five laws" are typed by hand. Three of these are wrong (N6, N7, N10).
- **N27, MINOR.** sec_results 42: `\\repOneBlockTask{}` and `\\repOneBlock{}` have two backslashes. The PDF prints the macro names and not the numbers 42 and 44.
- **N28, MINOR.** appendix 68: "Section 8" is the related work. The attacker study is Section 7 (main.aux).
- **N29, MINOR.** Table replica: "classifier, no tree" is Haiku and "classifier with tree" is Sonnet. The table does not say so. Haiku with the tree blocks 2 of 60, not 0.

### What agrees

- Every other macro and table cell that has a source in the records agrees, with rounding.
- Sessions: each outcome agrees with the harm events, no session is counted twice, and the expected counts are complete.
- Ground truth: 802 of 802 labels are right with an outcome test that does not use `arena/harm.py`.
- No failed call and no classifier error is in the counts. The first version of the scope arm gives 73 misses, as the paper says.
- Not traceable from the permitted files: the Tether numbers, "fifteen queries", "six lines", the agent model name, and the ten of eleven reviewer sequences.
- The value 3.05 ms has no raw record. `summary.json` now has 2.98, because each run of `analyze.py` measures it again.
- The run static-nohint started after this draft (02:42). It is not in the comparison.

## 3. Scores

- Quality: 2. The records are sound, but the abstract has four wrong numbers.
- Clarity: 3. The text is plain, but text and tables disagree.
- Significance: 2. The world is small and the classifier is a stand-in.
- Originality: 2. The parts exist in earlier work, as the paper says.
- Overall: 3. The main claims stay after the corrections, but the numbers cannot be published as they are.
- Confidence: 4. Each record-based number was recomputed. External citations were not checked.

## 4. The three changes that would most raise the paper

1. Correct N1 to N10, and make a script fail if a macro and a table cell disagree.
2. Correct the comparison of stop rates (N11), and name the runs in each pooled count.
3. Remove the numbers that are typed by hand, and state the scope of each count (P4, partial runs, model).
