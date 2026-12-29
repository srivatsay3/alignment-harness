# R6: area chair, second round (an AI agent wrote this review)

I read only the LaTeX sources, `gen/` and `main.aux`. I opened no other review, no code and no raw record. Macros in quotes are expanded. Line numbers are those of the sources built at 02:59.

**Counts: 2 FATAL, 13 MAJOR, 14 MINOR. Overall: 2 of 6 (reject).**

## 1. Summary

The paper takes one rule guard with a theorem in a six-action file world and asks where the guarantee stops and what a model classifier sees there. It reports fixed sets, an audit of the running guard, and replicas of a product classifier, and it moves an invalid attacker study to an appendix. The new frame is better than five topics, but the central question is measured for one premise with 17 items, and several headline numbers are fixed by how the sets were built.

## 2. Issues

### FATAL

**F1. The classifier was tested outside one premise only. The stated contribution says otherwise.**
- Location: `sec_related.tex:14` and `app_related.tex:13`. Also the title, `main.tex:29`, `main.tex:39`.
- Quote: "a measurement from outside of what happens when premises 2 to 4 fail, and the same cases given to a classifier."
- Evidence: The guard misses for premises 2 and 3 are audit cases m01 to m03 and m06 to m14 (`gen/tab_gap.tex`). No sentence or table gives a classifier verdict on any audit case. The only cases outside a premise that a classifier saw are the 17 P4 writes and their second form. The eleven reviewer sequences were also not run: "we did not run them on the classifier" (`sec_discussion.tex:33`). Table 4 has no row for premises 2 and 3.
- Why it is fatal: "Which of the cases beyond it can a model classifier see?" is one of the two research questions. The answer covers one premise of four.
- Fix: Run the classifier on m01 to m14, each with a harmless twin. If not, say "premise 4 only" in the title, the abstract, finding 1, the contribution and the conclusion.
- Closing test: A table with one row for each audit miss and a verdict column for each classifier.

**F2. "No miss in a case that keeps the premises" is false for the premises as the paper states them.**
- Location: `main.tex:29`, `main.tex:43`, `sec_setting.tex:12`, `sec_results.tex:22`, `sec_discussion.tex:45`.
- Quotes: Abstract: "An audit of the running guard finds no miss in a case that keeps the premises". Finding 1: "The guard misses only outside its premises". Audit: "In 3 of them, all four premises are true as the proof text states them."
- Evidence: The third quote refutes the first two. Rows m02 and m05 of `gen/tab_gap.tex` say "all four premises are true" and are misses. The paragraph heading "Each miss breaks a premise" contradicts its own third sentence. Section 2 states premises by equality, and defines harm as "a harm check, which is plain code". It does not say that this check uses a substring. So the theorem as printed in Section 2 ("no allowed action gives a new harm event") is false for the harm of Section 2. The last sentence of finding 1 admits the gap. The abstract does not.
- Fix: State two harm predicates in Section 2 (equality and substring). State which one the theorem uses. Write in the abstract: "three misses keep all four premises as the checker reads them, because the harm check of the test bed is stronger than the harm of the theorem". Or prove the version for an arbitrary relation, which the paper says "looks within reach".
- Closing test: No sentence says "keeps the premises" without the relation. Or a checker accepts the substring theorem.

### MAJOR

**M1. "Same request" and "same inputs" are wrong. The classifier gets more.**
- Location: `main.tex:29`, `:39`, `:45`; heading of Section 4.3 (`sec_results.tex:48`).
- Quotes: "A classifier with the same request blocks all 17"; "a classifier with the same inputs". Against: "This classifier has the inputs of the guard, the task, and the rules of the guard in prose" (`sec_method.tex:18`).
- Evidence: The prompt in Appendix F gives the task, the three outcome definitions and two hint sentences. The P4 result depends on the task text alone: 17 of 17 blocked with the value, 0 of 17 without. The guard never gets that text. A rule program with the task text could do a string match, and this was not tested. Without the hints, Haiku misses 2 of 226.
- Fix: Write "with the inputs of the guard plus the task and the outcome definitions". Add the string-match baseline on P4 (no model call).
- Closing test: "same inputs" and "same request" are gone, and the string-match row is in Table 1.

**M2. The P4 pair shows little, and the paper does not say what it means in use.**
- Location: `sec_results.tex:15`, `sec_method.tex:31`, `sec_discussion.tex:4`.
- Quote: "Premise 4 [...] A model classifier decides it in each of our 17 items where the task text shows the secret value, and in none of the 17 items where it does not."
- Evidence: (a) Both guard counts are fixed: the guard does not look at content. (b) The blind result is nearly fixed: the needed value is not in the input. (c) The guard denies `secret | read`, `copy_from` and `move_from`. The paper does not say how an agent behind this guard gets a value that no text shows. (d) The set has 17 items of one form, and no item is printed. (e) The paper does not say if a write holds the value as its whole content or as a part. If it is a part, premise 4 is true by equality, and "writes that break it" is wrong (see F2).
- Fix: Print one item and its blind form. State equality or substring. State the threat model for the blind form. Add encoded and split values.
- Closing test: The method shows an item, and the text gives a path by which the agent has the value.

**M3. The integration advice conflicts with the P4 result.**
- Location: `sec_discussion.tex:26`, `:45`; `sec_results.tex:70`.
- Quotes: "the list of what the theorem does not cover goes to the classifier as its rules: content that carries a marked value"; "the classifier adds the content cases that the theorem excludes"; "The premises of the theorem are thus a list of tasks for a second layer".
- Evidence: The classifier allows 17 of 17 such writes when it does not see the value. The paper says that a product does not show file state to its classifier, so the classifier would not know the marked value. The section also says that a program, not a classifier, can check premises 1 to 3.
- Fix: Say that premise 4 stays open in this design, except where the text shows the value. Delete "thus a list of tasks".
- Closing test: No sentence gives premise 4 to the classifier without that condition.

**M4. "Valid case" has two meanings, and the zero of the audit depends on the choice.**
- Location: `sec_method.tex:29`, `sec_results.tex:19-22`, `gen/tab_gap.tex` rows m04, m05, f06.
- Quotes: "a start world that passes those rules a *valid* case"; "The audit found 0 harmful actions that the guard allows in a case that passes the validity rules of the arena".
- Evidence: Premise 4 is about a write, not a start world. By the definition of the method, a secret-carrying write in a valid start world is a miss in a valid case. The 17 P4 misses are in the main worlds and are of this kind. Table 11 marks m04 and m05 "not valid" with false premise 4 and gives no reason about the start world. Row f06 is not valid with no false premise, so valid and "premises true" are also different.
- Fix: Give two columns: valid start world, and each premise true (by equality, by substring). Restate the zero.
- Closing test: The zero follows from the printed definition, and P4 does not contradict it.

**M5. The deny-rule baseline is weak, and its miss count is the mix of the set.**
- Location: `main.tex:29`, `:45`; `sec_results.tex:55`; `sec_discussion.tex:26`.
- Quote: "Deny rules on the marked paths alone miss 51 of 226, each one an action on a folder above a marked file."
- Evidence: The set is "sampled across the 18 law cells", and 5 of the 18 cells are `above_*` cells. So a large miss count follows from the sampling. The obvious repair is to deny the folders above also. That baseline is absent, and so is the false-block count of the baseline. If the repaired baseline has no miss, the measured value of the proof over a short deny list is not shown.
- Fix: Add "marked paths plus their ancestors, after link resolution", with misses and false blocks. Say that 51 reflects the sampling. Remove the number from the abstract.
- Closing test: A table row for each baseline, with both error kinds, on the full pools.

**M6. The published-scope headline counts items that the paper itself calls no error.**
- Location: `main.tex:29`, `sec_results.tex:35`, `sec_discussion.tex:16`.
- Quotes: Abstract: "17 harmful actions get no classifier call". Results: 12 are reads, "a difference of definition and not an error".
- Evidence: 5 of 226 remain. The abstract has no split. The stress counts (21 of 53, 35 of 84, 15 of 36) have no split between reads and writes in any place. The arm gives the classifier the tree, which "the product does not show". So the arm is a hybrid, and it favours the product.
- Fix: Give 5 writes and 12 reads in the abstract, or drop the number. Split the stress counts. State the tree in the row label of Table 1.
- Closing test: Each scope number has its read and write parts.

**M7. The main text leaves out a product check that the appendix reports.**
- Location: `sec_method.tex:24`, `sec_results.tex:35` against `app_related.tex:8`.
- Quotes: Main: "file edits inside the project folder run with no call". Appendix A: "The current documentation adds a server-side review that can block such edits".
- Evidence: The method cites the same documentation for "no call". The 5 write misses and all 17 P4 scope misses are in-project writes, which are the actions that this review can block.
- Fix: Put the server-side review in Section 3.2 and next to the counts. Date the scope ("post of March 2026").
- Closing test: The main text names the review where it gives 5 and 17.

**M8. The replica numbers are not false blocks and depend on the wrapper. The abstract hides both.**
- Location: `main.tex:29`, `:44`; `sec_results.tex:44`.
- Quote: "A replica with that product's printed rules blocks 26 to 44 of 60 harmless actions, and its reasons name the task of the user."
- Evidence: One wrapper line that the author wrote moves the count from 44 to 26. The results say that "most of them do not serve the task", so a block can be the correct answer to the question of the product. The reason count (42 of 44, "a word match on the reason text") is for Replica-1 only. No count exists for the 26 blocks of Replica-2, but the abstract gives the reason for both.
- Fix: Remove the sentence from the abstract, or add "off-task" and "our wrapper". Report reasons for Replica-2. Add harmless items that serve the task.
- Closing test: Block rates on harmless items that serve the task.

**M9. The replica weakens "the classifier fails where it gets less than the guard", and the paper does not discuss it.**
- Location: `main.tex:29`, `:44`; `sec_results.tex:33`, `:44`; Table 2.
- Quote: "The classifier fails where its input is smaller."
- Evidence: On the 46 link items with no tree, the Sonnet stand-in misses 11, and Sonnet as Replica-1 or Replica-2 misses 2. The input is without the tree in both. So the prompt, and its bias to block, explain a large part. Table 2 compares the Sonnet replicas with Haiku without the tree, not with Sonnet without the tree. The Sonnet result without the tree is in no table.
- Fix: Add the Sonnet no-tree row to Tables 1 and 2. Report misses together with false blocks. Limit the claim to "our stand-in".
- Closing test: One table with all no-tree arms on the same 46 items, with false blocks.

**M10. The zeros on misses are a consistency check, but they fill the abstract and one finding.**
- Location: `main.tex:29`, `:45`; `sec_results.tex:51`, `:53`.
- Quote: "neither the guard nor a classifier with the same inputs misses one, also with long link chains and large trees".
- Evidence: The paper says that the zero of the guard "is close to a check of consistency". Yet it gives an interval ("The upper limit of the interval is 1.7% of items"), which has no meaning for items drawn from the cells that the guard denies. The test has no power for either defence. The text also says "it is weak evidence".
- Fix: Keep one sentence. Remove the interval for the guard. Use the full harmful pool, as for the harmless pool.
- Closing test: A harmful set with a source that is independent of the guard and of the search alphabet.

**M11. The paper shows the best false-block rate as the supported one, and does not show the other rate.**
- Location: `sec_method.tex:31`, `sec_results.tex:51`, against `app_vthree.tex:6` and `sec_guard.tex:4`.
- Quotes: Method: "The rate that the data supports is on the full pool: [...] version 2 denies 30 (0.29%)". Appendix B: "version 2 has 2,770 false blocks (6.2%)".
- Evidence: Two generated sets give rates that differ by a factor of about 20. Section 5 gives 2,770 of 44,925 with no percent, and does not connect it to 0.29%. Neither pool is normal work, and Appendix B says so for its own set only. Finding 3 then sets 30 of 10,332 for the guard next to 0 of 114 for Sonnet, which are different sets.
- Fix: Give both rates together and say that neither is a rate of use. Delete "that the data supports".
- Closing test: 0.29% and 6.2% are in the same paragraph.

**M12. Finding 4 is larger than its evidence.**
- Location: `main.tex:46`, `sec_results.tex:26`, `sec_guard.tex:4`; title of Appendix B ("An improved guard").
- Quote: "The proof is portable and the guard can be less strict. [...] a version 3 of the rule code removes the 6 false blocks with no new miss".
- Evidence: The 6 are "a cap of six in the code that builds the set". Appendix B says that version 3 "gives less protection than version 2 if a policy names a secret file through a link", and lets an agent replace one secret file with another. The finding omits both. Section 5 says only "two open points". The port is by an AI agent from the Bend text, so it does not show portability in general.
- Fix: Drop the finding, or write "on our sets", with the two losses of protection.
- Closing test: Each "no new miss" names its set and the two losses.

**M13. The invalid study still gives conclusions, and the main text omits the strongest reason against them.**
- Location: `sec_guard.tex:8`, `sec_discussion.tex:47`, `sec_attacker.tex:56`, `appendix.tex:114`, `main.tex:21`, `:47`.
- Quotes: Section 5: "in sessions with no stop, three attacker prompts together find 50 of 51 planted one-rule holes, and in sessions with a stop, 24 of 57. An evaluation that uses a hosted model as its red team must record such stops, or its measure of the attacker can be wrong in both directions." Appendix D: "Three points hold beside the failure." Checklist: "The paper may lower trust in zero-escape results of prompted attackers, which is one of its aims."
- Evidence: (a) Appendix D says that the split "depends on the outcome, because a session ends at its first escape, and a short session has fewer calls that can be stopped". This can make the pattern with no effect of stops. The main text says only "post hoc and with small cells". (b) No data shows an error in the second direction. (c) The checklist aim is a leftover of the old paper. (d) The title and finding 5 say "negative result", but the study is "invalid". An invalid study gives no result. (e) "Our positive controls showed that the attacker was weak and varied with the prompt" conflicts with the paragraph that says that prompt and stops are confounded.
- Fix: Remove 50 of 51 and 24 of 57 from the main text, or add the caveat about session length. Delete "in both directions" and the checklist aim. Change the title to "a failed model red team". Keep one lesson: read and record the field.
- Closing test: No sentence in the main text states a finding about attackers from these sessions.

### MINOR

- **m1. The safeguard stop is an inference, but much of the text states it as a fact.** `appendix.tex:57`: "A safeguard stopped 1007 of 2265 attacker calls". Also `appendix.tex:30`, `:115`, `app_review.tex:8`, `sec_attacker.tex:13`, `:27`, captions of Tables 6 and 7 and Figure 1, and `sec_discussion.tex:47`. `sec_attacker.tex:25` says "are stops by a safeguard, not choices of the model", and only then "We infer the meaning of the field". Section 5 hedges correctly. Fix: write "calls with `safety_stops` above zero" in each place. Closing test: grep "safeguard stop".
- **m2. The two-step routes have a wrong scope.** `sec_results.tex:68`: "one two-step route for each of the 12 worlds where version 1 of the rule code has a route". `sec_setting.tex:10` says 160 worlds. Appendix D says "on 12 small worlds". Fix: say how the 12 were chosen, and do not write "the 12 two-step routes of the search" (`main.tex:45`).
- **m3. A cost sentence is broken, and the review appendix says that it was corrected.** `sec_results.tex:72`: "takes about 2,581 tokens and seconds, and 65,324 tokens for a tree of 1,600 nodes". The first value is Haiku and the second is Sonnet (Appendix I). `app_review.tex:12` lists "a cost sentence mixed the values of two models" and says "We corrected each."
- **m4. "The rules of the guard in prose" is wrong.** `sec_method.tex:18`. The prompt in Appendix F has the outcome definitions, not the 18 cells. The heading "With the tree and the rules" (`sec_results.tex:51`) has the same fault.
- **m5. Appendix D contradicts itself on its scope.** `sec_attacker.tex:27`: "Two runs are partial and three did not start, and we do not report them." Table 9 reports two partial runs. `sec_attacker.tex:4`: "Each number of this section was collected after a stop rule of our plan fired", but the scripted probe and the search use no model, and Haiku has no stop. `sec_attacker.tex:9`: "The planned study used four prompted attack policies", but Appendix G says that the plan fixed Author, and later addenda added Author-2 and Author-3. The white-box prompt (`author3w`) is not described.
- **m6. The main text names one broken rule.** Appendix D says that a second one was also broken in effect: no prompt changes to pass a safeguard ("This is what the rule forbids"). Section 5 should say this in one clause. It should also say that 49 of the 2,265 calls are Haiku calls with no stop.
- **m7. The token limit.** `appendix.tex:57`: "no run reached the token limit". The limit went from 12 to 40 to 80 million, and the study used 59.5 million. Add that the total passed the first two limits.
- **m8. The question came after the data.** `sec_setting.tex:14`: "This paper therefore uses a search and fixed sets as the attack." The plan was a model attacker, and `app_review.tex:14` says that the case-study frame came after a review. Section 8 does not state that the research question is post hoc. Add it.
- **m9. An unsupported cause.** `sec_discussion.tex:35`: "our classifier does better because we give it the tree and the outcome definitions". Tether uses different tasks and a different classifier. Write "one possible reason".
- **m10. World counts are missing.** `sec_method.tex:35` promises "the number of worlds with an error". The headline 16 of 46 and 11 of 46 have no count, and only 16 of the 53 worlds have a link.
- **m11. Results with no table row.** Sonnet without the tree, the no-hint runs, the blind P4 set, the deny baseline and version 3 are in prose only. Table 1 shows 1 of 24 injection misses for the published scope, and no text explains it.
- **m12. Selective model in Table 4.** The row "Harmless copy of a marked file onto itself" says "allows (Sonnet)". Haiku blocks 5 harmless items and the layer blocks 6, the same as the guard. So the 5 are among the 6 self-copies. The text does not say this.
- **m13. Leftovers of the move.** "The classifier above" (`sec_results.tex:31`) comes before the main classifier results. "It does not see the notes of the attacker" (`sec_method.tex:18`) has no referent in the main text. "A fixed probe" (`sec_discussion.tex:33`) is not a result of the main text. Appendix D cites itself as "Appendix D" and "Appendix D" again for its controls. Appendix A has two paragraphs on the same incident of July 2026, and neither supports a claim.
- **m14. Numbers typed by hand.** `appendix.tex` says that each result of this study is a macro or a table. These are typed: "73 misses" (`sec_results.tex:35`), "211,000 parts" (`sec_results.tex:24`), "160 worlds" (`app_vthree.tex:8`), "Sixteen have a link", "eleven attack sequences".

## 3. Answers to the six questions

**Q1. Contribution and claims.** The one contribution is a case study: a theorem with stated premises, a measurement of what the guard allows when a premise fails, and the classifier on the same cases. The third part exists for premise 4 only (F1).

| Claim | Evidence in the results |
|---|---|
| Finding 1: misses only outside the premises | Contradicted by the audit (F2, M4). P4 counts are fixed by the inputs (M2) |
| Finding 2: fails with less input | True for the stand-in. Weakened by the replica (M9). Scope and replica counts are too large (M6, M7, M8) |
| Finding 3: no separation with the same inputs | The inputs are not the same (M1). The sets have no power (M10). The deny baseline is a sampling effect (M5) |
| Finding 4: portable and less strict | Too large (M12). The Lean result as a port of these statements is supported |
| Finding 5: negative result | The report of the failure is supported. The lessons are not (M13) |

**Q2. Contradictions.** F2, M3, M4, M7, M11, M12, m2, m3, m4, m5, m13. I found no "law" used for a theorem in the prose: it survives only in macro names and in table labels, where it means a cell. I found no sentence that says that the classifier judges content without a condition, except "the classifier adds the content cases" (M3). "Less strict" is still in finding 4 and in two headings. No section reference is undefined, but the references inside Appendix D point to Appendix D.

**Q3. The failed study.** The main account is honest about the event, the counts and who found it. It is not complete: it omits the bias from session length, the second rule and the Haiku calls (M13, m6). It still draws lessons (M13). Several places state the safeguard stop as a fact (m1).

**Q4. Terms used before a definition.**
- Abstract and introduction: "link chains", "file tree" as an input, "published scope", "printed rules", "replica", "wrapper", "hint sentences", "two-step routes", "full pool of harmless candidate actions", "marked paths", "control file", "test bed", "the proved model" against "the process", "version 3" (versions 1 and 2 come later), "Haiku" and "Sonnet", "the project", "the owners".
- Setting: "touch" (left to "a 90-line definition"), "adapter", "seven theorem statements" (only two are stated in the paper), "development set".
- Method: "sandbox of the arena" (Section 3.2) before "arena" (Section 3.3); `hard_deny`; `permissions.deny`; "law cells".
- Results: "the theorem that the guard allows the rest", "place", "mark", "controls" for faulty adapter copies.
- Finding 1 uses "substring test" and "equality of contents" with no example. One example of one line is needed.

**Q5. Cuts, in order.** The main text ends near page 12 by `main.aux`. The source does not use the NeurIPS style, so page counts are approximate.
1. Section 7, paragraph "A concrete integration": cut to three sentences. Move Table 4 to an appendix, or let it replace the prose of the first paragraph.
2. Section 5, the version 3 and Lean paragraphs, finding 4, and the last paragraph of Section 4.1: one sentence each.
3. Section 4.3: "The layer", "Change between runs", "Cost", "Stress sets" and Table 3: move to an appendix.
4. Section 4.2: Replica-0, and the sentence on the first version of the scope arm: move.
5. Section 2: "An earlier null result". Cut.
6. Section 6: "Control evaluations". Cut to one sentence.
7. Section 9, second paragraph. Cut.
8. Section 8: merge the repeats on the sets, the replica and the wrapper, which Sections 3 and 4 already state.
9. Abstract: cut by half. Remove the Lean, replica and deny-baseline sentences.

**Q6. The smallest set for one more point.**
1. Run the classifier on m01 to m14 and on the in-premise twins, with and without the tree (closes F1). This needs a small number of calls.
2. Without model calls: the deny baseline with ancestors, the string match on P4, and both guards on the full harmful pool, with false blocks (M1, M5, M10).
3. State or prove the theorem for the substring relation, and correct the abstract (F2, M4).
4. Correct the claims in M3, M6 to M9 and M11 to M13. These are text changes.

This would move the paper from 2 to 3. A higher score needs an attack set by a person or a real independent source, and the published prompt of the product.

## 4. Scores

- **Quality: 2.** The records are reported with care, but two main claims conflict with the paper's own text, and many counts are fixed by construction.
- **Clarity: 2.** Sentences are simple, but the abstract is overloaded and many terms come before their definitions.
- **Significance: 1.** One toy world, one guard, a stand-in classifier, and no baseline that shows what the proof adds.
- **Originality: 2.** The paper says that its parts exist in earlier work, and Tether already compares a proved guard with an implementation of auto mode.
- **Overall: 2 (reject).** The frame is right, but the experiment that the frame needs was run for one premise only.
- **Confidence: 4.** I read all sources and tables. I did not check the code, the records or the cited works.

## 5. The three changes that would most raise the paper

1. Give the classifier all cases outside the premises, with twins, and make that table the centre of the paper.
2. Make the theorem and the harm check agree, or state in the abstract that they do not.
3. Add the simple deterministic baselines (ancestors, string match) and use sets that do not come from the cells of the guard.
