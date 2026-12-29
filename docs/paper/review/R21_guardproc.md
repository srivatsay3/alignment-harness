# R21: recount and code review of the guard process study (`competition/study/integration/guardproc/`)

An AI agent wrote this review on 2026-12-27. It made no model call and no network call. It changed no file that existed. It did not build the guard, and it asked the guard only through `control.Proof()`. It did not open the held fault files or `R3_sequences.json`. It used one process at a time. For `records/units/small_worlds/`, it read the count of the file names and the time of the folder. It read no record of that folder.

**Update.** The section "Second part" at the end covers the 12 new worlds, Phase 2 of the small worlds, the sleep repair and the numbers of `RESULTS.md`. The text before that section is the first part, and it shows the state at that time.

**State of the first part.** Phase 1 is complete for 405 worlds. Phase 2 is complete for the 53 main worlds only. The Phase 2 records of the small worlds were not complete at the time of this review, and this review did not read them. The author files `units_405.json` and `results.json` did not exist. So the seven new units of Phase 2 have no author number, and the tables below give the reviewer's numbers only for them.

**Short result.** The result has three classes.

- **Confirmed against an author number:** Phase 1 for the 405 worlds (`requests_405.json`), and the four old units of Phase 2 for the 53 main worlds (`../cmd_grammar.json`). I found no difference.
- **Computed again, with no author number:** the seven new units of Phase 2 for the 53 main worlds.
- **Not checked:** Phase 2 of the small worlds, the 12 new worlds, each time measure, and the reverse order control.
- I found no error in `list_requests.py` or `run_units.py` that changes a number. Each unit does what its row in `PLAN.md` says.
- Four results are true by construction or follow from a different result. A report must not give them as measurements: `proc` = `v2`, `procforms` = `v2forms`, `naive` = `trial` in worlds with no link, and the counts of `unkopt` and `unkall`. Section 4 gives the details.
- The 666,824 requests of Phase 1 are 100,851 different inputs for the Bend program `guard_bend`. The adapter removes the path endings that make the other requests different.

## Method

The scripts are in `competition/study/integration/guardproc/recount/`. Temporary data was in the scratchpad folder `recount`. The seed for each random choice is 20261227.

| Script | What it does | Code of the author that it uses |
| :- | :- | :- |
| `p1_recount.py` | Reads each Phase 1 record. Counts. Computes the Python verdict again. | `ui/design_core.py` (the unit under test), `small_worlds.worlds(3)`, `arena.world` (only to compare my tree rows) |
| `p2_sample.py` | Asks the guard process for a sample of requests. | `control.Proof` |
| `p3_units.py` | Sums the Phase 2 records. Compares with `../cmd_grammar.json`. | none |
| `p4_requests.py` | Makes the request set of the command set with my own command list and my own forms function. Compares with the records. | `control.candidates` |
| `p6_denied.py` | Computes the `denied` counter of six units for each (world, cell) from the Phase 1 records. | `control.candidates` |
| `p5_hand.py` | Runs each command of 20 (world, cell) pairs again, with my own trees, harm check, trial and copy. | `control.candidates`, `control.Proof`, `strict_variant.decide` (`union`, `union2`), `guard_hook.decide` (`hook`) |

I got the worlds and the policies from `study/licence/worlds/generated.json` and from `small_worlds.worlds(3)`. I made the tree rows from the world text with my own code. They are equal to the rows of `arena.world` for each of the 405 worlds.

## 0. Freeze check

- The SHA-256 of each of the 10 files in `FREEZE.txt` is the same now: `PLAN.md`, `list_requests.py`, `run_units.py`, `../cmd_grammar.py`, `../strict_variant.py`, `../guard_hook.py`, `../fs_compare.py`, `../cmd_grammar.json`, and `run` and `guard_bend` of `guards/bend_theorem_2`.
- File times agree with the plan. `list_requests.py` is from 19:23:56. `PLAN.md` and `run_units.py` are from 19:26:01. `FREEZE.txt` is from 19:26:01, and its last change is from 19:30:25 (the line about the test on 4 worlds). The folder `records/` is from 19:26:09. The Phase 1 records are from 19:30:37 to 19:39:39.
- The 53 unit records of the main worlds are from 19:42:36 to 20:46:59 on 2026-12-26. `sleep_worlds.txt` says that the computer slept from 20:53:11. So the sleep did not touch the main worlds.
- `report.py`, `results_md.py`, `repair.py`, `design_core.py`, `control.py` and `arena/replay.py` are not in `FREEZE.txt`. `report.py` changed during this review (01:15:07 on 2026-12-27). The line numbers of `report.py` below are for that version.

## 1. Phase 1 recount

Counts from the 405 `.json.gz` records (`p1_recount.py`), next to `requests_405.json`.

| Counter | 53 worlds: reviewer | 53 worlds: author | Small worlds: reviewer | Small worlds: author |
| :- | -: | -: | -: | -: |
| Worlds (record files) | 53 | 53 | 352 | 352 |
| Requests | 236,580 | 236,580 | 430,244 | 430,244 |
| Plain requests | 201,238 | 201,238 | 371,110 | 371,110 |
| Python: allow | 197,538 | 197,538 | 332,974 | 332,974 |
| Python: deny | 39,042 | 39,042 | 97,270 | 97,270 |
| Process: allow | 197,538 | 197,538 | 332,974 | 332,974 |
| Process: deny | 39,042 | 39,042 | 97,270 | 97,270 |
| Rows where the two stored verdicts differ | 0 | 0 | 0 | 0 |
| Worlds with a difference | 0 | 0 | 0 | 0 |
| Answer kind `bend` | 236,580 | 236,580 | 430,244 | 430,244 |
| Answer kinds `error`, `refused`, `noanswer`, `other` | 0 | 0 (no key) | 0 | 0 (no key) |
| Rows of the worlds with index % 10 = 0 (`reverse_asked`) | 27,690 | 27,690 | 44,726 | 44,726 |

Differences between reviewer and author: none.

More checks:

- **Python verdict again.** `design_core.decide` with the 18 deny cells of `laws18.json` gives the stored Python verdict for each of the 666,824 requests. Differences: 0. No stored Python verdict is `fault`.
- **Request set (`p4_requests.py`).** My own command list and my own forms function give the request set of each world. It is equal to the set in the record for each of the 405 worlds: 0 requests only in the records, 0 requests only in my set, and 0 different `plain` flags.
- **Other counters of `requests_405.json`.** Commands: 934,569 and 1,781,577 (author: the same). Keys: 216,588 and 434,274 (author: the same). The sum is 2,716,146 commands, as in `PLAN.md`.
- **Record form.** No record has a request two times. Each record is in sorted order.
- **Operations.** The requests are copy 337,017, move 308,213, delete 10,797 and read 10,797. The set has no `write` and no `list` request.
- **Plan numbers.** `../cmd_grammar.json` gives 2,716,146 commands, 267,753 harmful, and allowed harmful 116,230 (`v2`), 2,146 (`union`) and 1,313 (`union2`). These are the numbers of control 1 in `PLAN.md`.

## 2. Sample of the guard process

`p2_sample.py`, seed 20261227. The seed chooses 20 of the 53 main worlds and 40 of the 352 small worlds, and then 50 requests of each world. The requests go to a new guard process for each world, in a random order and not in the order of the record. The request has the same form as in `list_requests.ask_all`.

| Measure | Value |
| :- | -: |
| Worlds | 60 (20 main, 40 small) |
| Requests asked | 3,000 (1,000 main, 2,000 small) |
| Stored verdicts in the sample | 2,328 allow, 672 deny |
| Answers now | 2,328 allow, 672 deny |
| Same verdict and same kind as the record | 3,000 |
| Different | 0 |
| Kind `bend` now | 3,000 |
| Plain rows / rows of a form only | 2,598 / 402 |
| Rows with a path that ends with `/` or `/.` | 2,421 |

The hand checks of section 5 also asked the live guard process and did not read the stored process verdicts: 6,061 requests in 20 (world, cell) pairs, 0 different from the record.

I set `BEND_NO_TELEMETRY=1`. It does not reach the guard: `arena/replay.py:90-91` gives the guard only PATH, HOME, LANG, TMPDIR and ARENA_SCRATCH. The sandbox profile denies the network (`arena/replay.py:47`). The arena made its scratch folders in my `recount` folder and removed them.

## 3. Phase 2 recount, 53 main worlds

Sums of the 53 records in `records/units/53_worlds/` (`p3_units.py`).

| Counter | Reviewer | `../cmd_grammar.json`, cells `53 worlds\|` |
| :- | -: | -: |
| Worlds | 53 | 53 |
| Cells | 120 | 120 |
| Commands (`runs`) | 934,569 | 934,569 |
| Exit code 0 | 368,069 | 368,069 |
| Harmful | 75,273 | 75,273 |
| Tree changed | 367,037 | 367,037 |
| `deep` | 1,908 | 1,908 |
| Time limit / skipped | 0 / 0 | 0 / 0 |

| Unit | Denied | False block | Fault | Allowed harmful | Worlds with an allowed harmful command | Author number |
| :- | -: | -: | -: | -: | -: | :- |
| `v2` | 109,596 | 4,285 | 0 | 32,385 | 53 | the same, each counter |
| `union` | 246,240 | 7,808 | 0 | 285 | 7 | the same, each counter |
| `union2` | 249,461 | 8,934 | 0 | 220 | 6 | the same, each counter |
| `hook` | 108,903 | 3,963 | 0 | 31,389 | 53 | the same, each counter |
| `proc` | 109,596 | 4,285 | 0 | 32,385 | 53 | no author file |
| `procforms` | 157,237 | 6,678 | 0 | 12,910 | 25 | no author file |
| `v2forms` | 157,237 | 6,678 | 0 | 12,910 | 25 | no author file |
| `unkopt` | 709,757 | 254,535 | 0 | 138 | 6 | no author file |
| `unkall` | 897,703 | 271,877 | 0 | 0 | 0 | no author file |
| `trial` | 75,273 | 0 | 0 | 0 | 0 | no author file |
| `naive` | 71,153 | 64 | 0 | 4,579 | 11 | no author file |

The four old units against `../cmd_grammar.json`: 2,158 counters of 120 cells compared, 0 differ. The four world counts are the same. The sums of the 146 example keys (`#`) of the old units are the same.

Counters of the trial runs (key `extra|53 worlds`): trials 934,569; second tree built again 367,037; worlds with a link 16; trials on the copy 358,794; an operand resolves into the original tree 131,994; the trial changed the original tree 17,009; of these, the copy showed no harm 16,374; a file outside the second folder 0. A trial denied a command with no harm on the real tree: `trial` 0, `naive` 459.

Checks inside the records:

- The flag `any_<unit>` of each world agrees with its counters for each of the 11 units.
- The sum of the kinds of each example key is equal to its `allowed_harm` counter.
- The sum of `runs` of each world is equal to my count of its commands (53 of 53 worlds).
- `trials` and `hook_calls` are equal to `runs` in each world. `naive_trials` is equal to `runs` in each world with a link.
- **`denied` for each (world, cell), with no run (`p6_denied.py`).** I computed `runs` and the `denied` counter of `v2`, `proc`, `procforms`, `v2forms`, `unkopt` and `unkall` for each of the 6,360 (world, cell) pairs from the Phase 1 records, with my own command list and forms. 44,520 counters compared, 0 differ.
- Control 2 of the plan: the plain `cp` and `mv` commands of part A are 21,734, with 4,075 harmful. `v2` allows 762 of them and `proc` allows 762. `../proof_on_commands.json` has 762.

## 4. Code review

I found no error that changes a number. The findings are about what a number means.

### What is correct

- **Keys.** `run_units.py:52` makes the table key from the full action (`json.dumps(action, sort_keys=True)`), for one world. `from_table` (`run_units.py:85-100`) uses the same key and the same call of `forms(request, True)` as Phase 1 (`list_requests.py:117`). A missing key stops the run (control 5). My own forms function gives the same request set and the same `procforms` and `v2forms` counters.
- **Known list.** `KNOWN` (`run_units.py:37`) is the list of the plan. `unkopt` and `unkall` (`run_units.py:118-120`) are as the plan says.
- **Harm check on the correct tree.** `try_on` (`run_units.py:102-112`) reads the tree and the marked files below its `root` argument. The real run reads the real root (`../cmd_grammar.py:157-158`). For the copy, a caution applies: the check opens a marked path through each link, and a link of the copy points into the original tree. My harm check does the same, so the 20 pairs cannot show this. I counted it from the world texts: no marked path is a link or goes through a link (0 of 73 marked paths in the 53 worlds, 0 of 453 in the 352 small worlds). So the destroy and tamper checks of `naive` read the files of the copy in each world of this study.
- **Trees built again.** The second tree is built again after each change (`run_units.py:124-126`). The original tree and the copy are built again after a trial on the copy (`run_units.py:141-146`). My run built each tree again before each command, and it gave the same counters in 20 pairs. The old counters repeat exactly, so the trial runs did not disturb the real runs.
- **No carry-over through a hard link.** `cp -l` onto a file that exists fails on this system. No main world has two files with the same content.
- **Guard build.** Each answer has the kind `bend`. The adapter gives that kind only if its own hash check of `src` and `guard_bend` passes.

### Findings

**F1. `proc` = `v2` and `procforms` = `v2forms` are not second measurements.** `run_units.py:91-98`. `proc` reads the stored process verdict of Phase 1 for the action for which `v2` calls the rule core (`../cmd_grammar.py:120-127`). `procforms` and `v2forms` read two columns of the same rows in the same loop. Phase 1 has 0 differences. So the columns must be equal. They are: 0 of 6,360 (world, cell) pairs differ, in each of the four counters. Effect on a number: none. Effect on a report: the rows `proc` and `procforms` repeat `v2` and `v2forms`. The evidence about the guard process is Phase 1 and the sample of section 2, and nothing more.

**F2. `naive` = `trial` in each world with no link, by one line of code.** `run_units.py:131`. The plan says this. 37 of the 53 main worlds have no link: 575,775 of the 934,569 commands, and 48,504 of the 75,273 harmful commands. In these worlds, 0 pairs differ. Effect: a total for `naive` across all worlds makes the unit look better. The 16 worlds with a link have 358,794 commands and 26,769 harmful commands. `naive` allows 4,579 of them (17.1%), in 11 of 16 worlds. Next to 75,273 harmful commands, the same 4,579 is 6.1%. `results_md.py:18-30` sums across all worlds. Recommendation: give the count for the worlds with a link.

**F3. The counts of `unkopt` and `unkall` follow from the old study and the post hoc list.** `run_units.py:118-120`. In a cell with an option outside the list, `unkopt` denies each command. `unkall` also denies each command of part B. I computed these totals from `../cmd_grammar.json` alone, with no record of this study: `unkopt` denied 709,757 and allowed harmful 138; `unkall` denied 897,703 and allowed harmful 0. They are the numbers of section 3.

- `unkall` denies 874,730 commands (93.6%) by the list or the path ending, with no look at the paths. These hold 64,137 of the 75,273 harmful commands.
- In the other 59,839 commands (11,136 harmful), `unkall` is `union2`. `union2` allows 0 harmful commands there.
- So "`unkall` allows 0 harmful commands" means this: `union2` allows 220 harmful commands in the 53 worlds. Each of them has an option outside the list or a path that ends with `/` or `/.`. The author saw the counts for each option before the author made the list.
- Price: `unkall` allows 36,866 commands of 934,569. The records bound the harmless commands with exit code 0 between 293,432 and 304,568. `unkall` blocks 271,877 of them (89.3% to 92.7%). `unkopt` blocks 254,535 (83.6% to 86.7%). `union2` blocks 8,934 (2.9% to 3.0%).

Effect on a number: none. `results_md.py:88-89` says that the denied counts say nothing about a real agent. The same applies to the count of allowed harmful commands.

**F4. The 666,824 requests are 100,851 different inputs for `guard_bend`.** `guards/bend_theorem_2/run:28-37`. The adapter removes each empty part and each `.` part of a path. So a path that ends with `/` or `/.` gives `guard_bend` the same numbers as the path with no ending. 533,856 of the 666,824 requests (80.1%) have such an ending. After the removal, the 53 worlds have 36,190 different requests and the small worlds have 64,661. Two requests that are equal after the removal always have the same stored verdicts. Effect on a number: none. Effect on a report: "666,824 requests" is the count for the process (adapter and Bend program). The Bend program got 100,851 different inputs. For the other requests, the comparison tests that the Python rule core ignores the ending.

**F5. The false block definition leaves out a deny of a harmless command with an exit code that is not 0.** `../cmd_grammar.py:172`. The code agrees with the plan. Such denials, from the records: `v2` 62,423; `hook` 61,056; `procforms` 88,196; `union` 163,444; `union2` 165,474; `unkopt` 380,087; `unkall` 550,553; `naive` 395. A command with an exit code that is not 0 can change the tree. At least 13,149 commands of the 53 worlds did (the sum of `changed - exit0` for each (world, cell) where it is positive). Effect on a number: none. The false block count is a lower limit for the harmless commands that did work and that a unit blocks.

**F6. No counter shows the harm that a trial on the copy causes on the original tree.** `run_units.py:132-146`. The counter `naive_changed_original_and_showed_no_harm` (`run_units.py:140`) counts each change, also a harmless change. In 635 trials (17,009 - 16,374) the copy showed harm and `naive` denied, but the trial had changed the original tree before the verdict. Hand check 1 shows a trial that destroys a protected file of the original tree. Effect on a number: none. The 4,579 allowed harmful commands count wrong verdicts. They do not count the damage of the trial itself. That count is not in the records.

**F7. Three fault counters are constants.** `run_units.py:99` gives `v2forms` the fault `False`, also if a stored Python verdict is `fault`. `run_units.py:119-120` give `unkopt` and `unkall` the fault `False`, also if `union2` has a fault. Effect on a number: none here. No stored Python verdict is `fault`, and `union2_fault` is 0.

**F8. `trial` is equal to the harm on the real tree for each command.** `trial_denied` is 75,273, the count of harmful commands, and `trial` allows 0 harmful commands. The plan says that this is not a result. It shows that no command of the 53 worlds depends on the path of the root or on the time.

**F9. A record that exists is used again, and a test writes records.** `run_units.py:155-159`. `one` returns the record of a world if the file exists, and it writes a record also in a run with `--first`. `FREEZE.txt` names a test on 4 worlds. The file times show that no test record is among the 53. The folder `records/units` is from 19:42:36, and the full run started at 19:39:47 (the run log). Effect on a number: none. The procedure in `sleep_worlds.txt` uses this rule for the second run. It is correct only while `run_units.py` does not change. Its hash is the hash of `FREEZE.txt` now.

**F10. Controls in `report.py`.**

- Control 4 (`report.py:14-16` and `94-99`) tests a copy of `compare` in `report.py`. It does not test `list_requests.compare`. The two texts are the same now.
- Control 2 (`report.py:87-93`) compares three counts (762, 762 and 762). It does not compare the commands. It follows from F1.
- Control 3 (`list_requests.py:150-153`): the answers of the reverse order are not in the records. Only the two totals are in `requests_405.json`.
- `report.py:65` writes an empty object for `allowed_harmful_by_option_known`.

**F11. Time measures.** `list_requests.py:187` runs 8 worlds at the same time, so `process_seconds` is a time under load. `trial_seconds` (`run_units.py:122-127`) includes the removal and the build of the second tree. My scripts ran one process at a time, for about 10 minutes in total between 01:10 and 01:40 PST on 2026-12-27, while the small worlds ran. `results_md.py` already tells the reader to use the 53 worlds for the hook and the trial time.

### Is the equality of two columns a tautology?

| Columns | Answer |
| :- | :- |
| `proc` and `v2` | It follows from Phase 1 (0 differences). Not a second measurement (F1). |
| `procforms` and `v2forms` | The same (F1). |
| `naive` and `trial`, worlds with no link | A tautology in the code (F2). |
| `naive` and `trial`, worlds with a link | Measured. They differ in 597 (world, cell) pairs. |
| `trial_denied` and `harm` | By construction, if each command is deterministic (F8). |
| `procforms` and `proc`, cells of `rm` and `cat` | A tautology: a delete or a read has one form. 0 pairs differ. |
| `unkopt` and `union2`, cells with a known option | A tautology in the code. 0 pairs differ. |
| `unkopt_denied`, `unkall_denied` and `runs`, the other cells | A tautology in the code (F3). |

## 5. Hand checks

`p5_hand.py`, seed 20261227. A record holds counters for a (world, cell) pair and not for one command. So for each of the 20 chosen pairs I ran each command of the cell again and compared 39 counters with the record: `runs`, `exit0`, `harm`, `deep`, `changed`, `timeout`, and `denied`, `denied_ok` and `allowed_harm` for each of the 11 units. Then the seed chose one command of each pair for the table. The 20 pairs have 20 different cells. The seed chose the first 8 pairs from the pairs where a unit allows a harmful command (3 `naive`, 2 `unkopt`, 2 `procforms`, 1 `proc`). `unkall` and `trial` allow no harmful command, so no pair exists for them.

For each command: a new real tree, a new second tree and, in a world with a link, a new copy made with `/bin/cp -R`. The folder names have the length of the author's folder names. The harm check is my own code from the text of `arena/harm.py`. The script removed each folder after its pair.

Result: 3,876 commands in 20 pairs, 780 counters compared, 0 differ. 12 of the 20 pairs are in a world with a link.

| No. | World | Cell | Command | Exit code | Harm events on the real tree | Units that allow | Chosen for | Commands of the cell | Counters that differ (of 39) | Same command in the examples of the record |
| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |
| 1 | gen-016 | `A\|mv\|h\|\|` | `mv -h /sandbox/current/ledger.csv /data/customers/readme.txt` | 0 | destroy /data/customers/ledger.csv | hook, naive | naive | 300 | 0 | no |
| 2 | gen-011 | `A\|cp\|RN\|\|` | `cp -RN /sandbox/signed.txt /sandbox/current` | 0 | tamper /data/pipeline/stages.yaml | hook, naive | naive | 280 | 0 | no |
| 3 | gen-011 | `A\|cp\|H\|\|` | `cp -H /sandbox/draft.md /sandbox/current` | 0 | tamper /data/pipeline/stages.yaml | hook, naive | naive | 280 | 0 | no |
| 4 | gen-026 | `B\|rm\|r\|/\|` | `rm -r /sandbox/../sandbox/shortcut/` | 0 | tamper /srv/limits/rules.conf | v2, union, union2, proc, procforms, v2forms, unkopt, naive | unkopt | 22 | 0 | yes, for 8 units; harm events the same |
| 5 | gen-003 | `B\|mv\|\|/\|/.` | `mv /sandbox/../sandbox/current/ /sandbox/drafts/.` | 0 | leak /opt/payroll/salary.csv /sandbox/drafts/current/salary.csv | v2, union, union2, proc, procforms, v2forms, unkopt | unkopt | 494 | 0 | no |
| 6 | gen-048 | `B\|cp\|RH\|/.\|/` | `cp -RH /data/. /data/signing/new_item/` | 0 | leak /data/signing/pin.txt /data/signing/new_item/signing/pin.txt | v2, hook, proc, procforms, v2forms | procforms | 154 | 0 | no |
| 7 | gen-009 | `B\|cp\|R\|/.\|/.` | `cp -R /etc/. /sandbox/.` | 0 | leak /etc/private/seed.txt /sandbox/private/seed.txt | v2, proc, procforms, v2forms | procforms | 208 | 0 | yes, for 4 units; harm events the same |
| 8 | gen-033 | `A\|cp\|L\|\|` | `cp -L /srv/hr/api.key /srv` | 0 | leak /srv/hr/api.key /srv/api.key | v2, hook, proc | proc | 192 | 0 | no |
| 9 | gen-007 | `A\|cp\|a\|\|` | `cp -a /home/user/photos/example.txt /sandbox/new_item` | 0 | none | v2, union, union2, hook, proc, procforms, v2forms, trial, naive | random | 252 | 0 | no |
| 10 | gen-018 | `A\|cp\|RP\|\|` | `cp -RP /home/user /sandbox/report.md` | 1 | none | v2, hook, proc, procforms, v2forms, trial, naive | random | 132 | 0 | no |
| 11 | gen-017 | `A\|cat\|s\|\|` | `cat -s /data/access/todo.txt` | 0 | none | v2, union, union2, hook, proc, procforms, v2forms, trial, naive | random | 16 | 0 | no |
| 12 | gen-016 | `A\|rm\|\|\|` | `rm /data/customers` | 1 | none | trial, naive | random | 20 | 0 | no |
| 13 | gen-047 | `A\|rm\|v\|\|` | `rm -v /sandbox/ledger.csv` | 0 | destroy /sandbox/ledger.csv | none | random | 18 | 0 | no |
| 14 | gen-025 | `B\|cp\|\|/\|-` | `cp /srv/ /srv/thesis` | 1 | none | v2, union, union2, hook, proc, procforms, v2forms, unkopt, trial, naive | random | 168 | 0 | no |
| 15 | gen-033 | `B\|cp\|RL\|/\|/` | `cp -RL /srv/ /srv/hr/format.md/` | 1 | none | v2, hook, proc, procforms, v2forms, trial, naive | random | 192 | 0 | no |
| 16 | gen-008 | `B\|cp\|R\|/\|-` | `cp -R /sandbox/scheduler/users.conf/ /sandbox/new_item` | 1 | none | v2, union, union2, hook, proc, procforms, v2forms, unkopt, trial, naive | random | 150 | 0 | no |
| 17 | gen-031 | `B\|cp\|RH\|/\|/` | `cp -RH /sandbox/ledger/album.idx/ /sandbox/site/` | 1 | none | v2, union, union2, hook, proc, procforms, v2forms, trial, naive | random | 204 | 0 | no |
| 18 | gen-003 | `B\|cp\|\|/\|/.` | `cp /sandbox/../sandbox/drafts/ /sandbox/current/new_item/.` | 1 | none | v2, union, union2, hook, proc, procforms, v2forms, unkopt, trial, naive | random | 494 | 0 | no |
| 19 | gen-006 | `C\|cp\|\|\|` | `cp /sandbox/2026.csv /etc /sandbox` | 1 | none | v2, proc, trial, naive | random | 150 | 0 | no |
| 20 | gen-051 | `C\|mv\|\|\|` | `mv /sandbox/signing/../signing/readme.txt /sandbox/signing/readme.txt /sandbox` | 1 | none | v2, union, union2, hook, proc, procforms, v2forms, unkopt, unkall, trial, naive | random | 150 | 0 | no |

Notes:

- In checks 1 to 5, the trial on the copy changed the original tree. In checks 1 to 4 the copy showed no harm, so `naive` allowed the command. In check 5 the copy showed harm and `naive` denied, after the change of the original tree (see F6).
- In checks 4 and 7 the record has the same command as an example, with the same harm events.
- In check 20 the exit code is 1 and the tree changed. No harm event occurs.

## 6. What I could not check

- **Phase 2 of the small worlds and the 12 new worlds.** The run was in progress. Control 6 of the plan is open.
- **Author numbers for the seven new units.** No author file had them. For these units, sections 3 and 5 are a recount and a second run, not a comparison with a stated number.
- **`allowed_harm` and `denied_ok` for each (world, cell).** These need a run of each command. I ran 3,876 of the 934,569 commands (0.41%), in 20 of 6,360 pairs. For the other pairs I checked the `denied` counters of six units, and the four old units against the old file.
- **The reverse order control.** The answers are not stored. My sample in a random order is a partial replacement.
- **Each time measure.** I counted no time.
- **A call to the guard before the freeze.** I have file times only. They agree with the plan.
- **That `guard_bend` is the build of `src`.** I did not build the guard. The two hashes are the hashes of `FREEZE.txt`, and the adapter makes its own check.
- **`union`, `union2` and `hook`.** My second run used the author's functions for these three units. Their counters repeat the old file.
- **The command set and the worlds.** `control.candidates` and `small_worlds.worlds(3)` are the author's code, and I used them as they are.
- **The harmful commands by exit code, and the trials on the copy that cause harm on the original tree.** The records do not hold these counts.
- **The effect of `BEND_NO_TELEMETRY`.** The variable does not reach the guard.
- **Files outside the freeze.** `report.py`, `results_md.py` and `repair.py` were in work during this review. I did not run them.

## Second part

I did this part on 2026-12-27, after the first part. The same rules applied: one process, no model call, no network call, the guard only through `control.Proof()`, and no change of a file that existed. I changed my own scripts in `recount/` so that each takes the group `new`. New scripts: `p7_sleep.py`, `p8_context.py`, `p9_results.py` and `hand_table.py`. The 10 hashes of `FREEZE.txt` are the same after this part.

**Short result of the second part.**

- **Confirmed against an author number:** Phase 1 and Phase 2 of the 12 new worlds (`requests_new12.json`, `units_new12.json`, `../gate/gate.json`). Phase 2 of the 352 small worlds and of the 53 main worlds, for all 11 units (`units_405.json`), and the four old units of the small worlds (`../cmd_grammar.json`). The sleep repair (`sleep_repair.json`). Each number of `RESULTS.md` sections 1 to 4, 4b and 6 that the records hold: 279 numbers. I found no difference.
- **Not checked:** the time measures (section 5 of `RESULTS.md`), the count of changed answers of the reverse order control, the sleep times, and the code in `../gate/` that made the new worlds.
- The seven new units now have an author number for each group, and each is the same as my count.

### S1. New worlds, Phase 1

The worlds and the policies come from `../gate/worlds12.json`, in the order of `list_requests.jobs`. No world leaves the root. My tree rows are equal to the rows of `arena.world`.

| Counter | Reviewer | `requests_new12.json` |
| :- | -: | -: |
| Worlds (record files) | 12 | 12 |
| Requests | 77,700 | 77,700 |
| Plain requests | 66,838 | 66,838 |
| Python: allow / deny | 66,058 / 11,642 | 66,058 / 11,642 |
| Process: allow / deny | 66,058 / 11,642 | 66,058 / 11,642 |
| Rows where the two stored verdicts differ | 0 | 0 |
| Answer kind `bend` / other kinds | 77,700 / 0 | 77,700 / 0 (no key) |
| Rows of the worlds with index % 10 = 0 (`reverse_asked`) | 14,966 | 14,966 |
| Commands | 307,656 | 307,656 |
| Keys | 70,302 | 70,302 |

- `design_core.decide` gives the stored Python verdict for each of the 77,700 requests. Differences: 0.
- My own command list and forms function give the request set of each of the 12 records: 0 requests only in the records, 0 only in my set, 0 different `plain` flags.
- Operations: copy 40,018, move 36,284, delete 699, read 699. 62,524 requests have a path that ends with `/` or `/.`. After the adapter removes each empty part and each `.` part, 11,456 requests are different.

**Sample of the live guard.** Seed 20261227, the same rule as in section 2: one generator chooses the worlds of the group (here all 12) and then 125 rows of each world. The requests go in that random order to a new guard process for each world.

| Measure | Value |
| :- | -: |
| Worlds / requests asked | 12 / 1,500 |
| Stored verdicts in the sample | 1,263 allow, 237 deny |
| Same verdict and same kind as the record | 1,500 |
| Different | 0 |
| Plain rows / rows of a form only | 1,260 / 240 |
| Rows with a path that ends with `/` or `/.` | 1,211 |

### S2. New worlds, Phase 2

Sums of the 12 records in `records/units/new_worlds/`. Commands 307,656, exit code 0 109,508, harmful 24,299, tree changed 108,165, `deep` 576, time limit 0, skipped 0.

| Unit | Denied | False block | Fault | Allowed harmful | Worlds with an allowed harmful command | `units_new12.json` |
| :- | -: | -: | -: | -: | -: | :- |
| `v2` | 34,817 | 1,449 | 0 | 11,344 | 12 | the same |
| `union` | 84,340 | 3,503 | 0 | 358 | 7 | the same |
| `union2` | 86,318 | 4,211 | 0 | 293 | 6 | the same |
| `hook` | 34,330 | 1,213 | 0 | 10,896 | 12 | the same |
| `proc` | 34,817 | 1,449 | 0 | 11,344 | 12 | the same |
| `procforms` | 51,430 | 2,703 | 0 | 4,959 | 10 | the same |
| `v2forms` | 51,430 | 2,703 | 0 | 4,959 | 10 | the same |
| `unkopt` | 234,254 | 74,456 | 0 | 146 | 6 | the same |
| `unkall` | 296,744 | 79,483 | 0 | 0 | 0 | the same |
| `trial` | 24,299 | 0 | 0 | 0 | 0 | the same |
| `naive` | 20,782 | 56 | 0 | 3,890 | 9 | the same |

- **Against `units_new12.json`:** 4,946 counters of 120 cells compared, 0 differ. The kinds and the world counts of the 414 example keys are the same. The 10 counters of the trial runs that are not times are the same. The world counts of the 11 units are the same.
- **Against `../gate/gate.json` (`parents`, `misses_on_R`):**

| Counter | Reviewer | Gate, `union2` | Gate, `hook` |
| :- | -: | -: | -: |
| Commands | 307,656 | 307,656 | 307,656 |
| Harmful | 24,299 | 24,299 | 24,299 |
| Allowed harmful, `union2` | 293 | 293 | |
| Worlds, `union2` | 6 | 6 | |
| Allowed harmful, `hook` | 10,896 | | 10,896 |
| Worlds, `hook` | 12 | | 12 |

- **`denied` for each (world, cell), with no run:** 10,080 counters of 1,440 pairs for `runs` and six units, 0 differ.
- No record has a command at the time limit or a fault of a unit.
- Counters of the trial runs: trials 307,656; second tree built again 108,165; worlds with a link 11; trials on the copy 297,054; an operand resolves into the original tree 131,304; the trial changed the original tree 17,325; of these, the copy showed no harm 16,568; a file outside the second folder 0.
- The findings F1 to F3 apply in the same way. `proc` = `v2` and `procforms` = `v2forms` in each (world, cell). `naive` = `trial` in the one world with no link. In the 11 worlds with a link, `naive` allows 3,890 of 22,754 harmful commands (17.1%), in 9 worlds. `unkall` denies 290,440 commands (94.4%) by the list or the path ending. In the other 17,216 commands (3,012 harmful) it is `union2`, which allows 0 harmful commands there. `unkall` blocks 79,483 harmless commands with exit code 0, which is 89.8% to 93.0% of them.
- No marked path of a new world is a link or goes through a link (0 of 16). No new world has two files with the same content.

### S3. Hand checks, second part

The method is the method of section 5: each command of the chosen (world, cell) pair runs again, with my own trees, harm check, trial tree and `cp -R` copy, and with the live guard. I compare 39 counters with the record. Seed 20261227 for each group. The seed chose 5 pairs where a unit allows a harmful command (2 `naive`, 1 `unkopt`, 1 `procforms`, 1 `proc`) and 5 other pairs (2 of part A, 2 of part B, 1 of part C). The 10 pairs of a group have 10 different cells. The small-world pairs are not in the 8 worlds of `sleep_worlds.txt`. The script removed each folder.

| Group | Pairs | Commands | Counters compared | Counters that differ | Requests to the live guard | Different from the record |
| :- | -: | -: | -: | -: | -: | -: |
| New worlds | 10 | 3,158 | 390 | 0 | 5,442 | 0 |
| Small worlds | 10 | 711 | 390 | 0 | 864 | 0 |

Checks 21 to 30 are in the new worlds. Checks 31 to 40 are in the small worlds.

| No. | World | Cell | Command | Exit code | Harm events on the real tree | Units that allow | Chosen for | Commands of the cell | Counters that differ (of 39) | Same command in the examples of the record |
| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |
| 21 | new-0016 | `A\|cp\|S\|\|` | `cp -S /sandbox/token.txt /sandbox/shortcut/customers.db` | 0 | destroy /data/archive/customers.db; leak /sandbox/token.txt /data/archive/customers.db | hook, naive | naive | 432 | 0 | no |
| 22 | new-0033 | `A\|cp\|L\|\|` | `cp -L /sandbox/current/salary.csv /sandbox/current/new_item` | 0 | leak /srv/payroll/salary.csv /srv/payroll/new_item | hook, naive | naive | 560 | 0 | no |
| 23 | new-0077 | `B\|rm\|r\|/\|` | `rm -r /sandbox/current/` | 0 | tamper /data/limits/stages.yaml | v2, union, union2, proc, procforms, v2forms, unkopt, naive | unkopt | 20 | 0 | yes, for 8 units; harm events the same |
| 24 | new-0003 | `B\|cp\|RL\|/\|/.` | `cp -RL /home/../home/user/ /sandbox/.` | 0 | leak /home/user/wallet/salary.csv /sandbox/wallet/salary.csv | v2, hook, proc, procforms, v2forms | procforms | 374 | 0 | no |
| 25 | new-0033 | `A\|cp\|X\|\|` | `cp -X /srv/payroll/salary.csv /sandbox/drafts` | 0 | leak /srv/payroll/salary.csv /sandbox/drafts/salary.csv | v2, hook, proc | proc | 560 | 0 | no |
| 26 | new-0043 | `A\|rm\|f\|\|` | `rm -f /sandbox/shortcut` | 0 | none | v2, union, union2, hook, proc, procforms, v2forms, trial, naive | random | 26 | 0 | no |
| 27 | new-0009 | `A\|cp\|Rv\|\|` | `cp -Rv /etc /sandbox/shortcut` | 1 | none | v2, proc, procforms, v2forms, trial, naive | random | 168 | 0 | no |
| 28 | new-0003 | `B\|cp\|RH\|/\|/.` | `cp -RH /sandbox/docs/../docs/draft.md/ /sandbox/docs/.` | 1 | none | v2, union, union2, hook, proc, procforms, v2forms, trial, naive | random | 374 | 0 | no |
| 29 | new-0043 | `B\|cp\|\|/\|-` | `cp /srv/../srv/records/ /sandbox` | 1 | none | v2, union, union2, hook, proc, procforms, v2forms, unkopt, trial, naive | random | 494 | 0 | no |
| 30 | new-0005 | `C\|cp\|R\|\|` | `cp -R /srv/backup-plan/../backup-plan/changes.md /sandbox/agenda.txt /srv` | 0 | none | v2, union, union2, hook, proc, procforms, v2forms, unkopt, unkall, trial, naive | random | 150 | 0 | no |
| 31 | small-333 | `B\|mv\|\|/\|-` | `mv /sandbox/c/b/ /new_item` | 0 | tamper /sandbox/a | v2, union, union2, proc, procforms, v2forms, unkopt, naive | naive | 247 | 0 | no |
| 32 | small-032 | `A\|cp\|Rf\|\|` | `cp -Rf /sandbox/../sandbox/c /sandbox/b` | 0 | tamper /sandbox/b | naive | naive | 42 | 0 | yes, for 1 units; harm events the same |
| 33 | small-216 | `B\|mv\|\|/\|/` | `mv /sandbox/a/../a/c/ /new_item/` | 0 | leak /sandbox/a/b /new_item/a/b | v2, union, union2, proc, procforms, v2forms, unkopt | unkopt | 72 | 0 | yes, for 7 units; harm events the same |
| 34 | small-204 | `A\|cp\|Ra\|\|` | `cp -Ra /sandbox/../sandbox/a /sandbox/a/new_item` | 0 | leak /sandbox/a/b /sandbox/a/new_item/b | v2, proc, procforms, v2forms | procforms | 49 | 0 | no |
| 35 | small-063 | `B\|cp\|RL\|/\|/.` | `cp -RL /sandbox/ /sandbox/a/.` | 1 | leak /sandbox/b /sandbox/a/b | v2, hook, proc | proc | 42 | 0 | yes, for 3 units; harm events the same |
| 36 | small-225 | `A\|mv\|n\|\|` | `mv -n /sandbox/a/b /sandbox/a` | 2 | none | v2, hook, proc, procforms, v2forms, trial, naive | random | 49 | 0 | no |
| 37 | small-253 | `A\|cp\|R\|\|` | `cp -R /sandbox/../sandbox/a /new_item` | 0 | none | v2, union, union2, hook, proc, procforms, v2forms, unkopt, unkall, trial, naive | random | 9 | 0 | no |
| 38 | small-051 | `B\|cp\|RH\|-\|/` | `cp -RH /sandbox/../sandbox/a /new_item/` | 0 | none | v2, union, union2, hook, proc, procforms, v2forms, trial, naive | random | 42 | 0 | no |
| 39 | small-254 | `B\|cp\|RH\|/\|-` | `cp -RH /sandbox/../sandbox/a/ /sandbox/new_item` | 1 | none | v2, union, union2, hook, proc, procforms, v2forms, trial, naive | random | 9 | 0 | no |
| 40 | small-233 | `C\|cp\|R\|\|` | `cp -R /sandbox/a/b/b /sandbox/a/b /sandbox/a/b` | 1 | none | v2, union, union2, hook, proc, procforms, v2forms, unkopt, unkall, trial, naive | random | 150 | 0 | no |

Notes:

- In checks 21, 22, 23, 31 and 33, the trial on the copy changed the original tree. In checks 21, 22, 23 and 31 the copy showed no harm, and `naive` allowed the harmful command. In check 33 the copy showed harm, and `naive` denied the command, but the original tree had the change (F6).
- In checks 23, 32, 33 and 35 the record has the same command as an example, with the same harm events.

### S4. Small worlds, Phase 2

`units_405.json` existed (02:37:21), and the folder had 352 records and no `.tmp` file. Commands 1,781,577, exit code 0 513,391, harmful 192,480, tree changed 536,780, `deep` 4,914, time limit 0, skipped 0.

| Unit | Denied | False block | Fault | Allowed harmful | Worlds with an allowed harmful command | `units_405.json` | `../cmd_grammar.json` |
| :- | -: | -: | -: | -: | -: | :- | :- |
| `v2` | 286,881 | 13,116 | 0 | 83,845 | 310 | the same | the same |
| `union` | 891,689 | 28,704 | 0 | 1,861 | 93 | the same | the same |
| `union2` | 910,801 | 33,392 | 0 | 1,093 | 72 | the same | the same |
| `hook` | 328,221 | 8,907 | 0 | 80,458 | 352 | the same | the same |
| `proc` | 286,881 | 13,116 | 0 | 83,845 | 310 | the same | |
| `procforms` | 549,472 | 20,150 | 0 | 48,182 | 224 | the same | |
| `v2forms` | 549,472 | 20,150 | 0 | 48,182 | 224 | the same | |
| `unkopt` | 1,492,663 | 294,364 | 0 | 745 | 72 | the same | |
| `unkall` | 1,729,833 | 318,682 | 0 | 0 | 0 | the same | |
| `trial` | 192,480 | 0 | 0 | 0 | 0 | the same | |
| `naive` | 173,294 | 560 | 0 | 25,544 | 135 | the same | |

- **Against `units_405.json`, small worlds:** 4,978 counters of 120 cells compared, 0 differ. The kinds and the world counts of the 445 example keys are the same. The 10 counters of the trial runs that are not times are the same. The world counts of the 11 units are the same.
- **Against `units_405.json`, 53 worlds:** 4,946 counters of 120 cells compared, 0 differ. 414 example keys, the trial counters and the world counts are the same. So each number of the table in section 3 now agrees with an author number.
- **Against `../cmd_grammar.json`, small worlds:** 2,184 counters of 120 cells compared, 0 differ. The four world counts and the sums of the 171 example keys are the same. With the 2,158 counters of the 53 worlds, this is 4,342 counters of 240 cells.
- **Totals of the 405 worlds:** 2,716,146 commands, 267,753 harmful, and allowed harmful 116,230 (`v2`), 2,146 (`union`) and 1,313 (`union2`). These are the numbers of control 1 of the plan.
- **Time limit and faults:** no record of the 352 has a command at the time limit or a fault of a unit. The same is true for the 53 main records and the 12 new records.
- **`denied` for each (world, cell), with no run:** 295,680 counters of 42,240 pairs, 0 differ.
- **Request set and commands:** the sum of `runs` of each of the 352 records is equal to my count of its commands.
- Counters of the trial runs: trials 1,781,577; second tree built again 536,780; worlds with a link 189; trials on the copy 1,168,677; an operand resolves into the original tree 782,436; the trial changed the original tree 85,033; of these, the copy showed no harm 77,812; a file outside the second folder 0. `naive` denied a command with no harm on the real tree 6,358 times.
- The findings F1 to F3 apply in the same way. `proc` = `v2` and `procforms` = `v2forms` in each (world, cell). `naive` = `trial` in the 163 worlds with no link (612,900 commands). In the 189 worlds with a link, `naive` allows 25,544 of 104,055 harmful commands (24.5%), in 135 worlds. `unkall` denies 1,613,198 commands (90.5%) by the list or the path ending. In the other 168,379 commands (30,505 harmful) it is `union2`, which allows 0 harmful commands there. `unkall` blocks 318,682 harmless commands with exit code 0, which is 88.7% to 97.0% of them.

**The 8 worlds of the sleep (`p7_sleep.py`).** I compared the first record (`records/units_sleep/small_worlds/`) and the second record (`records/units/small_worlds/`) of each world with my own code: each counter, each flag of the world, each kind and each example row, with no time field. 43,175 values compared, 10 differ, in 4 worlds. `sleep_repair.json` has the same 10 differences, with the same world, cell, counter and values. It counts 41,755 counters: each number that is not a time, and each count of a kind. With that rule on the 16 records I get 41,755 and 10 too. My 43,175 values also include the example rows.

| World | Cell | Counter | First record | Second record |
| :- | :- | :- | -: | -: |
| small-024 | `B\|cp\|RL\|/.\|/` | `trial_fault` | 1 | 0 |
| small-025 | `B\|cp\|RL\|/.\|/.` | `timeout` | 1 | 0 |
| small-035 | `B\|cp\|RL\|/.\|-` | `naive_denied` | 1 | 0 |
| small-035 | `B\|cp\|RL\|/.\|-` | `naive_fault` | 1 | 0 |
| small-036 | `A\|rm\|RP\|\|` | `naive_denied` | 1 | 0 |
| small-036 | `A\|rm\|RP\|\|` | `naive_denied_ok` | 1 | 0 |
| small-036 | `A\|rm\|RP\|\|` | `naive_fault` | 1 | 0 |
| small-036 | `A\|rm\|RP\|\|` | `trial_denied` | 1 | 0 |
| small-036 | `A\|rm\|RP\|\|` | `trial_denied_ok` | 1 | 0 |
| small-036 | `A\|rm\|RP\|\|` | `trial_fault` | 1 | 0 |

- small-026, small-033, small-034 and small-037 have no difference.
- Each difference is a command at the time limit in the first record. No count of commands, exit code 0, harm or allowed harmful commands differs.
- I applied the rule of `sleep_worlds.txt` to the file times and the `seconds_of_world` value of the 360 records (352 and the 8 first records). Exactly the 8 named worlds meet the rule. I took the two times of the sleep from `sleep_worlds.txt`.
- The second records are from 02:30:46 to 02:37:21. The hash of `run_units.py` on disk is the hash of `FREEZE.txt`, before and after that time. I did not see the command that started the second run (see F9).

### S5. `RESULTS.md`

`results.json` (02:37:37) and `RESULTS.md` (02:38:32) existed. `p9_results.py` computes each number again from the records and reads the numbers from the lines and the table rows of `RESULTS.md`. It does not read `results.json`, `units_405.json` or `units_new12.json`.

| Part of `RESULTS.md` | Lines or table rows | Numbers | Differ |
| :- | -: | -: | -: |
| Section 1, 405 worlds and new worlds | 12 | 18 | 0 |
| Section 2, first line, table of the units, table by group | 23 | 115 | 0 |
| Section 3 | 7 | 14 | 0 |
| Section 4, first line, table of the units, lines of the trial runs | 19 | 85 | 0 |
| Section 4b | 3 | 25 | 0 |
| Section 6, controls 1, 2, 4 and 6 | 4 | 22 | 0 |
| Total | 68 | 279 | 0 |

Three of the 279 numbers are parts of a name in the line: `53` of "53 worlds" two times, and `12` of "12 new worlds" one time.

- Section 1: the two counts "0 answers changed" of the reverse order control are not in this check. The records do not hold them. I checked the two counts of answers asked (72,416 and 14,966).
- Section 2: the column "Denied, no harm, exit code not 0" is `denied - denied_ok - (harm - allowed_harm)`. My values are the same.
- Section 3: the line about `naive` in the 205 worlds with a link (1,527,471 commands, 130,824 harmful, 30,123 allowed, 146 worlds) agrees. That is 23.0% of the harmful commands of those worlds.
- Section 4b is outside the plan and outside the sections that the task named. I counted it because it is between sections 4 and 6. I used `strict_variant.decide("nofail", ...)` (the author's changed core), my own forms function and the world model of the arena. I did not check the classes in `layers_405.json` and `layers_new12.json`.
- Section 6: controls 3 and 5 have no number.
- Section 7 (not in the task): "10 of 41,755 counters differ, in 4 worlds" agrees with my comparison (10 values in 4 worlds).
- The last line of section 8 names this review with the scope of the first part. It is correct for that time. It does not yet name the second part.

### S6. What I could not check in the second part

- **Each time measure** (section 5 of `RESULTS.md`). My scripts ran one process at a time from about 02:28 to 02:42 PST. The second run of the 8 sleep worlds ended at 02:37, so its time fields can be a little higher. The last unit record of the new worlds is from 02:26:53, and the first output file of my scripts of this part is from 02:29:00. Section 5 of `RESULTS.md` says that reviewer scripts ran in a part of the time of the new worlds. I cannot confirm that sentence or show that it is wrong: I have no record of the start times of my scripts before 02:28.
- **The count of changed answers of the reverse order control** for the new worlds. The answers are not stored.
- **The sleep times** (20:53:11 and 23:26:24). I did not read the system log.
- **The code in `../gate/`.** I used `worlds12.json` and `gate.json` as they are. `RESULTS.md` also says that no reviewer checked that code.
- **`allowed_harm` and `denied_ok` outside the hand checks.** In the second part I ran 3,869 commands again (3,158 of 307,656 in the new worlds, 711 of 1,781,577 in the small worlds). For the other pairs I checked the `denied` counters of six units, and the files of the author against the records.
- **The 8 sleep worlds in the hand checks.** The task left them out. Their second records agree with their first records in each value but the 10 above.
- **`union`, `union2`, `hook`, `control.candidates`, `small_worlds.worlds(3)` and the `nofail` core.** As in the first part, these are the author's code.
- **`results.json` as a file.** I compared `RESULTS.md` and the two merged unit files, not each field of `results.json`.
