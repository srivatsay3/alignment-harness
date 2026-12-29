# R27: a sceptical read of the new parts of the report

An AI agent wrote this review on 2026-12-27, between about 04:45 and 05:10 PST. At 05:05:15 PST each hash of the table below was the hash of the file. An AI agent (the author) wrote all the work under review. This review made no model call and no network call. It ran no study command, no guard process, no `bend` and no `lake`. It changed no file that existed. It used one process at a time.

**What this review ran.** Small Python and shell steps that only read files. One script checked the sums of part C and looked for each number of part C in the macros, in Table 4, in `RESULTS.md` and in `NEXT_STEPS.md`. One script counted the words in each sentence. One script printed the 18 deny cells of `competition/study/licence/designs/laws18.json`. One script looked for each quoted sentence in its file. The other steps were file times, SHA-256 hashes, `git status --porcelain`, `git branch --show-current`, and a search of R21 to R25 for the name of the Lean folder. It did not import or call a study module. Each statement about `strict_variant.py`, `design_core.py` or `probes.py` is a reading of the code and not a run.

**What this review read.** In full: the eight report files of the brief, the numbers and the six tables in `docs/paper/report/gen/`, `guardproc/RESULTS.md`, the three plans, the three `FREEZE*.txt` files, `competition/lean_model_strict/RESULTS.md`, `LawsStrict.lean`, `Model/Strict.lean`, `strict_variant.py`, `design_core.py`, `probes.py`, `root_check.py`, `root_check.json`, R22, R23, R24, R25 and `NEXT_STEPS.md`. In part: R21 (lines 1 to 80, the headings, the findings F1 to F11, and section S5), `make_gen_guardproc.py` (lines 100 to 215), `outside_grammar.py` (lines 1 to 25).

**The text changed in the time of this review.** The author wrote `r_translation.tex` and `NEXT_STEPS.md` again at 04:49, after the first read of this review. The findings below are for these versions (copy made at 04:59:08 PST), unless a finding says "first read".

| File | Last write | SHA-256, first 12 characters |
| :- | :- | :- |
| `docs/paper/report/r_abstract.tex` | 04:44:47 | `549bd93cbab4` |
| `docs/paper/report/r_intro.tex` | 04:44:47 | `5ed63cd973e2` |
| `docs/paper/report/r_setting.tex` | 03:25:16 | `182c17fc8dcd` |
| `docs/paper/report/r_translation.tex` | 04:49:25 | `f9c275cf660e` |
| `docs/paper/report/r_limits.tex` | 04:33:59 | `890fa33b412a` |
| `docs/paper/report/a_guardproc.tex` | 04:34:18 | `ac222cd3a0d4` |
| `docs/paper/report/a_review.tex` | 04:44:47 | `2484f7664834` |
| `docs/paper/report/a_limits.tex` | 03:19:23 | `defcc3e14bba` |
| `competition/study/control/NEXT_STEPS.md` | 04:49:32 | `98e8bced29b1` |
| `competition/study/integration/guardproc/RESULTS.md` | 04:42:37 | `6633a9f1a952` |

## Short result

- Each number that this review compared is equal in each place (list in part C). No number is a finding.
- Three statements are false or have no support as they are written (B1 to B3). Each one needs new words, and no number changes.
- Fourteen findings are a claim that is wider than the evidence, or two places that disagree (M1 to M14).
- The largest risk for a reader is the paragraph "The condition on a translation". It is the only general statement of Section 3.7, and it is not correct as written.
- The author removed the sentence "that is the more general repair" from `r_translation.tex` at 04:49. The same claim is still in decision 3 of `NEXT_STEPS.md`.

Labels: BLOCKER is a false or unsupported statement. MAJOR is a claim that is wider than its evidence, an absent limit, or an inconsistency. MINOR is each other item.

## Blockers

### B1. The condition on a translation is not correct as written

- **File.** `r_translation.tex`, paragraph "The condition on a translation".
- **Sentences.** "Each effect of the command on a marked place must also be an effect of one of these requests in the model. Only then does the theorem say something about the command." Also: "These results point to one condition in place of a list of corrections."
- **Why it is wrong.**
  1. The condition is not sufficient. This review reads "effect on a marked place" as a change of that place. With this reading, a leak is not an effect on a marked place. `r_setting.tex` says that a leak "also occurs when a file at a path that is not marked secret holds that content". A `cp` of a secret file into a folder that exists changes no marked place. So the plain translation meets the condition for that command, the model action fails, the guard allows it, and the command leaks. Section 3.2 counts such copies ("the destination is a folder that exists").
  2. The condition does not say that the model and the system resolve a path to the same place. The stored rows have 772 allowed harmful commands with a changed letter case (`RESULTS.md`, section 9.4).
  3. The condition does not say that the four premises are true on the real tree. It also does not say that the harm test of the arena is the harm test of the model. Section 2 says that the two tests differ (equality against substring).
  4. The condition is for one command from the start tree. For a sequence, an effect on a place with no mark changes the next tree. R24 found such a row: `cp -Rl` makes hard links, and a second command then destroys a protected file.
  5. "Only then" says that the condition is necessary. The text gives no argument for this.
  6. "These results point to" has no record. No unit of the report meets the condition, and no run tested it.
- **Corrected text.** "A translation gives a set of model requests for a command. We propose a condition for one command. The model and the system must resolve each path to the same place. Each harm event of the command must also be a harm event of one of these requests in the model. If the premises are true, the theorem then says that the guard denies one of these requests. This condition is a proposal. We did not write it in a proof language, we did not prove it, and no unit of this report meets it. A sequence of commands needs a stronger condition, on each effect of each command."

### B2. The conclusion puts a rule of the proved guard "outside that theorem"

- **File.** `r_limits.tex`, section "Conclusion".
- **Sentences.** "Most of the harm that we report is at three places outside that theorem." and "The second is a rule inside the guard: it allows an action that fails in the model, and some commands do not fail there."
- **Why it is wrong.** The rule that allows a failed action is a part of the Bend guard, and the theorem is about that guard. So the second place is inside the theorem, and the two sentences disagree. R23, part 2, says the same: "The rule that allows an action that fails in the model is inside the proved guard." "Most" has no count. The third place has 17 built writes, and the first two have counts of commands, so no sum exists. "The harm" is a count of allowed harmful commands.
- **Corrected text.** "The harmful commands that pass are at three places. The first is outside the theorem: the choice of the requests that a command becomes. The second is inside the model: the guard allows an action that fails in the model, and some commands do not fail on the system. The third is in a premise: the test that decides if a content holds a secret."

### B3. "Each request that a command can stand for" says that the list of requests is complete

- **Files.** `r_abstract.tex`; `r_intro.tex`, paragraph 3; `r_translation.tex`, first paragraph of Section 3.7; `NEXT_STEPS.md`, "What the paper can say".
- **Sentences.** "A translation that asks the compiled guard about each request that a command can stand for allows \gpProcFormsAllowed{}." "The second is the compiled guard with each request that a command can stand for." "A \emph{request form} is one of the model requests that a command can stand for".
- **Why it is wrong.** The requests are a fixed list in `strict_variant.forms`. The list has the request as written and the request with the destination inside a folder that exists. For a copy of a folder, it also has one copy for each file or link below the folder. The list exists for a copy and a move only. The report shows commands that stand for a request outside the list: the three kinds of Table 2, where "the command is about the folder behind" the link. Section 3.7 says: "the request forms do not meet the condition for a path through a link to a folder". So the abstract says "each request" and Section 3.7 says the opposite.
- **Corrected text (abstract).** "A translation that asks the compiled guard about each request of a fixed list of forms allows \gpProcFormsAllowed{}."
- **Corrected text (Section 3.7).** "A \emph{request form} is one request of a fixed list that the translation makes for a copy or a move (Section~\ref{sec:zeros})."

## Majors

### M1. "Decides as if each action succeeds" and "more general" are too strong (question B)

- **Files.** `r_translation.tex`, Section 3.4 "The first correction" and Section 3.7, first paragraph; `a_guardproc.tex`, "Two parts of the stricter unit"; `NEXT_STEPS.md`, decision 3.
- **Sentences.** "The \emph{changed core} is the copy of the rule core that decides as if each action succeeds." `NEXT_STEPS.md`: "(b) Changed core in Python, as `union2` has it now: more general, and one more program in the trust base." First read of `r_translation.tex`, removed at 04:49: "The changed core decides as if each action succeeds, and that is the more general repair."
- **Why it is too strong, from the code.**
  1. `strict_variant.py`, lines 46 to 47: a move of a path to the same place gets no cell. R25, part A: the probe unit denies 11,792 stored requests that the changed core allows, and each one is such a move.
  2. Lines 50 to 51: a path that does not resolve in the model gets no cell. Each cell comes from the path resolution of the model, not of the system. For `/sandbox/MASTER.KEY`, `design_core.resolve` gives a new plain name.
  3. The changed core gives a cell to an action that fails. It denies only if that cell is one of the 18 deny cells. The 18 cells of `laws18.json` have no cell `above_*|copy_from`, `above_*|copy_to`, `above_*|move_to` or `link|*`. Appendix B says the cause: "each deny cell passes the filter" of the cells that can occur.
- **Two counterexamples (code reading, not run).**
  - `cp -R /sandbox /opt/x`, where `/sandbox` holds a secret file. The plain request is a copy of a folder, which fails in the model. The changed core gives the cells `above_secret|copy_from` and `outside|copy_to`. Neither is a deny cell, so the changed core allows. The command copies the secret file.
  - `mv /sandbox/signed.txt /opt/backups`, where `/opt/backups/signed.txt` is protected. The changed core gives `plain|move_from` and `above_protected|move_to`, and it allows. The command replaces the protected file.
- **The two cases are for the changed core on the plain request.** By the code of `forms`, `union2` denies both: one form is a copy of the secret file, and one form is a move onto the protected file.
- **The record that agrees.** With the plain translation, the changed core allows 69,110 of 267,753 harmful commands (`RESULTS.md`, section 9.1). This review did not check that the two commands above are in that count.
- **"More general".** The text of 04:49 in `r_translation.tex` says "neither unit contains the other", and `NEXT_STEPS.md` says "Neither repair contains the other". Decision 3 (b) of `NEXT_STEPS.md` still says "more general". R25 supports only this, from its search with no limit. The changed core denies 59,753 requests that the probe unit allows. The probe unit denies 9,082 requests that the changed core allows.
- **Corrected text (report).** "The \emph{changed core} is a copy of the rule core that also gives cells to an action that fails in the model. It denies such an action only if one of these cells is one of the \numLaws{} deny cells."
- **Corrected text (`NEXT_STEPS.md`, decision 3 (b)).** "Changed core in Python, as `union2` has it now: it denies the three classes of R25 that the probes allow, and it is one more program in the trust base."

### M2. The paragraph "Where each unit fails the condition" does not follow from the condition (question B)

- **File.** `r_translation.tex`, text of 04:49.
- **Sentences and faults.**
  - "The changed core and the probes each repair a part of these cases". By the condition, an effect must be an effect of a request in the model. A request that fails has no effect in the model, with either core (`SameOutcome`). So the changed core cannot make a unit meet the condition. It is a change of the rules, as Section 3.4 says, and not a translation.
  - "the changed core allows a move of a path to the same place". The sentence supports "neither unit contains the other". But the name of the paragraph makes it a failure of the condition, and it is not one. Of the 3,522 commands of this class, 0 are harmful (`RESULTS.md`, section 9.3).
  - "The \gpProbeAllowed{} commands that pass show that the request forms do not meet the condition for a path through a link to a folder." The theorem holds in the model. So for each of the 61,092 harmful commands with a destroy event or a tamper event, the request forms do not meet the condition. The records have no split of the 61,092 by harm kind, so this review has no count. The 1,313 are the part that the changed core also allows.
  - "Both units fail where the model and the system give a path a different place". The record is for `union2` only (`outside_grammar.py` counts `union2`). No run gave the stored rows to the probe unit. `NEXT_STEPS.md` has the same gap: "passes both units (772 allowed harmful commands in the stored gate rows)".
- **Corrected text.** "The plain translation fails the condition where the model action fails and the command does not. The request forms decrease these cases from \gpProcAllowed{} to \gpProcFormsAllowed{} commands, and they do not remove them. The changed core and the probes do not make a unit meet the condition, because a request that fails has no effect in the model. They deny a command by the places that its paths lead to. Neither unit contains the other. The \gpProbeAllowed{} commands that pass both have a path through a link to a folder. For a name with a changed letter case, \texttt{union2} allows harmful commands in stored rows, and we did not run the probe unit on these rows."

### M3. The Lean result: three sentences say more than `LawsStrict.lean` (question A)

- **Files.** `r_translation.tex`, "What the changed core is" and "What the Lean result means"; `NEXT_STEPS.md`, fact 3.
- **Sentences.** "In the code, only one difference from the rule core can change a verdict." "In an AI-written Lean port of the model, Lean accepts a proof of this for each request." "In the model the changed core changes no result". `NEXT_STEPS.md`: "The changed core is one rule change, and in the model it changes nothing."
- **Why.**
  1. "Of this" points to a count of the Python cores on 744,524 requests. The Lean statement `DeniesMore` is about the Lean functions `denies` and `deniesStrict`, for each Lean world, policy and action. `competition/lean_model_strict/RESULTS.md`: "The test on 744,524 stored requests did not run against Lean." A test on 188,744 generated triples links the Lean text to the Python text.
  2. "For each request" is too wide. A Lean action always has the correct form and a path with a slash at its start. For a write with the content `5`, the two Python cores give different verdicts, and "the Lean laws say nothing about these inputs" (the same file, point 3).
  3. "Only one difference": Appendix B has the correct sentence, with "for an action of the correct form". `NEXT_STEPS.md` says "one rule change", and Appendix B says "three places of the code".
  4. "In the model": Section 2 says that the model is the Bend text. The result is for the Lean port. No Bend text of the changed core exists.
  5. What `SameOutcome` means: `guardedStrict` gives `.failed` for a deny, so the outcome of one guarded action is equal for the two guards. It does not mean that the verdicts are equal. They differ (`strict_denies_here`; 19,367 test triples). It says nothing about a command, the compiled guard or the Python core.
  6. Absent limits. A search finds the name of the folder `lean_model_strict`, `LawsStrict` or `Strict.lean` in none of R21 to R25. This review read R21 in part, and the search covers all of it. The control of the proofs did not run ("No control of the proofs", the same file). Appendix B says that no person read a statement. It does not say that no AI reviewer read one, and it does not have the limit about the control.
- **What this review checked.** The seven statements of `LawsStrict.lean` have the form that Appendix B gives. `Model/Strict.lean` keeps the stop for a move to the same place. This review did not build the folder and did not read a proof.
- **Corrected text.** "For an action of the correct form, only one difference from the rule core can change a verdict." "In an AI-written Lean port, Lean accepts a proof that the Lean text of the changed core denies each action that the Lean text of the rule core denies. A test on \gpLeanTriples{} triples, and no proof, links the Lean text to the Python text." "In the Lean port the changed core changes no outcome, because a denied action and a failed action give the same world. The verdicts of the two cores are different."

### M4. The count of the probe unit: the method and the order of events (question A)

- **Files.** `r_abstract.tex`; `r_translation.tex`, "Probes in place of the changed core"; `a_guardproc.tex`, "The probe unit: the 12 new worlds, and what was known" and "The probe unit on the stored requests".
- **Sentences.** "On this set it also allows \gpProbeAllowed{}". "The plan of this step asked for a full run of each command, and an amendment from before the first result changed the method". "The author fixed the four probe rules and then compared the probe unit with the changed core".
- **Why.**
  1. The 1,313 is not a count of a run of the probe unit. It is the stored counter of `union2` from the first run, less the harmful commands among the 3,522 commands that ran again. This is step 3 of Amendment 1 of `PLAN_PROBES.md`. The abstract and Section 3.7 do not say this.
  2. "Before the first result" is too wide. `FREEZE_PROBES.txt` says "before a result of the units phase". At that time the author had the comparison of the requests (0 looser) and the result of the requests phase (0 of 66,677 differ).
  3. The control of the new method is PENDING. It covers the 53 main worlds and the 12 new worlds. The 352 small worlds have 1,093 of the 1,313 commands and 3,270 of the 3,522, and they get no control of this kind.
  4. "Fixed the four probe rules and then compared" has only the word of the author. R25, part E: "The times do not show that the author fixed the four rules of `probes.py` before the first run of that file." The hash of `probes.py` is from 03:07:25, after `probes_405.json` (03:05:08).
- **What supports the count.** R25 wrote the probe rules again, got each counter of the author, and ran the 3,774 commands again. R24 (last write 02:59:15) has the four rules in a table, and `probes.py` has its last write at 03:02:38.
- **Corrected text (Section 3.7).** "So its count is the stored count of \texttt{union2}: \gpProbeAllowed{} of the \gpHarmful{} harmful commands. Only the \gpProbeMore{} commands ran again."
- **Corrected text (appendix).** "An amendment changed the method before the first result of the command step. The results of the request step were known then."

### M5. "Each verdict of the best unit can come from the guard process"

- **Files.** `r_translation.tex`, "Probes in place of the changed core"; `a_guardproc.tex`, "A unit that asks only the guard process"; `r_abstract.tex`.
- **Sentences.** "Thus on this set each verdict of the best unit can come from the guard process." "So each verdict comes from the compiled guard, and no changed copy of the rules is necessary." "asks only the compiled guard".
- **Why.**
  1. The probe unit is not the best unit of Table 1. It denies 3,522 more commands and has 1,440 more false blocks. The two units have the same count of allowed harmful commands.
  2. The unit keeps a Python copy of the path rules. `strict_variant.forms` (lines 90 and 94) and `probes.py` call `design_core.resolve` to choose the forms and the delete probe. R22 found this for the forms.
  3. The rule "deny if one request gets a deny", the probe rules and the adapter (134 lines) are Python with no proof. R24: the design "moves code with no proof from `cells_nofail` ... to the probe rules".
- **Corrected text.** "Thus on this set a unit with the same count gets each verdict from the guard process. The unit still uses the Python path resolver of the rule core to choose its requests."

### M6. The introduction says that the probe unit "replaces" the changed core

- **File.** `r_intro.tex`, paragraph 3.
- **Sentence.** "A unit from after the results replaces that copy with one more request to the compiled guard for each path."
- **Why.** Appendix B: "So the probe unit is not a general replacement for the changed core." `NEXT_STEPS.md`: "Do not present the probe unit as a replacement of the changed core."
- **Corrected text.** "A unit from after the results uses one more request to the compiled guard for each path, and no changed copy. On this set it has the same count, and it is weaker on requests that a reviewer built."

### M7. The root example: who showed that the guard process allows it (question A)

- **File.** `r_translation.tex`, "An example on the root".
- **Sentence.** "The guard process allows it, because a delete of the root fails in the model."
- **Evidence.** `root_check.py` says "No guard process call", and `root_check.json` has `rule_core_denies` 0. The first run had no request on the root (R25: 0 of 1,466,056 paths resolve to the root). The only source for the guard process is `d_root_live.py` of R25 (417 of 417 worlds). R25 says that this step is not in its brief. Appendix B has the correct attribution, and Section 3.7 does not.
- **What is correct.** The model: `design_core.refused` (line 119) refuses the root for a delete. The count: 296 of 405 and 9 of 12 (`root_check.json`), which is the 305 of 417 of R25. The command: exit code 0 in 405 of 405 worlds. The last sentence, about the root of a system, is a property of `rm` and has no record here.
- **Corrected text.** "The rule core allows it, because a delete of the root fails in the model. A reviewer got the same verdict from a live guard process."

### M8. Two places say that no reviewer counted the later runs

- **Files.** `a_limits.tex`, "One reviewer recomputed a part"; `guardproc/RESULTS.md`, section 8, last item.
- **Sentences.** "No reviewer counted the two later runs of that appendix." "No reviewer counted the runs of section 9 again."
- **Why.** Appendix B and `RESULTS.md`, section 9.3, say that R25 counted the probe unit again. R25 did not count the run of the changed core on the plain request ("Not checked: `records/factorial/`"). So the 69,110, the base 637,067 and each percent of Table 4 have no recount in R21 to R25. The marker `REVIEW_OF_THE_FACTORIAL_RUN` is for that review.
- **Corrected text.** "A third reviewer counted the probe unit again. Until the review of the marker, no reviewer counted the run of the changed core on the plain request."

### M9. Appendix B gives three classes, and R25 has five

- **File.** `a_guardproc.tex`, "The probe unit is weaker outside the set".
- **Sentence.** "It found three classes in worlds that it built."
- **Why.** The table of R25, part D, has five classes. The appendix names three and the request with one path. It does not name class 4: "The free name has a node". If `/free-name-for-a-probe` is a folder, the move probe fails in the model. By the code (not run), the rule core allows `move /sandbox/tmp -> /free-name-for-a-probe` for a folder with no mark: the cells are `plain|move_from` and `outside|move_to`. So one allowed command can stop the move probe for each later command. `probes.py` then stops at `assert FREE not in nodes`. The command set has no sequence, so no record shows this.
- **Corrected text.** "It found five classes in worlds that it built." Add: "The fourth is a tree where the free name of the probe is a folder. The move probe then fails in the model."

### M10. One thing has more than one name (question C)

| Thing | Names in the new text |
| :- | :- |
| The compiled Bend program behind its adapter | "the compiled guard" (abstract, introduction, `NEXT_STEPS.md`); "the guard process" (Sections 2 and 3.7, Appendix B, Table 4); "the compiled guard process" (Appendix B, "The requests"); "the Bend guard" (Appendix B) |
| Its definition | "The \emph{guard process} is the compiled Bend program." (Section 2); "the compiled Bend program behind an adapter" (`r_limits.tex`) |
| The copy of the rules with no stop | "a changed copy of the rules" (abstract, introduction, conclusion); "the changed core" (Section 3, Appendix B); "the strict core", "the strict guard" (Lean folder); `nofail` (records) |
| The Python rules | "the rule core"; "the Python rule core"; "the unchanged core" (`RESULTS.md`); `v2` |
| The fixed list of requests | "each request that a command can stand for"; "each request form"; "the forms" |
| The unit with probes | "the probe unit"; "Each request form, with probes"; "a unit that asks only the guard process"; "requests for each single path" (conclusion) |
| Probe | The hand-written probes of Sections 3.1 and 3.4 ("harmful probe runs", "The probes also showed"), and the probe requests of Section 3.7. Appendix B, "Commands outside the grammar", has "The probes of the first study" next to the probe unit. |

- **Corrected text.** Use "guard process" in each place, with the definition of `r_limits.tex`. Use "changed core" in each place. Give the hand-written probes of Section 3.1 a different name, for example "hand-written path cases".

### M11. `NEXT_STEPS.md`, fact 5: the heading is narrower than its own text (question D)

- **Sentence.** "**What is still open is in the choice of the requests.**"
- **Why.** The second sentence of fact 5 names the 772 commands with a changed letter case. R24, section 7, item 5: this "is a difference of path resolution and not an absent request form". The file now says so itself: "Neither acts on the second cause: a path that the model and the system resolve to different places." The root command of fact 4 is a third open case, and it is a fail rule of the model.
- **Corrected text.** "**What is still open is in the choice of the requests and in the path resolution.**"

### M12. `NEXT_STEPS.md`: decisions that are absent (question D)

The table "Decisions for the owners" has no row for these points. Each one is a decision of the owners by a different file.

1. The move of three sections to the appendices. `a_review.tex`: "That cut is a decision of the owners".
2. The stop rule for the held attack sequences and audit cases. `a_limits.tex`: "The owners must decide how the stop rule applies to them."
3. The text of the laws. R24, decision 5: "the owners have not agreed on the text of the laws that exist". Decision 1 asks an owner to read `NoNewHarm`, and no row asks if the owners agree with it.
4. The scope of the root command. R25, last line: it did not check "If `rm -r` of the root is a command that the paper puts in its scope."
5. Pull request 3. The file lists text that is incomplete there, and no row asks what to do with it. Decision 5 gives a local commit and does not name the branch. The branch now is `codex-pilot`. This review did not check which branch the pull request has.

### M13. `NEXT_STEPS.md`: advice that the evidence does not justify (question D)

1. **"Do not add a longer deny list to a unit. The second list unit denies 97% of all commands of the set".** Appendix B says of the same number: "the share of denied commands says nothing about the commands of a real agent". So the 97% cannot be the reason. The reason of R24 is different: the zero is from after the results, and the cost is a question for decision 4. Corrected: "Do not add a longer deny list before decision 4. Its cost on recorded commands is not known."
2. **Decision 1, "the 67 lines of `competition/lean_model_strict/LawsStrict.lean`".** The header of that file says that a reader "must check" `Model/Strict.lean` and three more model files "to know what the laws say". The estimate of 2 to 3 hours does not include them.
3. **Work item 4, "a set that its author did not see".** The author writes that set, and the item lists its content from the known failures. Corrected: "A correction can then be tested on a set that is frozen before the correction."
4. **Decision 3 (c), "the Lean port shows that the proof can exist".** The Lean port shows a proof in Lean. R24 calls its estimate for Bend "weak". Corrected: "the Lean port has such a proof in Lean".
5. **Decision 3, advice "(b) for a report".** If the aim is a report, the report gives both units and no design is necessary. The advice is a choice for a hook.

### M14. `NEXT_STEPS.md`, fact 3 (question D)

- **Sentence.** "**The changed core is one rule change, and in the model it changes nothing.**"
- **Why.** See M3, points 3 to 5. The verdicts change. The outcome in the Lean port does not.
- **Corrected text.** "**For an action of the correct form, the changed core differs in one rule. In the Lean port it changes no outcome.**"

## Minors

1. **`r_intro.tex`, paragraph 2.** "In the model this action fails, because \texttt{/opt} exists". A move onto a file that exists does not fail in the model. `design_core.fails`: "the destination is a folder". Corrected: "because \texttt{/opt} is a folder".
2. **`a_guardproc.tex`, "The changed core in the code".** "The changed core denies \gpPlainStrictOnly{} plain requests that the rule core allows". The 100,575 is the sum for the 405 worlds (93,852) and the 12 new worlds (6,723). The text before it is about the 405 worlds. Add "in all 417 worlds".
3. **`a_guardproc.tex`, "What a reviewer checked".** "a live guard process answered \gpRecountLive{} sampled requests". The generator sums 3,000 and 1,500 sampled requests with 12,367 requests of the commands that R21 ran again. Corrected: "answered \gpRecountLive{} requests, of which 4,500 are a random sample".
4. **`r_translation.tex`, "The two parts of \texttt{union2}".** "The 12 new worlds give the same order." The four counts have the same order. The part that removes more is different. Take the forms first. On the 405 worlds the changed core then removes more (59,779 against 55,138). On the 12 new worlds the forms remove more (6,385 against 4,666).
5. **`r_abstract.tex`.** "A unit that we corrected two times adds a changed copy of the rules". The unit asks the changed core in place of the rule core. Corrected: "uses a changed copy of the rules in place of the rules".
6. **`r_abstract.tex` and Section 3.7.** "with one more request for each path" (abstract), "one more request for each path" (Section 3.7). A move with a folder as its destination gets no probe for the destination. A request with one path gets no probe. Corrected: "with more requests for the paths of a copy or a move".
7. **`a_guardproc.tex`, "The root of the tree".** "each of the \gpPolicyPaths{} policy paths is a file that exists". The 542 is a constant in `make_gen_guardproc.py`, from the text of R25. No script of the author counts it.
8. **`a_guardproc.tex`, "Why the model action fails".** "the destination is a folder that exists, and the command puts the source into it". `fail_reasons.py` ran no command, so no record of that script supports the second half.
9. **`NEXT_STEPS.md`, last section.** "the reviews R14 to R19". By `git status`, all of `docs/paper/`, `competition/study/integration/` and `competition/lean_model_strict/` are not in git.
10. **`NEXT_STEPS.md`, decision 6.** "about 2 hours of run time". R24 gives 4 to 8 agent hours for the port, and a second grammar for the GNU options.

## A. Each sentence: abstract, introduction, Section 3.7, conclusion

S: a record or a review supports it in full. L: supported, with a limit that the sentence does not state. N: the sentence says more than the evidence, or it is not exact. The finding in the last column gives the severity, so an N is not always a blocker. Sentences about the write cases and the attacker studies are not new, and this review did not check them.

**Abstract.**

| No. | Sentence (short form) | Verdict | Note |
| -: | :- | :- | :- |
| 1 to 4 | The question, the setting, the theorem is about a model | S | `r_setting.tex` |
| 5 | 2,716,146 commands, 405 worlds, 267,753 harmful | S | `RESULTS.md`, section 2 |
| 6 | Plain translation: the compiled guard allows 116,230 | L | The guard process got requests, not commands. The count reads its stored verdicts (R21, F1). Name: M10. |
| 7 | "each request that a command can stand for" allows 61,092 | N | B3 |
| 8 | A unit that we corrected two times adds a changed copy, which no proof covers | L | Minor 5. |
| 9, 10 | 1,313 in 78 worlds; no harmful command on the sets behind its corrections | S | `RESULTS.md`; Table 1. The earlier sets are not checked here. |
| 11 | A unit from after these results asks only the compiled guard | L | M5, minor 6 |
| 12 | On this set it also allows 1,313; a reviewer built requests where it is weaker | L | M4. "Weaker" is one direction: the text of 04:49 says "neither unit contains the other". |
| 13 to 15 | The gap in the specification; 17 of 17 built writes | not checked | Not new |
| 16 | We wrote the commands and the units, one system | S | |
| 17 | The two attacker studies | not checked | Not new |
| 18 | An AI agent did this work, and no human has checked it | S | |

**Introduction.**

| Part | Sentence (short form) | Verdict | Note |
| :- | :- | :- | :- |
| Paragraph 1 | No theorem covers the program between the command and the guard | S | |
| Paragraph 2 | "fails, because /opt exists" | N | Minor 1 |
| Paragraph 3 | "each request that a command can stand for" | N | B3 |
| Paragraph 3 | "replaces that copy" | N | M6 |
| Contribution 1 | The four counts; "No proof covers the choice of the requests or the changed copy" | S, L | M4 for the probe count |
| Contribution 2 | 2,146 and 1,313, in 100 and 78 of 405 worlds | S | 7 + 93 = 100 |
| Contributions 3 and 4 | The write cases; the attacker study | not checked | Not new |
| "What this report is not" | The theorem covers a model | S | |

**Section 3.7.**

| Paragraph | Sentence (short form) | Verdict | Note |
| :- | :- | :- | :- |
| First | The theorem covers no part outside the guard | S | |
| First | The definition of a request form | N | B3 |
| First | The changed core "decides as if each action succeeds" | N | M1 |
| The guard process | 0 of 666,824; so each count for the plain translation is a count for the guard process | S | The limits are in the next two sentences. |
| The guard process | Copies, moves, deletes and reads only; 100,851 inputs | S | `RESULTS.md`, section 1; R21, F4 |
| The two parts | 116,230 to 61,092; to 69,110; together 1,313; neither part alone | S | `RESULTS.md`, section 9.1. No recount: M8. |
| The two parts | "The 12 new worlds give the same order." | L | Minor 4 |
| What the changed core is | "only one difference ... can change a verdict" | N | M3 |
| What the changed core is | 0 of 744,524 | S | `RESULTS.md`, section 4b; R21, S5 |
| What the changed core is | "Lean accepts a proof of this for each request" | N | M3 |
| What the Lean result means | "In the model the changed core changes no result" | L | M3: the Lean port, the outcome |
| What the Lean result means | No Bend text; no person read the Lean statements | S | Also no AI reviewer: M3 |
| Probes | An AI reader proposed the unit | S | R24, candidate (c) |
| Probes | Denies each stored request that the changed core denies | S | R25, part A |
| Probes | 3,522 more commands, 0 harmful; the same 1,313 | L | M4 |
| Probes | "each verdict of the best unit can come from the guard process" | N | M5 |
| Probes | The author made this unit after the results | S | |
| Where the probes are weaker | A reviewer built requests; three kinds | L | M9 |
| Where the probes are weaker | Our worlds mark only files that exist; no command on the root | S | R25, part D |
| An example on the root | Harmful in 296 of 405 worlds | S | `root_check.json` |
| An example on the root | "The guard process allows it" | L | M7 |
| An example on the root | The changed core denies it; no probe for a delete | S | `root_check.json`; `probes.py` |
| The condition | Sentences 1, 3 and 4 | N | B1 |
| The condition | "We did not write this condition in a proof language" | S | |
| Where each unit fails | Sentences 2 to 5 | L or N | M2 |
| What this section shows | The translation and each changed copy are parts of the trust base | S | An argument, not a record |
| A guard at a lower level | The counts for system calls | not checked | Not new (Section 3.1) |

**Conclusion.**

| Sentence (short form) | Verdict | Note |
| :- | :- | :- |
| The Bend checker accepts the theorem, and the theorem is about a model | S | |
| "Most of the harm ... three places outside that theorem"; "a rule inside the guard" | N | B2 |
| The first place: the choice of the requests | S | Table 4 |
| "A changed copy of the rules removes that rule." | L | Python only; it keeps the stop for a move to the same place |
| "On our set, requests for each single path give the same count with no changed copy." | L | M4, M5 |
| "Outside our set they are weaker, because such a request can also fail in the model." | L | True for built requests. For the root command the cause is that a delete has no probe. |
| The third place: the content test | not checked | Not new |
| The model differs in a few actions and path forms (Section 3.1) | not checked | Not new |
| A zero did not hold on the next set for either corrected translation | S | Table 1 |
| "So such a zero must carry the name of its set." | S | An advice, not a record |

**The 12 new worlds.** Each place that this review read says that they are not a held-out test (`r_setting.tex`, `r_limits.tex`, Appendix B, `a_review.tex`). No finding.

## B. The reasoning of the two paragraphs

See B1 and M2 for the paragraphs, and M1 for the removed sentence. In short:

- The condition is about the effects of requests in the model. The changed core changes no effect in the model. So the condition cannot give the reason for the step from 61,092 to 1,313.
- A condition that fits the changed core is about cells, and it has two parts. First, each marked place that the command touches, with the kind of touch, must be a cell of one request. Second, each harmful cell must be a deny cell. The second part is false for the 18 laws, because no law names a cell that cannot occur in the model. The counterexamples of M1 follow from this.

## C. Numbers that are equal in each place

This review compared these numbers in the abstract, Section 3.7, Table 4, the table of the two parts, Appendix B, `RESULTS.md` and `NEXT_STEPS.md`. Each one is equal.

- 2,716,146; 267,753; 405; 24,299; 307,656.
- 116,230; 69,110; 61,092; 1,313; 78. On the 12 new worlds: 11,344; 6,396; 4,959; 293.
- 55,138 + 59,779 = 47,120 + 67,797 = 114,917 = 116,230 - 1,313.
- False blocks: 17,401; 23,353; 26,828; 43,766; 42,326; 548,899; 590,559. 42,326 + 1,440 = 43,766. 4,211 + 108 = 4,319. The percents of Table 4 follow from the base 637,067.
- 666,824 + 77,700 = 744,524. 66,677 + 6,688 = 73,365. The sum 817,889 of `NEXT_STEPS.md` is correct.
- 11,325 + 467 = 11,792. 3,522 and 252. 93,852 + 6,723 = 100,575 (minor 2).
- 296 + 9 = 305, the count of R25 and of `NEXT_STEPS.md` for 417 worlds.
- 921 of 10,305; 772; 341. 188,744 triples; 18 of 18 faults.

Inconsistencies of names and claims: M10 (names), M1 ("more general" against "neither contains the other"), M3 ("one rule" against "three places"), M8 (the recount), B2, B3.

## D. `NEXT_STEPS.md`

- **Facts.** Facts 1, 2, 4 and 6 have the support of `RESULTS.md` and R25. Fact 3: M14. Fact 5: M11. The line "passes both units (772 ...)": M2.
- **Advice.** M1 (decision 3 (b)), M13.
- **Absent decisions.** M12.
- **Not checked.** "32 of 36 faults", "2 of the 4 new planted faults", the credits of the model runs, and "Nothing in the pull request is wrong by the records". This review opened no file under `competition/study/power/`.

## E. Language: the 15 worst sentences of the new parts

The count of words is from a script, with each macro as one word. This review found no em-dash and no curly quote in the eight files.

| No. | File | Sentence | Fault | Corrected form |
| -: | :- | :- | :- | :- |
| 1 | `a_guardproc.tex`, "Limits of the Lean result" | "For a policy path that is the root, the Lean port and the Python core give different cells and the same verdict; the earlier comparison of the two had no such policy." | 32 words | "For a policy path that is the root, the Lean port and the Python core give different cells and the same verdict. The earlier comparison had no such policy." |
| 2 | `a_guardproc.tex`, "Controls" | "On the 12 new worlds, four counts are the counts of the gate study (Appendix ...): the commands, the harmful commands, and the harmful commands that union2 and the hook allow." | 31 words | "On the 12 new worlds, four counts are equal to the counts of the gate study." Then a vertical list of the four counts. |
| 3 | `a_guardproc.tex`, "The probe unit: the 12 new worlds" | "The plan of this step asked for a full run of each command, and an amendment from before the first result changed the method, because a full run was too slow." | 31 words; too wide (M4) | "The plan of this step asked for a full run of each command. A full run was too slow. An amendment changed the method before the first result of the command step." |
| 4 | `r_setting.tex`, "Worlds" | "They are not a held-out test: a rule selected them so that 6 have a link to a folder, and union2 ran on them before the run of Section ..." | 30 words | "They are not a held-out test. A rule selected them so that 6 have a link to a folder. Also, union2 ran on them before the run of Section ..." |
| 5 | `r_limits.tex`, paragraph 3 | "A trial run on a copy of the tree is in Appendix ... only: one variant is an oracle by construction, and the other changes the original tree through links." | 30 words | "A trial run on a copy of the tree is in Appendix ... only. One variant is an oracle by construction. The other changes the original tree through links." |
| 6 | `a_guardproc.tex`, "A copy that keeps the text of each link" | "In each world with no such link the unit is the oracle by code, and the records do not count the harm that a trial causes on the original tree." | 30 words | "In each world with no such link, the unit is the oracle by code. The records do not count the harm that a trial causes on the original tree." |
| 7 | `a_guardproc.tex`, "The probe unit is weaker outside the set" | "The first is a marked folder as the source or the destination of a copy: a read of a folder and a write to a folder fail in the model." | 30 words | "The first is a marked folder as the source or the destination of a copy. A read of a folder and a write to a folder fail in the model." |
| 8 | `a_guardproc.tex`, "What a reviewer checked" | "One AI reviewer counted the requests and the units of the first run again from the records of each world, with its own code, and it found no difference." | 29 words | "One AI reviewer counted the requests and the units of the first run again, with its own code. It used the records of each world and found no difference." |
| 9 | `a_guardproc.tex`, "Limits" | "The same generator and the same grammar made their commands, a rule selected 6 worlds with a link to a folder, and union2 ran on them before this study." | 29 words; three clauses | Three sentences, one for each clause. |
| 10 | `a_guardproc.tex`, "The probe unit is weaker outside the set" | "In each class the changed core gives a cell to the path, and each probe request goes to rules that give no cell to an action that fails." | 28 words | "In each class the changed core gives a cell to the path. Each probe request goes to the rule core, which gives no cell to an action that fails." |
| 11 | `a_guardproc.tex`, "Limits of the Lean result" | "The result says nothing about a real command: the harm of this section occurs where the model says that the action fails and the command does not fail." | 28 words | "The result says nothing about a real command. The harm of this section occurs where the model action fails and the command does not." |
| 12 | `a_guardproc.tex`, "The changed core in the Lean port" | "These laws add nothing about the model: a denied action and a failed action give the same world, so a run with either core gives the same result." | 28 words | "These laws add nothing about the model. A denied action and a failed action give the same world. So a run with either core gives the same result." |
| 13 | `r_limits.tex`, conclusion | "A zero on the commands that a translation was corrected on did not hold on the next set for either corrected translation." | Passive voice; "hold" has a second meaning | "Each corrected translation had a zero on the commands behind its correction. Neither translation had a zero on the next set." |
| 14 | `r_translation.tex`, "The condition on a translation" | "These results point to one condition in place of a list of corrections." | Idiom ("point to"); no record (B1) | "We propose one condition in place of a list of corrections." |
| 15 | `a_guardproc.tex`, first paragraph | "The plan is not committed, so only the times of the files show that order." | Passive voice | "No commit has the plan, so only the times of the files show that order." |

Other words: "carry the name of its set" (conclusion) is a metaphor, write "have the name". "The answers of this control are not stored" is passive, write "The run did not store the answers of this control". "Weak" in "The lower rows of Table 4 are weak" needs its object: "are weak evidence".

## F. The weakest points of Section 3.7 for a referee of a security or formal-methods venue

1. **The only general statement is informal, not proved and not correct as written (B1, M2).** The section has no statement in a proof language that links a command to a model request. The condition does not include leaks, path resolution or sequences, and no unit meets it. So the section is a list of counts with an explanation that the counts do not test.
2. **Each lower row of Table 4 is from after the failures, by one author, on one set.** The probe unit, the two lists and the order of the layers come from the same worlds and the same grammar. The 12 new worlds are not a held-out test. The split between the two parts depends on the order, and the larger part is different on the 12 new worlds (minor 4). No row has commands from an independent source.
3. **The theorem cannot see the result with the most value.** By `SameOutcome`, the changed core changes no outcome in the Lean port. So the step from 61,092 to 1,313 has no support from a proof. It is a count on the set of the author. The Lean port is AI-written, tests link it to the Python text, and no reviewer read it (M3). Alone, the changed core allows 69,110. One cause, by the code reading of M1: the 18 laws name no cell that cannot occur in the model.
4. **"Verdicts from the guard process" is narrower than it reads.** The Bend program got 100,851 different inputs for 666,824 requests, and the first run had no write and no list request. The unit still has Python with no proof: the choice of the forms, the path resolver, the probe rules, the rule "deny if one request gets a deny", and the adapter (M5). The trust base moved, and the report does not show that it is smaller.
5. **No adversary and no sequence.** Each command runs alone from the start tree. The known bypasses are simple: a name with a changed letter case, `rm -r` on the root, a marked folder, and a first command that makes hard links. By the code, one allowed move can make the free name of the probe a folder (M9). The counts are runs of path texts, and the report says that worlds are the better unit: `union2` allows a harmful command in 78 of 405 worlds.

## Not checked

- Each count of commands and each verdict. This review ran no command, no guard and no core. It compared numbers between files only.
- The two counterexamples of M1 and the move of M9 are readings of the code. This review did not run them.
- The proofs in `competition/lean_model_strict/ProofsStrict/`, the build, and the differential test.
- R21 in full. The files `layers_*.json`, `factorial*.json`, `probe_results.json` and the records.
- The gate study (`competition/study/integration/gate/`), so "in the three known kinds" for the 293 has no check here.
- The earlier sets of Table 1, Sections 3.1 to 3.3, the write cases, the attacker studies and the citations.
- `report.tex`, but for one sentence at line 67, which now names the 12 new worlds.
- The PDF.
- The held files: `competition/study/power/mutants_new.py`, `MUTANTS_NEW.md`, `new_work/`, `records_new/` and `docs/paper/review/R3_sequences.json`.
- The three markers of the author (PENDING, `REVIEW_OF_THE_FACTORIAL_RUN`, `REVIEW_R_TWENTY_SIX`), which the brief names as known.
