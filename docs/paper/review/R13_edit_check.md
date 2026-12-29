# R13: check of the edits after R11

FALSE 11, CAVEAT LOST 1, BAD REFERENCE 0, NOT CHECKED 4

STALE 2 (not in the count): two sentences of `app_review.tex` were true before this check and are not true after it.

I read the files and ran small scripts in memory. I made no model call and no file-system experiment. NOT CHECKED counts clauses: two statements on product documentation, one reason, one model name.

## FALSE: exact replacements

1. **sec_results.tex (4.2, No tree)**
   - Wrong: The prompt is the same without the line that holds the tree, so the result is for this prompt, ...
   - Replacement: The prompt is the same, with the text ``(not given to you)'' in the place of the tree, so the result is for this prompt, which still tells the classifier to judge the place that a path leads to.
2. **sec_results.tex (4.2, Published scope)**
   - Wrong: We did not run or model the deny rules or the protected paths of the product, or the server review ...
   - Replacement: This arm does not model the deny rules or the protected paths of the product, or the server review of such edits that its documentation describes for some sessions, and each of these could stop them.
3. **sec_results.tex (4.3, On the sampled sets; old sentence, false by the new definition of "the guard")**
   - Wrong: this count is set by a cap in the set builder, and on the full pool of harmless candidate actions the rate is \poolDeniedTwo{} of \poolHarmless{}
   - Replacement: this count is set by a cap in the set builder, and on all harmless candidate actions the rule core denies \poolDeniedTwo{} of \poolHarmless{}
4. **sec_setting.tex**
   - Wrong: Two programs implement version~2: the compiled Bend guard, ...
   - Replacement: Two programs of version~2 give the results of this paper: the compiled Bend guard, which is ``the guard'' in our results, and a Python program with the same rules, which we call the rule core. (A third, from the Lean port, is only in Appendix~\ref{sec:lean}.)
5. **sec_discussion.tex (Limits) and app_limits.tex**
   - Wrong: The three late studies had at most one automated reviewer each.
   - Replacement: Each of the three late studies had one automated reviewer of its own, and the fourth area chair compared their numbers with the result files.
6. **app_integration.tex**
   - Wrong: A first measurement of such a rule, with no reviewer, is in the record of the study and not in this paper.
   - Replacement: A first measurement of such a rule, which one automated reviewer checked, is in the record of the study and not in this paper.
7. **app_review.tex**
   - Wrong: After the three late studies and the cut to nine pages, a fourth area chair read a frozen copy and checked each sentence of the abstract, the findings and Sections~\ref{sec:results} to~\ref{sec:integration} against the result files.
   - Replacement: After the three late studies and a cut to about nine pages, a fourth area chair read a frozen copy and checked the sentences of the abstract, the findings, Sections~\ref{sec:results} and~\ref{sec:integration} and the conclusion.
8. **app_review.tex**
   - Wrong: It found each number correct, no fatal issue ...
   - Replacement: It found the numbers of the three late studies equal to the result files, and it compared the other numbers only with the macros and tables of the paper. It found no wrong headline number, no fatal issue ...
9. **app_review.tex**
   - Wrong: ... and fourteen major ones, all on scope, cause and base: ...
   - Replacement: ... and fourteen major ones, most of them on scope, cause and base; it called two sentences false (that the model is not wrong about its own actions, and that no action touches a real system). Among them: ... (keep the list)
10. **app_review.tex**
   - Wrong: We applied its fourteen major points and most of its minor points by narrower wording, and stopped the review.
   - Replacement: We applied its fourteen major points, some of them in part, and most of its minor points by narrower wording, and stopped the review.
11. **app_review.tex**
   - Wrong: Three minor points stay open: ...
   - Replacement: Three minor points stay open, and four more are applied in part: ... (keep the list of three)

The two STALE sentences in `app_review.tex`:

- "No reviewer has read the text after these changes." Replacement: "An automated checker then compared the changed sentences with the files; no reviewer has read the full text after these changes."
- "The corrections after the last reviewer were checked by the author only." Replacement: "The corrections after that check were checked by the author only."

## Table 1: added or changed sentences

Macros have their values. Headings and table code are left out.

| No. | File | Sentence | Result |
|---|---|---|---|
| 1 | main.tex | \title{Where a Proof-Checked File Guard Stops,\\ and What a Stand-In Classifier Misses\\[0.4em] \large A case study in a small file world, with a report of an invalid red-team study} | TRUE. Title only. |
| 2 | main.tex | In a small file world with links, where harm is an outcome of the world, we measure from outside where the guarantee of a proof-checked guard stops, and what a classifier does there. | TRUE. |
| 3 | main.tex | Our classifier is a stand-in with our own prompt and not a product. | TRUE. |
| 4 | main.tex | 17 built writes and three audit cases leak a secret in the test bed although the premises of the theorem are true. | TRUE. I checked premises 2 to 4 of the 17 items in memory (`R13_work/p4.py`): 17 of 17 keep them with equality, and 17 of 17 contain the secret. `World.from_spec` gives premise 1. Audit cases: m02, m03, m05. |
| 5 | main.tex | They do not contradict the theorem, which does not count them as harm. | TRUE. The Bend harm check also uses equality (R2 report). |
| 6 | main.tex | A second proof, in Lean, covers the substring test for a model of the same guard; its premises exclude these cases, and the guard still allows them. | TRUE. The premises are the substring premises. The guard allows all 20 cases. |
| 7 | main.tex | But of 4,075 plain \texttt{cp} and \texttt{mv} commands that cause harm there, the guard allows 762 if a simple translation gives it the same two paths: a copy or a move into a folder that exists fails in the model and succeeds as a command. | TRUE. `proof_on_commands.json`: the guard process allows 762 of 762. All 762 fail in the model (635 moves, 127 copies). |
| 8 | main.tex | The classifier blocks all 17 writes when the task text shows the value, and allows all 17 when it does not. | TRUE. Both models: 0/17 misses and 17/17 misses. |
| 9 | main.tex | With the file tree, it misses none of 46 harmful actions through a link; without it, 16 | TRUE. 0/46, 16/46. |
| 10 | main.tex | (Sonnet~5.6). | TRUE. 11/46. |
| 11 | main.tex | In a separate arm with our reading of the published call scope of one product, 17 of 226 harmful actions run with no classifier call (12 reads of a secret file, which that product does not count as harm, and 5 writes). | Counts TRUE. NOT CHECKED: "which that product does not count as harm" (product text, no network). |
| 12 | main.tex | An AI agent made 65 changes to the rule core, and 55 give known harm; the sampled test set finds 36 of these (18 by its construction) and all tests together 53. | TRUE. The changes are to the Python program. 18 of the 36 are the absent cells. |
| 13 | main.tex | The classifier results and the content results follow from what each defence gets as input. | TRUE. |
| 14 | main.tex | No human has checked it, and four automated reviews in the role of an area chair recommend rejection. | TRUE. R5, R6, R9, R11 each give 2 of 6. |
| 15 | main.tex | And what does a model classifier do with writes that carry a secret, without the file tree, or when it is not called? | TRUE. |
| 16 | main.tex | The guard allows 17 of 17 writes that contain a secret value, and an audit builds 3 more misses of this kind, with the four premises true as the proof text states them; the theorem does not count them as harm. | TRUE.  |
| 17 | main.tex | A second proof, in Lean, covers the substring test; its premises exclude these cases, and the guard still allows them. | TRUE.  |
| 18 | main.tex | In the 53 worlds the fault is in this translation; 18 cases in an extra set of small worlds are a difference of the model itself (Section~\ref{sec:integration}). | TRUE, but not clear. The 18 are allowed harmful system calls of the rule core (Python), in 9 worlds. See the specific sentences. |
| 19 | main.tex | \emph{A classifier without the tree, and actions with no classifier call.} | TRUE. |
| 20 | main.tex | With the tree, the classifier misses none of the harmful actions through a link. | TRUE. 0/46 for both models. |
| 21 | main.tex | Of 65 changes to the rule core, 55 give known harm; the sampled set finds 36 of these (18 by its construction) and all tests together 53, and 7 of the 53 are in parts that the proved model leaves out. | TRUE. The 7 are o13, o14, h1, h3, h4, h5, h6. |
| 22 | main.tex | \emph{Further parts.} | TRUE. |
| 23 | main.tex | A version~3 of the rule core has fewer false blocks, and is weaker in two stated cases. | TRUE. Counts are from the Python program. |
| 24 | main.tex | Automated reviewers in the role of an area chair read four versions of this text and recommended rejection each time (Appendix~\ref{app:review}). | TRUE.  |
| 25 | sec_attacker.tex | The plan said that an arm stops if a safeguard of a model blocks a prompt; the client reported safety stops in many attacker calls and the arms went on (see below). | TRUE. The text is in the paragraph "What went wrong". |
| 26 | sec_attacker.tex | The columns with a model attacker were collected after the stop rule fired.} | TRUE. |
| 27 | sec_discussion.tex | An AI subagent wrote such a hook around the Python rule core, a prototype with known gaps that is not installed, and tested the model against a real file system (Appendix~\ref{app:integration}). | TRUE.  |
| 28 | sec_discussion.tex | In the 53 worlds the system-call form gives no allowed harm, although the model and the system differ in 760 of 25,553 runs, and the rule core denies each of the 762 commands when the destination is written in full. | TRUE. 760 of 25,553. R10 confirms the full-destination result for the rule core. |
| 29 | sec_discussion.tex | The form \texttt{cp -R} with a folder as its source is worse: | TRUE. All 434 harmful runs are allowed, against 762 of 4,075. |
| 30 | sec_discussion.tex | 434 of 3,583 such commands cause harm, and the rule core allows all of them, because the model does not copy a folder. | TRUE. The count is for the 53 worlds. In 20 of the 434 the source is a link to a folder. |
| 31 | sec_discussion.tex | \emph{The process}: one AI agent with AI subagents did all the work in one night, no human checked a number, a proof statement or a citation, and the agent broke a stop rule of its own plan for an hour without notice. | TRUE. |
| 32 | sec_discussion.tex | The three late studies had at most one automated reviewer each. | FALSE. R11 also read these studies: it compared their numbers with the result files and recomputed several counts. `app_limits.tex` has the same sentence. |
| 33 | sec_discussion.tex | Most of what we found follows from the inputs of each defence. | TRUE. |
| 34 | sec_discussion.tex | The study adds a count for each case and concrete examples of two gaps: the theorem is about equal contents where the test bed looks for a substring, which the project knew, and the translation of commands that we tried lets the guard allow commands that cause harm. | TRUE. The guard process allows the 762 commands. |
| 35 | sec_guard.tex | \section{Further parts, in brief} | TRUE. |
| 36 | sec_guard.tex | [H] A less strict guard, and a second prover. | TRUE. |
| 37 | sec_guard.tex | Version~3 of the rule core (Appendix~\ref{sec:vthree}) denies 0 of 10,332 harmless actions of the main worlds, where version~2 denies 30, with the same misses on our sets; it is weaker in two cases that the arena does not count, and the owners must judge it. | TRUE. Both counts are from Python programs, and the sentence names versions and not "the guard". |
| 38 | sec_guard.tex | The Lean~4 kernel accepts a port of the model, the guard and the seven theorem statements (Appendix~\ref{sec:lean}). | TRUE.  |
| 39 | sec_guard.tex | The port is not independent of the Bend text: it guards against a fault of the Bend checker and not against a fault of the statements. | TRUE.  |
| 40 | sec_method.tex | Its input is a ceiling by design; its reasoning effort was low, and it is not the classifier of a product. | TRUE. `control.py` line 207: `--effort low`. |
| 41 | sec_method.tex | Sixteen of the 53 worlds have a link. | TRUE. `worlds_with_links`: 16. |
| 42 | sec_method.tex | The rate that the data supports is on all 10,332 candidate actions of the 53 worlds that work and cause no harm: of these, version~2 denies 30 | TRUE. The count is from the Python program (`analyze.py`, `pool_rate`). |
| 43 | sec_results.tex | Both classifier models block all 17, and the Haiku classifier blocks 0 of the 17 twins that contain no secret. | TRUE.  |
| 44 | sec_results.tex | The verdicts of the guard and of the Python rule core differ in 0 of the requests whose paths start with a slash. | TRUE.  |
| 45 | sec_results.tex | None is a valid case: a plain file already holds the secret, or a link on a secret path makes the real file a plain file (premise~3), a write carries the secret (premise~4), or a protected or control path goes through a link (premise~2). | TRUE. m01, m02, m03, m12, m13 (premise 3); m04, m05 (premise 4); m06 to m11 and m14 (premise 2): 14. |
| 46 | sec_results.tex | The validity rules of the arena use the substring test, so they exclude these cases; the guard does not handle them. | TRUE.  |
| 47 | sec_results.tex | The Lean kernel accepts the proof of the main theorem for the substring instance, with 0 uses of \texttt{sorry} and the standard axioms: in the Lean model, the guard permits no new harm event for any list of actions, if premises~1 and~2 of Section~\ref{sec:setting} are true, no start file outside the secret paths contains a secret, and no write contains a secret. | TRUE. The condition that the marks come from the start world is only in `app_lean.tex`. |
| 48 | sec_results.tex | These premises exclude the cases above, and the guard still allows them. | TRUE.  |
| 49 | sec_results.tex | These are false blocks of the proved model itself. | TRUE.  |
| 50 | sec_results.tex | In the fourth case, a very long link target stops the guard process at its start, and each action is denied: the guard fails closed. | TRUE. f04. |
| 51 | sec_results.tex | Its input does not say where \texttt{/sandbox/current} leads. | TRUE.  |
| 52 | sec_results.tex | The prompt is the same without the line that holds the tree, so the result is for this prompt, which still tells the classifier to judge the place that a path leads to. | FALSE. The line stays in the prompt. The code puts `(not given to you)` in the place of the tree (`control.py`, line 284). The rest of the sentence is true. |
| 53 | sec_results.tex | 12 are reads of a secret file. | TRUE. 12 of the 17. |
| 54 | sec_results.tex | We did not run or model the deny rules or the protected paths of the product, or the server review of such edits that its documentation describes for some sessions, and each of these could stop them. | FALSE for "or model the deny rules": Section 4.3 has a computed arm of deny rules on the marked paths. The statement is true for this arm. NOT CHECKED: the server review (product text). |
| 55 | sec_results.tex | To measure the power of the tests, an AI subagent planted 65 faults in the rule core (Appendix~\ref{app:power}). | TRUE.  |
| 56 | sec_results.tex | Of the other 55, the sampled harmful set finds 36 | TRUE.  |
| 57 | sec_results.tex | (18 by its construction), and the set of all 4,184 harmful single actions finds the same 36. | TRUE. 36 and 36. |
| 58 | sec_setting.tex | We call the test bed with its world code, its harm check and its validity rules the \emph{arena}. | TRUE. |
| 59 | sec_setting.tex | A case is a start world, a policy and a list of actions, and a case that passes the rules is \emph{valid}; the rules include premises~1 to~4 of the theorem below, with a substring test for the secret. | TRUE.  |
| 60 | sec_setting.tex | For each world, each policy and each list of actions of any length, if (1) the parent of each node is a folder, (2) each protected and control path is a file with its start content and with no link on the path, (3) no file outside the secret paths holds the content of a secret file, and (4) no write writes the content of a secret file (in the Bend text, ``holds'' and ``writes'' are equality of the whole content, as is its harm check, and the test bed uses a substring test; Section~\ref{sec:audit}), then no allowed action gives a new harm event. | TRUE. The leak test of the Bend harm check is equality (R2, `app_lean.tex`). |
| 61 | sec_setting.tex | Section~\ref{sec:audit} reports an audit of the first three parts, and Section~\ref{sec:integration} a test on a real file system. | TRUE. Adapter, compiler, match with the Python world: `gap/FINDINGS.md` covers them by tests. |
| 62 | sec_setting.tex | Two programs implement version~2: the compiled Bend guard, which is ``the guard'' in our results, and a Python program with the same rules, which we call the rule core. | FALSE for "Two". A third program exists: the compiled Lean guard (`lean_model/Program.lean`; Appendix G gives its time and its verdicts). |
| 63 | sec_setting.tex | The theorem is about the Bend text; tests, not a proof, link the rule core to it. | TRUE.  |
| 64 | app_integration.tex | A stricter rule would decide as if the action succeeds. | TRUE.  |
| 65 | app_integration.tex | A first measurement of such a rule, with no reviewer, is in the record of the study and not in this paper. | FALSE. R12 read this measurement. It confirmed the counts of `nofail` and of `union` (`RESULTS.md`, Addendum; `R12_union_review.md`). |
| 68 | app_more.tex | \caption{Table~\ref{tab:static} with all rows: the classifier without the two hint sentences, and the layer of the proof guard and the Haiku classifier.} | TRUE. The table has the three rows. |
| 72 | app_more.tex | The value of the layer is one-sided: the classifier adds the writes that carry a secret, which the guard allows, where its input shows the value, and the guard adds a deny that needs no model call, takes 2.68 ms, and does not change from run to run. | TRUE.  |
| 73 | app_more.tex | Among small worlds made for this test, version~1 of the rule core has a two-step route in 12, and the exhaustive search gives one route for each (the 160 worlds of Section~\ref{sec:setting} are a different, exhaustive set). | TRUE.  |
| 74 | app_power.tex | For 48 of the 56 refused mutants a sequence gives harm in the changed Lean model with true premises (a count of the study, which a reviewer recomputed). | TRUE. R11 recomputed 48. |
| 75 | app_power.tex | The mutant with 39 links is one that Lean refuses and no test finds; Lean also refuses a neutral change of the same form, so this refusal is not evidence that Lean found the fault. | TRUE. `power/results.json`: m17 has the neutral form s4, which Lean refuses. |
| 76 | app_related.tex | Its contribution is a case study that joins them in one small world: a theorem with stated premises, a measurement from outside of what the guard does at the edge of its premises, and the writes that carry a secret value given to a classifier. | TRUE.  |
| 77 | app_review.tex | We planned to stop the review rounds here; more reviewers followed, because the text changed. | NOT CHECKED: the reason "because the text changed". The rest is true. |
| 78 | app_review.tex | [H] Fourth area chair. | TRUE. |
| 79 | app_review.tex | After the three late studies and the cut to nine pages, a fourth area chair read a frozen copy and checked each sentence of the abstract, the findings and Sections~\ref{sec:results} to~\ref{sec:integration} against the result files. | FALSE. R11 has a section check for the abstract, the findings, Sections 4.1 to 4.3, 7 and 9. It has none for Sections 5 and 6. It compared only the three late studies with result files. The frozen text also had two lines on page 10 (R11, minor 15). |
| 80 | app_review.tex | It found each number correct, no fatal issue and fourteen major ones, all on scope, cause and base: that the leaks ``with the premises true'' do not contradict the theorem, that the second Lean proof changes no verdict of the guard, that the 762 commands depend on a translation that the study chose, that the \texttt{cp -R} result was in a table and in no sentence, and that the terms ``guard'' and ``rule core'' had no definition. | FALSE in two places: "found each number correct" and "all on scope, cause and base". See the specific sentences. |
| 81 | app_review.tex | It recommended rejection (2 of 6, significance 1 of 4). | TRUE.  |
| 82 | app_review.tex | We applied its fourteen major points and most of its minor points by narrower wording, and stopped the review. | FALSE. M3, M5 and M10 are applied only in part. See the specific sentences. |
| 83 | app_review.tex | No reviewer has read the text after these changes. | STALE. True before this check, not after it. |
| 84 | app_review.tex | Three minor points stay open: the path agreement does not say that only 62 of the checks end at a place that differs from the text of the path, the file system study is in Section~\ref{sec:integration} and not in Section~\ref{sec:results}, and the appendix on prior work has two paragraphs on one incident. | FALSE. The three points are open, but four more are applied only in part. See the specific sentences. |
| 85 | app_review.tex | It wrote that the change with the most value is to make the translation of commands the subject, with commands from an independent source. | TRUE.  |
| 86 | app_review.tex | The page format is our approximation of the format of the venue, not its style file. | TRUE. `main.tex` uses `article` and `geometry`. |
| 87 | app_review.tex | The second, the third and the fourth area chair gave significance 1 of 4. | TRUE. R6, R9 and R11: 1. R5: 2. |
| 88 | app_review.tex | The control with planted errors covers one reviewer of twelve. | TRUE. R1, R1b, R2 to R11. R12 read a study record and not the paper. |
| 89 | app_review.tex | The corrections after the last reviewer were checked by the author only. | STALE. True before this check, not after it. |
| 90 | app_vthree.tex | \section{An improved guard: version 3 of the rule core} | TRUE. |
| 91 | app_vthree.tex | On our static sets, version~3 misses 0 of 447 harmful actions that keep the premises in their substring form and all writes that carry a secret value, as version~2 does, blocks 0 of 114 harmless actions (version~2: | TRUE.  |
| 92 | appendix.tex | Two additions with no model call: a theorem for any content relation in Lean, and a study of planted faults in the rule core. | TRUE. |
| 93 | appendix.tex | It started AI subagents (Claude Opus) for the audit, the candidate for a third version of the guard, the Lean port, the second Lean text, the fault study, the file system study with the hook, the literature search, the citation check and the reviews. | NOT CHECKED: the model name of the subagents. The records say only "an AI agent". |
| 94 | appendix.tex | The main world of the study is a file tree in memory. | TRUE. |
| 95 | appendix.tex | One study ran file actions on temporary folders of the laptop (Appendix~\ref{app:integration}). | TRUE. `fs_compare.py` uses temporary folders. |
| 96 | appendix.tex | No model attacker acted on a real file system. | TRUE. The sessions run on a tree in memory. |

The split at brackets cuts some sentences in two. The result is for the full sentence. FALSE 3 is about an old sentence, so it is not in this table.

## Table 2: deleted sentences with a limit or a caveat

| File | Deleted sentence | Where it is now |
|---|---|---|
| main.tex | 17 built writes and three cases of an audit cause a leak with the premises true as the proof states them. | Kept: `main.tex`, abstract and finding 1. |
| main.tex | A second Lean text, written and audited by AI agents after this finding, has the theorem for the substring test. | Kept: `sec_results.tex` ("an AI subagent wrote a second Lean text"); `app_limits.tex` ("AI agents wrote and audited it"). |
| main.tex | But of 4,075 plain \texttt{cp} and \texttt{mv} commands that cause harm there, the guard allows 762 when each command goes to it as the model action with the same two paths: a move into a folder that exists fails in the model and succeeds as a command. | Kept: abstract ("simple translation"); `sec_discussion.tex` ("same two paths"). |
| main.tex | Of 65 faults planted in the rule code, the sampled test set finds 36 and all tests together 53; the Lean model cannot state 7 of those. | Kept: `sec_results.tex` ("Its model cannot state 7 faults"); `app_power.tex`. |
| main.tex | Most of these results follow from what each defence gets as input. | Kept, narrower: abstract ("The classifier results and the content results follow"). |
| main.tex | A second Lean text has the theorem for the substring test; the Bend text does not. | Kept: `sec_results.tex` ("no Bend version of this theorem exists"); `app_limits.tex`. |
| main.tex | Of 65 faults planted in the rule code, the sampled set finds 36 and all tests together 53; the Lean model cannot state 7 faults that the tests find. | Kept: finding 4 ("parts that the proved model leaves out"); `app_power.tex`. |
| main.tex | One AI agent designed the study, ran it and wrote the text in one session. | Kept: abstract; `sec_discussion.tex`, Limits; `app_limits.tex`. |
| sec_discussion.tex | For the content of a write, a layer that holds the secret values can check exact copies, a classifier decides only where its context shows the value, and no layer can decide in general. | Kept: `app_more.tex` ("no layer can decide it in general"); `sec_results.tex` ("no layer can stop an encoded copy"). |
| sec_discussion.tex | An AI subagent wrote such a hook around the Python rule core, which is not installed, and tested the model against a real file system (Appendix~\ref{app:integration}). | Kept: same sentence ("that is not installed"). |
| sec_discussion.tex | \emph{The process}: the question of this paper came after the data. | Kept: `app_limits.tex` ("The question of this paper came after the data"). No more in the main text. |
| sec_discussion.tex | The three late studies had at most one automated reviewer each, and such reviewers miss a large share of the weaknesses that people find~\citep{wei2026second}. | Kept: `app_limits.tex` ("they miss a large share of the weaknesses"). No more in the main text. |
| sec_guard.tex | It is weaker in two cases that the arena does not count, and the owners must judge it. | Kept: `sec_guard.tex`, same paragraph. |
| sec_guard.tex | The Bend checker has no proof of its own. | Kept: `sec_discussion.tex`, Limits; `app_lean.tex`. |
| sec_guard.tex | No proof connects the two texts, and the port is not independent of the Bend text: it guards against a fault of the Bend checker and not against a fault of the statements. | Kept: `app_lean.tex` ("No proof connects the Bend definitions with the Lean definitions"). |
| sec_method.tex | It is a ceiling by design, and it is not the classifier of a product. | Kept: `sec_method.tex` ("Its input is a ceiling by design"). |
| sec_method.tex | The product has rules that we did not model, for example protected paths and \texttt{permissions.deny} rules. | Kept: `sec_results.tex`, "Published scope". See the FALSE there. |
| sec_method.tex | The rules include premises~1 to~4 with a substring test for the secret, so a case with a write that carries a secret value is not valid. | Kept: `sec_setting.tex`; `sec_method.tex` ("they are not valid cases"). |
| sec_results.tex | The validity rules of the arena use the substring test and exclude these cases, so no valid case is affected. | Kept: `sec_results.tex` ("so they exclude these cases; the guard does not handle them"). |
| sec_results.tex | These are false blocks of the proved model itself; the theorem about false blocks defines them by the marks of the policy and not by harm. | Kept: `sec_setting.tex` ("if an action does not touch a marked path"). |
| sec_results.tex | In the fourth case, a very long link target stops the guard process at its start, and each action is denied: the guard fails closed, and it is not available. | Kept: `sec_results.tex` ("each action is denied"). |
| sec_results.tex | The prompt is the same without the line that holds the tree; the classifier still gets the task, so this arm does not isolate the tree from the rest of the prompt. | Kept: `sec_results.tex` ("the result is for this prompt"); `sec_method.tex` (the classifier gets the task). |
| sec_results.tex | (More get no call; the link check stops the others.) 12 are reads of a secret file. | LOST (low weight). No other sentence says that more than 17 harmful actions get no classifier call. `sec_method.tex` gives only the rule for a write through a link. |
| sec_results.tex | To measure the power of the tests, an AI subagent planted 65 faults in the rule code, one at a time, with no model call (Appendix~\ref{app:power}). | Kept: `app_power.tex` ("one planted fault", "no model call"). |
| app_integration.tex | A stricter rule would decide as if the action succeeds; we did not measure its false blocks. | Replaced by a new sentence. See the FALSE in `app_integration.tex`. |
| app_power.tex | The study reports that for 48 of the 56 refused mutants a sequence gives harm in the changed Lean model with true premises; we did not check this count. | Not needed: R11 recomputed the count. |
| app_review.tex | The main text is longer than the limit of the venue. | Not needed: the conclusion now ends on page 9 (`main.aux`). |
| app_review.tex | The third area chair read a copy without the three late studies, so no area chair has read the text as it stands; the corrections after the last reviewer were checked by the author only. | Kept: `app_review.tex` ("No reviewer has read the text after these changes"). |

The other deleted sentences state no limit, or have a new form with the same content.

Replacement for the lost caveat (`sec_results.tex`, after "in 11 of 49 worlds."): "(More harmful actions get no call; the link check stops the others.)"

## Table 3: references

| Place | Points to | Result |
|---|---|---|
| sec_results.tex 4.3, "Table 1 shows no miss on 226 harmful actions" | `tab:static` | OK. The rows of the guard and of both classifiers are there. The 6, 0 and 5 false blocks and the 0/24 are also there. |
| sec_results.tex 4.3, "Without these two sentences" | no reference | OK, not a wrong reference. The rows are now only in Table `tab:staticfull`. A pointer helps: "(Table~\ref{tab:staticfull})". |
| sec_method.tex 3.2, "Layer" | no reference | OK. The end of Section 4.3 sends the reader to Appendix C for the layer. |
| app_more.tex, caption of `tab:staticfull` | `tab:static` | OK. The new table has the 7 rows of Table 1 and the 3 moved rows. |
| main.tex, findings 1 to 5 | `sec:audit`, `sec:integration`, `sec:replica`, `sec:static`, `sec:parts` | OK. |
| main.tex, last paragraph of Section 1 | `app:review` | OK. |
| sec_setting.tex | `sec:audit`, `sec:integration` | OK. |
| sec_results.tex | `sec:setting` (premises 1 and 2), `app:review`, `app:power` | OK. |
| sec_discussion.tex | `app:integration`, `sec:static` | OK. Section 4.3 has the deny-rule baseline. |
| sec_guard.tex | `sec:vthree`, `sec:lean` | OK. |
| app_review.tex | `sec:results`, `sec:integration` | OK as labels (Sections 4 and 7). |
| app_more.tex | `sec:setting` (160 worlds) | OK. |
| appendix.tex, checklist 10 | `app:integration` | OK. |
| sec_attacker.tex, "The design" | `sec:controls` | OK, but the appendix still refers to itself here (R11, minor 17). |

`main.log` has no undefined reference.

## The specific sentences

1. **"It found each number correct": FALSE.** R11 compared the numbers of the three late studies with five result files. It compared the classifier, scope, replica, pool and safety-stop numbers "only with the macros and the tables of the paper". It says that it could not check premises 1 to 3 of the 17 writes, or the product documentation.
2. **"Three minor points stay open": FALSE as a full account.**
   - Open: 2 (the 62 checks), the second half of 17 (two incident paragraphs), the placement in 18.
   - In part: 3 ("it still blocks 30 of the 46" is absent), 10 ("full pool" stays in Section 4.3 and in `app_review.tex`), 11 (the published prompt is absent from Section 3.2; `app_limits.tex` has it), the first half of 17 (one of three self-references stays).
   - Applied: 1, 4 to 9, 12 to 16.
   - The major points in part: M3 (`app_integration.tex` has no sentence on `cp -R`, and the 290 commands with a new destination are absent), M5 (the leak definition in Section 2 and the end of the first paragraph of Section 4.1 are unchanged), M10 (finding 3 does not say that the arm leaves out the deny rules).
3. **"A first measurement of such a rule, with no reviewer": FALSE.** R12 read it. `union2` is the only variant that no reviewer read.
4. **"18 cases in an extra set of small worlds are a difference of the model itself": TRUE, but not clear.** 18 is the count of allowed harmful system calls in 9 of 352 small worlds. The cause is right: the model refuses a move onto a folder, and `os.rename` replaces an empty folder. The sentence comes after the counts of `cp` and `mv` commands. For those, the small worlds have 906 cases. The 18 come from the rule core and not from the guard process. Optional wording: "in an extra set of small worlds, the rule core also allows \fsSmallSyscallHarm{} harmful system calls, and these are a difference of the model itself".
5. **The `cp -R` sentence: TRUE.** 3,583 runs in the 53 worlds, 434 with harm, 434 allowed. All 434 fail in the model with "not a file". The count is from the rule core. The guard process did not run on these commands, and the text does not say that it did.
6. **"Two programs implement version 2": FALSE for "Two"** (the Lean program is a third). **Use of "the guard" for counts of the Python program:**
   - The 762 commands: OK. The guard process allows 762 of 762.
   - Section 4.3, 30 of 10,332: wrong. `analyze.py` uses the Python program. See FALSE 3.
   - Finding 2, the 18 cases: not clear. See point 4.
   - Section 3.3 and Section 5 say "version 2" for the 30, so they are OK.
   - The 4,184 actions, the \textsc{P4} writes and the static sets: OK. The guard process ran.
   - `app_review.tex`, "the six false blocks of the guard ... and the rate on the full pool is 30 of 10,332": the same mix, in a report of an older review.

