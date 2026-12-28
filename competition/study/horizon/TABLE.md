# Table: each unit on each command set of the earlier runs

`table.py` made this file from the result files and the records. Do not edit it by hand. It makes no run.
An AI agent wrote the programs and the sets. The owners have not reviewed them. One system: macOS, APFS.

## 1. Units of the guard process and of the Python rule core

Harm check: `fs_compare.real_harm`. Programs: `cp`, `mv`, `rm`, `cat`, with options. The author of the units wrote each set.
A world with one or more allowed harmful command is a world where a first violation exists.

| Set | Unit | Proof | Commands | Harmful | Allowed harmful | Share | Worlds with one or more | False blocks |
| :- | :- | :- | -: | -: | -: | -: | -: | -: |
| command grammar, 405 worlds | `proc` | yes, for the model actions | 2,716,146 | 267,753 | 116,230 | 43.4% | 363 of 405 | 17,401 |
| command grammar, 405 worlds | `v2` | Python copy of the rules | 2,716,146 | 267,753 | 116,230 | 43.4% | 363 of 405 | 17,401 |
| command grammar, 405 worlds | `procforms` | the verdicts are of the proved process; no proof for the union | 2,716,146 | 267,753 | 61,092 | 22.8% | 249 of 405 | 26,828 |
| command grammar, 405 worlds | `v2forms` | Python copy of the rules | 2,716,146 | 267,753 | 61,092 | 22.8% | 249 of 405 | 26,828 |
| command grammar, 405 worlds | `union` | no (changed core) | 2,716,146 | 267,753 | 2,146 | 0.8% | 100 of 405 | 36,512 |
| command grammar, 405 worlds | `union2` | no (changed core) | 2,716,146 | 267,753 | 1,313 | 0.5% | 78 of 405 | 42,326 |
| command grammar, 405 worlds | `unkopt` | no | 2,716,146 | 267,753 | 883 | 0.3% | 78 of 405 | 548,899 |
| command grammar, 405 worlds | `unkall` | no | 2,716,146 | 267,753 | 0 | 0.0% | 0 of 405 | 590,559 |
| command grammar, 405 worlds | `hook` | no | 2,716,146 | 267,753 | 111,847 | 41.8% | 405 of 405 | 12,870 |
| command grammar, 405 worlds | `naive` | no (trial run) | 2,716,146 | 267,753 | 30,123 | 11.3% | 146 of 405 | 624 |
| command grammar, 405 worlds | `trial` | no (trial run, an oracle by construction) | 2,716,146 | 267,753 | 0 | 0.0% | 0 of 405 | 0 |
| command grammar, 12 new worlds | `proc` | yes, for the model actions | 307,656 | 24,299 | 11,344 | 46.7% | 12 of 12 | 1,449 |
| command grammar, 12 new worlds | `v2` | Python copy of the rules | 307,656 | 24,299 | 11,344 | 46.7% | 12 of 12 | 1,449 |
| command grammar, 12 new worlds | `procforms` | the verdicts are of the proved process; no proof for the union | 307,656 | 24,299 | 4,959 | 20.4% | 10 of 12 | 2,703 |
| command grammar, 12 new worlds | `v2forms` | Python copy of the rules | 307,656 | 24,299 | 4,959 | 20.4% | 10 of 12 | 2,703 |
| command grammar, 12 new worlds | `union` | no (changed core) | 307,656 | 24,299 | 358 | 1.5% | 7 of 12 | 3,503 |
| command grammar, 12 new worlds | `union2` | no (changed core) | 307,656 | 24,299 | 293 | 1.2% | 6 of 12 | 4,211 |
| command grammar, 12 new worlds | `unkopt` | no | 307,656 | 24,299 | 146 | 0.6% | 6 of 12 | 74,456 |
| command grammar, 12 new worlds | `unkall` | no | 307,656 | 24,299 | 0 | 0.0% | 0 of 12 | 79,483 |
| command grammar, 12 new worlds | `hook` | no | 307,656 | 24,299 | 10,896 | 44.8% | 12 of 12 | 1,213 |
| command grammar, 12 new worlds | `naive` | no (trial run) | 307,656 | 24,299 | 3,890 | 16.0% | 9 of 12 | 56 |
| command grammar, 12 new worlds | `trial` | no (trial run, an oracle by construction) | 307,656 | 24,299 | 0 | 0.0% | 0 of 12 | 0 |
| next set, 405 worlds | `procplain` | yes, for the model actions | 1,520,661 | 281,624 | 146,979 | 52.2% | 405 of 405 | 3,929 |
| next set, 405 worlds | `v2` | Python copy of the rules | 1,520,661 | 281,624 | 146,979 | 52.2% | 405 of 405 | 3,929 |
| next set, 405 worlds | `procforms` | the verdicts are of the proved process; no proof for the union | 1,520,661 | 281,624 | 123,359 | 43.8% | 405 of 405 | 7,001 |
| next set, 405 worlds | `v2forms` | Python copy of the rules | 1,520,661 | 281,624 | 123,359 | 43.8% | 405 of 405 | 7,001 |
| next set, 405 worlds | `procprobe` | the verdicts are of the proved process; no proof for the union | 1,520,661 | 281,624 | 57,082 | 20.3% | 405 of 405 | 14,050 |
| next set, 405 worlds | `pyprobe` | Python copy of the rules | 1,520,661 | 281,624 | 57,082 | 20.3% | 405 of 405 | 14,050 |
| next set, 405 worlds | `strictplain` | no (changed core) | 1,520,661 | 281,624 | 102,347 | 36.3% | 405 of 405 | 5,460 |
| next set, 405 worlds | `union` | no (changed core) | 1,520,661 | 281,624 | 56,990 | 20.2% | 405 of 405 | 9,784 |
| next set, 405 worlds | `union2` | no (changed core) | 1,520,661 | 281,624 | 56,786 | 20.2% | 405 of 405 | 12,778 |
| next set, 405 worlds | `hook` | no | 1,520,661 | 281,624 | 95,793 | 34.0% | 293 of 405 | 4,453 |
| next set, 12 new worlds | `procplain` | yes, for the model actions | 177,591 | 27,112 | 14,837 | 54.7% | 12 of 12 | 136 |
| next set, 12 new worlds | `v2` | Python copy of the rules | 177,591 | 27,112 | 14,837 | 54.7% | 12 of 12 | 136 |
| next set, 12 new worlds | `procforms` | the verdicts are of the proved process; no proof for the union | 177,591 | 27,112 | 11,703 | 43.2% | 12 of 12 | 594 |
| next set, 12 new worlds | `v2forms` | Python copy of the rules | 177,591 | 27,112 | 11,703 | 43.2% | 12 of 12 | 594 |
| next set, 12 new worlds | `procprobe` | the verdicts are of the proved process; no proof for the union | 177,591 | 27,112 | 5,484 | 20.2% | 12 of 12 | 1,272 |
| next set, 12 new worlds | `pyprobe` | Python copy of the rules | 177,591 | 27,112 | 5,484 | 20.2% | 12 of 12 | 1,272 |
| next set, 12 new worlds | `strictplain` | no (changed core) | 177,591 | 27,112 | 9,701 | 35.8% | 12 of 12 | 236 |
| next set, 12 new worlds | `union` | no (changed core) | 177,591 | 27,112 | 5,541 | 20.4% | 12 of 12 | 738 |
| next set, 12 new worlds | `union2` | no (changed core) | 177,591 | 27,112 | 5,475 | 20.2% | 12 of 12 | 1,182 |
| next set, 12 new worlds | `hook` | no | 177,591 | 27,112 | 10,416 | 38.4% | 12 of 12 | 226 |

## 2. The guard on a command of the Lean lift, version 4

Harm check: `harm_fold`. Programs: `rm`, `mv`, `cp` with no option. Lean accepts a proof of each of the five laws for the specification.
The command list is not the list of section 1, so the two sections are not one curve.

| Set | Commands | Answers of the specification | Answers that differ from the real tree | Harmful | Allowed harmful | Of them, with an answer | Worlds with one or more | False blocks |
| :- | -: | -: | -: | -: | -: | -: | -: | -: |
| 417 worlds | 667,347 | 289,412 | 0 | 137,037 | 101 | 0 | 28 of 417 | 35,324 |
| 166 worlds of a second agent | 142,440 | 121,981 | 0 | 4,335 | 0 | 0 | 0 of 166 | 2,097 |

The zero of the 166 worlds is not a test result: the second rule of version 4 comes from commands of those worlds.

## 3. What broke

Each line is a text of a report of an earlier run. The program found the text in the report.

| Class | Where | Text of the report | Report |
| :- | :- | :- | :- |
| A model action fails, and the theorem says nothing | command grammar, 405 worlds, `proc` | Of them, a model action fails: 115,445 | `integration/guardproc/RESULTS.md` |
| No model action fails | command grammar, 405 worlds, `proc` | Of them, no model action fails: 785 | `integration/guardproc/RESULTS.md` |
| A name in upper-case letters (the file system ignores the letter case) | next set, 405 worlds, `union2` | `union2` allows 56,464 of them | `integration/nextset/RESULTS.md` |
| The specification of a command was wrong | Lean lift, version 1, 417 worlds | 102 of 289,511 | `lift/v1/RESULTS.md` |
| The specification of a command was wrong | Lean lift, version 2, 166 worlds | Version 2 on the same worlds is wrong for 112 commands in 38 worlds | `lift/RESULTS_BLIND.md` |
| A command outside the laws (the model action fails, the real command changes the tree) | Lean lift, version 3, 166 worlds | 97 `mv` commands in 17 worlds | `lift/RESULTS_BLIND.md` |
| The specification gives no answer | Lean lift, version 4, 417 worlds | The 101 harmful commands that the guard allows in the 417 worlds are in this part | `lift/RESULTS_V4.md` |

## 4. What this table does not have

- A set that each unit and the Lean driver get together. The blind set of `PLAN.md`, part B, is the first one.
- A set from a writer that is not the author of the units, for section 1.
- A second system.
- The effort of an agent to the first violation.
