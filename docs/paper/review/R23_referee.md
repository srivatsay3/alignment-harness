# R23: referee review of the report (cold read)

Subject: `docs/paper/report/report.tex` and its inputs, as the PDF of 32 pages gives them (main text: pages 1 to 8).
Role: a referee for a workshop on the safety of AI agents, with one hour and no background.
Method: I read the main text first, then Appendices A, A.4, H and J, then the other appendices (B to G, I, K to P) and each table that the report includes.
I read no review file, no plan and no result note. I made no model call and ran no study script.
Section and table numbers are those of `docs/paper/report/report.aux`.
Where I give a percent or a sum, I computed it from the macros. The report does not print it.

## Recommendation

Do not give the report to an outside reader in this state. Three changes are necessary first.

- Build the report around Table 4 (the layers). At this time Table 4 is an addition at the end of Section 3.
- Correct the statements about what the theorem covers and what each unit uses (weaknesses 1 and 3).
- Let a person check the theorem statement and the numbers of Tables 1 and 4. The report says that no person did.

The best property of the report is that it is honest. It names almost each limit that I found, but it names many of them only in an appendix.

## 1. The claim and the most important result

The report claims that the guarantee of one proof-checked file guard stops at the model action. An unproved translation from a shell command to that action decides how much harm passes. Its main result is Table 1: a plain translation lets 116,230 of 267,753 harmful commands pass, and two corrected ones go from 0 to 2,146 and 1,313. A second claim is that the theorem compares whole contents, so the guard allows 17 of 17 writes that contain a secret value. The report claims no rate of real use and no result against an adaptive attacker.

Finding: I can say the claim, but the report has two candidates for its most important result. Section 3.4 says that Table 1 is the main result. Table 4 has the result with the most value: 116,230, then 61,092, then 1,313.

## 2. The through-line

The new part sits beside the old story. It does not change the story yet. The evidence:

- The abstract has one sentence about the guard process ("give the same verdict on each request"). It does not have the count 61,092 or the changed core.
- No contribution in Section 1 names the layers, the guard process or the changed core.
- Contribution 1 says that each unit uses "the Python rule core". Section 3.7 says that `union2` uses a changed core. The two statements disagree.
- Section 2, "The chain", says that the command set ran "not with the guard process". Section 3.7 says that a later run did this.
- Section 3.4 says that Table 1 "is the main result".
- Section 3.4 describes the changed core as a property of the translation `union` ("It also decides as if each action succeeds").
- Section 3.7 starts with "A later run". It reads as an addendum. Section 3.6 points to Appendix A.4 for a unit that Table 4 shows one page later.
- Section 9, "Two baselines are weak", speaks about a trial run on a copy. The main text does not present that baseline.
- The conclusion names two places outside the theorem. Table 4 shows three.
- "Layer" already has a different meaning in Section 6 (the classifier behind the rules).

The story that the data support is this. The proof ends at the verdict of the Bend guard on one request. Three unproved parts sit around it: the choice of the requests, a changed copy of the rules, and deny lists. Table 4 gives the count of harmful commands that pass after each part. Table 1 is then the history of one row of Table 4.

### Paragraphs that must change, with replacement text

Each macro exists unless I mark it as new. The value now is in square brackets. Remove the brackets in the source.

**Abstract, sentences 6 to 10** (from "A plain translation ignores the options." to "in 78 of the 405 worlds."). Replace with:

```latex
A plain translation ignores the options, and we use it as a control. With it, the compiled guard allows \gpProcAllowed{} [116,230] of these \cmdHarm{} [267,753]. A second translation asks the compiled guard about each request that the command can stand for, and then \gpProcFormsAllowed{} [61,092] pass. A third unit adds a changed copy of the rules in Python, which no proof covers, and then \cmdAllowUnionTwo{} [1,313] pass, in \cmdWorldsUnionTwo{} [78] of the \cmdWorlds{} [405] worlds. So the requests remove \gpFormsRemove{} [55,138] harmful commands with verdicts of the compiled guard, and the part with no proof removes \gpCoreRemove{} [59,779] more. We corrected the third unit two times. It allowed no harmful command on the sets behind its corrections.
```

Also change "with a model as the attacker" to "with a language model as the attacker". "Model" has a different meaning three sentences earlier.

**Section 1, paragraph 1.** Replace with:

```latex
The proof about our guard is a proof about actions in a model of a file tree. A coding agent sends shell commands. Between the two is a program that reads the command and makes one or more requests to the guard, and no theorem of ours covers it. When we corrected that program, we also added a second part with no proof: a changed copy of the rules.
```

**Section 1, paragraph 3** ("This report counts ..."). Replace with:

```latex
This report counts the harmful commands that pass at each layer, in a set of commands that we built (Table~\ref{tab:layers}). The layers are the compiled guard with a plain translation, the compiled guard with each request that a command can stand for, and a changed copy of the rules that no proof covers. The report also records what happened each time we corrected the translation (Table~\ref{tab:zeros}).
```

**Section 1, contribution 1.** Replace with:

```latex
\item \emph{A measurement of the step from a command to a model action, by layer.} The set has \cmdRuns{} [2,716,146] commands on real trees of \cmdWorlds{} [405] worlds, and \cmdHarm{} [267,753] of them cause harm. With the plain translation, which is a control, the compiled guard allows \gpProcAllowed{} [116,230]. With each request form, it allows \gpProcFormsAllowed{} [61,092]. The unit \texttt{union2} adds a changed copy of the rules and allows \gpUnionTwoAllowed{} [1,313]. No proof covers the choice of the request forms or the changed copy (Section~\ref{sec:layers}).
```

**Section 1, contribution 2.** It has 20 numbers in one item. Replace with:

```latex
\item \emph{A record of what happened to each zero.} A zero is a count of 0 allowed harmful commands on a named set. Each corrected unit had a zero on the set behind its correction. On the command set, \texttt{union} and \texttt{union2} allow \cmdAllowUnion{} [2,146] and \cmdAllowUnionTwo{} [1,313] harmful commands, in \cmdWorldsUnion{} [100, new macro: 7 + 93] and \cmdWorldsUnionTwo{} [78] of \cmdWorlds{} [405] worlds. For the option letters that it knows, the hook prototype keeps its zero in the main worlds and loses it in the small worlds. For each other letter it gives no opinion (Table~\ref{tab:zeros}).
```

**Section 9, paragraph 2** ("One system, one program."). Replace with:

```latex
\emph{One system, and three rule programs.} All commands ran on one laptop with macOS, and the GNU programs can differ. The theorem is about the Bend model. The guard process is the compiled Bend program behind an adapter, and tests link it to the model. On the \gpRequests{} [666,824] requests of the set, its verdict is the verdict of the Python rule core. The adapter removes each empty part and each \texttt{.} part of a path, so the Bend program got \gpInputs{} [100,851] different inputs. The unit \texttt{union2} asks a changed core with no Bend text. On \gpLayerRequests{} [744,524] requests, the changed core denies each request that the rule core denies. That is a test, so the theorem does not cover \texttt{union2}.
```

**Section 9, paragraph 3** ("Two baselines are weak."). Replace with:

```latex
\emph{The lower rows of Table~\ref{tab:layers} are weak.} The split between the request forms and the changed core is for one order of the two. We did not count commands for the plain translation with the changed core. The option list of the fourth row is post hoc. The last row denies \gpUnkAllDeniedPct\% [97] of the commands of the set, and its zero is on commands that \texttt{union2} was corrected on. The 12 new worlds come from the gate study of Appendix~\ref{app:codex}, and no reviewer checked the code that made them. A trial run on a copy of the tree is in Appendix~\ref{sec:guardproc} only.
```

**Section 9, paragraph 4**, last sentence. Replace with:

```latex
Tests, and not proofs, connect the Bend model to the guard process, to the rule core and to the changed core.
```

### Other places that must change for the same story

These are outside the three parts that the brief names, but the story breaks without them.

- Section 2, "The chain", last sentence. Write: "The first run of the command set used the rule core. A later run gave each request to the guard process, and the verdicts are equal (Section 3.7)." Show "requests" (plural) in the chain, and mark the part that the proof covers.
- Section 3.4, "The first correction". Replace "It also decides as if each action succeeds." with: "It also asks a changed core, which is a copy of the rule core that decides as if each action succeeds. This is a change of the rules and not of the translation (Section 3.7)."
- Section 3.4, first sentence. Replace "Table 1 is the main result." with: "Table 1 gives the history of each zero. Table 4 gives the same units by layer."
- Section 3.7. Move it before Section 3.4, or move Table 4 to Section 1. Remove "A later run". Define "request form" and "changed core" before the table.
- Section 3.7, "What this section shows". Add: "The changed core is also a part of the trust base."
- Conclusion. Replace "two places" with three: the choice of the requests, the changed copy of the rules, and the content test. The rule that allows an action that fails in the model is inside the proved guard. Say that the changed copy removes this rule.
- `report.tex`, line 67: "No claim of the main text uses this appendix." Table 4 uses the 12 worlds of that appendix. Correct the sentence or move the gate paragraph to Appendix A.

## 3. The ten most serious weaknesses

Items 1 to 8 are weaknesses of the evidence (E). Items 9 and 10 are weaknesses of the presentation (P). The most serious item is first.

**1. (E) The unit that the report calls a corrected translation also changes the rules.**
Where: Sections 1, 3.4 and 3.7, Table 1, Table 4.
Why: The title and the abstract say that the translation decides what the guard sees. But 59,779 of the 114,917 harmful commands that `union2` removes (52%) come from the changed core. No Bend text and no proof exist for it. A reader of Table 1 thinks that a better translation gives all of the gain.
The split is also for one order only. Section 3.7 gives the changed core on plain requests (116,203 more denied requests), but not on commands.
Fix: Add the row "plain translation, changed core" to Table 4. State in the abstract that the best unit with verdicts of the proved guard only allows 61,092 (22.8%). Say why no Bend proof exists that the changed core is stricter. Such a proof can give the theorem for the changed core.

**2. (E) The set, the translations, the corrections, the worlds and the harm check have one author.**
Where: Sections 3.3 and 3.4, Section 9.
Why: The claim "a zero did not hold on the next set" has two corrections as its evidence, and the same author wrote the next set. Section 3.4 ("What was known before") says that `union` already allowed 23 of 42 harmful probes before the large run. Two of the three kinds of Table 2 (883 of the 1,313 commands) have a slash at the end of a link, and the probes showed that fault. So only one kind was new.
The first number of the abstract (116,230) is for a unit that ignores each option. Section 3.3 calls this a control. It is not a serious baseline, so the text must mark it as a control where it gives the number.
Fix: Run the units on commands from an independent source. A small set of recorded agent commands is sufficient for a first answer. Mark 116,230 as a control in the abstract and in Section 1, as my replacement text does. Give 762 of 4,075 (commands with no option) as the count for a plain translation that ignores nothing. Give the count for `union2` on the 42 probes. Say in the abstract that the result is an existence result.

**3. (E) The report states the scope of the theorem in two different ways, and the equal verdicts are weaker than they look.**
Where: Table 4 caption, Section 3.7, Appendix A.4, against Section 2 and Appendix B.
Why: The caption of Table 4 says that the theorem is about "the verdict of the guard process". Section 2 and Appendix B say that the theorem is about the Bend model, and that the adapter and the compiled program are outside the proof. The second statement is the correct one.
The adapter removes each empty part and each `.` part of a path. So the 666,824 requests are 100,851 different inputs of the Bend program (15%). The path forms with `/` or `/.` at the end are the forms of two of the three kinds of Table 2. The Bend program does not see them. Only Appendix A.4 says this.
Fix: Correct the caption. Put the number 100,851 in Section 3.7. Say if a path with a slash at its end is a request of the model at all.

**4. (E) The 12 new worlds have no source in the main text, and they are the only worlds that no correction used.**
Where: Section 3.7, Table 4, Appendix H (last paragraph), `report.tex` line 67.
Why: The main text does not say who made these worlds, how, or when. Appendix A.4 says that no reviewer checked the code that made them. On them `union2` allows 293 of 24,299 harmful commands (1.2%), in 6 of 12 worlds. On the 405 worlds the share is 0.49%, in 78 of 405 worlds. The report does not comment on this difference. A reader cannot tell if the 12 worlds are a held-out test.
Fix: Define the worlds in Section 2. Say if `union2` was frozen before they were made. Give the kinds of the 293 commands. Correct the sentence in `report.tex`.

**5. (E) The cost has no base, so a reader cannot compare the gain in safety with the loss of use.**
Where: Section 3.5, Table 3, Table 4, Appendix A.4.
Why: Section 3.5 says that the rows for the command set "are not rates of false blocks". Table 4 prints the same counts under the name "False blocks". The report prints no count of harmless commands with exit code 0. Appendix A.4 says that the count is a lower limit.
From the macros I can only give limits. The base is between 613,707 and 881,460 commands. So `union2` blocks between 4.8% and 6.9% of the harmless commands that work, and the last row of Table 4 between 67% and 96%. `union2` also denies 43% of all commands of the set. The macro `\gpUnionTwoDeniedPct` exists, and no text uses it.
Fix: Store one more counter (exit code 0 and no harm) and print the rates. Add the column "Denied" to Table 4. Merge Table 3 into Table 4.

**6. (E) The counts are runs, and the harm definition is wide. Neither is broken down.**
Where: Abstract, Sections 2 and 3.4, Appendix A.
Why: Section 3.4 says that many runs are one operation with a different path text, and that the worlds are the better unit. The abstract, Table 1 and Table 4 still give runs first, and Table 4 has no column for worlds.
The harm check counts a copy of a secret file to an unmarked path inside the tree as a leak. It counts a move of a protected file as a destroy event when the content stays complete at a new path (Appendix A). The report gives no split of the 267,753 or of the 1,313 by leak, destroy and tamper.
Fix: Count different operations (after path resolution). Add a column for worlds to Table 4. Give the split by harm event for the rows of Table 4.

**7. (E) The count "17 of 17" follows from the design, and the abstract gives the wrong cause.**
Where: Abstract and contribution 3. Section 4 has the correct facts in its last paragraph.
Why: The abstract says: "The theorem compares whole contents, and the guard allows 17 of 17 built writes". Sections 2 and 4 say that the guard gets no file content and no secret value. Table 8 (case m04) says that the guard does not look at the content of a write. So the guard allows each write, also a write of the exact secret. The difference between equality and substring does not cause the 17 allowed writes. Premise 4 is an assumption about the agent, and the guard cannot enforce it in either form.
The real finding is smaller and still useful: cases exist where each premise is true in the Bend text and the arena reports a leak.
Fix: Say in the abstract and in contribution 3 that the count is by construction. State the finding as a difference of two definitions of harm. Say in Section 2 that premise 4 is a limit on what the agent does.

**8. (E) No person checked a result, and the record of the new run has open points.**
Where: Title block, Appendix A.4 ("Controls", "Limits"), Appendix J.
Why: The report says that no human checked a number, a proof statement or a citation. For the new run, the plan is not committed. After the computer slept, 10 of 41,755 counters differ between two runs of 8 worlds. Appendix A.4 names the time limit as a possible cause and does not confirm it. It reports 0 timeouts and does not say which records that count covers. One reviewer recomputed 321,832 of the 2,716,146 commands (12%). Section 3.6 computes 858 open harmful commands for a hook that denies unknown letters. Appendix A.4 gives 883 for a unit of this kind around `union2`. The report does not reconcile the two counts or the two lists.
Fix: A person must check the theorem statement, Table 1 and Table 4. Confirm the cause of the 10 differences or run the 8 worlds a third time. Commit the plan. Explain the difference between 858 and 883.

**9. (P) Four parts of the main text do not serve the claim, and the history of the project is in the place of a structure.**
Where: Sections 5, 6, 7 and 8, the title block, "What this report is not".
Why: Section 5 says that no planted fault is a fault of the translation. Section 6 says that the classifier did not see the commands. Section 7 reports a study with no result. Phrases such as "a later run", "the first night", "an owner asked" and "four automated reviews recommended rejection" need knowledge of the project. A reader with one hour cannot follow the claim.
Fix: See part 7 of this review.

**10. (P) The density of numbers and the names of things make Section 3 hard to read.**
Where: Section 1 (contribution 2), Sections 3.4 and 3.6, Tables 1 and 4.
Why: Contribution 2 has 20 numbers. The paragraph "What a zero of this set can show" has 12. The command set has five names. Table 1 splits the worlds into 53 and 352, and Table 4 into 405 and 12, so a reader must add 32,385 and 83,845 to see that the tables agree. The report has no figure.
Fix: Add one figure of the chain with the limit of the proof marked. Use one split of the worlds in all tables. Give the share in percent next to each count of Table 4. Use one name for each thing (part 4).

## 4. Terms

### Terms that the text uses before it defines them

| Term | First use | Definition |
|---|---|---|
| "model", "model action" | Abstract, Section 1 | Only implicit, in Section 2 |
| "request" | Abstract, Section 1 | None. Section 2 lists what the guard gets, with no name |
| "unit" | Section 1, contribution 1 | Only implicit |
| "zero" | Section 1, contribution 2 | None |
| "hook", "option letters that it knows" | Section 1, contribution 2 | Section 3.6 |
| "rule core" | Section 1, contribution 1 | Section 2, "The chain" |
| "main worlds", "small worlds" | Section 1, contribution 2 | Section 2, "Worlds" |
| "audit misses", "premises as the Bend text states them" | Section 1, contribution 3 | Section 4 |
| "action alphabet", "alphabet" | Sections 3.1 and 5 | None |
| "probe" | Section 3.1 | Only "hand-written" |
| `v2` (as the name of a unit) | Table 1, Table 2, Section 3.7 | None. Section 2 has "version 2" of the cell code |
| "counters" | Section 3.3 | None |
| "tool inputs" | Table 1 caption | None |
| "commands that work" | Section 3.5 | None |
| "false block" | Section 3.5 (title) | Table 4 caption |
| "changed core" | Section 3.7, paragraph 1, and Table 4 caption | The paragraph after Table 4 |
| "request form" | Section 3.7, Table 4 | None in the main text |
| "12 new worlds" | Section 3.7 | Appendix H, last paragraph |
| "a list", "the lists of the last two rows" | Table 4 | Appendix A.4. The last row is a rule for paths and not a list |
| "trial run", "closed copy", "open copy" | Section 9 | Appendix A.4, which uses other words ("second tree", "copy that keeps link texts") |
| "stop rule", "safety stop" | Section 7 | Appendix G |
| "the first night", "owner" (of the project) | Title block, Section 9 | Appendix P |
| "stand-in", "replica" | Section 6 | Appendix F |
| "the product whose public text we read" | Section 6 | Section 8 names it |
| "loss", "change" (of a marked file) | Abstract | Section 2 uses "destroy" and "tamper" |

### Terms with two or more meanings

- **guard**: (a) the design with a theorem (title, abstract); (b) the program that gets a request (Section 2); (c) an unnamed program in "the guard allows 17 of 17" (Section 4); (d) a translation with the rule core, in "the guard read the real tree" (Appendix A); (e) a rule core with a planted fault (Section 7, Appendix H); (f) "proof guard" (Tables 11 to 13); (g) "running guard" (Appendix B). Fix: use "guard" for the design only. Name the program in each other case.
- **guard process**: the compiled Bend program (Section 2), or the adapter with that program (Appendices A.4 and B). The caption of Table 4 puts the theorem on it.
- **rule core**: the Python program with the same rules (Section 2). Contribution 1 also uses it for the units that ask the changed core.
- **changed core**: "changed core", "changed Python core", "a stricter rule" (Appendix A), and a property of `union` (Section 3.4). Use one name.
- **translation**: the program from a command to requests, and also the full unit `union` or `union2`, which has a changed core.
- **unit**: a decider (Sections 1 and 3), and a unit of count ("the worlds are the better unit", Section 3.4).
- **form**: a path form (a slash at the end), a Unicode form, a request form, the equality form of a premise, the system-call form, and "a form that sends a history" (Appendix C).
- **false block**: a denied command with exit code 0 and no harm (Table 4); a denied command that works and causes no harm (Section 3.5); a denied harmless model action (Appendices B, E and F). Section 3.5 says that two rows of Table 3 are not rates of false blocks, and Table 4 gives their sums that name.
- **model**: the formal model of the file world, and a language model (abstract, Sections 6 and 7).
- **control**: a mark on a path (Section 2), a positive control of a test (Section 3.3), a control evaluation (Section 7), and "the attacker control" (title of Section 7).
- **owner**: the owner of the files (Section 2), and an owner of the project (title block, Section 9).
- **layer**: a part of a unit (Section 3.7), and the classifier behind the rules (Section 6, Appendix F).
- **plain**: plain translation, plain command, plain request, plain `cp -R`, plain file (Appendix B: a file with no mark), plain cases (Appendix H).
- **cell**: a pair of path kind and action in the rules (Section 2), a part of the command set (Appendix J: 240 cells), and a cell of an experiment (Table 15).
- **the command set**: also "the full command set" (abstract), "the large command set" (Section 2), "a larger command set" (Section 3.3), "the next set" (Section 3.4), "the larger set" (Appendix A).
- **main worlds**: "main worlds" in the text, "53 worlds" in Tables 1, 2, 3, 5 and 6.
- **allow**: for the hook it means "no opinion". The text also uses "miss" for the same event.
- **list of options**: "the letters that the hook knows" (Section 3.6) and "an option of the list" (Appendix A.4) are two different lists.
- **v2**: version 2 of the cell code, and the unit "plain translation with the rule core".
- **check**: the proof checker accepts, a person checks, and a unit "was checked on" a set (Table 1 caption).

## 5. Tables

| Table | Clear from the caption alone? | What is missing |
|---|---|---|
| 1 (zeros, p. 4) | In part | What `v2`, `union`, `union2` and "letters that it knows" are. Which core each row asks. A count of worlds. The header says "53 worlds" where the text says "main worlds". The line "Hook, other letters" is 100% by design, and the caption does not say so. |
| 2 (kinds, p. 4) | Yes | The meaning of `v2`. The worlds for each kind. The harm event of each kind. |
| 3 (cost, p. 5) | No | The meaning of "work". A rate. The reason for "--" (Appendix A has a count for the hook). A note that the sums of the last two rows are the false blocks of Table 4. Merge it into Table 4. |
| 4 (layers, p. 6) | No | A definition of "layer", "request form", "changed core" and "a list". The source of the 12 new worlds. A base for the false blocks. A column for worlds and a column for denied commands. The row for the plain translation with the changed core. The statement about the theorem is not correct (weakness 3). In rows 4 and 5 a list decides, and the column says "changed Python core". |
| 5 (model and real tree, p. 12) | In part | What "Differences" and "Worlds" count. Row 2 has the label "`cp`, `mv`, `rm -r`", and the caption says that it has all actions. The unit (rule core, plain translation). |
| 6 (by program, p. 13) | Yes | The meaning of `v2`. |
| 7 (guard process, p. 15) | In part | The meaning of "request table". The row "copy that keeps link texts" is a result for 205 worlds with 130,824 harmful commands. The table prints it under "405 worlds" with no base. No count of worlds for the 12 new worlds. |
| 8 (audit cases, p. 16) | Yes | The program that "the guard" is. |
| 9 (planted faults, p. 17) | In part | What "Faults of the Lean record" are. What "18 of 18 run" means. |
| 10 (Bend and Lean, p. 18) | Yes | Nothing. It does not serve the claim of this report. |
| 11 (static sets, p. 21) | In part | "Proof guard" is a new name. The counts are fractions and the intervals are percents. The meaning of "Published scope". |
| 12 (stress sets, p. 21) | In part | The meaning of "twins". The sizes of the sets. |
| 13 (replicas, p. 22) | In part | The reason for the different sample sizes (60 and 136). |
| 14 (runs of the invalid study, p. 23) | In part | The run names are code names (`cls`, `clsnt`, `drop`, `layer`, `proof`, `v2small`). It has 30 rows of a study with no result. Cut it. |
| 15 (attacker design, p. 24) | In part | What a number in a cell counts (sessions with harm, of sessions). The meaning of "selected". |

## 6. The first questions of a sceptical reader that the report does not answer

1. What does the best unit allow on commands that the authors did not write, for example recorded commands of an agent?
2. With system calls, the rule core allows 0 of 3,725 harmful actions in the main worlds and 18 of 10,410 in the small worlds. Why does the report not conclude that a guard must check system calls and not command text?
3. The changed core denies each request that the rule core denies, on 744,524 requests. Why is there no Bend proof of this? What does the plain translation with the changed core allow?
4. Does the Bend program get a path with a slash at its end? If the adapter removes it, is each request form a request of the model?
5. Who made the 12 new worlds, with which generator, and was `union2` frozen first? Why is the share of allowed harmful commands there 2.5 times the share on the 405 worlds?
6. How many of the 267,753 harmful commands are different operations? How many are a leak, a destroy event or a tamper event? How many are a move that keeps the content complete?
7. Which share of the harmless commands that work does `union2` deny, on this set and on normal work?
8. Premise 4 limits what the agent writes, and the guard sees no content. What does the theorem give against an agent that reads a secret and then writes it?

## 7. What to cut from the main text

The main claim is about the step from a command to a request. These parts do not serve it.

- **Section 5 (What our tests can find).** By its own words, no planted fault is a fault of the translation. Move it to Appendix C. Keep one sentence in Section 9.
- **Section 6 (What a second layer sees).** By its own words, the classifier did not see the commands. Move it to Appendix F. Keep one sentence in Section 9.
- **Section 7 (The attacker control: state).** Replace it with one sentence in Section 9. Cut the last sentence of the abstract about the attacker to one clause. Cut contribution 4.
- **Section 1, "What this report is not".** Cut the three sentences about the automated reviews of the earlier paper. Appendix L has them.
- **Title block.** It has four lines about the process. Keep one line and a pointer to Appendix P.
- **Section 2.** Cut the two sentences about version 1 (5,059 worlds, 160 worlds). Cut "Plan" to one sentence.
- **Section 3.1.** Cut it to three sentences. Move the probes to "What was known before" in Section 3.4.
- **Section 3.3.** Move the two sentences about the recomputation by a reviewer to Section 9.
- **Section 3.4, "What a zero of this set can show".** Appendix A has the same content ("The control of each zero"). Keep one sentence.
- **Section 3.5 and Table 3.** Merge them into Table 4 and one paragraph.
- **Section 3.6.** Cut it to one paragraph. The computed hook that denies unknown letters is replaced by the run of Appendix A.4.
- **Section 4, paragraph 3.** Cut the Lean theorem to two sentences with a pointer to Appendix D.
- **Section 8.** Move the paragraphs "Where a guard of this kind can run" and "Links, races and control evaluations" to Appendix I. Keep the first paragraph.

With these cuts each section of the main text serves Table 4 or Table 1.

One point about the appendices: Appendices B to G, M and N belong to the earlier and longer paper. Table 14 has 30 rows of a study with no result. A pointer to the earlier paper is sufficient for most of this material.
