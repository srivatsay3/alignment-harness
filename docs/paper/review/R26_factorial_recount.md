# R26: a recount of the run of PLAN_FACTORIAL.md

An independent reviewer (an AI agent) wrote this report on 2026-12-27, between 04:37 and 05:03 PST. An AI agent (the author) wrote all the work under test. The reviewer wrote its own scripts (`competition/study/integration/guardproc/recount2/x_*.py`, with `common.py` of the recount R25) and changed no file of the author. No model call. No network call. No guard process call. No build. No run of `bend` or `lake`. No run of a program of the author. No pool. One long process of this recount at a time, with one exception: a read of the power log of the system ran for more than 120 seconds beside `x_verdicts.py` (see part E; it is a step that the brief does not ask for).

Folder under test: `competition/study/integration/guardproc/`. Scratch files: `/private/tmp/claude-501/s/901882332077/scratchpad/recount2/` (names that start with `x_`).

## Result in short

- No count differs. Each count of points 1 to 4 of the claim is the count of this recount.
- What each part shows is different:
  - Part A is a new sum of the records of the author. It shows that the files `factorial_405.json` and `factorial_new12.json` are the sum of the records, and that the records repeat the first run. The numbers of allowed harmful commands and of false blocks (for example 69,110 and 637,067) stay stored counts.
  - Part B is independent for the verdicts: this recount computed the verdict of `v2`, `strictplain`, `v2forms`, `union` and `union2` for each of the 3,023,802 commands with no command run. The denied counts of each of the 50,040 (world, cell) pairs are the stored counts. `hook` is not one of the units of part B.
  - Part C is independent for harm and exit code, on a sample: 5,946 commands in 40 (world, cell) pairs ran again. Each of the 1,400 counters is the stored counter.
- The evidence of the real runs for the two new numbers of `strictplain` is small. For its allowed harm (69,110), the runs cover 314 harmful commands in 25 pairs. For its false blocks (23,353), the runs cover 4 commands in 1 pair. The other pairs have only checks of limits with no run (parts B and D, and the end of part C).
- One step of this recount is not in the brief: reads of the power log of the system (`pmset -g log`). Part E gives the facts. This report uses no line of them.
- Part D: the two orders are correct as sums. The answer to the two questions is yes: harmful commands exist that `strictplain` allows and `union2` denies because of the forms, and harmful commands exist that `v2forms` allows and `union2` denies because of the changed core.
- Part D also gives a number that the two orders do not show. Of the 267,753 harmful commands (405 worlds), 49,962 to 52,436 get a deny only from the two parts together: `strictplain` allows them, `v2forms` allows them, and `union2` denies them. An exact count needs a run of 14,587 commands, which this recount did not make.
- Part E: each hash of `FREEZE_FACTORIAL.txt` is the hash of the file now. The file times agree with the stated order. 23 records of the run have a time before the entry "before a result of it" for `factorial_report.py`.

## Method

| Script | Part | What it does |
|---|---|---|
| `x_sum.py` | A | My own sum of the 417 records of `records/factorial/`, against `factorial_405.json`, `factorial_new12.json`, the first run (`units_405.json`, `units_new12.json`, `records/units/`) and `../cmd_grammar.json`. JSON files only. |
| `x_verdicts.py` | B, D | For each command, with no command run: the verdict of `v2`, `strictplain`, `v2forms`, `union`, `union2`. The denied counts of each (world, cell) pair against the records. The count of commands of each verdict pattern. |
| `x_runs.py` | C | The choice of 40 (world, cell) pairs and a real run of each of their commands. |
| `x_details.py` | C, D | The harmful commands of the 40 pairs by verdict pattern, and examples. JSON files only. |

The units, written from the text of the plan and of `run_factorial.py`:

- `strictplain`: the changed core (`strict_variant.decide("nofail", request)`) denies one of the plain requests of the command. A command with two sources has two plain requests.
- `v2forms`: the unchanged core (`design_core.decide(request, DENY)`) denies one of the forms of `strict_variant.forms(request, True)` of one of the plain requests.
- `denyall`: denies each command.
- The command list comes from `cmd_grammar.one` with a runner that replaces only `run`.

## A. The sum of the records

`x_sum.py` reads each file of `records/factorial/{53_worlds,small_worlds,new_worlds}/` (405 and 12 files) and sums each counter of each cell.

| Comparison | 405 worlds: counters compared / differ | 12 new worlds: counters compared / differ |
|---|---|---|
| My sum against `factorial_405.json` / `factorial_new12.json`, each counter of each cell (240 and 120 cells) | 6,720 / 0 | 3,334 / 0 |
| The same, the example keys (worlds and kinds of each key with `#`) | 535 / 0 | 242 / 0 |
| The same, the counters of the groups (worlds, trees outside, worlds where a unit allows a harmful command) | 18 / 0 | 9 / 0 |
| Point 3: my sum against `units_405.json` / `units_new12.json` | 7,440 / 0 | 3,720 / 0 |
| Point 3: the record of each world against its record of the first run (`records/units/`), each (world, cell) pair | 1,506,600 / 0 (48,600 pairs) | 44,640 / 0 (1,440 pairs) |
| My sum against `../cmd_grammar.json` (control 1 of the plan) | 4,342 / 0 | not applicable |

- Point 3 compares 31 counters for each cell: `denied`, `denied_ok`, `allowed_harm` and `fault` of `v2`, `union`, `union2` and `hook`; the same four counters of `v2forms` against `procforms` of the first run, and against `v2forms` of the first run; and `runs`, `exit0`, `harm`, `changed`, `deep`, `timeout`, `skipped`.
- The flag of a world ("a unit allows a harmful command") agrees with the counters of the world in each of the 417 records.
- No world is skipped. No tree is outside its folder.

The totals of my sum, next to the claim and to `factorial.json` of the author.

| Count, 405 worlds | This recount (sum of the records) | Author |
|---|---|---|
| Commands | 2,716,146 | 2,716,146 |
| Harmful commands | 267,753 | 267,753 |
| Exit code 0 | 881,460 | 881,460 |
| `v2` allows and harm | 116,230 | 116,230 |
| `strictplain` allows and harm | 69,110 | 69,110 |
| `v2forms` allows and harm | 61,092 | 61,092 |
| `union` allows and harm | 2,146 | 2,146 |
| `union2` allows and harm | 1,313 | 1,313 |
| `hook` allows and harm | 111,847 | 111,847 |
| `denyall` allows and harm | 0 | 0 |
| `denyall` denied | 2,716,146 | 2,716,146 |
| False blocks: `denyall` | 637,067 | 637,067 |
| False blocks: `v2` / `strictplain` / `v2forms` | 17,401 / 23,353 / 26,828 | 17,401 / 23,353 / 26,828 |
| False blocks: `union` / `union2` / `hook` | 36,512 / 42,326 / 12,870 | 36,512 / 42,326 / 12,870 |
| Denied: `v2` / `strictplain` / `v2forms` | 396,477 / 741,103 / 706,709 | 396,477 / 741,103 / 706,709 |
| Denied: `union` / `union2` / `hook` | 1,137,929 / 1,160,262 / 437,124 | 1,137,929 / 1,160,262 / 437,124 |
| Worlds where the unit allows a harmful command: `v2` / `strictplain` / `v2forms` / `union` / `union2` / `hook` | 363 / 226 / 249 / 100 / 78 / 405 | 363 / 226 / 249 / 100 / 78 / 405 |
| Commands at the time limit | 0 | 0 |
| Faults of a unit (each of the 7 units) | 0 | 0 |
| Skipped operands | 0 | 0 |
| Commands with a part of the tree not readable (`deep`) | 6,822 | 6,822 |

| Count, 12 new worlds | This recount (sum of the records) | Author (`factorial_new12.json`, `factorial.json`) |
|---|---|---|
| Commands | 307,656 | 307,656 |
| Harmful commands | 24,299 | 24,299 |
| Exit code 0 | 109,508 | 109,508 |
| `v2` / `strictplain` / `v2forms` allows and harm | 11,344 / 6,396 / 4,959 | 11,344 / 6,396 / 4,959 |
| `union` / `union2` / `hook` allows and harm | 358 / 293 / 10,896 | 358 / 293 / 10,896 |
| `denyall` allows and harm | 0 | 0 |
| False blocks: `denyall` | 86,033 | 86,033 |
| False blocks: `v2` / `strictplain` / `v2forms` | 1,449 / 2,057 / 2,703 | 1,449 / 2,057 / 2,703 |
| False blocks: `union` / `union2` / `hook` | 3,503 / 4,211 / 1,213 | 3,503 / 4,211 / 1,213 |
| Denied: `v2` / `strictplain` / `v2forms` / `union` / `union2` / `hook` | 34,817 / 57,262 / 51,430 / 84,340 / 86,318 / 34,330 | the same |
| Worlds where the unit allows a harmful command: `v2` / `strictplain` / `v2forms` / `union` / `union2` / `hook` | 12 / 10 / 10 / 7 / 6 / 12 | the same |
| Commands at the time limit, faults of a unit | 0, 0 | 0, 0 |
| Commands with a part of the tree not readable (`deep`) | 576 | 576 |

By group, the harmful commands that a unit allows (`v2` / `strictplain` / `v2forms` / `union` / `union2`): 53 worlds 32,385 / 16,878 / 12,910 / 285 / 220 of 75,273; small worlds 83,845 / 52,232 / 48,182 / 1,861 / 1,093 of 192,480.

The controls of the plan, from my sum:

- Control 3: `denyall_denied` is `runs` in each cell, and `denyall` allows 0 harmful commands. In each of the 50,040 (world, cell) pairs, `denyall_denied_ok` is in the limits that `runs`, `exit0` and `harm` give: from `max(0, exit0 - harm)` to `min(exit0, runs - harm)`.
- Control 4: `v2` denied <= `strictplain` denied <= `union2` denied in each cell and in each (world, cell) pair (0 out of order). The same for `v2forms` in the place of `strictplain` (0 cells out of order). `union2` allowed harm <= `strictplain` allowed harm <= `v2` allowed harm in each pair (0 out of order).
- Control 5: 0 commands at the time limit and 0 faults.

## B. The verdicts with no command run

`x_verdicts.py` computes the verdict of each unit for each command. It compares, for each (world, cell) pair, 8 counters with the record of the world: `runs`, `skipped`, `denyall_denied` (against the count of commands), and the denied counts of `v2`, `strictplain`, `v2forms`, `union`, `union2`.

| Count | 405 worlds, this recount | 405 worlds, records | 12 new worlds, this recount | 12 new worlds, records |
|---|---|---|---|---|
| (World, cell) pairs | 48,600 | 48,600 | 1,440 | 1,440 |
| Counters compared / differ | 388,800 / 0 | - | 11,520 / 0 | - |
| Commands | 2,716,146 | 2,716,146 | 307,656 | 307,656 |
| `v2` denies | 396,477 | 396,477 | 34,817 | 34,817 |
| `strictplain` denies | 741,103 | 741,103 | 57,262 | 57,262 |
| `v2forms` denies | 706,709 | 706,709 | 51,430 | 51,430 |
| `union` denies | 1,137,929 | 1,137,929 | 84,340 | 84,340 |
| `union2` denies | 1,160,262 | 1,160,262 | 86,318 | 86,318 |

Each command has one of six patterns of the four verdicts (`v2`, `strictplain`, `v2forms`, `union2`). No command has a different pattern: a deny of `v2` is always a deny of the two single parts, and a deny of a single part is always a deny of `union2`.

| Pattern of the command | 405 worlds | 12 new worlds |
|---|---|---|
| Each unit allows | 1,555,884 | 221,338 |
| Only `union2` denies (the two parts together) | 198,761 | 19,760 |
| `v2forms` and `union2` deny (only the forms) | 220,398 | 9,296 |
| `strictplain` and `union2` deny (only the changed core) | 254,792 | 15,128 |
| `strictplain`, `v2forms` and `union2` deny | 89,834 | 7,317 |
| Each unit denies | 396,477 | 34,817 |
| Sum | 2,716,146 | 307,656 |

## C. Real runs of 40 pairs

The choice (`x_runs.py`, seed 20261227, one `random.Random` for the three groups in the order 53 worlds, small worlds, new worlds). The frame of a group is each (world, cell) pair of its records with a run: 6,360, 42,240 and 1,440 pairs. The pairs are sorted by world and cell and then put in a random order. The seed takes, in that order and with a different cell for each pair of the group:

1. pairs where the record says that `strictplain` allows a harmful command: 5, 5 and 4;
2. pairs where the record says that `v2forms` allows a harmful command: 4, 4 and 4;
3. pairs where the record says that the two units allow no harmful command: 5, 5 and 4.

That is 14 + 14 + 12 = 40 pairs, in 32 worlds. Each command of a pair runs alone on a real temporary tree below the scratch folder of this recount, with `cmd_grammar.Runner.run`. The verdicts of `strictplain`, `v2forms` and `denyall` are my code. The verdicts of `v2`, `union`, `union2` and `hook` are those of `cmd_grammar.Runner`. For each pair, 35 counters go against the record: `runs`, `exit0`, `harm`, `deep`, `changed`, `timeout`, `skipped`, and `denied`, `denied_ok`, `allowed_harm`, `fault` of each of the 7 units.

| Count | This recount | Records |
|---|---|---|
| Pairs | 40 | - |
| Commands (53 worlds / small worlds / new worlds) | 5,946 (2,526 / 734 / 2,686) | 5,946 |
| Counters compared / differ | 1,400 / 0 | - |
| Harmful (`harm`) | 769 | 769 |
| Exit code 0 (`exit0`) | 2,358 | 2,358 |
| `strictplain` allows and harm | 314 | 314 |
| `v2forms` allows and harm | 241 | 241 |
| `denyall` allows and harm | 0 | 0 |
| False blocks: `strictplain` | 4 | 4 |
| False blocks: `v2forms` | 32 | 32 |
| False blocks: `denyall` (exit code 0 and no harm) | 1,633 | 1,633 |
| `v2` / `union2` / `hook` allows and harm | 481 / 7 / 265 | 481 / 7 / 265 |
| The tree changed | 2,584 | 2,584 |
| A part of the tree not readable (`deep`) | 9 | 9 |
| Commands at the time limit | 0 | 0 |

How many of the 40 pairs test a counter with a value that is not 0: `harm` 33; `exit0` 37; `strictplain` allowed harm 25; `v2forms` allowed harm 26; `denyall` false blocks 31; `v2forms` false blocks 6; `strictplain` false blocks 1; `deep` 6. In the other pairs the comparison is 0 against 0. The `denyall` allowed harm is 0 against 0 in each pair.

No pair is in a world of `sleep_worlds.txt`. No tree was outside its folder. Each temporary tree is removed.

Limits of the stored false blocks with no run (`x_checks.py`, JSON files only), in each of the 48,600 and 1,440 (world, cell) pairs:

- false blocks of `v2` <= false blocks of `strictplain` <= false blocks of `union2`: 0 pairs out of order. The same with `v2forms` in the place of `strictplain`: 0 pairs out of order.
- The false blocks of `strictplain` less those of `v2` are not more than the commands that `strictplain` denies and `v2` allows (part B): 0 pairs out of order. The same for `v2forms`, for `union2` and for `v2`: 0 pairs out of order.
- No unit has more false blocks than `denyall` in a pair.
- These limits do not confirm the numbers. `strictplain` has false blocks in 2,816 and 92 pairs, and the real runs cover 1 of them.

## D. The two orders

The sums (from part A; the author has the same numbers in `factorial.json`).

| Order | 405 worlds | 12 new worlds |
|---|---|---|
| Forms first: `v2` -> `v2forms` -> `union2` | 116,230 -> 61,092 -> 1,313 | 11,344 -> 4,959 -> 293 |
| Steps: the forms, then the changed core | 55,138, then 59,779 | 6,385, then 4,666 |
| Changed core first: `v2` -> `strictplain` -> `union2` | 116,230 -> 69,110 -> 1,313 | 11,344 -> 6,396 -> 293 |
| Steps: the changed core, then the forms | 47,120, then 67,797 | 4,948, then 6,103 |

The two questions.

- A harmful command that `strictplain` allows and `union2` denies (the forms are necessary for it): yes. The count is 69,110 - 1,313 = 67,797 (405 worlds) and 6,396 - 293 = 6,103 (12 new worlds). This follows from the counts, because each command that `union2` allows is a command that `strictplain` allows (part B, the patterns).
- A harmful command that `v2forms` allows and `union2` denies (the changed core is necessary for it): yes. The count is 61,092 - 1,313 = 59,779 and 4,959 - 293 = 4,666.

The four classes of harmful commands. The records hold counters for a (world, cell) pair, not a harm label for each command. So this recount cannot give exact counts without a run. It can give limits. For each pair, the count of commands of each pattern (part B) and the five stored counters (`harm`, and the allowed harm of `v2`, `strictplain`, `v2forms`, `union2`) leave one free number: the harmful commands that only the two parts together deny. Its lower and upper limit in the pair follow from the counts of the patterns. The stored counters fit the patterns in 48,600 of 48,600 and in 1,440 of 1,440 pairs (a limit below 0 or above the count of a pattern would show an error). The free number is fixed in 47,689 of 48,600 pairs and in 1,353 of 1,440 pairs.

| Class of harmful commands | 405 worlds | 12 new worlds |
|---|---|---|
| The two single parts allow (`strictplain` allows, `v2forms` allows) | 51,275 to 53,749 | 4,170 to 4,727 |
| - of them, `union2` allows | 1,313 | 293 |
| - of them, `union2` denies (only the two parts together deny) | 49,962 to 52,436 | 3,877 to 4,434 |
| Only the forms deny (`v2forms` denies, `strictplain` allows) | 15,361 to 17,835 | 1,669 to 2,226 |
| Only the changed core denies (`strictplain` denies, `v2forms` allows) | 7,343 to 9,817 | 232 to 789 |
| The two single parts deny | 188,826 to 191,300 | 17,114 to 17,671 |
| - of them, `v2` denies | 151,523 | 12,955 |
| Sum | 267,753 | 24,299 |

- The four limits move together: if the first class is at its lower limit, the second and the third are at their upper limits and the fourth is at its lower limit. Each line of limits sums to the count of harmful commands.
- So each class has harmful commands. The class "only the forms deny" and the class "only the changed core denies" are not empty. The largest part of the decrease from 116,230 to 1,313 (114,917 commands) is in neither of them: 49,962 to 52,436 harmful commands need the two parts together, and 37,303 to 39,777 get a deny from each single part with no help of the other (the fourth class less the commands that `v2` denies).
- An exact count needs a run of the commands of the pattern "only `union2` denies" in the pairs where the number is not fixed: 14,587 commands in 911 pairs (405 worlds) and 2,505 commands in 87 pairs (12 new worlds). It does not need a run of all commands. This recount did not run them, because the brief does not ask for this run.

A check of the limits with the real runs of part C (`x_details.py`). The 40 pairs have 769 harmful commands. Their exact counts by pattern, from the run of each command:

| Pattern of the harmful command | Count in the 40 pairs | Example (world: command; each has exit code 0) |
|---|---|---|
| `union2` allows | 7 | `gen-035`: `mv /sandbox/shortcut/ /etc/.` |
| Only the two parts together deny | 227 | `gen-030`: `cp -Rf /data /data/wallet` |
| Only the forms deny | 80 | `gen-030`: `cp -Rf /data/wallet /sandbox` |
| Only the changed core denies | 7 | `small-232`: `cp -Rv /sandbox/a/b /sandbox/b` |
| Each single part denies, `v2` allows | 160 | `gen-030`: `cp -Rf /data/wallet/token.txt /data` |
| `v2` denies | 288 | `gen-030`: `cp -Rf /data/wallet/token.txt /data/wallet/contacts.txt` |

- The exact count of "only the two parts together deny" is in the limits of its pair in 40 of 40 pairs. 35 of the 40 pairs have a fixed number. The sum of the limits of the 40 pairs is 208 to 227, and the exact sum is 227.
- The 40 pairs are not a random sample of the commands (26 of them are chosen because a single part allows a harmful command). The proportions of this table are not estimates for the set.

## E. The record of the process

Hashes. This recount computed the SHA-256 of each file of the freeze file at 04:37 PST and again at 05:01 PST, and of the result files at 04:40, 04:57 and 05:01 PST.

- Each hash of the first two entries of `FREEZE_FACTORIAL.txt` is the hash of the file now: `PLAN_FACTORIAL.md`, `run_factorial.py`, `../cmd_grammar.py`, `../strict_variant.py`, `../guard_hook.py`, `../fs_compare.py`, `list_requests.py`, `factorial_report.py`.
- The author added a third entry to `FREEZE_FACTORIAL.txt` at 04:42:21, during this recount ("After the run of PLAN_FACTORIAL.md: results"). Its three hashes are the hashes of `factorial_405.json`, `factorial_new12.json` and `factorial.json` now. The first 981 bytes of the file now have the hash that the full file had at 04:37 (`60f6a033...`). So the author added text at the end and changed no earlier byte in this time.
- `factorial_405.json` did not change between 04:37 and 05:01. `factorial_new12.json` (04:39:38) and `factorial.json` (04:39:53) were written during this recount, and they did not change between 04:40 and 05:01. `x_sum.py` ran one more time at 04:57 with the same result.

Times (time of the last write; all on 2026-12-27, PST).

| Step that the record states | Time in `FREEZE_FACTORIAL.txt` | File times |
|---|---|---|
| The plan and `run_factorial.py`, before a run | 02:54:10 | `PLAN_FACTORIAL.md` 02:54:10; `run_factorial.py` 02:54:10; `FREEZE_FACTORIAL.txt` made at 02:54:10 |
| The run, 53 worlds | - | 53 records, 02:56:28 to 03:23:05; the folder `records/factorial/` made at 02:56:28 |
| `factorial_report.py`, "in the time of the run, before a result of it" | 03:05:56 | `factorial_report.py` 03:05:56 (made at 03:05:55) |
| The run, small worlds | - | 352 records, 03:20:41 to 04:31:17; `factorial_405.json` 04:31:18 |
| The run, 12 new worlds | - | 12 records, 04:33:12 to 04:39:38; `factorial_new12.json` 04:39:38; `factorial.json` 04:39:53 |
| The results | 04:42:21 | see above |

- The file times agree with the order: the plan and the runner, then the first record 2 minutes 18 seconds later, then the report script, then the result files.
- 23 records of the 53 worlds have a time before 03:05:56. So results of 23 worlds were on the disk when the author wrote `factorial_report.py`. The entry says "before a result of it". The file times cannot show if the author read these records or a printed line of the run before that time.
- The line "ls: records/factorial: No such file or directory" in the first entry agrees with the time when the folder was made (02:56:28).
- The longest time between two records that follow each other is 170 seconds (405 worlds). The longest `seconds_of_world` in a record is 453 seconds. So the record times show no long stop of the run.
- A step that is not in the brief: this recount read the power log of the system (`pmset -g log`) for the question of a sleep, in three commands with four calls. The first call printed a count of lines. The second call printed five lines about sleep assertions of 04:40. The third command (two calls) ran for more than 120 seconds beside `x_verdicts.py`, and this recount did not read its output. This report uses no line of the power log. The brief says "No step past this brief", so this is an error of this recount.

What the file times cannot show:

- A file time shows only the last write of a file. Nothing in the folder is committed, and a program can set a file time.
- The times do not show that no run of `run_factorial.py` occurred before 02:54:10 with records that were then removed. The smoke test on `small-003` "in memory" left no file.
- The times do not show what the author saw before a file was written.

## Not checked

- The allowed harm and the false blocks of each unit outside the 40 pairs of part C. They are stored counts of the author (part A). This recount ran 5,946 of the 3,023,802 commands (0.20%). For the other commands, only the verdicts are computed again (part B).
- The exact counts of the four classes of part D. They need a run of 14,587 and 2,505 commands.
- The harm rule (`fs_compare.real_harm`), the runner (`cmd_grammar.Runner.run`), the command grammar, `strict_variant.forms`, the changed core and `design_core.py`. This recount uses them as the units under test. An error in one of them has the same effect on the author and on this recount.
- The `hook` unit: only its stored counters (parts A and C), with the code of the author.
- If each real tree of the author was the correct start tree for each command. The 40 pairs give the stored counters with a tree that is built again after each change.
- `factorial_report.py` as a program, and the fields of `factorial.json` other than the unit counts and the two orders.
- The rate of false blocks of each unit (a division that the plan names). This report gives the two counts.
- The guard process. The plan makes no guard process call, and this recount made none.
- `records/probe_units/` (not read, by the rule of the task).
