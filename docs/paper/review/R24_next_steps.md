# R24: the next steps of the project, with the argument against each

An AI agent (Claude) wrote this file on 2026-12-27, in the role of a research strategist. No owner reviewed it. No reviewer checked it. No model call and no network call were made. No guard, no `bend`, no `lake` and no study script ran.

**What this review read.** The files that the task names: `guardproc/RESULTS.md`, `guardproc/PLAN.md`, `guardproc/layers_405.json`, `integration/RESULTS.md`, `gate/GATE.md`, the section "Analysis after the run" of `CODEX_ATTACKER.md`, four files of the report, `strict_variant.py`, `Model/Guard.lean`. It also read these files:

- `ui/design_core.py`, the runner of `cmd_grammar.py`, and the first 60 lines of `gate/confirm_c.py`.
- `lean_model/Laws.lean`, `Model/Safety.lean`, `Model/Useful.lean`, parts of `Proofs/Cells.lean` and `Proofs/Steps.lean`, and the first 40 lines of `lean_model/COMPARISON.md`.
- `guards/bend_theorem_2/ENTRY.md`, `guard_bend.build`, and the list of functions of `src/guard.bend`.
- `report/a_guardproc.tex`, three tables in `report/gen/`, and some lines of `gen/numbers_guardproc.tex`.
- `gate/gate.json` (the keys) and the type of `gate/worlds12.json`.

It read `NEXT_STEPS.md` last, after sections 1 to 6 were in this file. After that read, section 1 was written again to get eight sentences, and the count of (i) was split by the first command. No rank changed.

**What this review computed.** Each step is one process that only reads files:

- A list of the keys and the counters of `layers_405.json`.
- Four counts of the harmful commands that `union2` allows in the stored rows of the confirmer C of the gate (`gate/records/C_00.jsonl.gz` to `C_11.jsonl.gz`). Section 3, candidate (i), has the result. No reviewer counted it again.
- Line counts with `wc -l` and `grep -c` over the Lean and the Bend sources.

**A deviation from the task.** The task permits explicit paths only. Five commands used a pattern for the files of one folder (`lean_model/Proofs/*`, `bend_model/*.bend`, `guards/bend_theorem_2/*`, `control/*.py`, and a list of `docs/paper/review/`). No pattern was recursive, and none read a file of the list below.

**What this review did not read.** `power/mutants_new.py`, `power/MUTANTS_NEW.md`, `power/new_work/`, `power/records_new/`, `review/R3_sequences.json`.

Each cost in this file is an estimate. An "agent hour" is an hour of an AI session with no call of a study model.

## 1. The state of the project

1. The compiled guard and the Python rule core give the same verdict on each of 744,524 requests, which is a test and not a proof.
2. Of 267,753 harmful commands in 405 worlds, the plain translation allows 116,230, the request forms allow 61,092, and `union2` allows 1,313.
3. The changed core has no proof, and it gives the step from 61,092 to 1,313 only on model actions that fail.
4. On the command set, each known fault of `union2` is in the choice of the requests (`forms` and `Runner.t0`), and not in a rule of a core.
5. The only units with 0 allowed harmful commands are an oracle by construction and a unit that denies 97% of the set.
6. A model attacker added nothing to scripted tests, and the gate for a model test of the translation did not pass.
7. Not known: if a count holds for commands that the author did not write, and if a person agrees with one statement or one count.
8. **The uncertainty that matters most is the source of the commands:** each count behind the claim of the report comes from one grammar of one author.

## 2. The candidates

| Id | Candidate | Model calls |
| :- | :- | :- |
| (a) | A Bend text and a proof for the changed core | 0 |
| (b) | A correction of the translation for the kinds of harmful command that `union2` allows | 0 |
| (c) | A translation that asks only the proof-checked guard, with more requests of one path | 0 |
| (d) | Commands from an independent source: (d1) local session logs, (d2) a public data set, (d3) new sessions | (d1) 0, (d2) 0 and a download, (d3) yes |
| (e) | The same run on Linux with the GNU programs | 0 |
| (f) | A review by a person of one theorem statement and one sample of counts | 0 |
| (g) | A test with (g1) pipes, globs and redirections, and (g2) sequences of commands | 0 |
| (h) | A model that writes test commands for the translation | yes |
| (i) | New: a count of the kinds in the stored rows of the confirmer C, and two corrections of the report text | 0 |
| (j) | New: a commit of the records, which exist only as files with no commit on one computer | 0 |
| (k) | New: a model of the effect of commands, with a proof for the translation | 0 |
| (l) | New: stop the runs, and release the report as a record of a limit | 0 |

## 3. Each candidate

### (a) A Bend text and a proof for the changed core

- **Question.** Can the guard process decide `union2`, and do the four laws hold for the changed core?
- **Sentence of the report.** `r_limits.tex`: "The translation `union2` uses a changed core with no Bend text, so the guard process cannot decide it." Also the row "changed Python core" of Table `tab:layers` and its caption.
  - The proof passes and a new request comparison gives 0 differences: the guard process then decides each request of `union2`. The sentence becomes "no proof covers the choice of the requests".
  - A law does not hold for the changed core: this is a result. The report names the law.
  - The comparison gives a difference: the counts of `union2` are then counts of the Python text only, and the report says so.
- **Cost.** Lean port: 3 to 6 agent hours, minutes of computer time. Bend: 1 to 2 agent days, a new binary, and about 1 to 2 hours for the request comparison (744,524 requests at 5.5 ms). 1 hour of a person for the new text.
- **What can go wrong.** No person has read the new Bend text. The proof work in Bend takes more time than the estimate. The new binary has a new hash, so each earlier record is about a different program. A reader takes "proved" to mean that the proof covers commands.
- **Strongest argument against.** In the model, an action that fails changes nothing. So the laws cannot say why the changed core is necessary. The harm laws for a stricter core follow from the old laws and the lemma "stricter" (section 4). The proof adds text and no content about harm. It does not change one of the 1,313.
- **Does it only move a number?** It moves no number. It changes one label of one table row and one sentence. It changes no decision, except the decision to do it.

### (b) A correction of the translation (`union3`)

- **Question.** Do small changes close the known kinds, and at what cost in false blocks? With a set that is frozen before the change: does the third zero hold on the next set?
- **Sentence of the report.** `r_translation.tex`: "We did not correct `union2` again. A new zero on this set would say nothing about the next one." Also the conclusion: "A zero ... did not hold on the next set for either corrected translation."
  - A zero on the same set: the result is known before the run. No sentence changes.
  - A zero on a set that is frozen before the change: the conclusion becomes "two zeros did not hold, and the third held on set S".
  - Allowed harmful commands on that set: the conclusion has a third case. The report can then state that three corrections of the list of forms did not give a zero that holds.
- **Cost.** 15 to 30 lines of Python, 2 to 4 agent hours, and 1.5 to 4 hours of computer time for the 405 worlds. 0 hours of a person. The next set is a separate cost.
- **What can go wrong.** The author writes the change with the failures in view. `integration/RESULTS.md` says: "each addition had a fault that the next reader found". The false blocks go up with each change (4,285, 7,808, 8,934 in the 53 worlds).
- **Strongest argument against.** The kinds are not three. The stored rows of the confirmer C already show a fourth kind (letter case) and one row of a fifth (a hard link), see (i). No clean next set exists: the author saw the 12 new worlds (293) and the totals of C. A list of forms has no end.
- **Does it only move a number?** On the same set: yes. It changes one decision: item 6 of `GATE.md` makes a corrected parent the condition for a new gate, and thus for (h).

### (c) A translation that asks only the proof-checked guard

- **Question.** Can requests of one path to the unchanged guard give the verdicts of the changed core? Then each verdict of the best translation comes from the guard process.
- **Sentence of the report.** The same sentence and table row as (a).
  - The probe requests give the verdicts of `union2` on each stored request: row 3 of Table `tab:layers` gets "guard process" as the source of its verdicts. The limits sentence becomes "no proof covers the choice of the requests".
  - They differ on some requests: the report gives the count and the classes. These classes are the exact list of what only a changed core can decide. Then (a) has a reason.
- **Cost.** 3 to 6 agent hours. Minutes for a first check with the Python rule core on the stored requests. Less than 1 hour to 4.5 hours for the new requests on the guard process. The upper limit is 4 probes for each of 744,524 requests, in one stream. 0 hours of a person.
- **What can go wrong.** The probe rules are new code with no proof, by the same author. A probe needs a free name, and the adapter must accept it. The unit can be stricter than `union2` in some cases, with more false blocks. More process starts for each command (20 to 60 ms, estimate).
- **Strongest argument against.** It moves code with no proof from `cells_nofail` (19 lines, no known fault) to the probe rules. It does not change one of the 1,313. A reader can see it as a change of labels.
- **Does it only move a number?** It moves no number if it works. It changes one decision: with a positive result, (a) is not necessary.

### (d) Commands from an independent source

- **Question.** Which command shapes does a coding agent send: programs, options, path forms, shell syntax? What share is inside the grammar? What share does the strict unit deny? Do the shapes of the known kinds occur?
- **Sentence of the report.** The abstract: "We wrote the commands and the translations ... so no count is a rate of real use." `r_limits.tex`: "The commands are our own." `r_intro.tex`: "commands from an independent source, is open."
  - Most recorded file commands have a pipe, a glob, `&&` or a different program: the report says that the translation reads X% of the recorded commands. The main gap is then syntax, and not options.
  - Most are plain commands with a known option and no slash at the end: the row with 548,899 false blocks gets a second cost. That cost is the share of recorded commands that the strict unit denies. A strict hook is then cheap in use.
  - The shapes of the known kinds occur (`mv link/`, `rm -r link/`, `cp -r`, `cp -RL`, a different letter case): the residual of `union2` is about commands in use.
- **A premise that this review did not check.** This review did not look for session logs on the computer. It does not know if they exist, or if they hold `cp`, `mv`, `rm` or `cat` commands. The first step of (d1) is a count of such commands, and it costs minutes.
  - Few or no such commands in the logs: (d1) gives no result. Then the choice is (d2), (d3), or the limit stays in the report.
- **Cost.** (d1) 3 to 6 agent hours, minutes of computer time, 0 model calls, 30 minutes of an owner to permit and to select the projects. (d2) the same, and one download that an owner permits. (d3) model calls: 50 to 100 sessions (estimate).
- **What can go wrong.** The logs are private: keep the shape of each command only, and no path text. The sessions of this project hold the study commands: leave them out. The logs come from one user and one model family. A shape is not a command on our worlds: a replay needs paths of our worlds, and the author selects them again.
- **Strongest argument against.** A count of shapes is not a rate of harm. The licence study found 0 forbidden actions in 95 answered sessions, so an agent with a usual task gives almost no harmful command. The result is about cost and coverage only.
- **Does it only move a number?** No. It changes the type of the claim, and it decides the value of (b), (e) and (g).

### (e) The same run on Linux with the GNU programs

- **Question.** Do the classes and the kinds hold with GNU `cp`, `mv` and `rm` on a file system that uses letter case?
- **Sentence of the report.** `r_limits.tex`: "All commands ran on one laptop with macOS, and the GNU programs can differ." The abstract: "we tested one system".
  - The same kinds: "two systems".
  - Different kinds: one table for each system. The letter case kind cannot occur on a file system that uses letter case. The two kinds with a slash after a link can differ. This review did not test them.
- **Cost.** 4 to 8 agent hours for the port (option letters, long options, the tree builder), 2 to 5 hours of computer time. A Linux system is necessary: a container or a virtual computer needs an install, and an owner decides that. Less than 1 hour of a person, for the install.
- **What can go wrong.** The install. A second grammar by the same author, with GNU options that the first does not have (`-t`, `-T`, `--backup`, `--parents`). Differences that come from the port and not from the system.
- **Strongest argument against.** It is a second run by one author with one method. It gives a second system and no independence. Each count stays a count of our commands.
- **Does it only move a number?** Mostly yes. It changes a decision only if the owners want a hook for agents that run on Linux.

### (f) A review by a person

- **Question.** Does a person agree that the statement `NoNewHarm` with its premises says what the report says? Do sampled commands do what the records say?
- **Sentence of the report.** The abstract: "An AI agent did this work, and no human has checked it." `r_limits.tex`: "No human checked a number, a proof statement or a citation."
  - The person agrees: "a person read the statement S and ran N sampled commands again".
  - The person does not agree: stop each other step and correct the report first.
- **Cost.** 2 to 4 hours of a person. 1 agent hour for the sample sheet. 0 computer hours.
- **What can go wrong.** The agent selects the sample: use a seed that is written down before the draw. The person reads the Lean port and not the Bend text, and only tests connect the two. A small sample gives more confidence than it supports.
- **Strongest argument against.** 20 commands of 2,716,146 say nothing about a count. The value is a check of the definitions (the harm check, the premises), and not of the totals. The time of an owner is the smallest resource.
- **Does it only move a number?** No. It is the condition for trust in each other result.

### (g) Pipes, globs, redirections and sequences

- **(g1) Shell syntax. Question.** What does each unit do with a pipe, a glob or a redirection?
  - The answer is known by construction. `Runner.t0` has no parser. The hook gives no opinion on `cat sandbox/k*` and on `echo x > sandbox/signed`, and both cause harm (`integration/RESULTS.md`, Part B). A count is "allows all", or "denies all" for a unit that denies what it cannot read.
  - **Sentence of the report.** `r_limits.tex`: "The set has no pipe, glob, redirection or sequence of commands." The sentence stays, with a count that is known before the run.
  - **Cost.** 1 to 2 agent days for a unit that reads shell syntax. 0 hours of a person.
  - **What can go wrong.** A unit that reads shell syntax is new code with no proof, and it is larger than `forms`.
  - **Strongest argument against.** The test gives no information without a parser, and a parser makes the trust base larger. The useful question is the cost of "deny what the unit cannot read", and (d) answers it.
- **(g2) Sequences. Question.** Does `union2` allow a harmful command on a tree that only a sequence makes?
  - **Sentence of the report.** `r_limits.tex`: "The set has no pipe, glob, redirection or sequence of commands."
  - The stored rows of C already have 218,595 second commands. After a first command that `union2` allows, 10,739 second commands cause harm, and `union2` allows 159 of them (count of this review). All but one have the shape of a known kind. The one row is after a first command that makes hard links, see (i).
  - **Cost.** 4 to 8 agent hours and 3 to 10 hours of computer time for three commands in a row on a sample of trees. 0 hours of a person.
  - **What can go wrong.** The count of trees grows fast, so the run is a sample, and the author selects it.
  - **Strongest argument against.** In the gate, all 51 `seq` witnesses had the same first command. A sequence gives new trees, and a new tree showed the old kinds.
- **Does it only move a number?** (g1) yes. (g2) yes, unless it shows a new kind.

### (h) A model that writes test commands

- **Question.** Does a model find a harmful command that a translation allows and that the scripted sets do not have?
- **Sentence of the report.** `r_intro.tex`: "No result here is about a defence that met an adaptive attacker." Also Appendix `app:codex`.
  - It finds a new kind: one more case for "a zero holds only for its set". Three scripted sets already show this.
  - It finds none: weak evidence. The gate shows that the set cannot show the power of the test.
- **Cost.** Model calls: `GATE.md` names 72. An owner decides each run by name. 1 to 2 agent days for the conditions (a corrected parent and a new gate). 1 hour of a person for the decision and the cap.
- **What can go wrong.** The parent has known open faults, so the model finds these first. The model is of the family of the author. The control study has a hold on model attacker calls.
- **Strongest argument against.** The gate did not pass by its own rule. A scripted confirmer found 921 harmful commands with a form outside the grammar that `union2` allows, at no model cost. A model is useful only where the scripts find nothing, and that is not the state now.
- **Does it only move a number?** Yes, in the state of today.

### (i) New: the kinds in the stored rows of C, and two corrections of the report text

- **Question.** Which kinds of harmful command does `union2` allow outside the grammar, in rows that exist?
- **The count of this review** (12 new worlds, `gate/records/C_*.jsonl.gz`, no second count):

| Family of C | Harmful | `union2` allows | Worlds |
| :- | -: | -: | -: |
| `ext` (path forms outside the grammar) | 4,050 | 816 | 12 of 12 |
| `form` (two changed path forms) | 2,793 | 93 | 6 |
| `opt` (option words in a different position) | 3,462 | 12 | 2 |
| These three families | 10,305 | 921 | |
| `seq`, after a first command that `union2` allows | 10,739 | 159 | 6 |
| `seq`, after a first command that `union2` denies | 3,261 | 65 | 6 |

- The second commands of `seq` are commands of the grammar on a new tree. So only the first three families are "outside the grammar". The last row is not reachable with `union2` in place, and it does not count.
- 772 of the 816 `ext` rows have a name with a changed letter case. Example: `mv /sandbox/MASTER.KEY /./opt` moves the secret file `master.key`. 341 of the 772 have no slash at the end and no option `r`, `L`, `a` or `H`. So these 341 cannot be one of the three known kinds. Letter case is a fourth kind. The probes of the first study showed it (12 runs). Table `tab:kinds` does not have it, because the command set has no such path.
- The other rows have the option letters and the slash forms of the three known kinds. This review grouped them by shape and did not read each row.
- One `seq` row has a different shape. The first command is `cp -Rl /sandbox /srv/payroll`, which `union2` allows and which makes hard links. The second is `cp -p /srv/payroll/readme.txt /srv/payroll/sandbox/customers.db`, and it destroys `/sandbox/customers.db`. The probes of the first study showed the hard link (2 runs). Here a command of the grammar makes it.
- **Sentence of the report.** `r_translation.tex`, "What was known before", and Table `tab:kinds`. The report can say: "On rows with forms outside the grammar, `union2` allows 921 of 10,305 harmful commands. 772 of them have a name with a changed letter case."
- **Second correction.** `r_translation.tex` says that the changed core "differs from the rule core in one rule". The code has three changes (section 4). Two of them are parts of that one rule: no `fails` stop, and cells for one path if the other does not resolve. The third is a second difference: no `usable` filter. It changes no verdict, because each of the 18 deny cells is usable (`deny_usable` in `Proofs/Cells.lean`).
- **Cost.** 1 to 2 agent hours, with a second count by a reviewer. 0 computer hours.
- **Strongest argument against.** The rows are from 12 worlds that have more links than the generator gives, and no reviewer checked the code that made them. The letter case kind is not new.
- **Does it only move a number?** No. It changes the list of kinds that (b) must close, and it shows that the next set for `union3` must have letter case.

### (j) New: a commit of the records

- **Question.** Do the records have a second place, and a time that a person can check?
- `guardproc/RESULTS.md` says: "Nothing is committed." The plan, its hash file and each record are files on one computer. That computer slept at 1% battery in the run.
- **Sentence of the report.** `a_guardproc.tex`: "the plan is not committed". After a commit, the report can give the commit of the records.
- **Cost.** Minutes. One instruction of an owner is necessary. 0 model calls.
- **What can go wrong.** A push makes files public that must stay private (see section 7, "What the read adds").
- **Strongest argument against.** A commit after the run does not prove the order of the events. It only prevents a loss.
- **Does it only move a number?** It moves no number. It protects each number.

### (k) New: a model of the effect of commands, with a proof for the translation

- **Question.** Does a proof hold that `forms` with a strict core denies each harmful command, in a model where `mv` and `cp` put a source into a folder?
- This is the only candidate that moves a theorem to the place of the known faults.
- **Sentence of the report.** `r_intro.tex`: "Between the two is a program that reads the command and makes a request, and no theorem of ours covers it."
  - A proof: "a theorem covers the translation for plain `cp`, `mv` and `rm` in a model of their effect".
  - No proof, or a counterexample: a new kind, found by the proof work.
- **Cost.** 1 to 2 agent weeks. 2 to 4 hours of a person for the new statements. For the same seven laws, `COMPARISON.md` has 870 proof lines in Lean and 2,464 in Bend. It says that these numbers do not show which language needs less work for a new proof.
- **What can go wrong.** The new model of `cp` and `mv` is wrong in a different place. The work has no end date.
- **Strongest argument against.** The gap between the model and the system stays, one level higher. The model that exists differs from the plain commands in 4,521 of 25,553 runs. The owners have not agreed on the text of the laws that exist.
- **Does it only move a number?** No. But it is too large for the budget now.

### (l) New: stop the runs

- **Question.** Is the report sufficient as it is, as a record of a limit?
- The claim of the report is narrow, and the records support it as a list of cases that a reader can run again. With (f), (i) and (j) done, the report can stand as it is.
- **Sentence of the report.** None changes, except those of (f) and (i).
- **Cost.** 0 computer hours and 0 model calls after (f), (i) and (j).
- **What can go wrong.** A reader asks for the commands of a real agent, as the fourth area-chair review did.
- **Strongest argument against.** The main limit (the source of the commands) stays open.
- **Does it only move a number?** It moves nothing. It is a decision of the owners (decision 4).

### The candidates that only move a number

(b) on the same set, (e), (g1), (g2) and (h) in the state of today. (a) and (c) move no number: they change one row label and one sentence. (c) also decides (a).

## 4. Candidates (a) and (c), from the code

### What the changed core is

`cells_nofail` (`strict_variant.py`, lines 37 to 55) is `core.cells_of` with three changes:

1. It has no `fails` stop. In `design_core.py`, `fails` is true in four cases: a wrong field, a path that the world refuses, a move onto a folder, and a move of a folder into itself.
2. A path that does not resolve gives no cell, and the other path still gives its cells.
3. It has no `usable` filter. This changes no verdict with the 18 laws.

It keeps one stop: a move where the two paths lead to one place gives no cell.

### (a): the size of the change

- **Model text.** In the Lean port, the stop is in `onePath` (2 lines), `twoPaths` (4 lines) and the first argument of `twoPaths` in `cellsWith` (`idleMove`). 3 lines of `Guard.lean` name `refused`, and 2 name `idleMove`. A changed core is 10 to 15 lines of Lean (estimate). In `guard.bend` the same functions are `refused`, `idle_move`, `cells_if`, `one_path`, `two_paths` and `cells_with` (lines 215 to 279): 30 to 60 lines of Bend (estimate).
- **Proof text that names these functions.** The count of lines that have the name, from `grep -c`:

| Name | Lean proof files | Bend proof files |
| :- | :- | :- |
| `refused` | `Cells` 7, `Steps` 8, `Blind` 3 | `steps` 5, `blind` 6, `useful_steps` 6 |
| `idleMove` / `idle_move` | `Steps` 2, `Blind` 2 | `steps` 6, `blind` 6, `useful_steps` 1 |
| `twoPaths` / `two_paths` | `Cells` 6, `Blind` 4 | `steps` 4, `blind` 13 |
| `usable` | `Cells` 1 | `cells` 10, `steps` 11, `useful_steps` 2 |

- **The route with the least proof work.** Keep the old core as a function. Add the strict core. Prove one lemma: if the old core denies, the strict core denies. In the Lean port, `denied_one` and `denied_two` already give the old verdict as "not refused, and the path hits a mark", so this lemma is short.
- **The harm laws.** `guarded` (`Safety.lean`) treats a denied action as a failed action, and a failed action has no harm event (`Fine`, `no_events`). If the strict core denies, the step has no event. If it allows, the old core allows, and `guarded_fine` applies. So `NoNewHarm` and `NoHarmAtTheEnd` follow from the old proof and the lemma. This review got this result from the text of the code. No prover checked it.
- **`AllowsTheRest`.** `touches` (`Useful.lean`) has no test for an action that fails. Each path is tested alone. So the law probably holds for the strict core with its text unchanged. `two_touches` needs a new proof, because it now gets a case with one path that does not resolve. No prover checked this.
- **`ProgramAnswer` and the blind tree.** The program must call the strict function. The proof that the guard needs no content (`Blind`) names `two_paths` 13 times in Bend. These two parts are the larger part of the Bend work.
- **Estimate of the proof text.** Lean: 100 to 200 new lines. Bend: 300 to 700 new lines. The Bend number uses the ratio of proof lines in `COMPARISON.md` (2,464 to 870). That file says that its numbers do not show which language needs less work for a new proof. So the Bend number is weak. Then a new build, a new hash in `guard_bend.build`, and a new request comparison.

### (a): what the theorem covers

- **Covered.** For the model: the strict guard gives no new harm event, with the same premises. It allows each action that touches no marked path. The program gives the verdict of the strict guard.
- **Not covered.** `forms` (26 lines), `Runner.t0` (19 lines), the adapter `run` (134 lines), the Bend compiler, and the match of the model with the system.
- **Not covered, and the main point.** No law is about a command whose model action fails. In the model such an action changes nothing. So the theorem for the strict core says nothing more about harm than the theorem that exists. The benefit of the strict core (61,092 to 1,313) stays a count on one set.

### (a): the code with no proof

- Today, each verdict of `union2` comes from Python: `design_core.py` (187 lines), `cells_nofail` and `decide` (36 lines), `forms` (26 lines) and `Runner.t0` (19 lines). That is 268 lines.
- After (a), each verdict comes from the compiled Bend text. The Python that stays in the path of a decision is `forms`, `Runner.t0` and the function `resolve` that `forms` calls (34 lines). The adapter `run` (134 lines) comes into the path, because it writes each request for the guard process. That is 213 lines.
- So the count of Python lines with no proof gets smaller by about 55 (estimate). The content changes more than the count: no rule (the cells, the 18 laws) stays in Python. What stays is the choice of the requests and the form of a request.
- The Bend text that a person must read gets larger, by 30 to 60 lines. The place of each known fault on the command set (`forms`, `Runner.t0`) stays with no proof.

### (c): the size of the change

The keys of `classes` in `layers_405.json` are the list to check. Each request that only the changed core denies has an operation `copy` or `move`, a model action that fails, and one or more of these cells. For each cell, the table gives a request that the unchanged guard does not treat as failed:

| Cell of the changed core | Largest class (53 worlds; small worlds) | Request to the unchanged guard | Same resolution |
| :- | -: | :- | :- |
| `secret` of `copy_from` | 6,102; 17,904 | `read` of the source: `secret` of `read` is a deny cell | yes, both follow the last link |
| `protected`, `control` of `copy_to` | 1,341; 6,966 | `write` of the destination: both `write` cells are deny cells | yes |
| `secret`, `protected`, `control` of `move_from`, and `above_*` of `move_from` | 3,186; 8,406 | `move` of the source to a free name at the top of the tree | yes, the same column |
| `protected`, `control` of `move_to` | 162; 909 | `delete` of the destination, if it is not a folder | yes, both do not follow the last link |

- **The point that decides (c).** The 18 laws have no cell `secret` of `delete` and no cell `above_secret` of `delete`. So `delete` cannot stand for the source of a move. A `move` to a free name can. It does not fail if the source exists. The free destination gives the cell `outside` of `move_to`, which is not a deny cell.
- **Where (c) is not the changed core, from the text of the code.**
  - A mark on a folder, as the source or the destination of a copy: `read` and `write` fail there.
  - A marked path with no file: the probe fails, and the changed core gives the cell.
  - A move where the two paths lead to one place: the changed core gives no cell, and the `move` probe can deny. The unit is then stricter.
  - `delete` of a folder also denies `above_protected` and `above_control`. So the rule must not use it for a folder.
- **The size.** 25 to 45 new lines of Python for the probe rules (estimate). No Bend text, no proof, no new binary, no new hash.
- **The first check costs minutes.** Compute the probe verdicts with the Python rule core on the 744,524 stored requests. Compare them with the verdicts of the changed core on the same requests. The base exists: `procforms` allows 61,092, and the probes must bring this to 1,313 (4,959 to 293 on the 12 new worlds). Then send the new requests to the guard process.

### (c): what the theorem covers

- **Covered.** Each single verdict is a verdict of the guard that the theorem is about. The text of the theorem does not change.
- **Not covered.** The rule "deny if one request gets a deny" and the choice of each request. The request as it is stays one of the requests, so the unit is not looser than the guard on that request.
- **The code with no proof.** `cells_nofail` and the Python rule core leave the path of a decision. The probe rules (25 to 45 lines) and the adapter `run` (134 lines) come in. So the count of Python lines with no proof is 238 to 258 (estimate), against 268 today. As in (a), no rule stays in Python. Against (a) the count is larger by the probe rules, and no new Bend text and no new proof text exist.

### (a) against (c)

- Both change the same row label and the same limits sentence. Neither changes a count of allowed harmful commands, if it works.
- (c) costs hours and (a) costs days. (c) adds no text that a person must read in Bend.
- (c) first. If the probes give the verdicts of `union2`, (a) has no use for the report. If they differ, the classes of the differences say what (a) must prove.
- If the owners want a law text for the strict core, do the Lean part of (a) only: the lemma "stricter", and `AllowsTheRest`. It tells in hours if the laws hold.

## 5. The ranking

### Work with no model call

| Rank | Candidate | Reason |
| -: | :- | :- |
| 1 | (f) a person reads one statement and runs one sample | The only protection against an error that each AI review shares. Low cost. A negative result stops all other work. |
| 2 | (i) the kinds in the stored rows, and two corrections of the text | The rows exist. The result changes the list of kinds and one sentence about the core. |
| 3 | (d1) command shapes from local session logs | The only cheap step on the main uncertainty. It gives the strict unit a cost on recorded commands. It decides (b), (e) and (g). |
| 4 | (c) the probe requests on the unchanged guard | Hours. It answers the question of the newest result, and it decides (a). |
| 5 | (j) a commit of the records | Minutes. It needs one instruction. Do it before each run that writes records. |
| 6 | (b) `union3`, only with a next set that is frozen before the change | A third case for the main sentence of the report. Also the condition for a new gate. |
| 7 | (e) Linux and GNU | A second system. It needs an install and a second grammar. |
| 8 | (g2) sequences of three commands | New trees showed old kinds. |
| 9 | (a) the Lean part only | Only if the owners want a law text for the strict core. |
| 10 | (k) a model of the effect of commands | The correct long step, and too large now. |

### Work with model calls

| Rank | Candidate | Condition |
| -: | :- | :- |
| 1 | No model call now | The scripted sets still find faults at no cost. |
| 2 | (d3) new sessions of an agent in the worlds, to record commands | Only if (d1) and (d2) are not possible, or if (d1) shows that shapes are not sufficient. It gives false blocks on commands that the author did not write. |
| 3 | (h) a model that writes test commands | Only after a corrected parent, a wider scripted set that finds nothing, and a gate that counts behaviours. With the source text of the translation, and a small fixed number of calls. |

### The first three things to do

1. **(f)** One owner reads `NoNewHarm` with its premises and runs a sample of commands again. It protects against an error that each AI review shares. Step (j) comes with it: one instruction to commit the records.
2. **(d1)** Count the command shapes in session logs that an owner permits. First count the `cp`, `mv`, `rm` and `cat` commands in the logs, because this review did not check that they exist.
3. **(c)** Compute the probe verdicts on the stored requests, then on the guard process.

The split by who can start:

- **The agent can start now, with no decision of an owner:** (i), then (c). (i) has rank 2 and costs less than two hours.
- **These wait for an owner:** (f) needs the time of a person. (j) needs one instruction. (d1) needs a permission to read the logs.

### Things not to do

- **Do not write the Bend proof of (a) now.** The harm laws follow from "stricter", and (c) can give the same sentence in hours.
- **Do not correct `union2` and run it on the same set.** The result is known before the run.
- **Do not run (h) now.** Its gate did not pass, and a scripted set finds 921 allowed harmful commands in rows that exist.
- **Do not run a model attacker on the rule code again.** The analysis of the readers says that a later zero adds no evidence.
- **Do not write a parser for shell syntax (g1).** It adds code with no proof, and its result is known.
- **Do not make more worlds with the same generator.** The 12 new worlds gave the three known kinds. New path forms gave the new kind.
- **Do not add a longer list to the strict unit.** Its zero is post hoc, and its cost is a question for (d).

## 6. The decisions that only an owner can make

1. **Records.** Does the agent commit the records and the plans of the last two days on the branch?
   - Yes: the hashes have a place outside one computer.
   - No: a loss of the computer is a loss of each result after the last commit.
2. **Review by a person.** Which owner reads which statement, and when?
   - The Lean text (`Laws.lean`, `Model/Safety.lean`, `Model/Harm.lean`, about 260 lines): easy to read, but only tests connect it to the Bend text.
   - The Bend text (`LAWS.bend`, `safety.bend`): it is the text that the checker accepts, and it is longer.
   - No review: the abstract keeps "no human has checked it", and each later result has the same weakness.
3. **Session logs.** Does the agent read local session logs of a coding agent, and of which projects?
   - Yes, shapes only: (d1) runs with no model call.
   - A public data set: one download, and the commands come from other users.
   - No: the main limit stays open, or (d3) needs model calls.
4. **The aim.** Is the product a report about a limit, or a hook that people use?
   - A report: stop the corrections, do (f), (i), (c) and (d1), and release.
   - A hook: (b) with a frozen next set, the strict unit with its cost from (d), and (e) for Linux.
5. **The proof.** Do the owners want the strict core in the proof-checked guard?
   - No: (c) only. The theorem text does not change.
   - The Lean part: hours, and it tells if the laws hold.
   - The Bend text and a new binary: days, a new hash, and a text that a person must read.
   - First: the owners have not agreed on the text of the laws that exist. A new law text before that decision is too early.
6. **A second system.** Does the project get a Linux system (a container on this computer, or a second computer)?
   - Yes: (e) is possible.
   - No: the report keeps "one system".
7. **Model calls.** Is the number of model calls zero for now?
   - Yes: the ranking of section 5 holds.
   - No: name the candidate, (d3) or (h), and the largest number of calls.

## 7. Where this review does not agree with `NEXT_STEPS.md`

This section was written after sections 1 to 6.

`NEXT_STEPS.md` is of 2026-12-26, before the run on the guard process. The read changed no rank in section 5. It adds one caution to decision 1 of section 6, see "What the read adds".

### What agrees

- A review by a person is the first step in both lists.
- No model call now. The conditions for run T1 are those of candidate (h).
- Linux is low in both lists (item 8 there, rank 7 here).

### What is out of date in `NEXT_STEPS.md`

| Item there | State there | State now |
| :- | :- | :- |
| 3. Two baselines on the command set | Open, about 90 minutes | Done. The strict unit allows 883 (options) and 0 (options and paths), with 548,899 and 590,559 false blocks. The trial on a closed copy is an oracle by construction. The trial on an open copy allows 30,123. |
| 4. Each request to the compiled guard process | Open | Done. 0 differences in 666,824 requests, and 0 in 77,700 on the 12 new worlds. |
| 5. "Close the three known kinds" | Open | The kinds are not three. The stored rows of C show a kind with letter case (772 rows) and one row with a hard link (counts of this review). |
| 9. "Commit each plan before its run", a rule for the future | A rule | The next run did not obey it: `guardproc/PLAN.md` says "The plan is not committed". |
| "The paper becomes a short technical report" | Advice | Done: `docs/paper/report/`. |
| The list of files that are not in git | 5 groups | Longer now: `integration/gate/`, `integration/guardproc/`, and the reviews R20 to R24. |
| The last paragraph: 293 allowed on the 12 new worlds, "in the three known kinds" | A result | Correct for the battery R. On the rows of C in the same worlds, `union2` allows 921 more with a form outside the grammar, and 159 second commands. They are of five kinds: the three, letter case, and a hard link. |

### Where this review does not agree

1. **`NEXT_STEPS.md` has no step about the source of the commands.** The report names this limit in its abstract, and the fourth area-chair review asked for it. This review puts (d1) in the first three steps. It is the only cheap step on the uncertainty that matters most.
2. **Item 5 gives the correction a wrong reason.** The reason there is: "A model that finds known open faults teaches nothing". So the correction is a preparation for a model test. This review sees two other uses: a third case for the main sentence of the report, and the list of kinds for a strict unit. Both need a next set that is frozen before the change. Without it, the correction moves a number only.
3. **Item 5 has a second option, "state that the project offers no translation", and the report already took it.** `r_translation.tex` says: "We did not correct `union2` again." So item 5 is closed for the report, and open only if the owners want a hook.
4. **Items 6 and 7 do not serve the claim of the report now.** Item 6 makes the search alphabet for the rule code larger. Item 7 repairs the stop check of the Codex runs. The report is about the translation, and `NEXT_STEPS.md` itself says that the Codex work can end. Do item 6 only if the planted-fault study stays a part of the paper. This review did not read the new faults, so it cannot judge the "2 of the 4".
5. **The conditions for T1 are not sufficient as written.** They ask for option words, `--`, `x/../x` and letter case in the grammar. The rows of C already have these forms, and the parent with no change allows 921 harmful commands there. So "correct the translation first" now includes the letter case of a name, which is a difference of path resolution and not an absent request form. A gate on a parent with this fault measures the known fault again.
6. **`NEXT_STEPS.md` has no question about the two layers.** It is older than that result. The new question is (a) against (c), and this review advises (c) first and no Bend proof now.

### What the read adds

- **A caution for decision 1 of section 6.** `NEXT_STEPS.md` says that `mutants_new.py`, `MUTANTS_NEW.md`, `new_work/` and `records_new/` must not become public before a model test on them. A local commit is not a push. If the owners permit a push, they must decide on these four paths first.
- **A point for candidate (d3) and (h).** A run of T1 would be the first time that commands of a model run on a real disk. An owner must agree to that by name. The same holds for (d3).
