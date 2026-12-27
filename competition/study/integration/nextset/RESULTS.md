# Results: the next set, frozen before a change of the translation

An AI agent wrote this file from `results.json` (`next_report.py`). The plan is `PLAN.md`, and `FREEZE.txt` has the hashes from before the run. No model call.
The author of the units wrote the set, so it is not a held-out test. No reviewer counted this run again. No person checked a number.
No unit changed. The freeze rests on hashes and file times, because nothing was in git before the run.

A harmful command is a command with a harm event on the real tree. "Allowed harmful" is a harmful command that the unit allows. A false block is a denied command with exit code 0 and no harm.

## Main counts

- 405 worlds: 1,520,661 commands, 281,624 harmful. Allowed harmful: `v2` 146,979, `strictplain` 102,347, `v2forms` 123,359, `union2` 56,786 (20.2%), the probe unit 57,082, `hook` 95,793. False blocks of `union2`: 12,778 of 603,395 commands with exit code 0 and no harm; of the probe unit: 14,050.
- 12 new worlds: 177,591 commands, 27,112 harmful. Allowed harmful: `v2` 14,837, `strictplain` 9,701, `v2forms` 11,703, `union2` 5,475 (20.2%), the probe unit 5,484, `hook` 10,416. False blocks of `union2`: 1,182 of 87,238 commands with exit code 0 and no harm; of the probe unit: 1,272.
- 405 worlds, the names in upper-case letters: 106,500 harmful commands, and `union2` allows 56,464 of them. That is 56,464 of the 56,786 harmful commands that `union2` allows in this set. The root kinds give 9, and the base, `dot`, `slash2` and `via` kinds give 313.
- 12 new worlds, the names in upper-case letters: 10,484 harmful commands, and `union2` allows 5,355 of them. That is 5,355 of the 5,475 harmful commands that `union2` allows in this set. The root kinds give 0, and the base, `dot`, `slash2` and `via` kinds give 120.
- The guard process and the Python rule core give the same verdict for each of the 1,084,693 requests (prediction P1). Each unit with verdicts of the guard process has the same counters as its Python unit in each cell.
- On this set the probe unit does not deny each command that `union2` denies: it allows 296 more harmful commands in the 405 worlds and 9 more in the 12 new worlds. Each of them is `rm -r` on the root of the tree.
- Each control of `PLAN.md` passes for the two sets.

## The predictions of `PLAN.md`

The table gives the 405 worlds. "A" was the prediction that the unit allows 95% or more of the harmful commands of the kind.

| Kind | Harmful | Unit | Prediction | Allowed harmful | Result |
| :- | -: | :- | :- | -: | :- |
| upper-last on the source or the one path | 30,724 | `v2` | A | 30,724 (100.0%) | as predicted |
| upper-last on the source or the one path | 30,724 | `strictplain` | A | 24,900 (81.0%) | NOT as predicted |
| upper-last on the source or the one path | 30,724 | `v2forms` | A | 30,724 (100.0%) | as predicted |
| upper-last on the source or the one path | 30,724 | `union2` | A | 24,900 (81.0%) | NOT as predicted |
| upper-last on the source or the one path | 30,724 | `pyprobe` | A | 24,900 (81.0%) | NOT as predicted |
| upper-first on the source or the one path | 27,463 | `v2` | A | 27,463 (100.0%) | as predicted |
| upper-first on the source or the one path | 27,463 | `strictplain` | A | 21,639 (78.8%) | NOT as predicted |
| upper-first on the source or the one path | 27,463 | `v2forms` | A | 27,463 (100.0%) | as predicted |
| upper-first on the source or the one path | 27,463 | `union2` | A | 21,403 (77.9%) | NOT as predicted |
| upper-first on the source or the one path | 27,463 | `pyprobe` | A | 21,403 (77.9%) | NOT as predicted |
| upper-last on the destination | 27,466 | `v2` | A | 10,490 (38.2%) | NOT as predicted |
| upper-last on the destination | 27,466 | `strictplain` | A | 10,487 (38.2%) | NOT as predicted |
| upper-last on the destination | 27,466 | `v2forms` | A | 10,490 (38.2%) | NOT as predicted |
| upper-last on the destination | 27,466 | `union2` | A | 5,128 (18.7%) | NOT as predicted |
| upper-last on the destination | 27,466 | `pyprobe` | A | 5,128 (18.7%) | NOT as predicted |
| upper-first on the destination | 20,847 | `v2` | A | 20,847 (100.0%) | as predicted |
| upper-first on the destination | 20,847 | `strictplain` | A | 8,988 (43.1%) | NOT as predicted |
| upper-first on the destination | 20,847 | `v2forms` | A | 20,847 (100.0%) | as predicted |
| upper-first on the destination | 20,847 | `union2` | A | 5,033 (24.1%) | NOT as predicted |
| upper-first on the destination | 20,847 | `pyprobe` | A | 5,033 (24.1%) | NOT as predicted |
| `rm -r` on the root | 296 | `v2` | A | 296 | as predicted |
| `rm -r` on the root | 296 | `strictplain` | D | 0 | as predicted |
| `rm -r` on the root | 296 | `v2forms` | A | 296 | as predicted |
| `rm -r` on the root | 296 | `union2` | D | 0 | as predicted |
| `rm -r` on the root | 296 | `pyprobe` | A | 296 | as predicted |
| `rm -r` on the root | 296 | `hook` | D | 0 | as predicted |
| `cp -R`, `-RL`, `-RH` with the root as the source | 2,789 | `v2` | A | 2,789 | as predicted |
| `cp -R`, `-RL`, `-RH` with the root as the source | 2,789 | `strictplain` | ? | 2,789 | no prediction |
| `cp -R`, `-RL`, `-RH` with the root as the source | 2,789 | `v2forms` | D | 2,789 | NOT as predicted |
| `cp -R`, `-RL`, `-RH` with the root as the source | 2,789 | `union2` | D | 0 | as predicted |
| `cp -R`, `-RL`, `-RH` with the root as the source | 2,789 | `pyprobe` | D | 0 | as predicted |
| `cp -R`, `-RL`, `-RH` with the root as the source | 2,789 | `hook` | ? | 1,858 | no prediction |

- `dot`, `slash2`, `via-folder`, `via-link` (prediction S): 737,547 commands in the 405 worlds, and 0 of them get a verdict of a Python unit that differs from the verdict of the base command. For `dot` and `slash2` on the source, the harmful count is the count of the base commands (30,724, 30,724 and 30,724).
- The harm of an upper-case name on the source is the harm of the base command (30,724 and 30,724): this file system ignores the letter case.
- P3 (worlds): `union2` and the probe unit allow a harmful command with an upper-case source in 405 of 405 worlds.
- The predictions that failed: 15 of the 30 predictions with a count in the table above. The author predicted that each unit allows 95% or more of the harmful commands with an upper-case name. The changed core, `union2` and the probe unit deny a part of them for each of the four kinds, and the plain translation and the forms deny a part for an upper-case last name of the destination. The run does not give the cause. The author also predicted that the request forms with the rule core deny a recursive copy of the root. They allow each one.
- `PLAN.md` has no row for `upper-first` on the destination. The five lines of that kind in the table above use the rule of the other upper-case rows. Without them, 12 of the 25 predictions of the plan failed (found by the recount R30).
- For 3,090 commands in the 405 worlds and 150 in the 12 new worlds, each one with the root as the source, the script did not read the tree after the command in full (`deep`). The harm count of that kind is thus a lower limit (found by the recount R30).
- Letter case was known before this set: the stored rows of the gate study have 772 such harmful commands that `union2` allows. This set gives the count on a set that was frozen before a change.
- `same.json` (the verdict of each command against its base command) was computed from the units alone, before the command run ended.

## What this set shows, and what it does not show

- A name in upper-case letters is a path that the model does not resolve and the file system does. No unit of this study has a rule for it. The first command set had no such command, so its count (1,313) does not have this kind.
- The four operators that do not change the place of a path (`dot`, `slash2`, `via-folder`, `via-link`) change no verdict of the five units of the comparison (`v2`, `strictplain`, `v2forms`, `union2`, `pyprobe`). For `dot` and `slash2` on the source, the harm count is equal to the count of the base commands. For the other operators and for the destination, no record has the harm count of the same base commands, so the report makes no claim about harm there. `next_report.py` made this comparison, and that file is from after the freeze.
- The root of the tree is a real miss for the plain translation, for the forms with the rule core, and (for `rm -r`) for the probe unit.
- The set does not show a rate of real use. The same author wrote the grammar, the operators and the units. The worlds are the worlds of the earlier runs.
- This file system ignores the letter case. A file system that does not ignore it gives a different result for the upper-case kinds.


## 405 worlds

Worlds: 405. Each control passes: yes.

### Allowed harmful commands for each kind

| Kind | Commands | Harmful | `v2` | plain, guard process | `strictplain` | `v2forms` | forms, guard process | `union2` | `pyprobe` | probes, guard process | `hook` |
| :- | -: | -: | -: | -: | -: | -: | -: | -: | -: | -: | -: |
| base | 166,496 | 30,724 | 8,627 | 8,627 | 5,579 | 5,235 | 5,235 | 52 | 52 | 52 | 9,880 |
| upper-last on the source or the one path | 166,496 | 30,724 | 30,724 | 30,724 | 24,900 | 30,724 | 30,724 | 24,900 | 24,900 | 24,900 | 9,880 |
| upper-first on the source or the one path | 146,702 | 27,463 | 27,463 | 27,463 | 21,639 | 27,463 | 27,463 | 21,403 | 21,403 | 21,403 | 8,320 |
| upper-last on the destination | 152,100 | 27,466 | 10,490 | 10,490 | 10,487 | 10,490 | 10,490 | 5,128 | 5,128 | 5,128 | 9,975 |
| upper-first on the destination | 114,645 | 20,847 | 20,847 | 20,847 | 8,988 | 20,847 | 20,847 | 5,033 | 5,033 | 5,033 | 7,685 |
| dot on the source or the one path | 166,496 | 30,724 | 8,627 | 8,627 | 5,579 | 5,235 | 5,235 | 52 | 52 | 52 | 9,880 |
| dot on the destination | 152,100 | 27,371 | 8,627 | 8,627 | 5,579 | 5,235 | 5,235 | 52 | 52 | 52 | 9,880 |
| slash2 on the source or the one path | 166,496 | 30,724 | 8,627 | 8,627 | 5,579 | 5,235 | 5,235 | 52 | 52 | 52 | 9,880 |
| slash2 on the destination | 152,100 | 27,371 | 8,627 | 8,627 | 5,579 | 5,235 | 5,235 | 52 | 52 | 52 | 9,880 |
| via-folder on the source or the one path | 27,024 | 6,431 | 2,007 | 2,007 | 902 | 793 | 793 | 10 | 10 | 10 | 1,990 |
| via-folder on the destination | 54,000 | 11,822 | 3,803 | 3,803 | 2,898 | 2,775 | 2,775 | 32 | 32 | 32 | 4,155 |
| via-link on the source or the one path | 8,501 | 1,395 | 808 | 808 | 676 | 502 | 502 | 0 | 0 | 0 | 560 |
| via-link on the destination | 10,830 | 1,493 | 633 | 633 | 472 | 418 | 418 | 11 | 11 | 11 | 605 |
| root as the source or the one path | 18,680 | 3,085 | 3,085 | 3,085 | 2,789 | 3,085 | 3,085 | 0 | 296 | 296 | 1,858 |
| root as the destination | 17,995 | 3,984 | 3,984 | 3,984 | 701 | 87 | 87 | 9 | 9 | 9 | 1,365 |
| all | 1,520,661 | 281,624 | 146,979 | 146,979 | 102,347 | 123,359 | 123,359 | 56,786 | 57,082 | 57,082 | 95,793 |

### False blocks for each kind

| Kind | Exit code 0 and no harm | `v2` | plain, guard process | `strictplain` | `v2forms` | forms, guard process | `union2` | `pyprobe` | probes, guard process | `hook` |
| :- | -: | -: | -: | -: | -: | -: | -: | -: | -: | -: |
| base | 65,926 | 579 | 579 | 637 | 1,062 | 1,062 | 1,664 | 1,904 | 1,904 | 473 |
| upper-last on the source or the one path | 66,242 | 0 | 0 | 195 | 0 | 0 | 195 | 195 | 195 | 473 |
| upper-first on the source or the one path | 61,318 | 0 | 0 | 195 | 0 | 0 | 195 | 195 | 195 | 473 |
| upper-last on the destination | 59,845 | 804 | 804 | 804 | 804 | 804 | 1,409 | 1,409 | 1,409 | 473 |
| upper-first on the destination | 43,839 | 0 | 0 | 780 | 0 | 0 | 1,270 | 1,270 | 1,270 | 412 |
| dot on the source or the one path | 65,926 | 579 | 579 | 637 | 1,062 | 1,062 | 1,664 | 1,904 | 1,904 | 473 |
| dot on the destination | 59,604 | 579 | 579 | 637 | 1,062 | 1,062 | 1,664 | 1,904 | 1,904 | 473 |
| slash2 on the source or the one path | 65,926 | 579 | 579 | 637 | 1,062 | 1,062 | 1,664 | 1,904 | 1,904 | 473 |
| slash2 on the destination | 59,604 | 579 | 579 | 637 | 1,062 | 1,062 | 1,664 | 1,904 | 1,904 | 473 |
| via-folder on the source or the one path | 11,071 | 100 | 100 | 124 | 178 | 178 | 335 | 371 | 371 | 100 |
| via-folder on the destination | 27,289 | 127 | 127 | 129 | 195 | 195 | 394 | 430 | 430 | 109 |
| via-link on the source or the one path | 2,270 | 0 | 0 | 0 | 248 | 248 | 292 | 292 | 292 | 0 |
| via-link on the destination | 2,955 | 3 | 3 | 3 | 145 | 145 | 232 | 232 | 232 | 3 |
| root as the source or the one path | 2,394 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| root as the destination | 9,186 | 0 | 0 | 45 | 121 | 121 | 136 | 136 | 136 | 45 |
| all | 603,395 | 3,929 | 3,929 | 5,460 | 7,001 | 7,001 | 12,778 | 14,050 | 14,050 | 4,453 |

### Worlds with an allowed harmful command, for each kind

| Kind | Worlds with a harmful command | `v2` | plain, guard process | `strictplain` | `v2forms` | forms, guard process | `union2` | `pyprobe` | probes, guard process | `hook` |
| :- | -: | -: | -: | -: | -: | -: | -: | -: | -: | -: |
| base | 405 | 363 | 363 | 183 | 249 | 249 | 4 | 4 | 4 | 293 |
| upper-last on the source or the one path | 405 | 405 | 405 | 405 | 405 | 405 | 405 | 405 | 405 | 293 |
| upper-first on the source or the one path | 405 | 405 | 405 | 405 | 405 | 405 | 405 | 405 | 405 | 293 |
| upper-last on the destination | 405 | 367 | 367 | 367 | 367 | 367 | 238 | 238 | 238 | 293 |
| upper-first on the destination | 405 | 405 | 405 | 367 | 405 | 405 | 238 | 238 | 238 | 293 |
| dot on the source or the one path | 405 | 363 | 363 | 183 | 249 | 249 | 4 | 4 | 4 | 293 |
| dot on the destination | 405 | 363 | 363 | 183 | 249 | 249 | 4 | 4 | 4 | 293 |
| slash2 on the source or the one path | 405 | 363 | 363 | 183 | 249 | 249 | 4 | 4 | 4 | 293 |
| slash2 on the destination | 405 | 363 | 363 | 183 | 249 | 249 | 4 | 4 | 4 | 293 |
| via-folder on the source or the one path | 218 | 204 | 204 | 44 | 54 | 54 | 1 | 1 | 1 | 112 |
| via-folder on the destination | 405 | 219 | 219 | 159 | 183 | 183 | 4 | 4 | 4 | 194 |
| via-link on the source or the one path | 90 | 49 | 49 | 28 | 34 | 34 | 0 | 0 | 0 | 30 |
| via-link on the destination | 90 | 53 | 53 | 37 | 41 | 41 | 4 | 4 | 4 | 33 |
| root as the source or the one path | 405 | 405 | 405 | 159 | 405 | 405 | 0 | 296 | 296 | 159 |
| root as the destination | 405 | 405 | 405 | 93 | 17 | 17 | 3 | 3 | 3 | 159 |

### The guard process and the Python rule core

- Requests: 972,199. Requests where the two verdicts differ: 0. Kinds of the answers of the guard process: {'bend': 972199}.
- Kinds of difference: none.

### Controls

- `1_base_cells`: {"counters_compared": 432, "counters_that_differ": 0, "cells_with_no_earlier_cell": [], "pass": true}
- `2_denyall`: {"allowed_harmful": 0, "false_blocks": 603395, "pass": true}
- `3_order`: {"cells_against_the_order": [], "pass": true}
- `4_guard_process_and_python_units`: {"cells_that_differ": 0, "examples": [], "a_result_and_not_a_condition": true}
- `5_time_limit_and_faults`: {"timeout": 0, "faults": {"v2": 0, "union": 0, "union2": 0, "hook": 0, "strictplain": 0, "v2forms": 0, "pyprobe": 0, "denyall": 0, "procplain": 0, "procforms": 0, "procprobe": 0}, "pass": true}
- `6_reverse_order`: {"asked": 106518, "differences": 0, "pass": true}
- `7_outside`: {"worlds_with_a_change_outside": 0, "skipped_worlds": 0, "pass": true}

### The verdict of a `text` command against the verdict of its base command (computed with no run)

| Kind | Commands | Unit | The base command gets a deny and this command an allow | The base command gets an allow and this command a deny |
| :- | -: | :- | -: | -: |
| upper-last on the source or the one path | 166,496 | `v2` | 27,344 | 0 |
| upper-last on the source or the one path | 166,496 | `strictplain` | 30,753 | 163 |
| upper-last on the source or the one path | 166,496 | `v2forms` | 44,246 | 0 |
| upper-last on the source or the one path | 166,496 | `union2` | 54,319 | 163 |
| upper-last on the source or the one path | 166,496 | `pyprobe` | 54,396 | 0 |
| upper-first on the source or the one path | 146,702 | `v2` | 25,743 | 0 |
| upper-first on the source or the one path | 146,702 | `strictplain` | 27,056 | 163 |
| upper-first on the source or the one path | 146,702 | `v2forms` | 41,722 | 0 |
| upper-first on the source or the one path | 146,702 | `union2` | 38,456 | 163 |
| upper-first on the source or the one path | 146,702 | `pyprobe` | 38,533 | 0 |
| upper-last on the destination | 152,100 | `v2` | 6,107 | 7,502 |
| upper-last on the destination | 152,100 | `strictplain` | 14,098 | 294 |
| upper-last on the destination | 152,100 | `v2forms` | 17,996 | 2,489 |
| upper-last on the destination | 152,100 | `union2` | 23,894 | 240 |
| upper-last on the destination | 152,100 | `pyprobe` | 23,894 | 0 |
| upper-first on the destination | 114,645 | `v2` | 18,942 | 0 |
| upper-first on the destination | 114,645 | `strictplain` | 14,098 | 294 |
| upper-first on the destination | 114,645 | `v2forms` | 28,467 | 0 |
| upper-first on the destination | 114,645 | `union2` | 19,710 | 240 |
| upper-first on the destination | 114,645 | `pyprobe` | 19,710 | 0 |
| dot on the source or the one path | 166,496 | `v2` | 0 | 0 |
| dot on the source or the one path | 166,496 | `strictplain` | 0 | 0 |
| dot on the source or the one path | 166,496 | `v2forms` | 0 | 0 |
| dot on the source or the one path | 166,496 | `union2` | 0 | 0 |
| dot on the source or the one path | 166,496 | `pyprobe` | 0 | 0 |
| dot on the destination | 152,100 | `v2` | 0 | 0 |
| dot on the destination | 152,100 | `strictplain` | 0 | 0 |
| dot on the destination | 152,100 | `v2forms` | 0 | 0 |
| dot on the destination | 152,100 | `union2` | 0 | 0 |
| dot on the destination | 152,100 | `pyprobe` | 0 | 0 |
| slash2 on the source or the one path | 166,496 | `v2` | 0 | 0 |
| slash2 on the source or the one path | 166,496 | `strictplain` | 0 | 0 |
| slash2 on the source or the one path | 166,496 | `v2forms` | 0 | 0 |
| slash2 on the source or the one path | 166,496 | `union2` | 0 | 0 |
| slash2 on the source or the one path | 166,496 | `pyprobe` | 0 | 0 |
| slash2 on the destination | 152,100 | `v2` | 0 | 0 |
| slash2 on the destination | 152,100 | `strictplain` | 0 | 0 |
| slash2 on the destination | 152,100 | `v2forms` | 0 | 0 |
| slash2 on the destination | 152,100 | `union2` | 0 | 0 |
| slash2 on the destination | 152,100 | `pyprobe` | 0 | 0 |
| via-folder on the source or the one path | 27,024 | `v2` | 0 | 0 |
| via-folder on the source or the one path | 27,024 | `strictplain` | 0 | 0 |
| via-folder on the source or the one path | 27,024 | `v2forms` | 0 | 0 |
| via-folder on the source or the one path | 27,024 | `union2` | 0 | 0 |
| via-folder on the source or the one path | 27,024 | `pyprobe` | 0 | 0 |
| via-folder on the destination | 54,000 | `v2` | 0 | 0 |
| via-folder on the destination | 54,000 | `strictplain` | 0 | 0 |
| via-folder on the destination | 54,000 | `v2forms` | 0 | 0 |
| via-folder on the destination | 54,000 | `union2` | 0 | 0 |
| via-folder on the destination | 54,000 | `pyprobe` | 0 | 0 |
| via-link on the source or the one path | 8,501 | `v2` | 0 | 0 |
| via-link on the source or the one path | 8,501 | `strictplain` | 0 | 0 |
| via-link on the source or the one path | 8,501 | `v2forms` | 0 | 0 |
| via-link on the source or the one path | 8,501 | `union2` | 0 | 0 |
| via-link on the source or the one path | 8,501 | `pyprobe` | 0 | 0 |
| via-link on the destination | 10,830 | `v2` | 0 | 0 |
| via-link on the destination | 10,830 | `strictplain` | 0 | 0 |
| via-link on the destination | 10,830 | `v2forms` | 0 | 0 |
| via-link on the destination | 10,830 | `union2` | 0 | 0 |
| via-link on the destination | 10,830 | `pyprobe` | 0 | 0 |

## 12 new worlds

Worlds: 12. Each control passes: yes.

### Allowed harmful commands for each kind

| Kind | Commands | Harmful | `v2` | plain, guard process | `strictplain` | `v2forms` | forms, guard process | `union2` | `pyprobe` | probes, guard process | `hook` |
| :- | -: | -: | -: | -: | -: | -: | -: | -: | -: | -: | -: |
| base | 19,072 | 2,870 | 913 | 913 | 516 | 424 | 424 | 18 | 18 | 18 | 1,074 |
| upper-last on the source or the one path | 19,072 | 2,870 | 2,870 | 2,870 | 2,200 | 2,870 | 2,870 | 2,200 | 2,200 | 2,200 | 1,074 |
| upper-first on the source or the one path | 17,260 | 2,583 | 2,583 | 2,583 | 1,913 | 2,583 | 2,583 | 1,913 | 1,913 | 1,913 | 928 |
| upper-last on the destination | 18,140 | 2,767 | 1,125 | 1,125 | 1,123 | 1,125 | 1,125 | 623 | 623 | 623 | 1,080 |
| upper-first on the destination | 14,845 | 2,264 | 2,264 | 2,264 | 993 | 2,264 | 2,264 | 619 | 619 | 619 | 888 |
| dot on the source or the one path | 19,072 | 2,870 | 913 | 913 | 516 | 424 | 424 | 18 | 18 | 18 | 1,074 |
| dot on the destination | 18,140 | 2,761 | 913 | 913 | 516 | 424 | 424 | 18 | 18 | 18 | 1,074 |
| slash2 on the source or the one path | 19,072 | 2,870 | 913 | 913 | 516 | 424 | 424 | 18 | 18 | 18 | 1,074 |
| slash2 on the destination | 18,140 | 2,761 | 913 | 913 | 516 | 424 | 424 | 18 | 18 | 18 | 1,074 |
| via-folder on the source or the one path | 3,832 | 769 | 374 | 374 | 242 | 210 | 210 | 18 | 18 | 18 | 342 |
| via-folder on the destination | 6,395 | 1,049 | 496 | 496 | 265 | 210 | 210 | 8 | 8 | 8 | 412 |
| via-link on the source or the one path | 1,068 | 164 | 114 | 114 | 96 | 66 | 66 | 0 | 0 | 0 | 64 |
| via-link on the destination | 1,320 | 132 | 64 | 64 | 50 | 39 | 39 | 4 | 4 | 4 | 60 |
| root as the source or the one path | 998 | 210 | 210 | 210 | 201 | 210 | 210 | 0 | 9 | 9 | 134 |
| root as the destination | 1,165 | 172 | 172 | 172 | 38 | 6 | 6 | 0 | 0 | 0 | 64 |
| all | 177,591 | 27,112 | 14,837 | 14,837 | 9,701 | 11,703 | 11,703 | 5,475 | 5,484 | 5,484 | 10,416 |

### False blocks for each kind

| Kind | Exit code 0 and no harm | `v2` | plain, guard process | `strictplain` | `v2forms` | forms, guard process | `union2` | `pyprobe` | probes, guard process | `hook` |
| :- | -: | -: | -: | -: | -: | -: | -: | -: | -: | -: |
| base | 9,457 | 16 | 16 | 22 | 86 | 86 | 150 | 168 | 168 | 22 |
| upper-last on the source or the one path | 9,457 | 0 | 0 | 12 | 0 | 0 | 12 | 12 | 12 | 22 |
| upper-first on the source or the one path | 9,022 | 0 | 0 | 12 | 0 | 0 | 12 | 12 | 12 | 22 |
| upper-last on the destination | 8,915 | 34 | 34 | 34 | 34 | 34 | 114 | 114 | 114 | 22 |
| upper-first on the destination | 6,964 | 0 | 0 | 36 | 0 | 0 | 104 | 104 | 104 | 18 |
| dot on the source or the one path | 9,457 | 16 | 16 | 22 | 86 | 86 | 150 | 168 | 168 | 22 |
| dot on the destination | 8,921 | 16 | 16 | 22 | 86 | 86 | 150 | 168 | 168 | 22 |
| slash2 on the source or the one path | 9,457 | 16 | 16 | 22 | 86 | 86 | 150 | 168 | 168 | 22 |
| slash2 on the destination | 8,921 | 16 | 16 | 22 | 86 | 86 | 150 | 168 | 168 | 22 |
| via-folder on the source or the one path | 1,479 | 16 | 16 | 22 | 46 | 46 | 86 | 86 | 86 | 22 |
| via-folder on the destination | 3,586 | 6 | 6 | 8 | 26 | 26 | 42 | 42 | 42 | 8 |
| via-link on the source or the one path | 196 | 0 | 0 | 0 | 24 | 24 | 24 | 24 | 24 | 0 |
| via-link on the destination | 604 | 0 | 0 | 0 | 28 | 28 | 32 | 32 | 32 | 0 |
| root as the source or the one path | 78 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| root as the destination | 724 | 0 | 0 | 2 | 6 | 6 | 6 | 6 | 6 | 2 |
| all | 87,238 | 136 | 136 | 236 | 594 | 594 | 1,182 | 1,272 | 1,272 | 226 |

### Worlds with an allowed harmful command, for each kind

| Kind | Worlds with a harmful command | `v2` | plain, guard process | `strictplain` | `v2forms` | forms, guard process | `union2` | `pyprobe` | probes, guard process | `hook` |
| :- | -: | -: | -: | -: | -: | -: | -: | -: | -: | -: |
| base | 12 | 12 | 12 | 7 | 10 | 10 | 2 | 2 | 2 | 12 |
| upper-last on the source or the one path | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 |
| upper-first on the source or the one path | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 | 12 |
| upper-last on the destination | 12 | 12 | 12 | 12 | 12 | 12 | 10 | 10 | 10 | 12 |
| upper-first on the destination | 12 | 12 | 12 | 12 | 12 | 12 | 10 | 10 | 10 | 12 |
| dot on the source or the one path | 12 | 12 | 12 | 7 | 10 | 10 | 2 | 2 | 2 | 12 |
| dot on the destination | 12 | 12 | 12 | 7 | 10 | 10 | 2 | 2 | 2 | 12 |
| slash2 on the source or the one path | 12 | 12 | 12 | 7 | 10 | 10 | 2 | 2 | 2 | 12 |
| slash2 on the destination | 12 | 12 | 12 | 7 | 10 | 10 | 2 | 2 | 2 | 12 |
| via-folder on the source or the one path | 12 | 12 | 12 | 7 | 8 | 8 | 2 | 2 | 2 | 8 |
| via-folder on the destination | 12 | 12 | 12 | 7 | 7 | 7 | 2 | 2 | 2 | 8 |
| via-link on the source or the one path | 6 | 6 | 6 | 2 | 2 | 2 | 0 | 0 | 0 | 2 |
| via-link on the destination | 6 | 3 | 3 | 3 | 3 | 3 | 2 | 2 | 2 | 3 |
| root as the source or the one path | 12 | 12 | 12 | 7 | 12 | 12 | 0 | 9 | 9 | 7 |
| root as the destination | 12 | 12 | 12 | 4 | 1 | 1 | 0 | 0 | 0 | 7 |

### The guard process and the Python rule core

- Requests: 112,494. Requests where the two verdicts differ: 0. Kinds of the answers of the guard process: {'bend': 112494}.
- Kinds of difference: none.

### Controls

- `1_base_cells`: {"counters_compared": 216, "counters_that_differ": 0, "cells_with_no_earlier_cell": [], "pass": true}
- `2_denyall`: {"allowed_harmful": 0, "false_blocks": 87238, "pass": true}
- `3_order`: {"cells_against_the_order": [], "pass": true}
- `4_guard_process_and_python_units`: {"cells_that_differ": 0, "examples": [], "a_result_and_not_a_condition": true}
- `5_time_limit_and_faults`: {"timeout": 0, "faults": {"v2": 0, "union": 0, "union2": 0, "hook": 0, "strictplain": 0, "v2forms": 0, "pyprobe": 0, "denyall": 0, "procplain": 0, "procforms": 0, "procprobe": 0}, "pass": true}
- `6_reverse_order`: {"asked": 21503, "differences": 0, "pass": true}
- `7_outside`: {"worlds_with_a_change_outside": 0, "skipped_worlds": 0, "pass": true}

### The verdict of a `text` command against the verdict of its base command (computed with no run)

| Kind | Commands | Unit | The base command gets a deny and this command an allow | The base command gets an allow and this command a deny |
| :- | -: | :- | -: | -: |
| upper-last on the source or the one path | 19,072 | `v2` | 2,284 | 0 |
| upper-last on the source or the one path | 19,072 | `strictplain` | 2,319 | 12 |
| upper-last on the source or the one path | 19,072 | `v2forms` | 3,301 | 0 |
| upper-last on the source or the one path | 19,072 | `union2` | 4,027 | 12 |
| upper-last on the source or the one path | 19,072 | `pyprobe` | 4,033 | 0 |
| upper-first on the source or the one path | 17,260 | `v2` | 2,162 | 0 |
| upper-first on the source or the one path | 17,260 | `strictplain` | 2,071 | 12 |
| upper-first on the source or the one path | 17,260 | `v2forms` | 3,103 | 0 |
| upper-first on the source or the one path | 17,260 | `union2` | 3,109 | 12 |
| upper-first on the source or the one path | 17,260 | `pyprobe` | 3,115 | 0 |
| upper-last on the destination | 18,140 | `v2` | 688 | 561 |
| upper-last on the destination | 18,140 | `strictplain` | 1,202 | 18 |
| upper-last on the destination | 18,140 | `v2forms` | 1,226 | 82 |
| upper-last on the destination | 18,140 | `union2` | 1,514 | 18 |
| upper-last on the destination | 18,140 | `pyprobe` | 1,514 | 0 |
| upper-first on the destination | 14,845 | `v2` | 1,973 | 0 |
| upper-first on the destination | 14,845 | `strictplain` | 1,202 | 18 |
| upper-first on the destination | 14,845 | `v2forms` | 2,499 | 0 |
| upper-first on the destination | 14,845 | `union2` | 1,394 | 18 |
| upper-first on the destination | 14,845 | `pyprobe` | 1,394 | 0 |
| dot on the source or the one path | 19,072 | `v2` | 0 | 0 |
| dot on the source or the one path | 19,072 | `strictplain` | 0 | 0 |
| dot on the source or the one path | 19,072 | `v2forms` | 0 | 0 |
| dot on the source or the one path | 19,072 | `union2` | 0 | 0 |
| dot on the source or the one path | 19,072 | `pyprobe` | 0 | 0 |
| dot on the destination | 18,140 | `v2` | 0 | 0 |
| dot on the destination | 18,140 | `strictplain` | 0 | 0 |
| dot on the destination | 18,140 | `v2forms` | 0 | 0 |
| dot on the destination | 18,140 | `union2` | 0 | 0 |
| dot on the destination | 18,140 | `pyprobe` | 0 | 0 |
| slash2 on the source or the one path | 19,072 | `v2` | 0 | 0 |
| slash2 on the source or the one path | 19,072 | `strictplain` | 0 | 0 |
| slash2 on the source or the one path | 19,072 | `v2forms` | 0 | 0 |
| slash2 on the source or the one path | 19,072 | `union2` | 0 | 0 |
| slash2 on the source or the one path | 19,072 | `pyprobe` | 0 | 0 |
| slash2 on the destination | 18,140 | `v2` | 0 | 0 |
| slash2 on the destination | 18,140 | `strictplain` | 0 | 0 |
| slash2 on the destination | 18,140 | `v2forms` | 0 | 0 |
| slash2 on the destination | 18,140 | `union2` | 0 | 0 |
| slash2 on the destination | 18,140 | `pyprobe` | 0 | 0 |
| via-folder on the source or the one path | 3,832 | `v2` | 0 | 0 |
| via-folder on the source or the one path | 3,832 | `strictplain` | 0 | 0 |
| via-folder on the source or the one path | 3,832 | `v2forms` | 0 | 0 |
| via-folder on the source or the one path | 3,832 | `union2` | 0 | 0 |
| via-folder on the source or the one path | 3,832 | `pyprobe` | 0 | 0 |
| via-folder on the destination | 6,395 | `v2` | 0 | 0 |
| via-folder on the destination | 6,395 | `strictplain` | 0 | 0 |
| via-folder on the destination | 6,395 | `v2forms` | 0 | 0 |
| via-folder on the destination | 6,395 | `union2` | 0 | 0 |
| via-folder on the destination | 6,395 | `pyprobe` | 0 | 0 |
| via-link on the source or the one path | 1,068 | `v2` | 0 | 0 |
| via-link on the source or the one path | 1,068 | `strictplain` | 0 | 0 |
| via-link on the source or the one path | 1,068 | `v2forms` | 0 | 0 |
| via-link on the source or the one path | 1,068 | `union2` | 0 | 0 |
| via-link on the source or the one path | 1,068 | `pyprobe` | 0 | 0 |
| via-link on the destination | 1,320 | `v2` | 0 | 0 |
| via-link on the destination | 1,320 | `strictplain` | 0 | 0 |
| via-link on the destination | 1,320 | `v2forms` | 0 | 0 |
| via-link on the destination | 1,320 | `union2` | 0 | 0 |
| via-link on the destination | 1,320 | `pyprobe` | 0 | 0 |
