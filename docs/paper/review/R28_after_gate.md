# R28: a read of the report after the corrections of R27

An AI agent wrote this review on 2026-12-27. An AI agent (the author) wrote all the work under review. This review made no model call and no network call. It ran no command of the study, no guard, no build and no script of the author. It changed no file that existed.

## Verdict

**Correct the text before a release. This review found no wrong number.** Section 1 says which numbers it compared, and with what. Counts: 1 blocker, 11 majors, 13 minors. No finding changes a record. The largest risk is the paragraph "A condition on a translation", which has absent premises.

Labels. BLOCKER: a general statement of the report that is false as written. MAJOR: a false detail, a claim that is wider than its evidence, or a contradiction between files. MINOR: each other item.

**What this review ran.** A few small Python scripts that only read files, and shell steps for hashes, file times and searches. The scripts added the counters of the JSON files and compared them with the macros, counted words, and looked for each quote at its line.

**What this review read outside the brief.** `r_setting.tex`, `report.tex`, four more tables in `gen/`, `report.aux` and one line of `report.log`. Also these files:

- in full: `probes.py`, `root_check.py`, `outside_grammar.py`, `laws18.json`, `differential_strict.json`;
- the first part of `class_run.py`, of `strict_variant.py` and of `design_core.py`;
- the family C rows and `worlds12.json` of the gate study.

Line numbers are for the files with these SHA-256 hashes (first 12 characters):

| File | Hash |
| :- | :- |
| `r_abstract.tex` | `640b74e804c4` |
| `r_intro.tex` | `a10434118a75` |
| `r_translation.tex` | `b2fc34b9f93f` |
| `r_limits.tex` | `ffe7bdff2fbc` |
| `a_guardproc.tex` | `7aa7c6518dc2` |
| `a_review.tex` | `ab1ee2ecc607` |
| `a_limits.tex` | `89f5a04c4884` |
| `a_commands.tex` | `9522227c99ae` |
| `README.md` (report) | `a544ac0b021d` |
| `guardproc/RESULTS.md` | `9fe4b8e1a6da` |
| `NEXT_STEPS.md` | `50a5ab54b80c` |

## 1. The numbers

Each number that this review compared is equal to its record.

- 122 comparisons of a macro with a new sum or a field of the JSON files: 0 differ. The files are the units, factorial, class, probe, request, layer, reason, sleep, root and outside-grammar files, and `differential_strict.json`. The 100,851 different inputs come from the request records of the 405 worlds.
- The 14 percents of Table 4 follow from the bases 637,067 and 86,033.
- The split is complete: 52,284 + 15,513 + 7,495 + 39,625 + 1,313 = 116,230. On the 12 new worlds: 4,378 + 1,725 + 288 + 4,660 + 293 = 11,344.
- The reasons are complete: 44,478 + 15,345 + 35,280 + 5,472 = 100,575.
- The controls: 5,163 + 2,567 + 1,200 + 600 = 9,530, and 1,080 + 1,080 = 2,160, with 0 differences.
- The list units: 228,218 commands with 122,562 of two sources, and `union2` allows 0 harmful commands there.
- The letter case: each of the 772 rows has an upper-case name, and no path of the 12 new worlds has one.
- The build log says 38 pages. The main text ends on page 10, and the appendices start on page 13, as `README.md` says.

Not compared with a record file:

- The counters of the copy that keeps link texts (205; 130,824; 1,527,471; 102,042; 94,186), and the times of the hook and the trial. They are equal to `RESULTS.md`.
- 542, 7,745, 16,867, 4,500, 2,000 and 5,946. Their source is a review or a constant, and they are equal to that text.

The Lean statements: `r_translation.tex`, line 110, and `a_guardproc.tex`, lines 37 and 39, agree with the seven statements of `LawsStrict.lean`. `DeniesMore` and `OnlyFailedMore` have no premise. The two harm laws have the premises `good` and `allFresh`. This review read no proof.

## 2. Blocker

### B1. The condition on a translation has absent premises, and its last sentence is false for a harmless command

- **File.** `r_translation.tex`, line 124.
- **Quote.** "If the premises are true, the theorem then says that the guard denies one of these requests."
- **Evidence.** The paragraph is correct in its direction: a request with a harm event in the model gets a deny. But these points are absent.
  1. The command must have a harm event. For a harmless command the condition is true with no content, and the theorem says nothing about a deny.
  2. The tree of the model must be the real tree before the command. The four premises must be true for that tree and for the requests.
  3. Each request must run alone from that tree. If not, the text does not say which tree a second request gets.
  4. The harm test must be the test of the Bend text. Section 2 says that the Bend text uses equality of the whole content and the arena uses a substring test.
  5. The unit must deny the command if the guard denies one request. The theorem has no such rule (`PLAN_PROBES.md`, "Limits").
  6. The theorem is about the guard of the model. Tests link the guard process to it.
- **A second point.** "The model and the system must resolve each path to the same place" is not necessary for the conclusion. If a harm event of the command is a harm event of a request, the conclusion follows. The sentence is a reason why the condition can fail, and not a premise. One common harm event is also sufficient, so "Each harm event" is stronger than necessary.
- **A conflict with R27.** R27 (B1, point 2) asked for the sentence about the path resolution, and the author added it. This review removes it from the premises. The author can keep it after the condition as an example of a failure.
- **Replacement.** "A translation gives a set of model requests for a command. We propose a condition for each command that causes harm. The model has the real tree from before the command, and each request runs alone from that tree. The premises are true for that tree and for each request. One harm event of the command is also a harm event of one request, by the harm test of the Bend text. The theorem then says that the guard of the model denies that request. The unit must also deny a command if one of its requests gets a deny. Tests, and no proof, link the guard process to the model. The condition says nothing about false blocks."

## 3. Majors

### M1. "no unit of this report meets it" needs a scope

- **File.** `r_translation.tex`, line 126.
- **Quote.** "we did not prove it, and no unit of this report meets it"
- **Evidence.** Line 124 defines the condition "for one command". For one command, a unit can meet it: a plain `cp` of a secret file to a new name is one example. The records show a failure only for units that allow a harmful command. The last list unit allows 0 on the set, so no count supports the sentence for that unit.
- **Replacement.** "We did not write it in a proof language, and we did not prove it. No unit with verdicts of the guard process meets it for each command of the set, because each one allows harmful commands."

### M2. The text gives 116,230 and 61,092 as counts of one cause, and they are not

- **File.** `r_translation.tex`, line 128.
- **Quote.** "The plain translation fails the condition where the model action fails and the command does not. The request forms decrease these cases from \gpProcAllowed{} to \gpProcFormsAllowed{} commands, and they do not remove them."
- **Evidence.**
  1. The two numbers are counts of allowed harmful commands. In some of them the model action does not fail. `gen/tab_programs.tex` has 10 + 151 = 161 harmful `rm` commands that the plain translation allows. `union2` allows the same count, and `gen/tab_kinds.tex` says that each of these is `rm -r` of a link with a slash. By the code, and with no run, the model deletes the link and that action does not fail (`design_core.resolve` and `refused`). No deny cell is `link|delete`. Section 3.4 says it: "the model action is about the link, and the command is about the folder behind it".
  2. An allowed harmful command fails the condition. The reverse is not true: a unit can deny a command for a different cell, and the condition can still fail. No record counts these commands. So the numbers are lower limits for the condition.
- **Replacement.** "Each harmful command that a unit allows with verdicts of the guard process is a case where the condition fails. The plain translation has \gpProcAllowed{} such commands, and the request forms have \gpProcFormsAllowed{}. The model action fails in many of them. In others it works, but on the link and not on the folder behind it. A denied command can also fail the condition, and we did not count these."

### M3. The effect of the changed core is wider than the sentence says

- **File.** `r_translation.tex`, line 112.
- **Quote.** "The effect of the changed core is on commands that do not fail where the model action fails."
- **Evidence.** `RESULTS.md`, section 2, compares each form with the rule core and `union2`. The denials with no harm and an exit code that is not 0 go from 473,220 to 851,496. That is 378,276 of the 453,553 added denials. So most of the added denials are for commands that end with an error.
- **Replacement.** "The decrease in allowed harm comes from commands that change the tree where the model action fails. The changed core also denies many commands that end with an error and cause no harm."

### M4. The caption of Table 4 gives a wrong order of events

- **File.** `r_translation.tex`, line 101.
- **Quote.** "The author made the probe unit after the other results."
- **Evidence.** The second row (plain translation, changed core) has a later result. `probe_fast_405.json` is from 03:39:06, and `factorial_405.json` is from 04:31:18. `FREEZE_FACTORIAL.txt` has the results at 04:42:21, and `FREEZE_PROBES.txt` has the totals of the probe unit at 03:40:16. The two runs overlap: the first records of the second row are from 02:56:28 (R26, part E).
- **Replacement.** "The author made the probe unit after the results of the first run on the guard process. By the times of the files, the total of the second row is later than the total of the probe unit."

### M5. The abstract and the introduction give 1,313 to the changed copy alone

- **Files.** `r_abstract.tex`, line 2; `r_intro.tex`, line 8.
- **Quotes.** "A unit that we corrected two times uses a changed copy of the rules in place of the rules, and no proof covers that copy." and "The third is a changed copy of the rules, the \emph{changed core}, that no proof covers."
- **Evidence.** The changed core alone allows 69,110. The 1,313 needs the request forms also, and 52,284 harmful commands get a deny only from the two parts together (`class_results.json`). The abstract does not say that the unit keeps the forms.
- **Replacement (abstract).** "A unit that we corrected two times uses the same forms with a changed copy of the rules. No proof covers the program text of that copy."
- **Replacement (introduction).** "The third is each request form with a changed copy of the rules, the \emph{changed core}. No proof covers the program text of that copy."

### M6. The sentence that only 3,522 commands ran again is not correct after the full control

- **Files.** `r_translation.tex`, line 116; `a_guardproc.tex`, line 53; `NEXT_STEPS.md`, line 21.
- **Quote.** "Only the \gpProbeMore{} commands ran again."
- **Evidence.** `a_guardproc.tex`, line 67, says that the full method ran on the 53 main worlds and on the 12 new worlds. `probe_results.json`, control `2_full_method`: 1,080 and 1,080 counters, 0 differ. So 220 of the 1,313 and all 293 also have a full run. The 1,093 of the small worlds do not.
- **Replacement.** "In the small worlds, only the commands where the two units differ ran again. As a control, each command of the 53 main worlds and of the 12 new worlds ran again, with equal counts."

### M7. Appendix A.3 names the wrong count for the stricter rule

- **File.** `a_commands.tex`, line 59.
- **Quote.** "A stricter rule also gives cells to an action that fails in the model. Section~\ref{sec:zeros} gives its count, and it is not a complete repair."
- **Evidence.** Section 3.4 gives the counts of `union` and `union2`. They are the request forms with the rule. The count of the rule alone is 69,110, and it is in Section 3.7 and Table 4.
- **Replacement.** "Section~\ref{sec:layers} gives its count alone and with the request forms. Neither count is 0."

### M8. Two files say that the later runs were counted again, and one run was not

- **Files.** `a_limits.tex`, line 10; `guardproc/RESULTS.md`, line 155.
- **Quotes.** "Two more reviews counted the two later runs of that appendix again." and "Two more reviews counted the runs of section 9 again".
- **Evidence.** `a_guardproc.tex`, line 114, says that no reviewer counted the small run for the exact split again. That run is in section 9.1 of `RESULTS.md`, and 52,284 comes from it. `RESULTS.md` gives the limit for the harm of the other commands, but it does not name this run. R26 did not compute the verdicts of the hook (R26, "Result in short"). `a_limits.tex` also does not say that the harm of each other command is a record of the author.
- **Replacement (`a_limits.tex`).** "Two more reviews computed again the verdicts of the probe unit and of the changed core for each command. They ran 3,774 and 5,946 commands on real trees. For each other command, the harm is a record of the author. No reviewer counted the run for the exact split."
- **Replacement (`RESULTS.md`).** Name the two runs (sections 9.1 and 9.3), and add: "No reviewer counted `class_run.py` again."

### M9. The appendix makes the result of R27 weaker, and says that its corrections are complete

- **Files.** `a_review.tex`, line 30; `README.md` of the report, line 111.
- **Quotes.** "It found no wrong number, three statements with no support and fourteen claims that were wider than the evidence." and "The text here has the corrections of R22, R23 and R27 that do not cut a section." The README says of R27: "its corrections are in the sources".
- **Evidence.** R27 says: "Three statements are false or have no support as they are written". It also says that the fourteen findings are "a claim that is wider than the evidence, or two places that disagree". Section 5 below has the items of R27 that are open. This review did not check the items of R22 and R23.
- **Replacement.** "It found no wrong number, three statements that were false or had no support, and fourteen claims that were too wide or did not agree. The text here has most corrections of R27. R28 lists the others."

### M10. `NEXT_STEPS.md` offers sentences for the paper that the report does not support

- **File.** `NEXT_STEPS.md`, lines 93, 95 and 23.
- **Quotes and evidence.**
  1. "With a changed copy of the rules, 1,313 pass, in 78 of 405 worlds." The changed copy with no forms gives 69,110 (M5).
  2. "On this set, one more request for each path gives the same 1,313 with no changed copy, and it is weaker outside the set." A move onto a folder has no request for the destination. "Weaker" is one direction only: line 30 of the same file says "Neither repair contains the other."
  3. "it changes no result in the model." Fact 3 says "In the Lean port it changes no outcome", and that the verdicts differ.
  4. Line 23: "does not come from the guard process with more requests alone". In fact 4, "more requests to the guard process" means the probe unit, and that unit gives 1,313. So facts 4 and 6 disagree as written.
- **Replacements.**
  1. "With the same forms and a changed copy of the rules, 1,313 pass, in 78 of 405 worlds."
  2. "On this set, more requests for the paths of a copy or a move give the same 1,313 with no changed copy. Outside the set, each unit denies requests that the other allows."
  3. "it changes no outcome in that port. The verdicts differ."
  4. "So the result of `union2` does not come from the request forms alone, and not from the changed core alone."

### M11. The conclusion gives three places, and the records have a fourth

- **File.** `r_limits.tex`, line 18.
- **Quote.** "The harmful commands that pass are at three places."
- **Evidence.** 772 allowed harmful commands have a changed letter case (`outside_grammar.json`). `NEXT_STEPS.md`, line 22, says that this "is a difference of path resolution between the model and the system, and not an absent request form". It is not a failed action and not a content test. So it is at none of the three places. Line 20 names the path forms as an addition ("also differs"), so the report does not hide the cause. But it gives no count, and it does not say that harmful commands pass there. Also, the third place has 17 built writes and no shell command.
- **Replacement.** "The harm that passes has four causes in our records. The first is outside the theorem: the choice of the requests that a command becomes. The second is also outside it: the model and the system can resolve a path to different places. The third is inside the model: the guard allows an action that fails there, and some commands do not fail on the system. The fourth is in a premise: the test that decides if a content holds a secret." Then remove "and path forms" from line 20.

## 4. Minors

1. **`r_translation.tex`, line 120.** "or a node at the free name of the probe". R25 (part D) needs a folder there. With a file or a link the two units agree. Also, the request with one path is absent. Replacement: "or a folder at the free name of the probe. A request with one path has no probe."
2. **`a_guardproc.tex`, lines 57 and 61.** "The first is a marked folder as the source or the destination of a copy." R25 also has a move onto a marked folder. "The third class is in our worlds." R25 puts `delete /` in class 5 (no probe), and the move of the root in class 3. The text also does not say that no world has a node at the free name. Add: "The fourth class is not in our worlds. The delete of the root is also in the fifth class."
3. **`r_translation.tex`, line 101; `r_intro.tex`, line 12.** "No proof covers the choice of the requests, the changed core, or the lists of the last two rows." The rule "deny if one request gets a deny" is absent. Add: "or the rule that combines the verdicts".
4. **`r_translation.tex`, line 128.** "neither unit contains the other". On this set the probe unit denies each command that `union2` denies (line 116). Replacement: "Outside this set, neither unit contains the other."
5. **`r_limits.tex`, line 6.** "exists only for an AI-written Lean port, so the theorem does not cover \texttt{union2}". The reason is a different one. Replacement: "The theorem does not cover \texttt{union2}, because no Bend text of the changed core exists."
6. **`r_limits.tex`, line 20.** "and no proof covers it". Section 3.7 has a Lean proof about a port of it. Replacement: "and no proof covers its Python text".
7. **`r_translation.tex`, line 134.** The paragraph gives the 0 of the main worlds as a reason for a lower level. It does not give the 18 of 10,410 of the small worlds (Section 3.1). Add: "In the small worlds it allows \fsSmallSyscallHarm{} of \sysHarmSmall{}."
8. **`a_guardproc.tex`, line 20.** "A small run then gave the exact count." The run has 198,761 and 19,760 commands. Give the numbers in place of "small".
9. **`a_review.tex`, line 28; `a_guardproc.tex`, line 114.** "The same reviewer (R26)". The file R26 says "An independent reviewer" that used `common.py` of R25. It does not say that it is the same reviewer. Cite a record, or write "A sixth reviewer (R26)".
10. **`guardproc/RESULTS.md`, line 159.** "Two more command runs have no plan from before the run". This is true for `root_check.py` only. `FREEZE_FACTORIAL.txt` has the amendment and the hash of `class_run.py` at 05:03:17, "before a run of class_run.py". The first record is from 05:03:40.
11. **`NEXT_STEPS.md`, lines 21 and 59.** Line 21 gives three classes of R25, and the report gives five. It also gives the root verdict of the guard process with no source (R25, live process). Line 59 gives "The first zero of a unit" as the thing that the work decides. A zero is not known before the run. Replacement: "Whether a unit has a zero on a set that was frozen before the correction".
12. **`a_limits.tex`, line 10.** The heading "One reviewer recomputed a part." is not correct for the text below it, which has four reviews. Replacement: "Reviewers recomputed a part."
13. **`r_translation.tex`, line 130.** "The \gpProbeAllowed{} commands that pass both units have a path through a link to a folder." Table 2 has 82 + 348 = 430 commands of the third kind. There the link is below the source folder and not in the text of an operand, as in `cp -RL /sandbox /opt`. A reader can also read "path" as a path that the command follows. This review did not check each command. `NEXT_STEPS.md`, line 22, has a clear form: "each needs a link to a folder". Replacement: "Each of the \gpProbeAllowed{} commands that pass both units needs a link to a folder: an operand is the link, or the source folder holds it."

## 5. The items of R27 that are not applied, or only in part

Most items have a full correction in the files that R27 names: B1 to B3, M1, M2, M4 to M8, and M11 to M13. The first three rows below are such items, and the text that R27 proposed has a fault. The other rows are items with a part that is open.

| Item of R27 | State | Where |
| :- | :- | :- |
| B1 | Applied word for word. The proposed text has absent premises: see B1 above. | `r_translation.tex`, line 124 |
| B2 | Applied word for word. The proposed text omits the path resolution: see M11 above. | `r_limits.tex`, line 18 |
| M2 | Applied. Two of the proposed sentences have a fault: see M2 and minor 13 above. | `r_translation.tex`, lines 128 and 130 |
| M3 and M14 | In part. "changes no result in the model" stays. | `NEXT_STEPS.md`, line 95 |
| M9 | In part. Section 3.7 has "a node" and four of the five classes. | `r_translation.tex`, line 120 |
| M10 | In part. Three definitions stay: "the compiled Bend program" (`r_setting.tex`, line 21), "the compiled Bend program behind an adapter" (`r_limits.tex`, line 6), "the compiled guard program" (abstract, `r_intro.tex`). "Probes outside the alphabet" stays in `a_commands.tex`, line 21. "the compiled guard" stays in `README.md`, line 109. "changed copy" stays in the abstract and in `NEXT_STEPS.md`. | As given |
| Minor 6 | In part. "one more request for each path" stays. | `NEXT_STEPS.md`, line 93 |

## 6. The disagreements between the files

This review found no number that differs between the report, `RESULTS.md` and `NEXT_STEPS.md`. The count 305 of 417 is 296 + 9. These claims differ:

| Subject | One place | A different place | Item |
| :- | :- | :- | :- |
| The causes of the harm that passes | Three places (`r_limits.tex`) | Path resolution is a separate cause (`NEXT_STEPS.md`, lines 22 and 31) | M11 |
| What the 1,313 have | A path through a link (`r_translation.tex`) | A link to a folder is necessary (`NEXT_STEPS.md`; Table 2) | Minor 13 |
| Which commands ran again for the probe unit | Only 3,522 (`r_translation.tex`) | Also a full run on 53 and 12 worlds (`a_guardproc.tex`, `RESULTS.md`) | M6 |
| The recount of section 9 | Counted again (`RESULTS.md`, `a_limits.tex`) | The split run was not counted (`a_guardproc.tex`) | M8 |
| The Lean result | No outcome changes in the Lean port (report, fact 3) | No result changes in the model (`NEXT_STEPS.md`, line 95) | M10 |
| The probe unit outside the set | Neither unit contains the other (report) | It is weaker (`NEXT_STEPS.md`, line 93) | M10 |
| "More requests" | The probe unit (fact 4) | The request forms (fact 6) | M10 |
| The classes of R25 | Five (`a_guardproc.tex`, `RESULTS.md`) | Four (`r_translation.tex`), three (`NEXT_STEPS.md`) | Minors 1 and 11 |
| The code of the probe unit | It "still uses the Python path resolver" (`a_guardproc.tex`) | "A unit that asks only the guard process", with no word about the resolver (`RESULTS.md`, line 223) | None: add the sentence of the report |
| The plan of `class_run.py` | No plan from before the run (`RESULTS.md`) | An amendment from before the run (`FREEZE_FACTORIAL.txt`) | Minor 10 |

## 7. Language: the 10 worst sentences

A macro counts as one word. This review found no em-dash and no curly quote in the eight files of the report. "Hold" with a second meaning is also in `a_guardproc.tex`, line 37.

| No. | File and line | Sentence | Fault | Corrected form |
| -: | :- | :- | :- | :- |
| 1 | `a_commands.tex`, 53 | "With all option letters counted, the zeros on the earlier inputs did not hold on the command set: the hook has no opinion on ..." | More than 25 words; "hold" | "The hook had zeros on the earlier inputs. With all option letters, it has no opinion on ..." |
| 2 | `a_commands.tex`, 59 | "In the small worlds, the rename of a folder onto an empty folder is a different kind: there the model action and the system call of the same name differ." | More than 25 words | "In the small worlds, the rename of a folder onto an empty folder is a different kind. There the model action and the system call differ." |
| 3 | `a_guardproc.tex`, 67 | "As a control, the full method ran on the 53 main worlds and on the 12 new worlds, and each counter is equal ..." | More than 25 words | End the first sentence after "new worlds". Then: "Each of the \gpProbeFullCompared{} counters is equal." |
| 4 | `r_translation.tex`, 72 | "In the first run of the command set we stored only the count of commands with exit code 0, and that base has harmful commands in it." | More than 25 words | "The first run stored only the count of commands with exit code 0. That base has harmful commands in it." |
| 5 | `r_abstract.tex`, 2 | "A unit that we made after these results gets each verdict from the guard process, with more requests for the paths of a copy or a move." | More than 25 words | "We made one more unit after these results. It gets each verdict from the guard process, with more requests for the paths of a copy or a move." |
| 6 | `r_abstract.tex`, 2 | "On this set it has the same count of \gpProbeAllowed{}, and a reviewer built requests outside the set that it allows and the changed copy denies." | "that it allows" is not clear | "On this set it has the same count of \gpProbeAllowed{}. A reviewer built requests outside the set. This unit allows them, and the changed copy denies them." |
| 7 | `r_intro.tex`, 4 | "Between the two is a program that reads the command and makes one or more requests to the guard, and no theorem of ours covers it." | More than 25 words; "it" is not clear | "A program between the two reads the command and makes one or more requests to the guard. No theorem of ours covers this program." |
| 8 | `a_guardproc.tex`, 92 | "We do not use the times of the small worlds for the hook and the trial, because other scripts ran in a part of that time." | More than 25 words | "Other scripts ran in a part of the time of the small worlds. So we do not use those times for the hook and the trial." |
| 9 | `a_guardproc.tex`, 65 | "The upper limit of the count of allowed harmful commands was known before this step, from the comparison of the requests." | Passive voice; long noun group | "The comparison of the requests gave an upper limit for this count before the step." |
| 10 | `r_translation.tex`, 120 | "The result does not hold outside the set." | "hold" has a second meaning | "Outside the set, the probe unit allows requests that the changed core denies." |

## 8. Not checked

- The harm and the exit code of a command. This review ran no command. The sums use the stored counters.
- The proofs and the build in `competition/lean_model_strict/`. This review read the statements and the results file only.
- The times of the decisions and the sleep of the computer, other than the counts in `sleep_repair.json` and the difference of the two times.
- The items of R22, R23 and R24, and if the text has their corrections.
- The write cases, the audit, the classifier and the attacker studies. For the abstract, this review checked only that the macros give 17 of 17.
- The held files of `competition/study/power/`. This review did not open them. So it did not check the numbers of `NEXT_STEPS.md` that come from them.
- The PDF as a picture.
