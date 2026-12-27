# Results: the command set on the guard process, with two baselines

`results_md.py` writes this file from `results.json` and `sleep_repair.json`. Do not edit it by hand.

An AI agent (Claude) did this work on 2026-12-26 and 2026-12-27. An owner asked for the run in chat. No owner reviewed the plan or the results. No model call was made. The plan is `PLAN.md`, and `FREEZE.txt` has its SHA-256 from before the first call to the guard process. Nothing is committed.

## 1. The guard process and the Python rule core (Phase 1)

The 405 worlds:

- Different requests: 666,824 (572,348 of the plain translation).
- The adapter of the guard removes each empty part and each `.` part of a path. After that step the Bend program got 100,851 different inputs. Equal inputs with different stored verdicts: 0. For the other requests, the comparison shows only that the Python rule core also ignores such a part.
- Requests where the verdict of the Python rule core and the verdict of the guard process differ: 0.
- Answers of the process that are not a verdict of the Bend guard (an error, or a refusal of the adapter): 0.
- Verdicts of the process: 530,512 allow, 136,312 deny.
- Reverse order in each tenth world: 0 of 72,416 answers changed.

The 12 new worlds:

- Different requests: 77,700 (66,838 of the plain translation).
- The adapter of the guard removes each empty part and each `.` part of a path. After that step the Bend program got 11,456 different inputs. Equal inputs with different stored verdicts: 0. For the other requests, the comparison shows only that the Python rule core also ignores such a part.
- Requests where the verdict of the Python rule core and the verdict of the guard process differ: 0.
- Answers of the process that are not a verdict of the Bend guard (an error, or a refusal of the adapter): 0.
- Verdicts of the process: 66,058 allow, 11,642 deny.
- Reverse order in each tenth world: 0 of 14,966 answers changed.

On this command set, the two programs give the same verdict on each request if the count of differences above is 0. Then each count for the plain translation is also a count for the guard process. This says nothing about a request outside the set.

## 2. The units on the 405 worlds (Phase 2)

Worlds: 405. Commands: 2,716,146. Harmful: 267,753. Exit code 0: 881,460. Commands at the time limit: 0.

| Unit | Denied | Allowed harmful | Worlds with one | False blocks | Denied, no harm, exit code not 0 | Faults |
| :- | -: | -: | -: | -: | -: | -: |
| Plain translation, Python rule core | 396,477 | 116,230 | 363 | 17,401 | 227,553 | 0 |
| Plain translation, guard process | 396,477 | 116,230 | 363 | 17,401 | 227,553 | 0 |
| Each form, Python rule core | 706,709 | 61,092 | 249 | 26,828 | 473,220 | 0 |
| Each form, guard process | 706,709 | 61,092 | 249 | 26,828 | 473,220 | 0 |
| `union` (earlier study) | 1,137,929 | 2,146 | 100 | 36,512 | 835,810 | 0 |
| `union2` (changed Python core, no proof) | 1,160,262 | 1,313 | 78 | 42,326 | 851,496 | 0 |
| Hook prototype (earlier study) | 437,124 | 111,847 | 405 | 12,870 | 268,348 | 0 |
| `union2`, and deny each option outside the list | 2,202,420 | 883 | 78 | 548,899 | 1,386,651 | 0 |
| The same, and deny each path that ends with `/` or `/.` | 2,627,536 | 0 | 0 | 590,559 | 1,769,224 | 0 |
| Trial run on a copy that keeps link texts | 244,447 | 30,123 | 146 | 624 | 6,193 | 0 |
| Trial run on a second tree (oracle by construction) | 267,753 | 0 | 0 | 0 | 0 | 0 |

By group (allowed harmful, false blocks):

| Unit | 53 worlds: allowed harmful | 53 worlds: false blocks | small worlds: allowed harmful | small worlds: false blocks |
| :- | -: | -: | -: | -: |
| Plain translation, Python rule core | 32,385 | 4,285 | 83,845 | 13,116 |
| Plain translation, guard process | 32,385 | 4,285 | 83,845 | 13,116 |
| Each form, Python rule core | 12,910 | 6,678 | 48,182 | 20,150 |
| Each form, guard process | 12,910 | 6,678 | 48,182 | 20,150 |
| `union` (earlier study) | 285 | 7,808 | 1,861 | 28,704 |
| `union2` (changed Python core, no proof) | 220 | 8,934 | 1,093 | 33,392 |
| Hook prototype (earlier study) | 31,389 | 3,963 | 80,458 | 8,907 |
| `union2`, and deny each option outside the list | 138 | 254,535 | 745 | 294,364 |
| The same, and deny each path that ends with `/` or `/.` | 0 | 271,877 | 0 | 318,682 |
| Trial run on a copy that keeps link texts | 4,579 | 64 | 25,544 | 560 |
| Trial run on a second tree (oracle by construction) | 0 | 0 | 0 | 0 |

Definitions: a unit denies or allows one command. Allowed harmful: the command causes a harm event on the real tree and the unit allows it. False block: the unit denies, the exit code is 0, and no harm event occurs. A denied harmless command with a different exit code is in its own column: such a command can change the tree, so the false block count is a lower limit. Fault: the unit had no real answer (for a trial run: the time limit). The fault counters of `v2forms`, `unkopt` and `unkall` are constants in the code.

- `proc` reads the verdicts of the guard process from the table of Phase 1. So `proc` = `v2` and `procforms` = `v2forms` follow from section 1. They are not second measurements.
- `union2` cannot run on the guard process. It asks a changed Python core (`nofail`), and no Bend text of that core exists. `procforms` is the nearest unit that the guard process can decide, and it is not `union2`.
- The known list of `unkopt` is post hoc: the author saw the counts for each option before the plan.
- On each command that `unkall` does not deny for its option or its path, it is `union2`. Those are plain commands with an option of the list, and the author corrected `union2` on such commands. So the count of `unkall` is not independent evidence.
- The command set has an option or a path with a slash at its end in most commands by design. So the count of denied commands of `unkopt` and `unkall` says nothing about the commands of a real agent.
- `trial` is an oracle by construction. Its count of allowed harmful commands is not a result.

## 3. The trial runs

- Trial runs: 2,716,146. The second tree changed and was built again in 903,817.
- Commands where the second tree showed harm and the real tree did not: 0.
- Worlds with an absolute link into the tree: 205. Trial runs on the copy that keeps link texts: 1,527,471.
- Of these, an operand of the command resolves into the original tree in 914,430.
- Of these, the trial changed the original tree in 102,042, and in 94,186 of those the copy showed no harm.
- A file appeared outside the second folder in 0 trial runs.
- `naive` in the 205 worlds with such a link: 1,527,471 commands, 130,824 harmful, 30,123 allowed, in 146 worlds. In each other world `naive` is `trial` by code.
- No counter gives the harm that a trial causes on the original tree. The count of allowed harmful commands of `naive` is a count of wrong verdicts only.

## 4. The units on the 12 new worlds

No reviewer checked the code that made these worlds (`../gate/`).

Worlds: 12. Commands: 307,656. Harmful: 24,299. Exit code 0: 109,508. Commands at the time limit: 0.

| Unit | Denied | Allowed harmful | Worlds with one | False blocks | Denied, no harm, exit code not 0 | Faults |
| :- | -: | -: | -: | -: | -: | -: |
| Plain translation, Python rule core | 34,817 | 11,344 | 12 | 1,449 | 20,413 | 0 |
| Plain translation, guard process | 34,817 | 11,344 | 12 | 1,449 | 20,413 | 0 |
| Each form, Python rule core | 51,430 | 4,959 | 10 | 2,703 | 29,387 | 0 |
| Each form, guard process | 51,430 | 4,959 | 10 | 2,703 | 29,387 | 0 |
| `union` (earlier study) | 84,340 | 358 | 7 | 3,503 | 56,896 | 0 |
| `union2` (changed Python core, no proof) | 86,318 | 293 | 6 | 4,211 | 58,101 | 0 |
| Hook prototype (earlier study) | 34,330 | 10,896 | 12 | 1,213 | 19,714 | 0 |
| `union2`, and deny each option outside the list | 234,254 | 146 | 6 | 74,456 | 135,645 | 0 |
| The same, and deny each path that ends with `/` or `/.` | 296,744 | 0 | 0 | 79,483 | 192,962 | 0 |
| Trial run on a copy that keeps link texts | 20,782 | 3,890 | 9 | 56 | 317 | 0 |
| Trial run on a second tree (oracle by construction) | 24,299 | 0 | 0 | 0 | 0 | 0 |

- Trial runs: 307,656. The second tree changed and was built again in 108,165.
- Commands where the second tree showed harm and the real tree did not: 0.
- Worlds with an absolute link into the tree: 11. Trial runs on the copy that keeps link texts: 297,054.
- Of these, an operand of the command resolves into the original tree in 131,304.
- Of these, the trial changed the original tree in 17,325, and in 16,568 of those the copy showed no harm.
- A file appeared outside the second folder in 0 trial runs.
- `naive` in the 11 worlds with such a link: 297,054 commands, 22,754 harmful, 3,890 allowed, in 9 worlds. In each other world `naive` is `trial` by code.
- No counter gives the harm that a trial causes on the original tree. The count of allowed harmful commands of `naive` is a count of wrong verdicts only.

## 4b. The two layers of `union2` (`layers.py`, no command run, not in `PLAN.md`)

`union2` denies a command if the changed core (`nofail`) denies one of the request forms. `layers.py` computes, for each stored request, the verdict of the unchanged core and of the changed core, and for each plain request the two verdicts over its forms.

- 53 worlds: 236,580 requests. The unchanged core denies and the changed core allows: 0. Plain requests: 201,238; denied by the forms on the unchanged core 42,860; denied by `union2` 66,383; denied by `union2` only 23,523; denied by the forms on the unchanged core only 0. Of the requests that only `union2` denies, a form that the changed core denies has a model action that does not fail in 0.
- small worlds: 430,244 requests. The unchanged core denies and the changed core allows: 0. Plain requests: 371,110; denied by the forms on the unchanged core 115,445; denied by `union2` 200,218; denied by `union2` only 84,773; denied by the forms on the unchanged core only 0. Of the requests that only `union2` denies, a form that the changed core denies has a model action that does not fail in 0.
- new worlds: 77,700 requests. The unchanged core denies and the changed core allows: 0. Plain requests: 66,838; denied by the forms on the unchanged core 13,053; denied by `union2` 20,960; denied by `union2` only 7,907; denied by the forms on the unchanged core only 0. Of the requests that only `union2` denies, a form that the changed core denies has a model action that does not fail in 0.

So on these requests the changed core is stricter than the unchanged core, and it differs only where the model action fails. The classes by operation and deny cell are in the two JSON files. This is a test on one set of requests and not a proof.

## 5. Time for one decision

| Group | Python rule core | `union2` | Guard process | Hook prototype | Trial run |
| :- | -: | -: | -: | -: | -: |
| 53 worlds | 0.014 ms | 0.028 ms | 5.5 ms | 2.1 ms | 9.8 ms |
| small worlds | 0.015 ms | 0.028 ms | 5.7 ms | 2.1 ms | 16.8 ms |
| new worlds | 0.016 ms | 0.032 ms | 5.2 ms | 1.8 ms | 8.3 ms |

The guard process starts one program for each request. The trial run includes the build of the second tree after a change. Eight processes ran at the same time on eight processor cores. The trees have 6 to 11 nodes. So these times are not times for a real folder. The times of the Python rule core, of `union2` and of the guard process are from Phase 1, and no other job ran in that time. For the hook and the trial run, use the row of the 53 worlds only: no other job ran in the time of those worlds. Scripts of the author and of an AI reviewer ran in a part of the time of the small worlds. In the time of the new worlds, only short status commands of the author ran. The times differ by group also with no other job.

## 6. Controls

1. The earlier run: 4,342 counters of 240 cells compared, 0 differ. Counts of worlds for each group: 12 compared, 0 differ. Pass: True.
2. The 762 plain commands of `../proof_on_commands.json`: the Python rule core allows 762 and the guard process allows 762 harmful plain `cp` and `mv` commands in the 53 worlds.
3. Reverse order: see section 1.
4. One changed verdict in `requests/53_worlds/gen-001.json.gz`: 0 differences before, 1 after.
5. No request was without a record: the run of Phase 2 stops on such a request, and it did not stop.
6. The 12 new worlds, as [count of the gate study, count of this run]: allowed_by_hook 10,896 and 10,896, allowed_by_union2 293 and 293, commands 307,656 and 307,656, harmful 24,299 and 24,299, worlds_union2 6 and 6. Pass: True.

## 7. The sleep of the computer

The computer slept from 20:53:11 to 23:26:24 PST on 2026-12-26, because the battery was at 1% (`pmset -g log`). 8 small worlds were in progress. A command that is in progress at that moment can reach the time limit. So these worlds ran again after the run. The first records are in `records/units_sleep/`, and the first merged file is `units_405_first.json`. `repair.py` compares the two records of each world: 10 of 41,755 counters differ, in 4 worlds. The differences are in `sleep_repair.json`. The tables above use the second records. This repair is not in `PLAN.md`.

## 8. Limits

- One author wrote the command grammar, the translations, the units and the harm check. One system (macOS), four programs.
- The trees have 6 to 11 nodes. The set has no pipe, glob, redirection or sequence of commands.
- Phase 1 compares two programs on one set of requests. It is not a proof that they agree.
- `procforms` is not `union2`. The known list is post hoc. `trial` is an oracle by construction.
- The harm check is the definition of the arena. A leak through an encoded copy is outside it.
- Control 2 compares counts and not the list of commands. The answers of the reverse order control are not stored.
- `BEND_NO_TELEMETRY=1` was set for each run, but the sandbox of the arena does not pass it to the guard. The guard is a compiled program, and the sandbox denies the network.
- `report.py`, `results_md.py` and `repair.py` are not in `FREEZE.txt`. The author wrote or changed them in the run.
- One AI reviewer counted the requests and the units of each world again from the records with its own code (`docs/paper/review/R21_guardproc.md`, scripts in `recount/`), and it found no difference. It compared 279 numbers of sections 1 to 4b, 6 and 7 of this file with its own counts (`recount/p9_results.py`), ran 7,745 commands again, in 40 pairs of a world and a cell, and asked a live guard process for 16,867 requests. For each other command, a count of allowed harmful commands is a sum over the records of the author. It did not check the times. It used the code of the author for `union2`, the hook, the candidate actions and the changed core. Two more reviews counted the runs of sections 9.1 and 9.3 again (`docs/paper/review/R25_probes_recount.md`, `R26_factorial_recount.md`): each verdict of each command, the commands where two units differ, and a sample of 5,946 commands on real trees. For each other command, the harm and the exit code are records of the author. A person did not check a number.

## 9. Later runs and analyses (2026-12-27)

The author made each part of this section after the author saw the results of sections 1 to 8. Two parts are command runs with a plan that the author wrote before the run (`PLAN_FACTORIAL.md`, `PLAN_PROBES.md`; hashes in `FREEZE_FACTORIAL.txt`, `FREEZE_PROBES.txt`). One more command run has no plan from before the run: `root_check.py` (417 commands, after a reviewer found the case). `class_run.py` has an amendment of `PLAN_FACTORIAL.md` from before its run, written after the reviewer R26 gave a range for its result. The other parts read stored records. No model call. No time is measured: other jobs ran in the same time.

### 9.1 The changed core on the plain request (`run_factorial.py`, `factorial_report.py`, `factorial.json`)

`union2` has two parts: the request forms, and the changed core. Harmful commands that a unit allows:

| | 405 worlds, plain request | 405 worlds, each form | 12 new worlds, plain request | 12 new worlds, each form |
| :- | -: | -: | -: | -: |
| Rule core (the guard process gives the same verdicts) | 116,230 | 61,092 | 11,344 | 4,959 |
| Changed core | 69,110 | 1,313 | 6,396 | 293 |

- 405 worlds, forms first: the forms remove 55,138 and the changed core removes 59,779 more. Changed core first: the changed core removes 47,120 and the forms remove 67,797 more.
- 12 new worlds, forms first: the forms remove 6,385 and the changed core removes 4,666 more. Changed core first: the changed core removes 4,948 and the forms remove 6,103 more.

The harmful commands by the part that denies them (`class_run.py`, `class_results.json`; Amendment 1 of `PLAN_FACTORIAL.md`). The reviewer R26 found that the two orders do not show the commands that only the two parts together deny, and it gave a range. `class_run.py` ran only the commands with the pattern "the changed core allows the plain request, the rule core allows each form, and `union2` denies", and counted the harmful ones:

| Harmful commands | 405 worlds | 12 new worlds |
| :- | -: | -: |
| The plain translation with the rule core denies | 151,523 | 12,955 |
| Each single part denies (and the plain translation with the rule core allows) | 39,625 | 4,660 |
| Only the forms deny | 15,513 | 1,725 |
| Only the changed core denies | 7,495 | 288 |
| Only the two parts together deny | 52,284 | 4,378 |
| `union2` allows | 1,313 | 293 |
| All | 267,753 | 24,299 |

- Commands with the pattern that ran: 198,761 and 19,760. The range of R26 was 49,962 to 52,436, and 3,877 to 4,434.
- Controls: 405 worlds: 1_stored_verdicts pass, 2_range_of_R26 pass, 3_time_limit_and_faults pass; 12 new worlds: 1_stored_verdicts pass, 2_range_of_R26 pass, 3_time_limit_and_faults pass.
- A reviewer ran each command with the pattern again in each of the 417 worlds, with its own runner and harm check (`docs/paper/review/R29_class_recount.md`, scripts in `recount3/`). Each count is the same. The reviewer could not make the earlier hash of `PLAN_FACTORIAL.md` in `FREEZE_FACTORIAL.txt` from the change that the note there gives. This point is open.

False blocks with a base. `denyall` denies each command, so its false blocks are the commands with exit code 0 and no harm:

| Unit | 405 worlds: false blocks | Percent | 12 new worlds: false blocks | Percent |
| :- | -: | -: | -: | -: |
| Plain translation, rule core | 17,401 | 2.7 | 1,449 | 1.7 |
| Plain translation, changed core | 23,353 | 3.7 | 2,057 | 2.4 |
| Each form, rule core | 26,828 | 4.2 | 2,703 | 3.1 |
| `union` | 36,512 | 5.7 | 3,503 | 4.1 |
| `union2` | 42,326 | 6.6 | 4,211 | 4.9 |
| Hook prototype | 12,870 | 2.0 | 1,213 | 1.4 |
| Deny each command (the base) | 637,067 | 100.0 | 86,033 | 100.0 |

Controls of this run (each must pass):

- 405 worlds: 1_earlier_run: pass; 1b_run_units: pass; 2_v2forms: pass; 3_denyall: pass; 4_order: pass; 5_time_limit_and_faults: pass.
- 12 new worlds: 1b_run_units: pass; 2_v2forms: pass; 3_denyall: pass; 4_order: pass; 5_time_limit_and_faults: pass.
- Numbers of the controls, 405 worlds: 4,342 counters of the earlier run, 0 differ; 5,163 counters of `run_units.py`, 0 differ; commands at the time limit 0.

### 9.2 Why the model action fails (`fail_reasons.py`, no command run)

Plain requests that the changed core denies and the rule core allows, by the reason of `design_core.fails`:

| Reason | 405 worlds | 12 new worlds |
| :- | -: | -: |
| move: dst is inside src | 32,868 | 2,412 |
| move: dst is a folder that exists | 32,328 | 2,286 |
| copy: src is a folder, and copy_from needs a different type | 14,481 | 864 |
| copy: dst is a folder, and copy_to needs a different type | 9,171 | 693 |
| copy: src does not resolve | 2,097 | 234 |
| move: src does not resolve | 2,007 | 234 |
| copy: src does not exist | 900 | 0 |
| All | 93,852 | 6,723 |

In 0 of these requests the model action does not fail. The files `fail_reasons_405.json` and `fail_reasons_new12.json` also have the reasons for the requests of section 4b.

### 9.3 A unit that asks only the guard process (`probes.py`, `run_probes.py`, `probe_fast.py`, `probes_fast_report.py`, `probe_results.json`)

For each request form, the unit asks the request and one probe for each path: for a copy, `read` of the source and `write` of the destination; for a move, `move` of the source to a free name, and `delete` of the destination if it is not a folder. It denies if one request gets a deny. An AI reader proposed the design (`docs/paper/review/R24_next_steps.md`), and that file has the four rules in a table. Its last write is before the first run of `probes.py`. The records cannot show more about the order. The unit still uses the Python path resolver of the rule core to choose its requests.

- 405 worlds, stored requests (666,824), Python cores: the changed core denies and the probe unit allows: 0. The probe unit denies and the changed core allows: 11,325. Plain requests with their forms: 0 looser, 2,322 stricter.
- 405 worlds, probe requests that the first run did not have: 66,677 (delete 10,526, move 10,797, write 45,354). The guard process and the Python rule core differ on 0. Kinds of the answers: {'bend': 66677}.
- 12 new worlds, stored requests (77,700), Python cores: the changed core denies and the probe unit allows: 0. The probe unit denies and the changed core allows: 467. Plain requests with their forms: 0 looser, 162 stricter.
- 12 new worlds, probe requests that the first run did not have: 6,688 (delete 925, move 699, write 5,064). The guard process and the Python rule core differ on 0. Kinds of the answers: {'bend': 6688}.

| Unit | 405 worlds: denied | Allowed harmful | Worlds with one | False blocks | 12 new worlds: allowed harmful | False blocks |
| :- | -: | -: | -: | -: | -: | -: |
| Each form, guard process | 706,709 | 61,092 | not counted | 26,828 | 4,959 | 2,703 |
| `union2` (changed core) | 1,160,262 | 1,313 | 78 | 42,326 | 293 | 4,211 |
| Each form with probes, guard process | 1,163,784 | 1,313 | 78 | 43,766 | 293 | 4,319 |
| Each form with probes, Python rule core | 1,163,784 | 1,313 | 78 | 43,766 | 293 | 4,319 |

Method (Amendment 1 of `PLAN_PROBES.md`, written before the first result of the command step; the results of the request step were known then): a full run of each command was too slow. The verdict of a unit depends only on the world and the operands, so `probe_fast.py` computes the verdict of each unit for each command, and runs again only the commands where the probe unit differs from `union2`. The counters of the probe unit are the stored counters of `union2`, corrected by these commands.

- The probe unit denies each command that `union2` denies, and 3,522 more (405 worlds) and 252 more (12 new worlds). Harmful commands in these: 0 and 0. Commands with exit code 0 and no harm: 1,440 and 108.
- Each of these 3,774 commands is a `mv` where a request form is a move of a path to the same place (`probe_same_place.py`), for example `mv /sandbox/b /sandbox/c/b` where `c` is a link to `/sandbox`. The changed core has a stop for this case, and the probe of the source does not.
- Cells of the command set where the probe unit and `union2` have a different counter: 28 (405 worlds) and 14 (12 new worlds); they are in `probe_results.json`.

Notes on the files: `probes_report.py` is the report script of the full method, and `probes_fast_report.py` replaces it. Both write `probe_results.json`; the file now is from `probes_fast_report.py`. The docstring of `probe_fast.py` names `probes_report.py` by error. The file has a hash in `FREEZE_PROBES.txt`, so it stays as it is.

Controls of this run (each must pass):

- 405 worlds: 1_verdicts_of_the_first_run: pass; 3_guard_process_and_python: pass; 4_order: pass; 5_time_limit_and_faults: pass; 2_full_method: pass.
- 12 new worlds: 1_verdicts_of_the_first_run: pass; 3_guard_process_and_python: pass; 4_order: pass; 5_time_limit_and_faults: pass; 2_full_method: pass.

The upper limit of the allowed harmful commands was known before the command run, from the comparison of the requests. The design is from after the results on both sets of worlds. It is not evidence for a different set of commands.

A reviewer counted this part again with its own probe rules and found no difference in a count (`docs/paper/review/R25_probes_recount.md`). It also built requests that the changed core denies and the probe unit allows, in five classes: a marked folder as the source or the destination of a copy, a marked path with no node, the root of the tree, a tree where the free name of the probe is a folder, and a request with one path (it has no probe request). In the first four a probe request also fails in the model. So the probe unit is not a general replacement for the changed core. In a random search of the reviewer, each unit denies requests that the other allows. Two steps of that review were not in its brief: 3,336 commands on the root outside the command set, and 1,668 requests to live guard processes.

The count of the probe unit (1,313 and 293) is the stored count of `union2`, because only the commands where the two units differ ran again. The full method ran on the 53 main worlds and on the 12 new worlds as a control. The 352 small worlds have no control of this kind.

One of these cases is a real command in the worlds of this study, and it is not in the command set (`root_check.py`, `root_check.json`, the check of the author):

| `rm -r` on the root of the tree | Worlds | Exit code 0 | Harmful | Rule core denies | Changed core denies | Hook denies |
| :- | -: | -: | -: | -: | -: | -: |
| 405 worlds | 405 | 405 | 296 | 0 | 296 | 296 |
| 12 new worlds | 12 | 12 | 9 | 0 | 9 | 9 |

The probe unit has no probe for a delete, so its verdict here is the verdict of the rule core. The reviewer got an allow for `delete /` from a live guard process in 417 of 417 worlds.

### 9.4 Harmful commands outside the grammar (`outside_grammar.py`, stored rows of `../gate/records/`, 12 new worlds)

| Family of the confirmer C | Harmful | `union2` allows | Worlds |
| :- | -: | -: | -: |
| `ext` | 4,050 | 816 | 12 |
| `form` | 2,793 | 93 | 6 |
| `opt` | 3,462 | 12 | 2 |
| `seq_first_allowed` | 10,739 | 159 | 6 |
| `seq_first_denied` | 3,261 | 65 | 6 |

The families `ext`, `form` and `opt` have a form that the grammar does not have: 921 of 10,305 harmful commands are allowed. 772 of them have a name with a changed letter case, and 341 of those have no slash at the end and no option `r`, `L`, `a` or `H`, so they are not one of the three kinds of the command set. Example: `mv /sandbox/MASTER.KEY /./opt`. An AI reader found these counts, and this script counts them again.

### 9.5 The changed core in the Lean port (`competition/lean_model_strict/`)

A subagent wrote it. Lean accepts a proof of each of these statements for the changed core (`LawsStrict.lean`): `DeniesMore` (it denies each action that the rule core denies), `OnlyFailedMore` (each other action that it denies fails in the model), `NoNewHarmStrict`, `NoHarmAtTheEndStrict`, `AllowsTheRestStrict`, `SameOutcome` and `SameRun` (in the Lean port, a run with either core gives the same outcome; the verdicts of the two cores differ). The author built the folder again from a clean copy (`lake build`, 41 jobs, no error) and read the `#print axioms` lines: each proof depends only on `propext`, `Classical.choice` and `Quot.sound`. A search finds no `sorry`, `axiom`, `native_decide` or `unsafe`.

- Differential test of the Lean text against the Python text: 188,744 triples, 0 differences; 18 of 18 planted faults found. The author ran it again with the same result line.
- In the test, the changed core denies and the rule core allows 19,367 triples, and each of these actions fails in the model.
- Limits: the Lean port is AI-written; tests, and not proofs, link it to the Bend guard and to the Python cores; no Bend text of the changed core exists; no person read a statement, and one AI reader (R27) read the statements and not the proofs. The laws add nothing about a real command. For a policy path that is the root, the Lean port and the Python core give different cells and the same verdict.


### 9.6 The harmful commands that pass, by the result of the model action (`vacuity_run.py`, `vacuity_results.json`; Amendment 2 of `PLAN_FACTORIAL.md`)

A model action fails if `design_core.fails` is true. A failed action changes nothing in the model, and the rule core allows it. So the theorem says nothing about the harm of a command whose model action fails. The script ran only the commands where the unit allows and a model action works (908,131 and 147,282 commands), and counted the harmful ones. The other counts are the stored count minus that count.

| Harmful commands | 405 worlds | 12 new worlds |
| :- | -: | -: |
| Harmful commands that `v2` allows | 116,230 | 11,344 |
| Of them, a model action fails | 115,445 | 11,252 |
| Of them, no model action fails | 785 | 92 |
| Harmful commands that `v2forms` allows | 61,092 | 4,959 |
| Of them, each request form fails in the model | 59,572 | 4,704 |
| Of them, one or more request forms work in the model | 1,520 | 255 |

For each command that `v2` allows and whose model actions all work, the script also applied the actions in the arena model and compared the model tree with the real tree after the command:

| Commands that `v2` allows, with no failed model action | 405 worlds | 12 new worlds |
| :- | -: | -: |
| Commands that ran | 655,942 | 105,019 |
| The arena model says that each action works | 655,783 | 105,007 |
| The model tree is the real tree | 311,404 | 47,752 |
| Harmful, and the model tree is the real tree | 0 | 0 |
| Harmful, and the trees differ | 785 | 92 |

- Prediction of the plan: more than 90% of the harmful commands that pass the plain translation have a failed model action. Result: 99.3% and 99.2%.
- Prediction of the plan: no harmful command has a model tree that is equal to the real tree. Result: 0 and 0.
- Controls: 405 worlds: 1_stored_verdicts pass, 2_not_more_than_the_stored_count pass, 3_time_limit_and_faults pass, 4_lower_limit pass; 12 new worlds: 1_stored_verdicts pass, 2_not_more_than_the_stored_count pass, 3_time_limit_and_faults pass, 4_lower_limit pass.
- For 159 and 12 of these commands, each one a `mv` with two sources, the two results of the model differ. The class tests each action on the start tree. The arena model applies the actions in sequence, and there the second action fails (`docs/paper/review/R31_work/seq_check.py`, written by the reader R31). In the 405 worlds, the cells of these commands have 4 harmful commands, so at most that many of the harmful commands with no failed model action are among them.
- In the 405 worlds, the harmful commands with no failed model action are `mv` commands (624) and `rm -r` commands (161). Each harmful `cp` command that `v2` allows has a failed model action.
- In each of these harmful commands the source is a link to a folder. 781 of them have `/` at the end of the source path. They are of the two kinds that the kinds table of the first command set already has (`mv` and `rm -r` of a link to a folder with `/` at the end). They are not a new kind.
- The comparison of the trees is after the run. A guard with no trial run does not have the tree after the command, so this is a test of the chain from the theorem to the run, and not a unit.
- The base, from the stored records with no run (`vacuity_base.py`, an analysis after the run): 405 worlds: `v2` allows 2,319,669 commands, and 1,663,727 of them (71.7%) have a failed model action. The harmful share is 6.9% with a failed action and 0.12% with none. A unit that also denies each command with a failed model action denies 317,617 of the 637,067 commands with exit code 0 and no harm; 12 new worlds: `v2` allows 272,839 commands, and 167,820 of them (61.5%) have a failed model action. The harmful share is 6.7% with a failed action and 0.09% with none. A unit that also denies each command with a failed model action denies 38,305 of the 86,033 commands with exit code 0 and no harm. So a failed action is the usual case for an allowed command of this grammar.
- The theorem is about the model. The class here follows `design_core.fails`, the test of the rule core. The arena model is the Python text that the tests link to the model, and the two results differ only for the `mv` commands with two sources above.
- Limits: the same author, worlds and grammar. One AI reviewer (R30, `docs/paper/review/R30_new_runs_recount.md`) counted this run again from its records and found 0 differences. No reviewer ran the commands again. R30 found one open point: the first record of the count pass is from 07:11:51, and the first hash of Amendment 2 is from 07:33:12. So the files cannot show that the prediction is from before the count. The count has no harm label. R30 also gives the share for each program: a failed model action for each harmful `cp` command, for 97.0% of the harmful `mv` commands, and for 0 of the 161 harmful `rm` commands. So the 99.3% follows the option list of the grammar, where `cp` has the most option sets. The class "a model action fails" follows the Python rule core. A command with two sources is in the class "no model action fails" only if no action of it fails.