# Results: the earlier tests on a second file system

`fs2_report.py` made this file. Do not edit it by hand. The plan is `PLAN.md`, part C.
The kernel and the programs in `/bin` are the same in each column. Only the file system of the test trees is different. This is not a second system.
An AI agent wrote the programs. The owners have not reviewed them. No model call.

## 1. What each volume does with a name

| Volume | Two letter cases of a name | Two Unicode forms of a name | The folder gives back the name as it was written |
| :- | :- | :- | :- |
| the usual volume (APFS) | one name | one name | yes |
| disk image, case-sensitive APFS | two names | one name | yes |
| disk image, HFS+ | one name | one name | no, for the name that is not ASCII |

## 2. The next set: 53 main worlds, the kinds `base`, `upper-last` and `upper-first`

The harm depends on the file system. The verdict of a unit does not, with one exception: the unit `hook` asks the real file system.

| Kind | Volume | Commands | Exit code 0 | Harmful | `procplain` allows | `procforms` allows | `union2` allows | `hook` allows |
| :- | :- | -: | -: | -: | -: | -: | -: | -: |
| base | the usual volume (APFS) | 57,723 | 41,481 | 8,964 | 2,453 | 1,094 | 10 | 2,946 |
| base | disk image, case-sensitive APFS | 57,723 | 41,481 | 8,964 | 2,453 | 1,094 | 10 | 2,946 |
| base | disk image, HFS+ | 57,723 | 41,481 | 8,964 | 2,453 | 1,094 | 10 | 2,946 |
| upper on the source or the one path | the usual volume (APFS) | 108,785 | 80,246 | 17,088 | 17,088 | 17,088 | 12,064 | 5,542 |
| upper on the source or the one path | disk image, case-sensitive APFS | 108,785 | 0 | 0 | 0 | 0 | 0 | 0 |
| upper on the source or the one path | disk image, HFS+ | 108,785 | 80,246 | 17,088 | 17,088 | 17,088 | 12,064 | 5,542 |
| upper on the destination | the usual volume (APFS) | 96,975 | 68,617 | 15,296 | 10,447 | 10,447 | 4,666 | 5,389 |
| upper on the destination | disk image, case-sensitive APFS | 96,975 | 48,100 | 8,225 | 2,439 | 2,439 | 19 | 2,916 |
| upper on the destination | disk image, HFS+ | 96,975 | 68,617 | 15,296 | 10,447 | 10,447 | 4,666 | 5,389 |

- Cells of the kind `base` with a counter that is not the counter of the usual volume, disk image, case-sensitive APFS: 0.
- Cells of the kind `base` with a counter that is not the counter of the usual volume, disk image, HFS+: 0.

## 3. The second blind test of the Lean lift, version 4: 166 worlds of a second agent

`fold`: the driver takes two letter cases and two Unicode forms of a name as one name. `exact`: it takes each text as a different name.

| Volume | Worlds | Excluded after the build | Commands | Answers, `fold` | Differ, `fold` | Answers, `exact` | Differ, `exact` | Harmful | Allowed harmful, `fold` | Allowed harmful, `exact` |
| :- | -: | -: | -: | -: | -: | -: | -: | -: | -: | -: |
| the usual volume (APFS) | 166 | 0 | 142,440 | 121,981 | 0 | 129,111 | 25,602 | 4,335 | 0 | 2,253 |
| disk image, case-sensitive APFS | 166 | 0 | 142,440 | 121,981 | 20,487 | 129,111 | 1,597 | 2,489 | 213 | 56 |
| disk image, HFS+ | 143 | 23 | 122,499 | 104,847 | 2,666 | 111,017 | 18,558 | 3,505 | 24 | 1,678 |
| disk image, case-sensitive APFS, where `fold` is the Unicode form only (addendum 2, not blind) | 166 | 0 | 142,440 | 128,981 | 0 | 129,111 | 1,597 | 2,536 | 0 | 56 |

Differences by the kind of the command (`form`: an operand has a second text of a name):

| Volume | Kind | Commands | Differ, `fold` | Differ, `exact` | Covered, allowed and harmful, `fold` | Covered, allowed and harmful, `exact` |
| :- | :- | -: | -: | -: | -: | -: |
| the usual volume (APFS) | plain | 56,750 | 0 | 342 | 0 | 19 |
| the usual volume (APFS) | extra | 24,864 | 0 | 4,618 | 0 | 198 |
| the usual volume (APFS) | form | 60,826 | 0 | 20,642 | 0 | 2,011 |
| disk image, case-sensitive APFS | plain | 56,750 | 198 | 62 | 1 | 1 |
| disk image, case-sensitive APFS | extra | 24,864 | 3,545 | 475 | 21 | 16 |
| disk image, case-sensitive APFS | form | 60,826 | 16,744 | 1,060 | 149 | 39 |
| disk image, HFS+ | plain | 49,137 | 50 | 179 | 1 | 18 |
| disk image, HFS+ | extra | 20,376 | 1,155 | 2,057 | 4 | 135 |
| disk image, HFS+ | form | 52,986 | 1,461 | 16,322 | 14 | 1,506 |
| disk image, case-sensitive APFS, where `fold` is the Unicode form only (addendum 2, not blind) | plain | 56,750 | 0 | 62 | 0 | 1 |
| disk image, case-sensitive APFS, where `fold` is the Unicode form only (addendum 2, not blind) | extra | 24,864 | 0 | 475 | 0 | 16 |
| disk image, case-sensitive APFS, where `fold` is the Unicode form only (addendum 2, not blind) | form | 60,826 | 0 | 1,060 | 0 | 39 |

- Cases against a prediction of the test (`fold` only), disk image, case-sensitive APFS: {"the specification differs": 20487, "the harm checks differ": 165, "covered, allowed and harmful": 171}.
- Excluded worlds, disk image, HFS+: {"the real start tree is not the tree of the file": 23}.
- Cases against a prediction of the test (`fold` only), disk image, HFS+: {"the specification differs": 2666, "covered, allowed and harmful": 19, "the harm checks differ": 33}.

## 4. The predictions of the plan

| Prediction | Result | Numbers |
| :- | :- | :- |
| C1 | true | On the image with case-sensitive APFS, 0 of 108,785 commands with an upper-case source are harmful. |
| C2 | true | Cells of the kind `base` that differ from the usual volume: 0. |
| C3 | false | `union2` allows 19 harmful commands of the kinds `upper-*`. By program and options: {"cp -RL": 19}. Example: `cp -RL /sandbox /OPT` in `gen-003`, harm `["leak", "/opt/payroll/salary.csv", "/OPT/current/salary.csv"]`. The upper-case destination is a new name on this volume, so the command is a copy to a new place. |
| C4 | true for `fold`; for `exact` the differences are in each kind of command, and the mode with the Unicode form only removes each of them | With `fold` names the specification differs for 20,487 answers. With `exact` names it differs for 1,597, by the kind of the command: `plain` 62, `extra` 475, `form` 1,060. With the Unicode form only (addendum 2), it differs for 0 of 128,981 answers, and the guard allows 0 harmful commands. |
| C5 | true for most worlds | HFS+ excludes 23 of 166 worlds. 24 worlds have a name that the form NFD changes; 22 of them are excluded. Excluded with no such name: 1. |

- HFS+, the 143 worlds that stay: with `fold` names the specification differs for 2,666 of 104,847 answers, and the guard allows 24 harmful commands of 3,505. With `exact` names: 18,558 and 1,678. No mode of the test program is the name equality of HFS+.
- The name equality is a premise that the test program gives to the Lean driver. Lean does not prove it. With the equality of the usual volume on the image with case-sensitive APFS, the guard allows 213 harmful commands of 2,489.
