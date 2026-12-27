# R11: fourth area-chair review

Copy read: `scratchpad/frozen4/paper` (34 pages). Result files read: `study/integration/results.json`, `by_op.json`, `proof_on_commands.json`, `study/power/results.json`, `lean_model_rel/results.json`. No experiment, model call or network.

**Counts: 0 FATAL, 14 MAJOR, 18 MINOR.**

## Summary

No headline number is wrong. Each number that I could trace to the five result files is equal to its macro and to its use in the text. The defects are in scope, cause and base. One sentence of Section 7 is false as written (M1), one sentence of the conclusion contradicts Section 4.1 (M4), and a result of the file system study with a worse rate than the headline has no text at all (M3).

I give M1 the severity MAJOR and not FATAL. The headline count (762 of 4,075) is right and its cause is right. The false part is a general statement about the model.

### Numbers that I checked against the result files

| Claim | File value | Result |
|---|---|---|
| 21,734 `cp` and `mv` runs, 4,075 with harm, 762 allowed (19%), 53 worlds | `by_op.json`, "copy and move" | equal |
| 635 moves and 127 copies | `by_op.json` | equal |
| The guard process allows all 762 | `proof_on_commands.json` | equal |
| 2,556 path checks, 0 differences | `results.json` | equal |
| 18 small-world system-call cases, in 9 worlds, all folder onto folder | `results.json` | equal |
| 65 faults; 36, 36, 43, 44, 50, 53 | recomputed from the mutant list; 53 needs the Large set | equal |
| 55 with known harm, 10 without, 2 that no test finds | recomputed | equal |
| Lean refuses 56 of 57, and 7 of 8 neutral changes | `results.json` | equal |
| 7 faults that tests find and Lean did not run | `o13 o14 h1 h3 h4 h5 h6` | equal |
| 48 refused mutants with a harm sequence (typed by hand in Appendix D) | recomputed: 48 | equal; the caveat "we did not check this count" can go |
| `sorry` 0, 3 audit cases, 12,000 cases, 0 differences | `lean_model_rel/results.json` | equal |

I could compare the classifier, scope, replica, pool and safety-stop numbers only with the macros and the tables of the paper. They agree there. From the permitted files I could not check: that premises 1 to 3 are true for each of the 17 P4 items, and each statement about product documentation.

## 1. MAJOR issues

### M1. "The model is not wrong about its own actions" is false
File: `sec_discussion.tex`, Section 7. Related: `main.tex`, finding 2, "The fault is in this translation and not in the model".

Quote: "The model is not wrong about its own actions: the count is zero for the system-call form, and the rule core denies each of the 762 commands when the destination is written in full."

Evidence: with system calls, the model and the real tree differ in 760 of 25,553 runs in the 53 worlds (Table 6 of the paper). In 669 of these a move succeeds in the model and fails with ENOTDIR. In 91 a copy of a file onto itself succeeds in the model and fails in Python. In the small worlds, 18 allowed system calls cause real harm, because the model refuses a rename onto an empty folder. Section 7 itself gives the 18 three sentences earlier. A zero count of allowed harm is not evidence that the model is right.

Replacement, Section 7: "In the 53 worlds, the system-call form gives no allowed harm, although the model and the system differ in 760 of 25,553 runs; the 18 small-world cases are a difference of the model itself. The rule core denies each of the 762 commands when the destination is written in full."

Replacement, finding 2, last sentence: "For these commands the fault is in the translation, which this study chose and no proof covers. In an extra set of small worlds, the model itself differs from the system call in 18 allowed harmful actions (Section 7)."

### M2. The abstract gives half of the cause of the 762 and hides who chose the translation
File: `main.tex`, abstract.

Quote: "the guard allows 762 when each command goes to it as the model action with the same two paths: a move into a folder that exists fails in the model and succeeds as a command."

Evidence: 127 of the 762 are copies. The translation is a choice of the study, not a part of the guard or of a product. The hook of the study, which writes the destination in full, denies all 762. The abstract says none of this, so a reader will take 762 as a miss rate of the guard. "The guard" is a correct subject here, because the guard process was run on all 762. "4,075" is a correct base, but it is a count over a built alphabet and not over normal commands.

Replacement: "But we also ran each copy and move of the alphabet as a plain `cp` or `mv` command. 4,075 of these cause harm on the real tree, and the guard allows 762 of them if a simple translation gives it the same two paths. A copy or a move into a folder that exists fails in the model and succeeds as a command. The Python version of the guard denies all 762 when the destination is written in full."

Note: the record shows the last sentence for the Python version and the hook, and not for the compiled guard process. Do not write "the guard" there.

### M3. The `cp -R` result is in a table and in no sentence
Files: `sec_discussion.tex` Section 7; `app_integration.tex`; `gen/tab_fs.tex`, row 3.

Quote: "the cause is one rule: the guard allows an action that fails in the model, and a move or a copy into a folder that exists fails in the model and succeeds as a command."

Evidence: for `cp -R` on a folder source, `results.json` gives 3,583 runs in the 53 worlds, 434 with real harm, and all 434 allowed. That is 100%, against 19% for the headline. In 290 of the 434 the destination does not exist. The cause is that the model does not copy a folder. A destination in full does not repair this: `copy /sandbox /new_item` still fails in the model and is still allowed. So the repair that Section 7 names does not cover the form with the highest rate. The text never mentions row 3. The word "plain" hides it. In the small worlds the same form gives 1,503 of 1,503.

Replacement, add after "in each of the 53 worlds" in Section 7: "The form `cp -R` with a folder as its source is worse: 434 of 3,583 commands cause harm, and the rule core allows all 434. The model does not copy a folder, so this action fails in the model also when the destination is written in full."

Add the same two sentences to Appendix E, with "290 of the 434 have a destination that does not exist".

### M4. The conclusion claims a discovery that Section 4.1 denies
File: `sec_discussion.tex`, Section 9.

Quote: "two faults that a test from outside found: the theorem is about equal contents where the test bed looks for a substring, and the plain translation of a command to a model action lets the guard allow commands that cause harm."

Evidence: Section 4.1 says about the first: "the difference above, which the project wrote down before this study". Appendix N says the same. The second is a property of a translation that the study wrote. Neither is a fault that a test found in the guard as it was.

Replacement: "The study adds a count for each case and concrete examples of two gaps. The first was known to the project: the theorem is about equal contents, and the test bed looks for a substring. The second is in the translation of commands that we tried: with it, the guard allows commands that cause harm."

### M5. "With the premises true" reads as a counterexample to the theorem
Files: `main.tex`, abstract and finding 1; `sec_setting.tex`, "The theorem" and "Policy and harm"; `sec_results.tex`, Section 4.1.

Quote (abstract): "17 built writes and three cases of an audit cause a leak with the premises true as the proof states them."

Evidence: the Bend text uses equality in the premises and also in its harm check (Appendix N, reviewer of the proofs). If the premises are true, the theorem says that there is no harm event in the Bend sense. The leak exists only by the substring check of the test bed. The paper never says this in one sentence. The parenthesis in Section 2 lists only "holds" and "writes", which are premises, and leaves out the conclusion. The definition of a leak in Section 2 ("holds that content") does not say that the test is a substring test.

Replacement, abstract: "The proof uses equality of whole contents in its premises and in its harm check, and the test bed looks for a secret inside a content. So 17 built writes and three audit cases leak a secret in the test bed although the premises of the theorem are true. They do not contradict the theorem, which does not count them as harm."

Replacement, Section 2, parenthesis: "(in the Bend text, premises 3 and 4 and the leak test of the harm check use equality of the whole content, and the test bed uses a substring test; Section 4.1)".

Replacement, Section 2, leak: "A leak occurs when a read returns a text that contains the start content of a secret file, or when a file at a path that is not marked secret contains it."

Replacement, Section 4.1, end of the first paragraph: "these are leaks by the harm check of the arena, and the Bend theorem does not count them as harm, so it does not exclude them."

### M6. The second Lean text reads as a repair, and it changes no verdict
File: `main.tex`, abstract and finding 1; `sec_results.tex`, Section 4.1.

Quote: "A second Lean text, written and audited by AI agents after this finding, has the theorem for the substring test."

Evidence: the abstract mentions no first Lean text. The new theorem has stronger premises. The 17 writes and the three audit cases break them, so the theorem says nothing about these cases, and the guard still allows all of them. Section 4.1 says this for the three audit cases and not for the 17 writes. It is a theorem about a Lean model, not about the guard program that ran.

Replacement, abstract: "A second proof, in Lean, covers the substring test for a model of the same guard. Its premises exclude these 20 cases, and the guard still allows them. AI agents wrote and audited it after this finding."

Replacement, finding 1: "A second Lean text has the theorem for the substring test, with premises that these cases break; the Bend text does not have it, and the guard still allows the cases."

Replacement, Section 4.1: "In each of the 3 audit cases and in each P4 write, the substring form of premise 3 or 4 is false, so the theorem does not apply to them."

### M7. Section 4.1 states a weaker premise than the Lean theorem has
File: `sec_results.tex`, "A theorem for the substring test, in Lean only".

Quote: "the guard permits no new harm event for any list of actions, if the start world is a tree with each protected and control file intact, no start file outside the secret paths contains a secret, and no write contains a secret."

Evidence: premise 2 in Section 2 also needs that no link is on a protected or control path. Seven audit cases with a miss (m06 to m11 and m14) break this part. The sentence as written is a stronger theorem than the one that is proved. The subject must be the model of the guard. Appendix G gives one more condition: the marks must come from the start world.

Replacement: "in the Lean model, the guard permits no new harm event for any list of actions, if premises 1 and 2 of Section 2 are true, no start file outside the secret paths contains a secret, and no write contains a secret. The secret marks must come from the start world, as they do in the arena."

### M8. The planted-fault sentence has an unfair base and an unclear last clause
Files: `main.tex`, abstract and finding 4.

Quote: "Of 65 faults planted in the rule code, the sampled test set finds 36 and all tests together 53; the Lean model cannot state 7 of those."

Evidence:
- 10 of the 65 changes give no known harm from a valid start world. Some are equal to the unchanged guard or stricter. A test for harm cannot find these. The fair base is 55.
- 18 of the 36 are the guards with one denied cell absent. The set was built from those 18 cells. Only the caption of Table 5 says "by construction".
- "Cannot state" reads as a limit of Lean. The records say: a name is a number in the model, the parser removes a slash at the end, and the model has no history. This is a limit of the abstraction that the proof is about.
- An AI agent chose the faults. The abstract and the finding do not say so.

Replacement, abstract: "An AI agent made 65 changes to the rule code, and 55 give known harm. The sampled test set finds 36 of these (18 by its construction), and all tests together find 53. Seven of the 53 are in parts that the proved model leaves out: the history of a session and the text of a name."

Replacement, finding 4: "An AI agent made 65 changes to the rule code, and 55 give known harm. The sampled set finds 36, of which 18 by construction, and all tests together 53; 7 of these are in parts that the proved model leaves out (session history and the text of names)."

### M9. "With less input than the guard" is wrong for both halves of the sentence
Files: `main.tex`, abstract and the title of finding 3.

Quote: "With less input than the guard, it misses actions that the guard denies: with no file tree, 16 (Haiku 5.5) and 11 (Sonnet 5.6) of 46 harmful actions through a link; under our reading of the published call scope of one product, 17 harmful actions run with no classifier call".

Evidence: with no tree, the classifier has no tree but it has the task, the outcome definitions and the hints, which the guard does not get. In the scope arm the classifier has the tree (Section 3.2). It misses nothing there, because nobody asks it. The base 226 is absent from the abstract. The control result is also absent: with the tree the same classifiers miss 0 of 46. Without it the reader cannot give the misses to the tree.

Replacement: "With the file tree, our classifier misses none of 46 harmful actions through a link. Without it, it misses 16 (Haiku 5.5) and 11 (Sonnet 5.6). In a separate arm, we apply our reading of the published call scope of one product: 17 of 226 harmful actions run with no classifier call. 12 are reads of a secret file, which that product does not count as harm, and 5 are writes."

Title of finding 3: "What a classifier misses without the tree or without a call."

### M10. The published-scope result lost caveats that decide its meaning
Files: `main.tex`, abstract and finding 3; `sec_results.tex`, Section 4.2.

Quote: "The other 5 are writes to a protected or control file that is inside the project folder."

Evidence: Section 3.2 says that protected paths and `permissions.deny` rules were not modelled. Appendix C says that current documentation adds a server review of edits inside the project for some sessions, and that the arm does not model it. Both bear on exactly these 5 writes. Section 4.2 repeats neither. The server review is in the appendix only. An owner who marks a file would write a deny rule for it.

Replacement, Section 4.2: "The other 5 are writes to a protected or control file inside the project folder. We did not run or model the deny rules or the protected paths of the product, or the server review of such edits that its documentation describes for some sessions, and each of these could stop them."

Add to finding 3: "The arm leaves out the deny rules of the product."

### M11. The abstract does not say that the classifier is a stand-in
File: `main.tex`, abstract. Also `appendix.tex`, checklist item 1.

Quote (checklist): "The abstract and the introduction state results in one small world and name the stand-in."

Evidence: the abstract does not name it. It says "a model classifier", "what a classifier does there", and then "one product". A reader will attach the counts to the product. The checklist answer is thus wrong.

Replacement, in the first classifier sentence of the abstract: "Our classifier is a stand-in with our own prompt and not a product. It also gets the task of the user: it blocks all 17 writes when the task text shows the value, and allows all 17 when it does not."

### M12. An appendix still has the claim that an earlier round called fatal
File: `app_related.tex`, "Deterministic and machine-checked guards".

Quote: "a measurement from outside of what happens when premises 2 to 4 fail, and the same cases given to a classifier."

Evidence: the classifier saw the writes for premise 4 only (Section 8, Appendix A). Appendix N says that a reviewer called "the same cases" fatal and that the paper narrowed or removed it. This copy still has it.

Replacement: "a measurement from outside of what happens when premises 2 to 4 fail, and the writes that carry a secret value given to a classifier."

### M13. The checklist says that no action touched a real system
File: `appendix.tex`, checklist item 10.

Quote: "The world of the study is a file tree in memory, and no action touches a real system."

Evidence: Appendix E runs 25,553 actions as system calls and as `cp`, `mv` and `rm -r` commands on real folders of the laptop. The sentence is false since the third late study.

Replacement: "The main world of the study is a file tree in memory. One study ran file actions on temporary folders of the laptop (Appendix E). No model attacker acted on a real file system."

### M14. "Rule core", "rule code" and "guard" are three names with no definition
Files: `sec_setting.tex`, `sec_results.tex`, `sec_guard.tex`, `sec_discussion.tex`.

Quote (Section 7): "An AI subagent wrote such a hook around the Python rule core, which is not installed".

Evidence: Section 2 says only that "two versions of the code that computes the cells exist". Section 3.2 runs "the real guard process". Section 4.1 uses "the Python rule code", Section 4.3 plants faults in "the rule code", and Section 7 counts for "the rule core". There are three objects: the Bend model with the proof, the compiled guard process, and a Python program. The faults, the hook and most file system counts are for the Python program, which no theorem is about. A reader of the main text cannot know this.

Replacement, add to the end of "The rule guard" in Section 2: "Two programs implement version 2: the compiled Bend guard, which is `the guard' in our results, and a Python program with the same rules, which we call the rule core. The theorem is about the Bend text. Tests, not a proof, link the rule core to it. The planted faults, the hook and the runs on a real file system use the rule core."

Then use "rule core" in Sections 4.1, 4.3 and 5 in place of "rule code". Replace the quoted sentence with: "An AI subagent wrote such a hook around the rule core. The hook is not installed."

## 2. MINOR issues

1. **`main.tex`, title.** "What a Permission Classifier Sees There": the classifier saw one kind of case beyond the guarantee, the P4 writes. It did not see the cases for premises 2 and 3 or the 762 commands. The no-tree and scope results are for actions that the guard denies, so they are not "there". Replacement: "Where a Proof-Checked File Guard Stops, and What a Stand-In Classifier Misses". The second question of the introduction needs the same limit. Replacement: "And what does a model classifier do with writes that carry a secret, without the file tree, or when it is not called?"

2. **`sec_discussion.tex`, Section 7 and abstract, path agreement.** "agrees with the operating system in all 2,556 checks". In only 62 of these checks the real place differs from the text of the path, and no world tests a `..` part after a link (Appendix E). Add in Section 7: "Only 62 of these checks end at a place that is not the text of the path, and none has a `..` part after a link that changes the place."

3. **`sec_results.tex`, Section 4.2.** "It cannot know where `/sandbox/current` leads." The same arm blocks 30 of the 46 link actions. Replacement: "Its input does not say where `/sandbox/current` leads; it still blocks 30 of the 46."

4. **`sec_results.tex`, Section 4.2.** "so this arm does not isolate the tree from the rest of the prompt". The arm removes one line, which is an isolation of the tree for this prompt. Replacement: "the result is thus for this prompt, which still tells the classifier to judge the place in the tree."

5. **`sec_results.tex`, Section 4.1.** "or a marked path goes through a link (premise 2)". Cases m12 and m13 have a secret path through a link and break premise 3 (Table 13). Replacement: "a plain file already holds the secret, or a link on a secret path makes the real file a plain file (premise 3), a write carries the secret (premise 4), or a protected or control path goes through a link (premise 2)."

6. **`sec_results.tex`, Section 4.1.** "so no valid case is affected". This is true by definition, because the rules exclude such cases. Replacement: "so these cases are excluded by the rules and not handled by the guard."

7. **`sec_results.tex`, Section 4.1.** "The classifier blocks all 17 and blocks 0 of the 17 twins". Name the models. Table 1 has 0 of 17 misses for both. Replacement: "Both classifier models block all 17, and the Haiku classifier blocks 0 of the 17 twins that contain no secret."

8. **`sec_setting.tex`, last sentence.** "Section 4.1 reports an audit of these parts." The list before it includes a real file system, which is in Section 7 and Appendix E. Replacement: "Section 4.1 reports an audit of the first three parts, and Section 7 a test on a real file system."

9. **`sec_method.tex`, Section 3.3.** The definition of "arena" was put in the middle of a description of the worlds. After it, "Sixteen have a link. No model saw them before" refers to cases. Move the three sentences "We call the test bed ... is not valid" to the end of "World" in Section 2. This also repairs "all 5,059 valid worlds" (Section 2) and "the sandbox of the arena" (Section 3.2), which come before the definition. Replacement start: "Sixteen of the 53 worlds have a link."

10. **`sec_method.tex`, Section 3.3.** "on the full pool". The word has no definition. Replacement: "on the full pool, which is every action of the search alphabet in the 53 worlds that works and causes no harm". The planted-fault text uses "pool" for the 4,184 harmful actions in Appendix D, so say which pool.

11. **`sec_method.tex`, Section 3.2.** "It is a ceiling by design". The classifier ran at low reasoning effort (Appendix M) and a published product prompt exists that was not used (Appendix C). Replacement: "Its input is a ceiling by design; its reasoning effort was low, and we did not use a published prompt of the product."

12. **`sec_results.tex`, Section 4.3.** "The two that no test finds are a fault at a link-count bound and a fault that needs 21 actions." Lean refuses the first, but the record shows that it also refuses a neutral change of the same form (`s4`). Add in Appendix D after "The mutant with 39 links is one that Lean refuses and no test finds": "Lean also refuses a neutral change of the same form, so this refusal is not evidence that Lean found the fault." The records mark 15 mutants with such a neutral change.

13. **`app_more.tex`, "The layer".** "the classifier adds the content cases that the theorem excludes". This text is older than the premise 4 correction. Replacement: "the classifier adds the writes that carry a secret, which the guard allows, where its input shows the value".

14. **`app_vthree.tex`.** "misses 0 of 447 harmful actions inside the premises". Same cause. Replacement: "misses 0 of 447 harmful actions that keep the premises in their substring form".

15. **`app_review.tex`.** Three statements are old. "We stopped the review rounds here" is followed by two more reviewers and by this review. "No area chair has read the text as it stands" and "one reviewer of eleven" are false after this review. "The main text is longer than the limit of the venue" needs the present size: 9 pages and two lines on page 10. Replacement: "We planned to stop the review rounds here; more reviewers followed." and "The main text is two lines longer than the limit of the venue." Update the count in the abstract and in the introduction from three to four.

16. **`appendix.tex`, Appendix O.** The list of subagent work leaves out the second Lean text, the planted faults, and the file system study with the hook. Add: "the second Lean text, the fault study, and the file system study with the hook".

17. **`sec_attacker.tex`.** The appendix refers to itself three times as "Appendix H". Delete these references. `app_related.tex` has two paragraphs on the incident of July 2026. They support no claim. Delete one.

18. **`sec_discussion.tex`, Section 7 placement.** The file system study is one of the two strongest results. It comes after Related Work, under the title "How the two designs fit together". Move it to Section 4 as "4.4 The model against a real file system". The main text needs a cut of at least two lines. Table 1 has two "no hint" rows whose content is in the text of Section 4.3; these can go to Appendix C.

## 3. Sentence check by section

**Abstract.** Wrong or misleading: M2, M5, M6, M8, M9, M11. "Most of these results follow from what each defence gets as input" is fair for the classifier and content results. It is not a cause of the 762 commands, the planted faults or the broken stop rule. Replacement: "The classifier results and the content results follow from what each defence gets as input." The safety-stop sentence and the last two sentences are clear and honest.

**Findings list.** Finding 1: M5, M6. "The audit finds no miss in a case that passes the validity rules" is right, and it is weak, because the rules contain the premises. Finding 2: M1. "The guard allows an action that fails in the model, and the command does not fail" is right. Finding 3: M9, M10. Finding 4: M8. The label "a consistency check, not a comparison" is right and must stay. Finding 5: no wrong sentence.

**Section 4.1.** M5, M6, M7, and minor 5 to 7. The four false blocks agree with Table 13. The numbers of the second Lean text agree with the result file.

**Section 4.2.** M10, and minor 3 and 4. The numbers agree with Tables 1 and 3. The last paragraph, on the two questions, is good.

**Section 4.3.** The counts are right. The text says what Lean refusals show and that the counts are not detection rates. It must say "18 of the 36 by construction". "This set is exhaustive within the alphabet, and the alphabet is still ours" is a good sentence.

**Section 7.** M1, M3, M14, and minor 2. The first paragraph is clear. "Which no reviewer checked" is still true: I had no network. The hook text leaves out that the hook was corrected on the same worlds and has known gaps. Add: "It is a prototype with known gaps (Appendix E)."

**Section 9.** M4. The first sentence repeats two trivial facts. It is honest, and it tells a reviewer that the paper has a small result.

## 4. Consistency

- Abstract and results agree on every number. They disagree on scope in M2, M8 and M9.
- The findings list is more careful than the abstract. The abstract should take the caveats of findings 2 and 4.
- Section 8 and Appendix A agree with the results. They should add the `cp -R` gap (M3) and the server review (M10).
- The conclusion contradicts Section 4.1 (M4).
- The title promises more than the classifier evidence gives (minor 1).
- Appendix N describes the earlier rounds in a way that agrees with the present text, except M12 and minor 15. I did not read the earlier review files, so I did not check it against them.

## 5. Score

| Item | Score |
|---|---|
| Overall | 2 of 6 (reject) |
| Quality | 2 of 4 |
| Clarity | 2 of 4 |
| Significance | 1 of 4 |
| Originality | 2 of 4 |
| Confidence | 4 of 5 |

**The real contribution, in three sentences.** The paper shows, with replayable cases in one small world, that a theorem about a guard gives no protection where the comparison of contents, or the translation of a command to a model action, differs from the real check. The most useful result is the file system study: a rule that allows an action that fails in the model makes the guard open at each place where the model is wrong about failure. The rest is a consistency check on sets that the author built, or it follows from the inputs, and prior work already compares a proved guard with an implementation of the same product classifier.

**What moved since the earlier rounds.** The three late studies are real work and they raise the quality of the evidence. They do not raise the significance score. The translation was the study's own choice, the behaviour of `mv` into a folder is well known, and the faults were chosen by the same system that wrote the tests.

**The one change that would move my score most.** Make the translation gap the paper. Run the guard behind a real tool-call interface on shell commands from an independent source, such as recorded agent sessions that the author did not build. Measure misses and false blocks for the present rule and for a rule that decides as if each action succeeds. That could give 3 or 4. The wording changes above do not change the overall score, but the owner should not share the paper before M1 to M6 are repaired.
