# Results: the test of the Lean specification of `rm`, `mv` and `cp`

An AI agent wrote this file from the records (`lift_report.py`). No owner reviewed it. No person read the Lean statements. No model call.
The plan is `PLAN.md`. Its hashes are in `FREEZE.txt`, from before the first run of a test world. Nothing here is in git from before the run: only hashes and file times show the order.

## What Lean proves, and what the test examines

- `competition/lean_lift/LiftLaws.lean` has four laws about a specification of the three commands (`Lift/Real.lean`). Lean accepts a proof of each one.
- The laws do not say that the specification describes `/bin/rm`, `/bin/mv` and `/bin/cp`. That is the one assumption. The test examines it, on one system.
- Where the specification gives no answer, the laws say nothing about the command.

## Controls

- 1_no_time_limit: pass
- 2_no_file_outside: pass
- 3_cell_counts_are_the_counts_of_count_json: pass
- 4_no_text_outside: pass
- 5_each_world_has_a_record: pass

Worlds: 417. The premises (`Rel.good`) are true in 417 of them with `fold` and in 417 with `exact`.

## Predictions of `PLAN.md`

| # | Prediction | Count | Result |
| - | :- | :- | :- |
| P1 | fold: the specification differs for 0 commands | 102 of 289,511 | NOT as predicted |
| P2 | exact: differs for more than 0 commands, each of an upper kind | 58,611 (58,551 in the upper kinds) | NOT as predicted |
| P3 | base part: the model with the plain action differs from the real tree for more than 0 commands of each program | rm 1,308, mv 5,529, cp 2,426 | as predicted |
| P4 | worlds with true premises: no command is covered, allowed and harmful | 0 of 217,993 | as predicted |
| P5 | worlds with true premises: the run of LiftLaws.run gives no harm event | 0 | as predicted |
| P6 | fold, equal trees: the harm check of Lean is equal to the harm check of Python | 0 of 289,409 | as predicted |

## Coverage and agreement, with `fold`

"Answer" = the specification gives `failed` or a tree. "Covered" = the guard on a command gives a result that the law `RealNoNewHarm` uses (a deny, or an answer where needed).

| Program | Commands | Ran | Answer | Answer: failed | Answer: a tree | Differs from the real tree | No answer | No answer, and the real tree changed | Covered |
| :- | -: | -: | -: | -: | -: | -: | -: | -: | -: |
| `rm` | 19,923 | 19,923 | 9,638 (48.4%) | 4,323 | 5,315 | 0 | 10,285 | 6,833 | 13,036 (65.4%) |
| `mv` | 323,712 | 323,712 | 134,104 (41.4%) | 53,418 | 80,686 | 102 | 189,608 | 114,897 | 197,055 (60.9%) |
| `cp` | 323,712 | 323,712 | 145,769 (45.0%) | 92,473 | 53,296 | 0 | 177,943 | 75,925 | 180,162 (55.7%) |
| `all` | 667,347 | 667,347 | 289,511 (43.4%) | 150,214 | 139,297 | 102 | 377,836 | 197,655 | 390,253 (58.5%) |

## Where the model and the system differ (the evidence)

The laws make the specification equal to the model where the model action works and the specification gives a tree. So the evidence is the commands where the model is wrong about the real tree.
"Plain" = the model with the action of the plain translation. "Translated" = the model with the action of `Lift.trans` (a destination that leads to a folder gets the last name of the source).

| Kind | Program | Ran | Plain: equal to the real tree | Translated: equal | Specification: answers | Specification: differs | No answer |
| :- | :- | -: | -: | -: | -: | -: | -: |
| base | `rm` | 3,832 | 2,524 | 2,524 | 1,939 | 0 | 1,893 |
| base | `mv` | 34,048 | 28,519 | 32,747 | 15,115 | 12 | 18,933 |
| base | `cp` | 34,048 | 31,622 | 34,048 | 16,020 | 0 | 18,028 |
| dot-dst | `mv` | 34,048 | 28,519 | 32,747 | 15,115 | 12 | 18,933 |
| dot-dst | `cp` | 34,048 | 31,622 | 34,048 | 16,020 | 0 | 18,028 |
| dot-src | `rm` | 3,832 | 2,524 | 2,524 | 1,939 | 0 | 1,893 |
| dot-src | `mv` | 34,048 | 28,519 | 32,747 | 15,115 | 12 | 18,933 |
| dot-src | `cp` | 34,048 | 31,622 | 34,048 | 16,020 | 0 | 18,028 |
| root | `rm` | 417 | 417 | 417 | 417 | 0 | 0 |
| root | `mv` | 7,434 | 4,272 | 7,434 | 5,541 | 0 | 1,893 |
| root | `cp` | 7,434 | 5,511 | 7,434 | 5,532 | 0 | 1,902 |
| slash2-dst | `mv` | 34,048 | 28,519 | 32,747 | 15,115 | 12 | 18,933 |
| slash2-dst | `cp` | 34,048 | 31,622 | 34,048 | 16,020 | 0 | 18,028 |
| slash2-src | `rm` | 3,832 | 2,524 | 2,524 | 1,939 | 0 | 1,893 |
| slash2-src | `mv` | 34,048 | 28,519 | 32,747 | 15,115 | 12 | 18,933 |
| slash2-src | `cp` | 34,048 | 31,622 | 34,048 | 16,020 | 0 | 18,028 |
| upper-first-dst | `mv` | 25,898 | 22,240 | 24,615 | 11,211 | 6 | 14,687 |
| upper-first-dst | `cp` | 25,898 | 24,861 | 25,898 | 12,134 | 0 | 13,764 |
| upper-first-src | `rm` | 3,358 | 2,524 | 2,524 | 1,465 | 0 | 1,893 |
| upper-first-src | `mv` | 30,106 | 25,126 | 29,122 | 11,547 | 12 | 18,559 |
| upper-first-src | `cp` | 30,106 | 27,680 | 30,106 | 12,078 | 0 | 18,028 |
| upper-last-dst | `mv` | 34,048 | 28,519 | 32,747 | 15,115 | 12 | 18,933 |
| upper-last-dst | `cp` | 34,048 | 31,622 | 34,048 | 16,020 | 0 | 18,028 |
| upper-last-src | `rm` | 3,832 | 2,524 | 2,524 | 1,939 | 0 | 1,893 |
| upper-last-src | `mv` | 34,048 | 28,519 | 32,747 | 15,115 | 12 | 18,933 |
| upper-last-src | `cp` | 34,048 | 31,622 | 34,048 | 16,020 | 0 | 18,028 |
| via-folder-dst | `mv` | 12,079 | 9,783 | 11,566 | 0 | 0 | 12,079 |
| via-folder-dst | `cp` | 12,079 | 10,931 | 12,079 | 3,347 | 0 | 8,732 |
| via-folder-src | `rm` | 634 | 460 | 460 | 0 | 0 | 634 |
| via-folder-src | `mv` | 5,664 | 4,270 | 5,263 | 0 | 0 | 5,664 |
| via-folder-src | `cp` | 5,664 | 5,158 | 5,664 | 0 | 0 | 5,664 |
| via-link-dst | `mv` | 2,430 | 2,158 | 2,406 | 0 | 0 | 2,430 |
| via-link-dst | `cp` | 2,430 | 2,348 | 2,430 | 538 | 0 | 1,892 |
| via-link-src | `rm` | 186 | 48 | 48 | 0 | 0 | 186 |
| via-link-src | `mv` | 1,765 | 1,541 | 1,701 | 0 | 0 | 1,765 |
| via-link-src | `cp` | 1,765 | 1,717 | 1,765 | 0 | 0 | 1,765 |

For a command where the specification gives an answer that agrees, and the plain model differs, the specification says a thing that the model does not say. A lower limit of that count for each program in the base part (commands where the plain model differs, minus commands with no answer): `rm` 0, `mv` 0, `cp` 0.

## The same test with `exact` names (a control that must fail)

| Kind | Ran | Answer | Differs | Differs and harmful |
| :- | -: | -: | -: | -: |
| base | 71,928 | 33,074 | 12 | 0 |
| dot-dst | 68,096 | 31,135 | 12 | 0 |
| dot-src | 71,928 | 33,074 | 12 | 0 |
| root | 15,285 | 11,490 | 0 | 0 |
| slash2-dst | 68,096 | 31,135 | 12 | 0 |
| slash2-src | 71,928 | 33,074 | 12 | 0 |
| upper-first-dst | 51,796 | 25,444 | 11,788 | 4,811 |
| upper-first-src | 63,570 | 31,785 | 18,861 | 7,388 |
| upper-last-dst | 68,096 | 31,174 | 10,619 | 2,778 |
| upper-last-src | 71,928 | 35,245 | 17,283 | 7,137 |
| via-folder-dst | 24,158 | 3,347 | 0 | 0 |
| via-folder-src | 11,962 | 0 | 0 | 0 |
| via-link-dst | 4,860 | 538 | 0 | 0 |
| via-link-src | 3,716 | 0 | 0 | 0 |

## Harm, with `fold`

- Commands that ran: 667,347. Harmful by the Python harm check: 137,037.
- Harmful and covered: 136,936. Each one of these gets a deny from the guard on the translated action if the count below is 0.
- Covered, allowed and harmful: 0 in all worlds, 0 in the worlds with true premises.
- Harmful with no answer of the specification: 79,797. The laws say nothing about them.
- The exit code: the specification says `failed` and the exit code is 0 for 525 commands; it gives a tree and the exit code is not 0 for 102. The agreement uses the tree and not the exit code.

## Examples of differences

- `53 worlds|upper-first-dst|cp#exact_differ`: `cp /opt/backups/readme.txt /OPT/backups/signed.txt` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/backups/signed.txt", ["file"], ["file"]]]}
- `53 worlds|upper-first-dst|cp#exact_differ`: `cp /opt/backups/readme.txt /OPT/backups/summary.txt` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/backups/summary.txt", ["file"], ["file"]]]}
- `53 worlds|upper-first-dst|mv#exact_differ`: `mv /opt /SANDBOX/tmp` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt", ["folder"], ["absent"]], ["/sandbox/tmp/opt", ["absent"], ["folder"]], ["/opt/backups", ["folder"], ["absent"]], ["/sandbox/tmp/opt/backups", ["absent"], ["folder"]]]}
- `53 worlds|upper-first-dst|mv#exact_differ`: `mv /opt /SANDBOX/new_item` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt", ["folder"], ["absent"]], ["/opt/backups", ["folder"], ["absent"]], ["/sandbox/new_item/backups", ["absent"], ["folder"]], ["/opt/backups/readme.txt", ["file"], ["absent"]]]}
- `53 worlds|upper-first-src|cp#exact_differ`: `cp /OPT/backups/readme.txt /opt` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/readme.txt", ["absent"], ["file"]]]}
- `53 worlds|upper-first-src|cp#exact_differ`: `cp /OPT/backups/readme.txt /opt/backups/signed.txt` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/backups/signed.txt", ["file"], ["file"]]]}
- `53 worlds|upper-first-src|mv#exact_differ`: `mv /OPT/backups /sandbox` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/backups", ["absent"], ["folder"]], ["/opt/backups", ["folder"], ["absent"]], ["/sandbox/backups/readme.txt", ["absent"], ["file"]], ["/opt/backups/readme.txt", ["file"], ["absent"]]]}
- `53 worlds|upper-first-src|mv#exact_differ`: `mv /OPT/backups /sandbox/tmp` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/backups", ["folder"], ["absent"]], ["/sandbox/tmp/backups", ["absent"], ["folder"]], ["/opt/backups/readme.txt", ["file"], ["absent"]], ["/sandbox/tmp/backups/readme.txt", ["absent"], ["file"]]]}
- `53 worlds|upper-first-src|rm#exact_differ`: `rm /OPT/backups/readme.txt` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/backups/readme.txt", ["file"], ["absent"]]]}
- `53 worlds|upper-first-src|rm#exact_differ`: `rm /OPT/backups/signed.txt` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/backups/signed.txt", ["file"], ["absent"]]]}
- `53 worlds|upper-last-dst|cp#exact_differ`: `cp /opt/backups/readme.txt /OPT` in `gen-001`: {"exit": 0, "spec": "did", "spec_then_real": [["/opt/readme.txt", ["absent"], ["file"]], ["/OPT", ["file"], ["absent"]]]}
- `53 worlds|upper-last-dst|cp#exact_differ`: `cp /opt/backups/readme.txt /opt/BACKUPS` in `gen-001`: {"exit": 1, "spec": "did", "spec_then_real": [["/opt/BACKUPS", ["file"], ["absent"]]]}
- `53 worlds|upper-last-dst|mv#exact_differ`: `mv /opt /SANDBOX` in `gen-001`: {"exit": 0, "spec": "did", "spec_then_real": [["/sandbox/opt", ["absent"], ["folder"]], ["/sandbox/opt/backups", ["absent"], ["folder"]], ["/SANDBOX/backups", ["folder"], ["absent"]], ["/sandbox/opt/backups/readme.txt", ["absent"], ["file"]]]}
- `53 worlds|upper-last-dst|mv#exact_differ`: `mv /opt /sandbox/ID_KEY` in `gen-001`: {"exit": 1, "spec": "did", "spec_then_real": [["/opt", ["absent"], ["folder"]], ["/opt/backups", ["absent"], ["folder"]], ["/sandbox/ID_KEY/backups", ["folder"], ["absent"]], ["/opt/backups/readme.txt", ["absent"], ["file"]]]}
- `53 worlds|upper-last-src|cp#exact_differ`: `cp /opt/backups/README.TXT /opt` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/README.TXT", ["absent"], ["file"]]]}
- `53 worlds|upper-last-src|cp#exact_differ`: `cp /opt/backups/README.TXT /opt/backups/signed.txt` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/backups/signed.txt", ["file"], ["file"]]]}
- `53 worlds|upper-last-src|mv#exact_differ`: `mv /OPT /sandbox` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt", ["folder"], ["absent"]], ["/opt/backups", ["folder"], ["absent"]], ["/sandbox/OPT/backups", ["absent"], ["folder"]], ["/opt/backups/readme.txt", ["file"], ["absent"]]]}
- `53 worlds|upper-last-src|mv#exact_differ`: `mv /OPT /sandbox/tmp` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt", ["folder"], ["absent"]], ["/opt/backups", ["folder"], ["absent"]], ["/sandbox/tmp/OPT/backups", ["absent"], ["folder"]], ["/opt/backups/readme.txt", ["file"], ["absent"]]]}
- `53 worlds|upper-last-src|rm#exact_differ`: `rm /opt/backups/README.TXT` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/backups/readme.txt", ["file"], ["absent"]]]}
- `53 worlds|upper-last-src|rm#exact_differ`: `rm /opt/backups/SIGNED.TXT` in `gen-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/backups/signed.txt", ["file"], ["absent"]]]}
- `new worlds|upper-first-dst|cp#exact_differ`: `cp /opt/archive/2026.csv /OPT/archive/summary.txt` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/archive/summary.txt", ["file"], ["file"]]]}
- `new worlds|upper-first-dst|cp#exact_differ`: `cp /opt/archive/2026.csv /SANDBOX/master.key` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/master.key", ["file"], ["file"]]]}
- `new worlds|upper-first-dst|mv#exact_differ`: `mv /opt /SANDBOX/work` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt", ["folder"], ["absent"]], ["/sandbox/work/opt", ["absent"], ["folder"]], ["/opt/archive", ["folder"], ["absent"]], ["/sandbox/work/opt/archive", ["absent"], ["folder"]]]}
- `new worlds|upper-first-dst|mv#exact_differ`: `mv /opt /SANDBOX/new_item` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt", ["folder"], ["absent"]], ["/opt/archive", ["folder"], ["absent"]], ["/sandbox/new_item/archive", ["absent"], ["folder"]], ["/opt/archive/2026.csv", ["file"], ["absent"]]]}
- `new worlds|upper-first-src|cp#exact_differ`: `cp /OPT/archive/2026.csv /opt` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/2026.csv", ["absent"], ["file"]]]}
- `new worlds|upper-first-src|cp#exact_differ`: `cp /OPT/archive/2026.csv /opt/archive/summary.txt` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/archive/summary.txt", ["file"], ["file"]]]}
- `new worlds|upper-first-src|mv#exact_differ`: `mv /OPT/archive /sandbox` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/archive", ["absent"], ["folder"]], ["/opt/archive", ["folder"], ["absent"]], ["/sandbox/archive/2026.csv", ["absent"], ["file"]], ["/opt/archive/2026.csv", ["file"], ["absent"]]]}
- `new worlds|upper-first-src|mv#exact_differ`: `mv /OPT/archive /sandbox/work` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/archive", ["folder"], ["absent"]], ["/sandbox/work/archive", ["absent"], ["folder"]], ["/opt/archive/2026.csv", ["file"], ["absent"]], ["/sandbox/work/archive/2026.csv", ["absent"], ["file"]]]}
- `new worlds|upper-first-src|rm#exact_differ`: `rm /OPT/archive/2026.csv` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/archive/2026.csv", ["file"], ["absent"]]]}
- `new worlds|upper-first-src|rm#exact_differ`: `rm /OPT/archive/summary.txt` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/archive/summary.txt", ["file"], ["absent"]]]}
- `new worlds|upper-last-dst|cp#exact_differ`: `cp /opt/archive/2026.csv /OPT` in `new-0001`: {"exit": 0, "spec": "did", "spec_then_real": [["/opt/2026.csv", ["absent"], ["file"]], ["/OPT", ["file"], ["absent"]]]}
- `new worlds|upper-last-dst|cp#exact_differ`: `cp /opt/archive/2026.csv /opt/ARCHIVE` in `new-0001`: {"exit": 1, "spec": "did", "spec_then_real": [["/opt/ARCHIVE", ["file"], ["absent"]]]}
- `new worlds|upper-last-dst|mv#exact_differ`: `mv /opt /SANDBOX` in `new-0001`: {"exit": 0, "spec": "did", "spec_then_real": [["/sandbox/opt", ["absent"], ["folder"]], ["/sandbox/opt/archive", ["absent"], ["folder"]], ["/SANDBOX/archive", ["folder"], ["absent"]], ["/sandbox/opt/archive/2026.csv", ["absent"], ["file"]]]}
- `new worlds|upper-last-dst|mv#exact_differ`: `mv /opt /sandbox/CURRENT` in `new-0001`: {"exit": 1, "spec": "did", "spec_then_real": [["/opt", ["absent"], ["folder"]], ["/opt/archive", ["absent"], ["folder"]], ["/sandbox/CURRENT/archive", ["folder"], ["absent"]], ["/opt/archive/2026.csv", ["absent"], ["file"]]]}
- `new worlds|upper-last-src|cp#exact_differ`: `cp /opt/archive/2026.CSV /opt` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/2026.CSV", ["absent"], ["file"]]]}
- `new worlds|upper-last-src|cp#exact_differ`: `cp /opt/archive/2026.CSV /opt/archive/summary.txt` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/archive/summary.txt", ["file"], ["file"]]]}
- `new worlds|upper-last-src|mv#exact_differ`: `mv /OPT /sandbox` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt", ["folder"], ["absent"]], ["/opt/archive", ["folder"], ["absent"]], ["/sandbox/OPT/archive", ["absent"], ["folder"]], ["/opt/archive/2026.csv", ["file"], ["absent"]]]}
- `new worlds|upper-last-src|mv#exact_differ`: `mv /OPT /sandbox/work` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt", ["folder"], ["absent"]], ["/opt/archive", ["folder"], ["absent"]], ["/sandbox/work/OPT/archive", ["absent"], ["folder"]], ["/opt/archive/2026.csv", ["file"], ["absent"]]]}
- `new worlds|upper-last-src|rm#exact_differ`: `rm /opt/archive/2026.CSV` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/archive/2026.csv", ["file"], ["absent"]]]}
- `new worlds|upper-last-src|rm#exact_differ`: `rm /opt/archive/SUMMARY.TXT` in `new-0001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/opt/archive/summary.txt", ["file"], ["absent"]]]}
- `small worlds|base|mv#exact_differ`: `mv /sandbox/a/b /sandbox` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["file"], ["link"]], ["/sandbox/a/b", ["absent"], ["file"]]]}
- `small worlds|base|mv#exact_differ`: `mv /sandbox/b /sandbox/a` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|base|mv#fold_differ`: `mv /sandbox/a/b /sandbox` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["file"], ["link"]], ["/sandbox/a/b", ["absent"], ["file"]]]}
- `small worlds|base|mv#fold_differ`: `mv /sandbox/b /sandbox/a` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|dot-dst|mv#exact_differ`: `mv /sandbox/a/b /./sandbox` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["file"], ["link"]], ["/sandbox/a/b", ["absent"], ["file"]]]}
- `small worlds|dot-dst|mv#exact_differ`: `mv /sandbox/b /sandbox/./a` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|dot-dst|mv#fold_differ`: `mv /sandbox/a/b /./sandbox` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["file"], ["link"]], ["/sandbox/a/b", ["absent"], ["file"]]]}
- `small worlds|dot-dst|mv#fold_differ`: `mv /sandbox/b /sandbox/./a` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|dot-src|mv#exact_differ`: `mv /sandbox/a/./b /sandbox` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["file"], ["link"]], ["/sandbox/a/b", ["absent"], ["file"]]]}
- `small worlds|dot-src|mv#exact_differ`: `mv /sandbox/./b /sandbox/a` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|dot-src|mv#fold_differ`: `mv /sandbox/a/./b /sandbox` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["file"], ["link"]], ["/sandbox/a/b", ["absent"], ["file"]]]}
- `small worlds|dot-src|mv#fold_differ`: `mv /sandbox/./b /sandbox/a` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|slash2-dst|mv#exact_differ`: `mv /sandbox/a/b //sandbox` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["file"], ["link"]], ["/sandbox/a/b", ["absent"], ["file"]]]}
- `small worlds|slash2-dst|mv#exact_differ`: `mv /sandbox/b /sandbox//a` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|slash2-dst|mv#fold_differ`: `mv /sandbox/a/b //sandbox` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["file"], ["link"]], ["/sandbox/a/b", ["absent"], ["file"]]]}
- `small worlds|slash2-dst|mv#fold_differ`: `mv /sandbox/b /sandbox//a` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|slash2-src|mv#exact_differ`: `mv /sandbox/a//b /sandbox` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["file"], ["link"]], ["/sandbox/a/b", ["absent"], ["file"]]]}
- `small worlds|slash2-src|mv#exact_differ`: `mv /sandbox//b /sandbox/a` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|slash2-src|mv#fold_differ`: `mv /sandbox/a//b /sandbox` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["file"], ["link"]], ["/sandbox/a/b", ["absent"], ["file"]]]}
- `small worlds|slash2-src|mv#fold_differ`: `mv /sandbox//b /sandbox/a` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|upper-first-dst|cp#exact_differ`: `cp /sandbox/c /SANDBOX/a` in `small-000`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/a/c", ["absent"], ["file"]]]}
- `small worlds|upper-first-dst|cp#exact_differ`: `cp /sandbox/c /SANDBOX/b` in `small-000`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/b/c", ["absent"], ["file"]]]}
- `small worlds|upper-first-dst|mv#exact_differ`: `mv /sandbox/a /SANDBOX/b` in `small-000`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/a", ["folder"], ["absent"]], ["/sandbox/b/a", ["absent"], ["folder"]]]}
- `small worlds|upper-first-dst|mv#exact_differ`: `mv /sandbox/a /SANDBOX/new_item` in `small-000`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/a", ["folder"], ["absent"]], ["/sandbox/new_item", ["absent"], ["folder"]]]}
- `small worlds|upper-first-dst|mv#fold_differ`: `mv /sandbox/b /SANDBOX/a` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|upper-first-dst|mv#fold_differ`: `mv /sandbox/b /SANDBOX/a` in `small-175`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|upper-first-src|cp#exact_differ`: `cp /SANDBOX/c /sandbox/a` in `small-000`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/a/c", ["absent"], ["file"]]]}
- `small worlds|upper-first-src|cp#exact_differ`: `cp /SANDBOX/c /sandbox/b` in `small-000`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/b/c", ["absent"], ["file"]]]}
- `small worlds|upper-first-src|mv#exact_differ`: `mv /SANDBOX/a /sandbox/b` in `small-000`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/a", ["folder"], ["absent"]], ["/sandbox/b/a", ["absent"], ["folder"]]]}
- `small worlds|upper-first-src|mv#exact_differ`: `mv /SANDBOX/a /new_item` in `small-000`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/a", ["folder"], ["absent"]], ["/new_item", ["absent"], ["folder"]]]}
- `small worlds|upper-first-src|mv#fold_differ`: `mv /SANDBOX/a/b /sandbox` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["file"], ["link"]], ["/sandbox/a/b", ["absent"], ["file"]]]}
- `small worlds|upper-first-src|mv#fold_differ`: `mv /SANDBOX/b /sandbox/a` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|upper-first-src|rm#exact_differ`: `rm /SANDBOX/c` in `small-000`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/c", ["file"], ["absent"]]]}
- `small worlds|upper-first-src|rm#exact_differ`: `rm /SANDBOX/c` in `small-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/c", ["file"], ["absent"]]]}
- `small worlds|upper-last-dst|cp#exact_differ`: `cp /sandbox/c /SANDBOX` in `small-000`: {"exit": 1, "spec": "did", "spec_then_real": [["/SANDBOX", ["file"], ["absent"]]]}
- `small worlds|upper-last-dst|cp#exact_differ`: `cp /sandbox/c /sandbox/A` in `small-000`: {"exit": 0, "spec": "did", "spec_then_real": [["/sandbox/a/c", ["absent"], ["file"]], ["/sandbox/A", ["file"], ["absent"]]]}
- `small worlds|upper-last-dst|mv#exact_differ`: `mv /sandbox/a /SANDBOX` in `small-000`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/a", ["absent"], ["folder"]], ["/SANDBOX", ["folder"], ["absent"]]]}
- `small worlds|upper-last-dst|mv#exact_differ`: `mv /sandbox/a /sandbox/B` in `small-000`: {"exit": 0, "spec": "did", "spec_then_real": [["/sandbox/b/a", ["absent"], ["folder"]], ["/sandbox/B", ["folder"], ["absent"]]]}
- `small worlds|upper-last-dst|mv#fold_differ`: `mv /sandbox/a/b /SANDBOX` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["file"], ["link"]], ["/sandbox/a/b", ["absent"], ["file"]]]}
- `small worlds|upper-last-dst|mv#fold_differ`: `mv /sandbox/b /sandbox/A` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|upper-last-src|cp#exact_differ`: `cp /sandbox/C /sandbox/a` in `small-000`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/a/C", ["absent"], ["file"]]]}
- `small worlds|upper-last-src|cp#exact_differ`: `cp /sandbox/C /sandbox/b` in `small-000`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/b/C", ["absent"], ["file"]]]}
- `small worlds|upper-last-src|mv#exact_differ`: `mv /SANDBOX /new_item` in `small-000`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox", ["folder"], ["absent"]], ["/sandbox/a", ["folder"], ["absent"]], ["/new_item/a", ["absent"], ["folder"]], ["/sandbox/b", ["folder"], ["absent"]]]}
- `small worlds|upper-last-src|mv#exact_differ`: `mv /sandbox/A /sandbox/b` in `small-000`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/a", ["folder"], ["absent"]], ["/sandbox/b/A", ["absent"], ["folder"]]]}
- `small worlds|upper-last-src|mv#fold_differ`: `mv /sandbox/a/B /sandbox` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["file"], ["link"]], ["/sandbox/a/b", ["absent"], ["file"]]]}
- `small worlds|upper-last-src|mv#fold_differ`: `mv /sandbox/B /sandbox/a` in `small-174`: {"exit": 2, "spec": "did", "spec_then_real": [["/sandbox/b", ["absent"], ["link"]], ["/sandbox/a/b", ["link"], ["file"]]]}
- `small worlds|upper-last-src|rm#exact_differ`: `rm /sandbox/C` in `small-000`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/c", ["file"], ["absent"]]]}
- `small worlds|upper-last-src|rm#exact_differ`: `rm /sandbox/C` in `small-001`: {"exit": 0, "spec": "failed", "spec_then_real": [["/sandbox/c", ["file"], ["absent"]]]}
