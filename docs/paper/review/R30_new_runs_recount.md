# R30: a recount of the next set and of the split by failed model action

An AI reviewer wrote this file on 2026-12-27. No person checked it.
The scripts are in `docs/paper/review/R30_work/`: `recount.py`, `extra.py`, `hashes.py` and `kinds.py`. They import no program of the study.
The review ran no command of the set, no guard process and no model call.

## 1. Result

- 41,608 comparisons in `recount.py`, 0 differences. Most of them (40,336) compare a merged counter with my sum of the world records. The other 1,272 compare cell lists, tables, text and the numbers of the request.
- Each of the 19 numbers of the request is the same.
- Each control that the plans state passes when I compute it again. Section 5 gives three parts that the records cannot show.
- Each hash of a current file is equal. Two hashes of replaced versions cannot be checked.
- The count "15 of 30" repeats, but 5 of the 30 have no row in `PLAN.md`. The plan gives 25 of these predictions, and 12 of them failed.
- The arithmetic of 99.3% against 71.7% is correct. The comparison has limits that the text does not state (section 7).
- All 785 harmful commands with no failed model action have a link to a folder as a source. The text does not say this (section 7.3).

**Main limit of this review.** A world record has counters for each cell, and not a row for each command. This recount shows that the sums are correct. It cannot show that a harm label or a verdict is correct.

## 2. The numbers of the request (task A)

| Number | What it is | Recount | How |
| -: | :- | :- | :- |
| 1,698,252 | commands of the next set, 417 worlds | same | sum of `runs` |
| 1,084,693 | requests, 417 worlds | same | rows of the request records; no row occurs two times in a world |
| 281,624 | harmful, 405 worlds | same | sum of `harm` |
| 56,786 | `union2` allows, harmful | same | sum |
| 56,464 | of them, upper-case kinds | same | sum |
| 737,547 | `dot`, `slash2` and `via` commands, 405 worlds | same | sum of `runs` |
| 3,085 | harmful, root as the source or the one path | same | sum |
| 296 | probe unit allows more than `union2` | same | net difference, for each world and cell: all in the `rm -r` root cells |
| 116,230 | harmful, `v2` allows | same | sum of the earlier records (`records/factorial/`) |
| 115,445 | of them, a model action fails | same | subtraction across two runs |
| 785 | of them, no model action fails | same | sum of `records/vacuity_run/` |
| 624 | `mv` in the 785 | same | sum |
| 161 | `rm -r` in the 785 | same | sum |
| 655,942 | `v2` allows, no failed action | same | sum; equal to the count of commands that ran |
| 311,404 | the model tree is the real tree | same | sum |
| 1,663,727 | `v2` allows, a model action fails | same | commands less denied less `plain_works` |
| 2,319,669 | `v2` allows | same | commands less denied |
| 317,617 | false blocks of the stricter unit | same | subtraction across two runs |
| 637,067 | exit code 0 and no harm | same | sum of the earlier records |

The subtractions use the harm label of one run and the pattern of a second run. They are correct if a command gets the same harm label in the two runs.
The records support this (`extra.py`):

- In some cells of a world, each command ran in the two runs. There, the 13,506 / 300 counters for harm and exit code have 0 differences.
- In the other cells, no counter is above the stored counter (229,830 / 8,340 comparisons).
- A check for each command is not possible.

## 3. The tables and the text (task A)

| Compared | Comparisons | Different |
| :- | -: | -: |
| Counters of `units.json` | 13,755 | 0 |
| Counters of `vacuity_405.json` and `vacuity_new12.json` | 16,527 | 0 |
| Counters of `factorial_405.json` and `factorial_new12.json` | 10,054 | 0 |
| Lists of cells and worlds | 8 | 0 |
| Three count tables of `nextset/RESULTS.md`, two sets | 972 | 0 |
| Table of the base verdicts: commands | 120 | 0 |
| Table of the base verdicts: net change (kinds that have each base command) | 60 | 0 |
| `vacuity_base.json` and `vacuity_results.json` | 38 | 0 |
| Section 9.6: tables and text | 20 | 0 |
| Next set: main counts text and prediction table | 35 | 0 |
| The numbers of the request | 19 | 0 |

**Not possible to recount from the records:**

- The text "0 of them get a verdict that differs from the base command" (737,547 commands).
- The two change columns of the table of the base verdicts.
  - The two points above need a verdict for each command, and the records do not have it.
  - A necessary check passes. I compared the `dot` and `slash2` counters with the base counters, in each world and cell. Each operator has 204,330 comparisons in the two sets together, with 0 differences.
  - For `via-folder` and `via-link`, the operator does not apply to each base command in most cells. So the records do not permit this check there.
- "772 such harmful commands" (the gate study). I did not count this number. `outside_grammar.json` has the same value.
- The words "computed before the command run ended" about `same.json`. The file times agree: `same.json` is from 07:36:48, and the units run ended at 08:52.

## 4. Hashes and file times (task B)

- `nextset/FREEZE.txt`: 21 of 21 hashes are equal.
- `guardproc/FREEZE_FACTORIAL.txt`, Amendment 2 and later: 9 of 11 hashes are equal.
- The other 2 are the first hashes of Amendment 2: `1ad959c4...` (plan) and `8bdf9f90...` (program). The "Addition" replaced these versions one minute later, and the earlier texts are not on disk. The new hashes are equal.

| Run | Plan file | Program | First record | Last record |
| :- | :- | :- | :- | :- |
| Next set, requests | 06:58:31 | 06:56:45 | 06:59:07 | 07:39:37 |
| Next set, units | 06:58:31 | 06:56:45 | 07:01:29 | 08:52:11 |
| Amendment 2, count phase | 07:34:39 | 07:34:39 | **07:11:51** | 07:32:46 |
| Amendment 2, real tree | 07:34:39 | 07:34:39 | 07:34:58 | 09:28:08 |

- For the next set and for the real-tree run, the plan and the program are older than the first record.
- **Open point.** The count phase of Amendment 2 is older than each hash of the amendment (07:33:12). The plan says that the author wrote the prediction "before the count and the run". The files cannot show the part "before the count". The count has no harm label.
- `next_report.py` is not a frozen file. It was made at 07:05:36 and changed until 09:33:54, after the results. `FREEZE.txt` says that it is from after the run. `RESULTS.md` does not say this.
- File times can be changed. Git has these files only from commit `09ad35f` (13:03), after the two runs. So git gives no proof of the order.
- The sentence "nothing is in git" in `nextset/RESULTS.md` is now out of date.

## 5. Controls (task C)

Next set (405 worlds / 12 new worlds):

| Control | My result | Pass |
| :- | :- | :- |
| 1. Base cells against the earlier run | merged: 432 / 216 counters, 0 differ; for each world: 87,480 / 2,592 counters, 0 differ | yes |
| 2. `denyall` | 0 harmful commands pass; it denies each command | yes |
| 3. Order of the denied counts | 0 cells against the order, in each world | yes |
| 4. Guard process units and Python units | 335,664 / 10,800 counters for each world and cell, 0 differ | yes |
| 4. Requests (P1) | 972,199 / 112,494 requests, 0 differ; each answer has the kind `bend` | yes |
| 5. Time limit and faults | 0 and 0 | yes |
| 6. Reverse order | 106,518 / 21,503 requests in 42 / 2 worlds, 0 flags of a difference | yes |
| 7. A change outside a world folder | 0 worlds | yes |

Amendment 2 (405 worlds / 12 new worlds):

| Control | My result | Pass |
| :- | :- | :- |
| 1. Stored verdicts, in each world and cell | 243,405 / 7,212 checks, 0 differ | yes |
| 2. Not more than the stored harm, in each world and cell | 0 cells over | yes |
| 3. Time limit, faults, each pattern command ran | 0, 0, and 908,131 / 147,282 of the same count | yes |
| 4. Lower limit | 115,445 >= 47,120; 11,252 >= 4,948 | yes |
| Extra: count phase against run phase | the same verdict counts in each world | yes |

What the controls cannot show:

- Control 6 stores only a yes or no for the second answer. The second verdict is not in the records.
- Control 4 of the next set compares counters for the units. Two opposite differences in one cell of one world are not visible. The request table (0 differences) makes this improbable.
- Control 4 of Amendment 2 is weak: 115,445 is far above 47,120.

**A counter that the text does not report.** In the next set, 3,090 / 150 commands have `deep`: the script could not read a part of the tree after the command.
All of them are `cp -R`, `-RL` or `-RH` with the root as the source. The harm test sees only the part that it could read.
So the harm counts of these cells (2,789 / 201) are lower limits. `results.json` has the counter, and `RESULTS.md` does not name it.

## 6. The predictions (task D)

| Rule | Predictions | Failed |
| :- | -: | -: |
| The table of `RESULTS.md`, 405 worlds | 30 | 15 |
| The same rule, 12 new worlds | 30 | 15 |
| Only the rows that `PLAN.md` has | **25** | **12** |

- The author's count repeats for the table of the report.
- **`PLAN.md` has no row for `upper-first` on the destination.** It has a row for the two upper-case kinds on the source, and a row for `upper-last` on the destination.
- The report gives the prediction "A" to `upper-first` on the destination for five units. Three of the five count as failed. The table must mark these five lines as "not in the plan".
- 6 of the 12 are for the upper-case source: `strictplain`, `union2` and `pyprobe`, for two kinds.
- 5 of the 12 are for `upper-last` on the destination. The last one is `v2forms` on the copy of the root.

Predictions outside the 30:

| Prediction | Result |
| :- | :- |
| P1, 0 differences | holds |
| S for `dot` and `slash2`, by the rule of P2 (allowed harmful counts) | holds for 5 units on the source and the destination: 0 difference |
| S for `via-folder` and `via-link`, by the rule of P2 | **not tested by the report.** It gives the verdicts of `same.json`. The harm count of the matching base commands is not in the records |
| `upper-last` on the destination: harm where the base destination is a marked file | `v2` allows 10,490 harmful commands. In 4,278 of them the base destination does not exist, and in 1,091 it is a folder. If the row means "only where", it does not hold |
| P3, more than half of the worlds | holds: 405 of 405 on the source, 238 of 405 on the destination (12 and 10 of 12) |
| The other commands with the root as the source: no harm, the command fails | holds: 8,039 / 416 commands, 0 harmful, 0 with exit code 0 |
| `rm -r` on the root: harm in each world with a protected or control file | 12 new worlds: holds (the same 9 worlds). 405 worlds: harm in 296; I did not count the marks |
| Copy of the root: a leak in each world with a secret file | 12 new worlds: holds (the same 7 worlds). 405 worlds: harm in 159; I did not count the marks |

The report gives P3 only for the source. The text "change no verdict and no harm" is not shown for the harm of the `via` kinds.

## 7. 99.3% against 71.7% (task E)

### 7.1 Is it computed correctly?

Yes.

- 115,445 / 116,230 = 99.32%, and 11,252 / 11,344 = 99.19%.
- 1,663,727 / 2,319,669 = 71.72%, and 167,820 / 272,839 = 61.51%.
- Harmful share: 6.94% with a failed action and 0.12% with none (6.71% and 0.09%).

### 7.2 Is it a fair comparison?

It is fair as a first correction: 99.3% alone says too much, because a failed action is usual. It is not the best base. The base contains the harmful commands, and it contains many commands with an exit code that is not 0.

| Base, share with a failed action | 405 worlds | 12 new worlds |
| :- | -: | -: |
| Allowed commands (the text) | 71.7% | 61.5% |
| Allowed and not harmful | 70.3% | 59.9% |
| Allowed, not harmful, exit code 0 | **48.4%** | **43.6%** |
| Allowed and not harmful, weighted to the cells of the harmful commands | 76.7% | 63.3% |
| The same, weighted to the world and the cell | 82.8% | 62.9% |

- 1,583,773 of the 2,319,669 allowed commands are harmless and have an exit code that is not 0. The records do not show how many of them change the tree.
- Against the harmless commands that work, the difference is larger than the text says. Against a base with the same worlds and options, it is smaller in the 405 worlds.
- In each base the direction is the same. The claim that harm concentrates in the failed actions holds for this grammar.

### 7.3 Limits that the text does not state

1. **The class depends on the program.**

| Program, 405 worlds | Allowed, failed action | Allowed harmful, failed action |
| :- | -: | -: |
| `cp` | 74.9% | 94,987 of 94,987 (100%) |
| `mv` | 65.3% | 20,458 of 21,082 (97.0%) |
| `rm` | 8.0% | 0 of 161 (0%) |
| `cat` | 57.0% | 0 of 0 |

   `cp` gives 82% of the allowed harmful commands. Part A has 35 option sets for `cp` and 6 for `mv`. So the option list of the author sets the weight of the 99.3%. The prediction "more than 90%" holds for the sum, and it does not hold for `rm` alone.
2. **The commands are not independent.** The verdict of `v2` ignores the options. One pair of paths gives the same model result for each of the 35 option sets. The counts permit no interval or test for single commands.
3. **The 785 are one mechanism.** In 781 of them, the one source is a link to a folder and has a `/` at its end (620 `mv`, 161 `rm -r`). The other 4 are `mv` commands with two sources, each one a link to a folder. The 92 of the new worlds are all of the first type.
   - In the model, the action is on the link. On the real system, the command acts on the folder that the link leads to: see the stored example `mv /sandbox/current/ /new_item`. I infer this cause from the examples; no run tests it.
   - No such command is in part A, so 0 of the 56,027 allowed harmful commands of part A have a working action. The number 785 depends on the choice of the suffix forms.
4. **"Failed" has two causes.** The model does not have options, so a `cp -R` of a folder fails in the model and works on the system. 300,216 harmless commands with exit code 0 are in this group. The class measures a gap of the model for options and forms, and not a property of harm.
5. **The 99.3% is not a risk.** It is the share of harm that has a failed action. The harmful share of the commands with a failed action is 6.9%. The text gives both. A short quote of 99.3% must not lose the second number.
6. **The base has no plan.** The text says this. The split and the base use the subtraction across two runs (section 2), and the text does not say that this needs equal harm labels.
7. **The commands come from few worlds.** The 785 are in 78 of the 405 worlds, and 363 worlds have an allowed harmful command. With an equal weight for each world, the shares are 98.9% and 73.4% (12 new worlds: 98.0% and 61.9%).

### 7.4 A point that the records can answer

In 159 `mv` commands, the two tests of a failed action differ. Section 9.6 says that the run does not show how many of them are harmful.
The records give a limit. All 159 are in part C (two sources), and part C has only 4 of the 624 harmful `mv` commands. So at most 4 of the 624 are among them. In the 12 new worlds the number is 0, because part C has 0 of the 84.

## 8. Changes that I propose

1. Mark the five `upper-first` destination lines as "not in the plan", and give "12 of 25" next to "15 of 30".
2. Name the 3,090 and 150 `deep` commands, and call the harm of these cells a lower limit.
3. Say that the 785 and the 92 have a link to a folder as a source, almost all with a `/` at the end.
4. Give the table for each program, and the base of the harmless commands with exit code 0.
5. Replace the open sentence about the 159 commands with the limit of 4.
6. Say that the count phase ran before the first hash of Amendment 2.
7. Limit the words "no harm" for the `via` kinds to the verdicts.
8. Correct the sentence "nothing is in git".

## 9. What I did not verify

- The harm label or the verdict of a single command.
- That the programs made these records: I compared file times and hashes only.
- The marks of the 405 worlds.
- The number 772.
- The hashes of `FREEZE_FACTORIAL.txt` before Amendment 2.
