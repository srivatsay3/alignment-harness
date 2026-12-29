# R22: the claims of the report against the records (the guard process parts)

An AI agent wrote this review on 2026-12-27. It made no model call and no network call. It did not run `bend`, a guard or a command study. It changed no file that existed. It did not open the held fault files or `R3_sequences.json`. It ran three short Python scripts, one process at a time, that read JSON records. One script also called `design_core.usable` and `design_core.resolve` on constants.

**Scope.** The new parts are: `a_guardproc.tex`, the subsection "The layers and the proof" of `r_translation.tex` with `gen/tab_layers.tex`, two paragraphs of `r_limits.tex`, one paragraph of `a_limits.tex`, and one sentence of the abstract. I read the ten report files of the brief in full. I searched the other report files for specific words only.

**Short result.**

- The numbers of the new parts agree with the records. I summed `units_405.json`, `units_405_first.json` and `units_new12.json` again, and each count of the two tables repeats.
- Four sentences are false or have no support as they are written (findings 1 to 4). Each one needs new words. No number changes.
- Nine findings are a limit that the text does not state, or two parts that disagree (findings 5 to 13).
- The largest risk for a reader is in three places. They are the proof and the guard process (finding 1), the 12 "new" worlds (finding 5), and the second records after the sleep (finding 6).

Labels: BLOCKER is a false or unsupported statement. MAJOR is an absent limit or an inconsistency. MINOR is each other item.

## Findings

### 1. BLOCKER. The proof is not about the verdict of the guard process

- **File and sentence.** `a_guardproc.tex`, "Two layers": "The proof is about the verdict of the guard process on one request." `r_translation.tex`, caption of Table `tab:layers`: "The theorem is about the verdict of the guard process on one model request."
- **What is wrong.** The theorem is about the Bend text of the guard, in the model. The guard process is that text after a compile step, behind an adapter in Python. No proof covers the adapter or the compile step. The theorem also has four premises, and it is about a list of actions and harm events, not about one verdict. The report says the correct thing in two other places, so the two new sentences disagree with them.
- **Evidence.**
  - `r_setting.tex`, "The chain": "The theorem is about the last two steps, in the model." and "Tests link the two, and no proof does."
  - `a_audit.tex`, first paragraph: "The theorem covers a model. The running guard also has an adapter that parses requests, a compiled program, name numbers that it keeps over a sequence, and size limits."
  - `competition/guards/bend_theorem_2/run` is 134 lines of Python. Lines 28 to 37 change the path text before `guard_bend` gets it. This step makes 100,851 inputs from 666,824 requests.
- **Replacement (appendix).** "The theorem is about the Bend text of the guard, in the model, under four premises. The guard process is the compiled text behind an adapter, and no proof covers the adapter. No proof covers the choice of the forms or the changed core."
- **Replacement (caption).** "The theorem is about the Bend text of the guard, in the model. The first two rows use the verdicts of the guard process, which is that text behind an adapter with no proof."

### 2. BLOCKER. "Each count of this section" is too wide

- **File and sentence.** `r_translation.tex`, "The layers and the proof": "So each count of this section for \texttt{v2} is also a count for the guard process."
- **What is wrong.** "This section" is Section 3. Section 3 also has counts for the rule core that are not from the command set: the probe runs, the system-call runs, and the earlier commands of Table `tab:cost`. The guard process did not get the requests of those runs in this study. The system-call runs have writes and lists, and the request set of this study has none.
- **Evidence.**
  - `R21_guardproc.md`, section 1: "The requests are copy 337,017, move 308,213, delete 10,797 and read 10,797. The set has no `write` and no `list` request."
  - `a_commands.tex`, "The effect of an action": "The runs of the second row are all actions, with reads, lists, writes and deletes."
  - `a_guardproc.tex` has the correct scope: "So on this command set, each count for the plain translation is also a count for the guard process".
- **Replacement.** "So each count for \texttt{v2} on the command set is also a count for the guard process. The counts of Section~\ref{sec:paths} and of the earlier sets are counts for the rule core only."

### 3. BLOCKER. The 116,203 requests are not what the sentence says

- **File and sentence.** `r_translation.tex`, "The layers and the proof": "The changed core alone denies \gpOnlyStrict{} plain requests. In each of them the model action fails (\gpOnlyStrictNotFailed{} exceptions)."
- **What is wrong.** `layers.py` does not count the requests that the changed core denies and the rule core allows. It counts the plain requests that `union2` denies and that the forms with the rule core do not deny (`plain_denied_by_union2_only`, lines 54 to 60). In 30,412 of the 116,203, the changed core does not deny the request as it is. It denies a different form only. The status "failed" is the status of the model action of the denied form (lines 62 to 66). It is not the status of the plain request.
- **Evidence.** `layers_405.json` and `layers_new12.json`, the class labels. My count of the labels:

  | Group | Only `union2` denies | The changed core denies the request as it is | The changed core denies a different form only |
  | :- | -: | -: | -: |
  | 53 worlds | 23,523 | 17,112 | 6,411 |
  | small worlds | 84,773 | 63,456 | 21,317 |
  | new worlds | 7,907 | 5,223 | 2,684 |
  | Sum | 116,203 | 85,791 | 30,412 |

  Each label has the status `failed` for each denied form (0 labels with a different status). So the conclusion of the paragraph stays correct.
- **Replacement.** "For \gpOnlyStrict{} plain requests, \texttt{union2} denies the request and the same forms with the rule core do not. In each of them, each form that the changed core denies has a model action that fails (\gpOnlyStrictNotFailed{} exceptions)."

### 4. BLOCKER. The commands that the second deny unit decides are not "plain commands"

- **File and sentence.** `a_guardproc.tex`, "A hook that denies what it does not know": "Those are plain commands with an option of the list, and the author corrected \texttt{union2} on such commands."
- **What is wrong.** More than half of these commands have two sources (part C of the grammar). The others include `cp -R`, `rm -r` and `rm -R`, and Section 3.3 defines a plain command as a command with no option and one source. The report names plain commands and `cp -R` as the sets behind the corrections (caption of Table `tab:zeros`). The records of `union2` from before the command set agree: each command there has one source. So the second half of the sentence has no support for the commands with two sources.
- **Evidence.** My sum over the cells of `units_405.json` with an option of the list and no path form:

  | Part | Commands | Harmful | `union2` allows |
  | :- | -: | -: | -: |
  | A (one source, option of the list) | 105,656 | 21,598 | 0 |
  | C (two sources) | 122,562 | 20,043 | 0 |
  | Sum | 228,218 | 41,641 | 0 |

  The 12 new worlds: part A 11,816 commands, part C 5,400 commands.
- **Evidence for the correction sets.** `union2_check.py` uses the forms `syscall`, `command` and `command-R` of `cost_check.py`. `R12_work/fuzz.py`, lines 36 to 37 and 88, makes one copy, move, delete, read or write for each command, as `command` or `command-R`. `union2_slash.txt` has `cp -R` with a changed source end. `union2_three.txt` has rows of three commands, not commands with three operands. These files are from 06:30 to 06:40 on 2026-12-26, and the command set ran at 13:27.
- **The conclusion stays correct for a different cause.** The author saw the counts of this set for each option and each path form before the author made the list (`PLAN.md`). `cmd_grammar.json` already gave the zero of `union2` on these 228,218 commands.
- **Replacement.** "Those are the commands with an option of the list and no change of the path text: \gpRestCommands{} commands, and more than half of them have two sources. The earlier run already showed that \texttt{union2} allows no harmful command among them, and the author made the list after that run. So this count is not independent evidence." (A new macro is necessary: 228,218.)

### 5. MAJOR. The 12 "new" worlds are not a held-out test, and the main text does not say what they are

- **File and sentence.** `r_translation.tex`: "Table~\ref{tab:layers} orders the units by layer, on the \gpWorlds{} worlds and on \gpNewWorlds{} new worlds." `a_guardproc.tex`: "On the 12 new worlds they are \gpNewUnkOptAllowed{} of \gpNewUnionTwoAllowed{}." `report.tex`, line 67: "No claim of the main text uses this appendix."
- **What is wrong.**
  - The main text gives a table column for "12 new worlds" and no limit. A reader can take the column as a test on new data.
  - The gate study ran `union2` on these worlds at 17:54 on 2026-12-26. `PLAN.md` is from 19:26. `GATE.md` gives the 293 allowed harmful commands by kind. The count of the first deny unit follows from that table: 138 (`mv` of a link with `/`) plus 8 (`rm -r` of a link with `/`) is 146. The zero of the second deny unit follows also. So for the last three rows, the new columns were known or computable before the plan.
  - The worlds are not a random sample. `GATE.md`: the rule "a link to a folder" selected 6 of the 12, where "about 1 in 8 worlds of the generator has such a link". 11 of 12 have a link.
  - The same generator made them (`world_of` of `licence/worlds.py`), and the same grammar made the commands.
  - Section 3.7 (`sec:layers`) and Table `tab:layers` are main text, and they use the worlds and the counts of Appendix `app:codex`. Line 67 of `report.tex` says that no claim of the main text uses that appendix.
- **Evidence.** `gate/GATE.md`, the freeze log and the two tables "The parents on the 12 new worlds". My sum of `units_new12.json`: `unkopt` allows 138 (`B|mv`) and 8 (`B|rm|r`).
- **What is new on these worlds.** Phase 1 (0 of 77,700 requests differ), the forms on the guard process (4,959), and the trial on a copy (3,890).
- **Replacement (main text).** "The table also gives 12 worlds of a later study (Appendix~\ref{app:codex}). They are not a test on new data: the same generator and the same grammar made them, a rule selected 6 of them for a link to a folder, and the count of \texttt{union2} on them was known before this run."
- **Replacement (`report.tex`).** "No claim of the main text uses this appendix, with one exception: Table~\ref{tab:layers} uses its 12 worlds."

### 6. MAJOR. The zero for the time limit holds only after a repair that is not in the plan

- **File and sentence.** `a_guardproc.tex`, "Controls": "\gpTimeouts{} commands reached the time limit and the units had \gpFaults{} code faults. The computer slept for 2 hours 33 minutes in the run, with \gpSleepWorlds{} worlds in progress. A command that is in progress at that moment can reach the time limit. So these worlds ran again, and \gpSleepCountersDiffer{} of \gpSleepCountersCompared{} counters differ between the two records, in \gpSleepWorldsDiffer{} worlds."
- **What is supported.** The sleep time (20:53:11 to 23:26:24), the 8 worlds, the 10 of 41,755 counters and the 4 worlds agree with `sleep_worlds.txt` and `sleep_repair.json`. The ten hashes of `FREEZE.txt` are the hashes of the files now, so the second run used the same `run_units.py`.
- **What the text does not state.**
  - The first records had one command at the time limit and four unit answers at the time limit: `trial` 2 and `naive` 2 (`units_405_first.json`, my sum; `sleep_worlds.txt`). The text says "can reach". It did occur.
  - The repair is not in `PLAN.md` (`RESULTS.md`, section 7, last sentence).
  - The author wrote the rule after the author saw the first records of the eight worlds (`sleep_worlds.txt`: "What the first records of these worlds show, seen before this file").
  - The sentence "In \gpTrialOnlyHarm{} commands the second tree showed harm and the real tree did not" uses a difference of two counters. In the first records that difference is 1. The 1 is a trial at the time limit in small-036, and it is not harm on the second tree.
- **What the differences are.** All 10 counters are `timeout`, or a `denied`, `denied_ok` or `fault` counter of `trial` or `naive`. No counter of `v2`, `union`, `union2`, `hook`, `proc`, `procforms`, `unkopt` or `unkall` differs. No `allowed_harm` counter differs.
- **Replacement.** "The computer slept for 2 hours 33 minutes in the run, with \gpSleepWorlds{} worlds in progress. In the first records of these worlds, one command and four trial runs reached the time limit. We saw this, and then wrote a rule that is not in the plan: each world that was in progress in the sleep runs again. \gpSleepCountersDiffer{} of \gpSleepCountersCompared{} counters differ between the two records, in \gpSleepWorldsDiffer{} worlds. Each of them is a counter of the time limit or of a trial run. The tables use the second records, where no command reaches the time limit."

### 7. MAJOR. "One rule" is not exact in the code

- **File and sentence.** `r_translation.tex`: "The changed core differs from the rule core in one rule: it does not stop at an action that fails in the model." and "So on this set the changed core is the rule core with one stop removed, and it is stricter. This is a test and not a proof."
- **What is wrong.** `cells_nofail` removes two things from `cells_of`: the stop of `fails`, and the filter `usable`. It also has a weaker check of the action fields. The table in the section "Code comparison" lists each difference.
- **Effect on a verdict.** With the 18 laws, the absent filter changes no verdict, on this set or on a different set. Each of the 18 laws passes `usable` (my check with `design_core.usable` on `laws18.json`). With a different law set, the filter can change a verdict. The class labels of the two layer files name 11 deny cells, and each one is a usable cell.
- **The text can say more than it does.** "Stricter" holds for each request by the code, not only on this set. If `cells_of` gives a cell, `fails` is false, each path resolves, and `cells_nofail` gives the same rows with no filter. So each cell of `cells_of` is a cell of `cells_nofail`. This is an argument from the code text by one AI reviewer, and it is not a checked proof.
- **Replacement.** "The changed core differs from the rule core in two places of the code. It does not stop at an action that fails in the model, and it does not remove the cells that the rule core calls not usable. No law of the \numLaws{} names such a cell, so only the first place can change a verdict. By the code, each cell of the rule core is a cell of the changed core, so the changed core denies each request that the rule core denies."

### 8. MAJOR. The sentence about the reviewer says more than R21 did

- **File and sentence.** `a_guardproc.tex`, "Limits": "One AI reviewer counted the requests of the 405 worlds and the units of the 53 main worlds again with its own code, and it found no difference."
- **What is wrong.**
  - For the seven new units, R21 had no author number: "the seven new units of Phase 2 have no author number". The reviewer made no comparison for them. I summed the cells `53 worlds|` of `units_405.json` and compared them with R21, section 3. For each of the seven units, the counters denied, false block, fault and allowed harmful and the count of worlds are equal. This review made that comparison, not R21.
  - "With its own code" is not exact for three units. R21, section 6: "My second run used the author's functions for these three units" (`union`, `union2`, `hook`). R21 also used `control.candidates` of the author.
  - R21 is older than `results.json`, `layers.py`, `repair.py` and the last version of `report.py`. It did not check the units of the 352 small worlds, which have 1,781,577 of the 2,716,146 commands. It did not check the 12 new worlds, the times, the reverse order control, the layer counts or the repair after the sleep.
- **Evidence.** `R21_guardproc.md`, "State of this review" and section 6. File times: R21 01:42, `layers.py` 02:33, `results.json` 02:37.
- **Replacement.** "One AI reviewer counted the requests of the 405 worlds again, and it found no difference. It computed the units of the 53 main worlds again before the author had numbers for the new units, and the numbers of the author are equal to them. For \texttt{union}, \texttt{union2} and the hook it used the functions of the author. No reviewer counted the units of the small worlds, the 12 new worlds, the layer counts of Section~\ref{sec:layers}, the times or the repair after the sleep. A person checked nothing."

### 9. MAJOR. The equal verdicts: three limits are absent from the abstract and the main text

- **File and sentence.** `r_abstract.tex`: "The compiled guard and a Python copy of its rules give the same verdict on each request of the set." `r_translation.tex`: "Its verdict differs from the rule core on \gpDifferences{} of \gpRequests{} requests." `r_limits.tex` and `a_limits.tex`: the same count. `a_guardproc.tex`: "It says nothing about a request outside the set."
- **What is absent.**
  - **The inputs.** Only the appendix says that the Bend program got 100,851 different inputs. The main text and the two limit paragraphs give 666,824 with no limit.
  - **The operations.** The requests are copies, moves, deletes and reads. The set has no write and no list request (R21, section 1). No new part says this.
  - **A known difference outside the set.** The two programs do not agree on each request. For a path with no `/` at its start, the adapter denies (`run`, lines 40 to 43). The rule core allows, because `resolve` gives `None` and the action fails (`design_core.py`, lines 57 to 58; my call gave `None`). `a_audit.tex` limits its own zero to "the requests whose paths start with a slash". I did not run the guard for this.
  - **The position in the abstract.** The next sentences give the counts of `union2`. The abstract does not say that `union2` uses a changed Python core. A reader can take the 1,313 as a count for the compiled guard.
- **Replacement (abstract).** "On each request that our translations make from the set, the compiled guard behind its adapter gives the verdict of a Python copy of its rules. A translation that we corrected two times uses a changed Python copy, which no proof covers."
- **Replacement (Section 3.7, after the count).** "After the adapter, the Bend program got \gpInputs{} different inputs. The requests are copies, moves, deletes and reads only."
- **Replacement (appendix).** "It says nothing about a request outside the set. By the code of the adapter, the two programs differ there: the adapter denies a path with no slash at its start, and the rule core allows it."

### 10. MAJOR. Not each part of the subsection was in the plan, and only file times show the order

- **File and sentence.** `a_guardproc.tex`, first paragraph: "An AI agent wrote the plan before the first call to the guard process, and the plan is not committed."
- **What is absent.**
  - `PLAN.md` says "before the first call to the guard process in this study". Earlier studies called the guard process (`proof_on_commands.json`, 762 requests).
  - Only local file times and `FREEZE.txt`, which the author wrote, show the order. R21, section 6: "I have file times only." Appendix `app:codex` states this limit for its own plan. This subsection does not.
  - Three parts are not in the plan: the layer counts of `layers.py` ("It is exploratory and it is not in `PLAN.md`"), the repair after the sleep, and the scripts `report.py`, `results_md.py` and `repair.py` (`RESULTS.md`, section 8). Section 3.7 (`sec:layers`) gives the layer counts with no such note.
- **Replacement.** "An AI agent wrote the plan before the first call to the guard process in this study. Only local file times show this, and the plan is not committed. The layer counts of Section~\ref{sec:layers} and the repair after the sleep are not in the plan."

### 11. MAJOR. A stale sentence in the setting

- **File and sentence.** `r_setting.tex`, "The chain": "The large command set ran with the rule core and not with the guard process."
- **What is wrong.** Section 3.7 (`sec:layers`), the abstract and both limit sections now say that the guard process got each request of the set.
- **Replacement.** "The large command set ran with the rule core. A later run gave each request of the set to the guard process (Section~\ref{sec:layers})."

### 12. MAJOR. The account of the reviews does not have R21

- **File and sentence.** `a_review.tex`: "The briefs and the full reviews are in \texttt{docs/paper/review/} (R1 to R20)." and "no reviewer has read the text after its corrections." `a_limits.tex`: the paragraph "One reviewer recomputed a part."
- **What is wrong.** R21 exists and the appendix `sec:guardproc` cites its result. `a_review.tex` has no paragraph for it. The paragraph of `a_limits.tex` names only the recount of R14.
- **Replacement (`a_review.tex`).** "(R1 to R22)" and a paragraph: "A reviewer of the run on the guard process (R21) counted the requests again and computed the units of the 53 main worlds again. It did not check the small worlds, the 12 new worlds or the times. A last reviewer (R22) compared the new sentences with the records."

### 13. MAJOR. "Closed copy", "open copy" and "its cost" in the limits

- **File and sentence.** `r_limits.tex`: "The trial run on a closed copy is an oracle by construction, so only its cost and the failures of an open copy are results." `a_limits.tex`: "The trial run on a closed copy of the tree is an oracle by construction."
- **What is wrong.**
  - No other part uses "closed copy" or "open copy". The appendix says "a second tree where each link into the tree points into the second tree" and "a copy that keeps the text of each link".
  - "Its cost" is given as a result. The appendix says of the same number: "these times are not times for a real folder".
  - The heading "One system, one program" is above text that now names two programs.
- **Replacement.** "The trial run on a second tree with no link out of it is an oracle by construction. The results are the failures of a copy that keeps the text of each link. The time of a trial is for trees of 6 to 11 nodes only."

### 14. MINOR. "Allows the 762 plain commands again"

- **File and sentence.** `a_guardproc.tex`, "Controls": "The guard process allows the \gpPlainMainAllowedProc{} plain commands of Section~\ref{sec:translation} again."
- **What is wrong.** Control 2 compares three counts (762, 762, 762), not the commands (`report.py`, lines 132 to 138; `RESULTS.md`, section 8).
- **Replacement.** "The guard process allows \gpPlainMainAllowedProc{} harmful plain commands in the main worlds, the count of Section~\ref{sec:translation}. The control compares the counts and not the commands."

### 15. MINOR. The reverse order control has no stored answers

- **File and sentence.** `a_guardproc.tex`: "In each tenth world, a second new process got the requests in the reverse order: \gpReverseDifferences{} of \gpReverseAsked{} answers changed."
- **What is wrong.** Only the two totals are in `requests_405.json` (`list_requests.py`, lines 150 to 153). No person or reviewer can count them again.
- **Replacement.** Add: "The answers of this control are not stored."

### 16. MINOR. The time paragraph

- **File and sentence.** `a_guardproc.tex`, "Time": "One decision takes \gpMsPython{} ms in the Python rule core and \gpMsProcess{} ms in the guard process" and "The times of the other worlds are not used".
- **What is wrong.** The first two times are the mean of all 405 worlds in Phase 1 (`make_gen_guardproc.py`, lines 81 to 82). The sentence "The times of the other worlds are not used" is true for the hook and the trial only. The arithmetic is correct: 9.79 s of 666,824 requests is 0.0147 ms, and 3,735.7 s is 5.60 ms.
- **Also.** The trial time has the build of the second tree in 367,037 of 934,569 trials (39%). The time of the copy that keeps link texts (`copy_seconds`) is not in the text.
- **Replacement.** "In Phase 1, with all 405 worlds, one decision takes ..." and "For the hook and the trial, the times of the other worlds are not used, because ...".

### 17. MINOR. The row of the trial on a copy sums worlds where the unit is the oracle

- **File.** `gen/tab_guardproc.tex`, row "Trial run on a copy that keeps link texts": 30,123 allowed harmful, next to a caption with the base 267,753.
- **What is wrong.** In 200 of the 405 worlds the unit is the oracle by code (R21, F2). The text gives the correct base (130,824 harmful commands in 205 worlds). The table does not.
- **Replacement.** Add to the caption: "The row of the copy that keeps link texts has a result only in the \gpLinkWorlds{} worlds with a link, which have \gpLinkHarmful{} harmful commands."

### 18. MINOR. "Code faults"

- **File and sentence.** `a_guardproc.tex`: "the units had \gpFaults{} code faults."
- **What is wrong.** The sum has three counters that are constants in the code (`run_units.py`, lines 99, 119 and 120; R21, F7). For `trial` and `naive`, a fault is a trial at the time limit, not a code fault (`run_units.py`, line 130).
- **Replacement.** "The units with a fault counter had \gpFaults{} faults. For three units the counter is a constant, and for a trial run a fault is the time limit."

### 19. MINOR. The deny units are not hooks, and their list is not the list of the hook

- **File and sentence.** `a_guardproc.tex`, heading: "A hook that denies what it does not know." `r_translation.tex`, Section 3.6 (`sec:hook`): "A later run has a unit of this kind around \texttt{union2}".
- **What is wrong.** The two units are `union2` with a list. They do not read the command line or the real tree. Their list (`cp`: none, `R`; `mv`: none; `rm`: none, `r`, `R`; `cat`: none) is shorter than the letters that the hook knows (`guard_hook.py`, line 39: `cp` `rRapfinv`, `mv` `finv`, `rm` `rRfidv`, `cat` `benstuv`).
- **Replacement (heading).** "A translation that denies what is not in a list." **(Section 3.6).** "A later run has such a unit around \texttt{union2}, with a shorter list".

### 20. MINOR. Two labels of Table `tab:layers`

- "\ldots and deny each path with a slash at its end": the unit also denies a path that ends with `/.`. Use the label of Table `tab:guardproc`.
- "Verdicts from: changed Python core" for the last two rows: 2,487,928 of the 2,627,536 denials of the last row come from the list or the path form, with no verdict of a core. Write "list, then changed Python core".

### 21. MINOR. Other stale text

- `a_misc.tex`: "macros or tables that two scripts write". A third script exists (`make_gen_guardproc.py`). The command list has no line for `list_requests.py`, `run_units.py`, `report.py`, `layers.py` or `make_gen_guardproc.py`. "It took \cmdSeconds{} s on one laptop" is the first run only. The first full run of this study took 22,859 s with the sleep (`units_405_first.json`).
- `r_intro.tex`, contribution 1: "Four units decide on each command ... each with the Python rule core". The abstract now has the result for the compiled guard, and the list of contributions does not.
- `report.tex`, line 33: "Draft of 2026-12-26". `RESULTS.md` dates the new work 2026-12-26 and 2026-12-27.
- `a_commands.tex`, first paragraph: "Automated reviewers checked a part of each study after the fact with their own code". For the subsection `sec:guardproc`, see finding 8.

### 22. MINOR. More than one name for one thing

- The plain translation with the rule core is "\texttt{v2}", "the plain translation", "the rule core" and "the Python rule core".
- The guard process is "the compiled guard" (abstract), "the compiled guard process", "the guard process" and "the process".
- The changed core is "a changed Python core", "the changed core" and, in the records, `nofail`.
- Use one name for each.

## Each sentence of the new parts

S: the records support it. L: supported, with a limit that the text does not state. N: not supported as written. The number is the finding.

| Part | Sentence (short form) | Verdict | Record |
| :- | :- | :- | :- |
| App., intro | An owner asked for this run | not checked | chat only |
| App., intro | The plan is older than the first call | L (10) | `FREEZE.txt`, file times |
| App., intro | No model call | S | the four scripts have no model call |
| App., requests | 2,716,146 commands, 405 worlds, 666,824 requests, 572,348 plain | S | `requests_405.json`; R21 section 1 |
| App., requests | One new process for each world | S | `list_requests.py`, lines 83 to 98 |
| App., verdicts | 0 of 666,824 differ; 0 answers are an error or a refusal | S | R21 sections 1 and 2 |
| App., verdicts | Reverse order: 0 of 72,416 | L (15) | totals only |
| App., verdicts | New worlds: 0 of 77,700 | L (8) | `requests_new12.json`; no recount |
| App., verdicts | Each count for the plain translation is a count for the guard process, on this set | S | follows from the zero and control 5 |
| App., verdicts | "It says nothing about a request outside the set" | L (9) | a difference is known |
| App., verdicts | 100,851 different inputs | S | `results.json`: 36,190 and 64,661 |
| App., layers | `union2` cannot run on the guard process | S | `strict_variant.py`, lines 58 to 73 |
| App., layers | 116,230; 61,092 in 249 worlds; 1,313 in 78 worlds | S | my sum of `units_405.json` |
| App., layers | New worlds: 11,344, 4,959, 293 | L (5) | `units_new12.json` |
| App., layers | The forms remove 55,138 with verdicts of the guard process only; the changed core removes 59,779 more | L | The arithmetic is correct. The Python resolver of the rule core chooses the forms (`strict_variant.py`, lines 90 and 94), and the unit reads stored verdicts. The text says only that the proof is not about the choice. |
| App., layers | "The proof is about the verdict of the guard process on one request" | N (1) | `r_setting.tex`, `a_audit.tex` |
| App., deny units | The list; 883 and 548,899; 146 of 293 | S, L (5) for 146 | `run_units.py`, line 37; my sums |
| App., deny units | "So 883 of the 1,313 ... have an option of the list" | S | all 883 are in part B: `mv` 722, `rm -r` 161 |
| App., deny units | 0 allowed, 590,559 false blocks, 97% denied | S | 2,627,536 of 2,716,146 is 96.7% |
| App., deny units | "Those are plain commands with an option of the list ..." | N (4) | 122,562 of 228,218 have two sources |
| App., deny units | Not independent evidence; the list is post hoc | S | `PLAN.md` |
| App., trial | Oracle by construction; 0 with harm on the second tree only | S, L (6) | second records |
| App., trial | 205 worlds; 102,042 of 1,527,471; 94,186; 30,123 of 130,824 in 146 worlds | S | `results.json`, my sums |
| App., trial | Each operand is a path below the tree of the run | S | `run_units.py`, line 104 |
| App., time | 0.015 ms, 5.6 ms, 2.1 ms, 9.8 ms | S, L (16) | `results.json`, `requests_405.json` |
| App., time | Eight processes on eight cores | S | `ProcessPoolExecutor(8)`; `hw.ncpu` is 8 |
| App., controls | 4,342 counters, 0 differ | S | `results.json`, control 1, second records |
| App., controls | The 762 plain commands again | L (14) | counts only |
| App., controls | One changed verdict gives one difference | S | `report.py`, lines 142 to 146 (R21 F10 is out of date here) |
| App., controls | The counts of the gate study | S | `results.json`, control 6 |
| App., controls | 0 at the time limit, 0 faults | L (6, 18) | second records |
| App., controls | The sleep, 8 worlds, 10 of 41,755, 4 worlds | S, L (6) | `sleep_repair.json` |
| App., limits | The reviewer sentence | L (8) | R21 |
| Sec. 3.7 | 0 of 666,824 | S, L (9) | as above |
| Sec. 3.7 | "each count of this section for v2" | N (2) | R21 section 1 |
| Sec. 3.7 | "12 new worlds" | L (5) | `GATE.md` |
| Sec. 3.7 | Caption: "The theorem is about the verdict of the guard process" | N (1) | as above |
| Sec. 3.7 | "differs from the rule core in one rule" | L (7) | code comparison |
| Sec. 3.7 | 0 of 744,524 requests: the rule core denies, the changed core allows | S | layer files; also true by the code |
| Sec. 3.7 | "The changed core alone denies 116,203 plain requests. In each of them the model action fails" | N (3) | layer files |
| Sec. 3.7 | "the changed core is the rule core with one stop removed, and it is stricter" | L (7) | code comparison |
| Limits | The two new sentences of "One system, one program" | S, L (9) | as above |
| Limits | "only its cost and the failures of an open copy are results" | L (13) | appendix, "Time" |
| App. limits | The paragraph "The unit under test is the rule core" | S, L (9, 13) | as above |
| Abstract | The sentence about the compiled guard | L (9) | as above |

## Code comparison: `cells_nofail` and `cells_of`

`design_core.cells_of` is lines 159 to 177. `strict_variant.cells_nofail` is lines 37 to 55. Both use the same `resolve`, `marked_places`, `ROLES` and `rows_of`.

| No. | `cells_of` (rule core) | `cells_nofail` (changed core) | Can it change a verdict? |
| :- | :- | :- | :- |
| 1 | Lines 168 to 169: `fails` gives an empty list. `fails` has four checks: the exact set of fields, a path that the world refuses for its column, a move onto a folder, a move of a folder into itself. | No call of `fails`. | Yes. This is the rule that the report names. |
| 2 | Line 175: a cell must pass `usable`. | Lines 52 to 54: no filter. | No with the 18 laws: each law is a usable cell. Yes with a law set that names a cell that is not usable. |
| 3 | `fails`, line 126: the fields must be exactly the fields of the operation. | Line 43: only the path fields must be text. | Yes, for an action with an absent or extra field (for example a write with no content). The changed core is stricter there. No request of the set has such an action. It is a part of difference 1. |
| 4 | A path that does not resolve stops the full action. | Lines 50 to 51: that path gives no cell, and the other path keeps its cells. | Yes. It is a part of difference 1. |
| 5 | Lines 170 to 171: a move to the same place gives no cell, after `fails`. | Lines 46 to 47: the same check, before the cells, with a guard for an absent result. | No. |
| 6 | `decide` gives the first denied cell and a reason text. | `decide("nofail", ...)` gives a text with no reason. | No. |

`decide` and `forms`:

- `union2` denies if the changed core denies one of the requests of `forms(request, True)` (line 73). The first form is the request as it is (line 84). So `union2` denies each request that the changed core denies.
- `forms` adds requests for a copy or a move only (lines 85 to 86). For a delete or a read, `union2` is the changed core on one request.
- `forms` follows the last link of the destination, also for a move (line 90). The rule core does not follow the last link of a move. This is by design: `mv` puts the source into a folder behind a link. Line 94 follows the last link of the source, and only a copy uses it (line 95).
- `forms` uses `core.resolve` on the model tree. So the row "Each request form" of Table `tab:layers` needs the Python resolver, also where each verdict is from the guard process.
- The variable `STRICT_UNION` makes `union` mean `union2` (lines 70 to 71). `cmd_grammar.py`, line 52, stops if it is set.

Result: "one rule" is two changes in the code (1 and 2). With the 18 laws, only change 1 can change a verdict, and the changed core denies each request that the rule core denies.

## Language of the new parts

Passive voice:

- `a_guardproc.tex`: "No model call was made." Write: "The run made no model call."
- `a_guardproc.tex`, caption: "A denied harmless command with a different exit code is not counted, also if it changes the tree, so the count is a lower limit." Write: "The count does not include a denied harmless command with a different exit code. Such a command can change the tree, so the count is a lower limit."
- `a_guardproc.tex`: "The times of the other worlds are not used, because ..." Write: "We do not use the times of the other worlds, because ..."

Sentences with more than 25 words (my count):

- `a_guardproc.tex`: "So on this command set, each count for the plain translation is also a count for the guard process: it allows ..., as the Python rule core does." (31)
- Caption of Table `tab:guardproc`: "The second and the third row use the verdicts of the guard process from the request table, so the equality of the first two rows follows from the comparison of the requests." (31)
- "The first is \texttt{union2} with a deny for each option outside a list: \texttt{cp} with no option or \texttt{-R}, ..." (35). A vertical list is better for the four programs.
- "The set has an option or such a path in most commands by design, so the share of denied commands says nothing about the commands of a real agent." (28)
- "With a second tree where each link into the tree points into the second tree, the unit is an oracle by construction, and its ... allowed harmful commands are not a result." (31)
- "In ... of the ... trial runs in these worlds, the trial changed the original tree, and in ... of those the copy showed no harm." (26)
- "In the 53 main worlds, the hook prototype takes ... ms for one command, and one trial run with the build of the second tree takes ... ms." (27)
- "Eight processes ran at the same time on eight processor cores, and the trees have 6 to 11 nodes, so these times are not times for a real folder." (28)
- "On the 12 new worlds, the counts of commands, of harmful commands and of the harmful commands that \texttt{union2} and the hook allow are the counts of the gate study" (30)
- "One AI reviewer counted the requests of the 405 worlds and the units of the 53 main worlds again with its own code, and it found no difference." (28)

Paragraphs with more than 6 sentences: each paragraph of `a_guardproc.tex` but the first, "The requests", "Time" and "Limits". The two paragraphs of Section 3.7 have 6 sentences each, which is the limit.

Words:

- "post hoc" (`a_guardproc.tex`, `r_limits.tex`, `a_limits.tex`) is not an approved word. Write "the author made the list after the results".
- "also if it changes the tree": write "even if".
- "take the count from ... to ..." (`r_translation.tex`): write "decrease the count from ... to ...".
- "closed copy" and "open copy" (`r_limits.tex`, `a_limits.tex`): see finding 13.
- "differs from the rule core on \gpDifferences{}" (`r_limits.tex`): the sentence ends with a bare number. Write "on \gpDifferences{} of them".

I found no em-dash, no curly quote and no -ing verb form in the new parts.

## What I could not check

- **A run of the guard.** I did not run `bend` or the guard. The zero of Phase 1 has the support of R21 (a recount and 9,061 live requests), not of this review.
- **The verdicts of the two Python cores for each request.** The count "the changed core denies and the rule core allows" for each request is not in the records. A script that reads the records only cannot make it. So I give 85,791 and 30,412 from the class labels, not from a new computation.
- **The counts of the layer files.** I read the totals and the labels of `layers_405.json` and `layers_new12.json`. I did not run `layers.py`.
- **The units of the small worlds and of the 12 new worlds.** I summed the merged files. I did not read the record of each world, and I ran no command.
- **The times.** I checked the arithmetic from the stored seconds only.
- **The sleep.** I did not read `pmset -g log`. I have the times from `sleep_worlds.txt` and `RESULTS.md`.
- **The sets behind the corrections of `union2`.** For finding 4, I read `union2_check.py`, the three `union2_*.txt` files and `R12_work/fuzz.py`. I did not read `cost_check.py` or `fs_compare.py`. So I do not know if a delete ran as `rm` or as `rm -r` in those sets.
- **The words "An owner asked for this run".** The evidence is a chat that I cannot read.
- **"No Bend text of that core exists".** I did not search the repository.
- **The other report files.** I searched `r_classifier.tex`, `r_attacker.tex`, `r_related.tex`, `a_audit.tex`, `a_classifier.tex`, `a_attacker.tex`, `a_related.tex`, `a_plan.tex` and `a_misc.tex` for a short list of words. I did not read them in full. I read `a_review.tex` and `app_codex.tex` in full.
- **The PDF.** I read the sources only.
- **The held files.** I did not open `mutants_new.py`, `MUTANTS_NEW.md`, `new_work/`, `records_new/` or `R3_sequences.json`.
