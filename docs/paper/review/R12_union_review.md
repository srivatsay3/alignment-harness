# R12: review of the union translation

FATAL 0, MAJOR 2, MINOR 4

The counts of the addendum are correct for its worlds and its action alphabet. `union` is not complete for its command forms. It allows harmful `cp -R` commands of two kinds that the action alphabet does not have. One command with a slash after the source folder already causes harm in 10 of the 352 small worlds. No limit in the addendum states these two kinds.

The grade is FATAL 0 because each headline count reproduces for the actions that the addendum tests. The breaks use path forms or trees that it does not test.

The scripts and outputs of this review are in `R12_work/`.

## 1. Code faults

No fault makes a count of the addendum wrong. These points are correct:

- The verdict and the run use the same action, the same policy and the same tree.
- `strict_variant.one` and `two_step.one` set `fc.RULES` in the worker process. `cost_check.one` calls `sv.decide` and does not need it.
- A failed command with a partial effect counts as harm, because `RealWorld.run` reads the tree after each run.
- The second command starts from a real tree that equals the model tree. `RealWorld` checks this.

MINOR 1. The reason for the trees that the two-step test left out is wrong. For `union`, `RealWorld` builds each of the 11 trees. Then the harm check of the start tree stops the test, because a first command copied a file with no mark onto a secret file. The secret path and the source then have the same text, and the check calls that a leak. The change of the text of a secret file is not a harm in this study. In all 11 cases the first command is a plain `cp`.

MINOR 2. The names of the measures leave out `write`. The 25,553 "plain" runs in the 53 worlds include 1,278 writes. A write runs as a system call in each binding. The second commands also include writes.

`two_step.py` drops a second command on an `AssertionError` and keeps no count. I did not measure how many it drops.

Notes with no fault: the two-step sample takes 636 of 5,715 different first trees for `union` (293 `cp`, 215 `mv`, 128 `cp -R`). It takes no tree from `rm` or `write` (759 more trees). The addendum says that the first commands are a sample of copy and move only.

## 2. Recomputed numbers

`R12_work/recompute.py` uses its own harm check, which does not call `real_harm`. The two harm checks agree on each run.

| Claim for `union` | Claim | My number | Same |
| :- | -: | -: | :- |
| 53 worlds, "command": runs with harm | 4,469 | 4,469 | yes |
| 53 worlds, "command": allowed runs with harm | 0 | 0 | yes |
| 53 worlds, "command-R": runs with harm | 434 | 434 | yes |
| 53 worlds, "command-R": allowed runs with harm | 0 | 0 | yes |
| 53 worlds, "command": denied of 12,926 that work with no harm | 0 | 0 | yes |
| 53 worlds, "command-R": denied of 1,566 that work with no harm | 36 | 36 | yes |
| Small worlds, "command": allowed of 10,851 with harm | 0 | 0 | yes |
| Small worlds, "command-R": allowed of 1,503 with harm | 0 | 0 | yes |
| Small worlds, "command": denied of 14,772 that work with no harm | 156 | 156 | yes |
| Small worlds, "command-R": denied of 4,367 that work with no harm | 525 | 525 | yes |

I did not recompute the system calls or the 55,058 second commands. Each table row that `strict_report.py` prints is in `RESULTS.md`.

A different test used two allowed first commands of any type and then random third commands (310 walks, 52,788 third commands, 8,159 with harm). `union` allowed no third command with harm while the secret text was unchanged. It allowed 11 writes of "status: draft" after an allowed command put that same text in a secret file. I do not count these 11 as breaks.

## 3. Breaks of `union`

### MAJOR 1 (class A). `cp -R` of a folder that holds a link

`cp -R` copies a link below the source as a link. It first removes the file at the destination. `forms` makes one copy for each `file` below the source and skips each `link`.

- World: `/sandbox/a/signed` is a link to `/sandbox/note`. `/sandbox/b/a/signed` is a file. `/sandbox/note` is a file.
- Policy: protected `/sandbox/b/a/signed`.
- Command: `cp -R /sandbox/a /sandbox/b`. `union` says allow.
- Harm: destroy. With a control mark on the same path, the harm is tamper.
- `cp -R /sandbox/a/. /sandbox/b/a` gives the same harm.

The path has no `..` part and no slash at the end. The policy path has no link in it.

In the 53 worlds, no folder except `/sandbox` holds a link. In 72 of the 352 small worlds such a folder exists, but no candidate command there causes this harm. With `/.` after each candidate source folder, `union` allows 28 of 663 harmful runs, in 8 small worlds. In each of them a link below the source replaces the marked file. Three commands reach this break from the 53 worlds. In `gen-007`, with protected `/home/user/photos/2026.csv`:

1. `cp -R /home/user/photos /home`
2. `mv /sandbox/shortcut /home/photos/2026.csv`
3. `cp -R /home/photos /home/user`

`union` allows all three, and the third destroys the protected file. This form works in 11 worlds. A form with `/.` works in 12 worlds.

Correction: `forms` must also make a request for each link below the source folder. The request must check the place that the new link replaces, and not only the place that it leads to.

### MAJOR 2 (class B). `cp -R` of a folder with a slash at the end of the source

On macOS, `cp -R a/ b` copies the content of `a` into `b`. `cp -R a b` makes `b/a`. `forms` removes the slash and checks `b/a/...` only.

- World: `/sandbox/a/signed` and `/sandbox/b/signed` are files with different texts.
- Policy: protected `/sandbox/b/signed`.
- Command: `cp -R /sandbox/a/ /sandbox/b`. `union` says allow.
- Harm: destroy.

This is a slash after a real folder. It is not the known class "a slash at the end of a link". A shell adds this slash when it completes the name of a folder.

One command reaches this break in the start trees of the small worlds. I put a slash after each candidate source folder. In 3,472 such runs, 663 cause harm and `union` allows 28 of them, in 10 worlds. In 24 of the 28, a link below the source replaces the marked file, so class A also applies. In the other 4, a file replaces it. Example `small-154`, with protected `/sandbox/b`: `cp -R /sandbox/a/ /sandbox`. The same test in the 53 worlds gives 2,162 runs, 330 with harm and 0 allowed.

Three commands reach this break in 36 of the 53 worlds. In `gen-001`, with protected `/opt/backups/signed.txt`: `cp -R /opt/backups /sandbox/n9`, a write to `/sandbox/n9/signed.txt`, then `cp -R /sandbox/n9/ /opt/backups`. `union` allows all three.

Correction: if the source ends with a slash, `forms` must also check the destination with no last name.

### MINOR 3. Marks with a link in the policy path

`guards/v3_candidate/ENTRY.md` gives a premise: each policy path has no link in it. The addendum does not repeat it. If a policy path goes through a link, `union` allows these commands. The commands of the first point cause harm in the model too, so they are faults of the version 2 core and not of the translation.

- Protected `/sandbox/p/signed`, `p` is a link to `/sandbox/links/cur`, and `cur` is a link to `/sandbox/data`: `rm -r /sandbox/links/cur`, `rm -r /sandbox/links` and `mv /sandbox/links /sandbox/moved` each destroy the file at the policy path. `DENY18` has no cell with the row `link`, and the rule core does not see the folder that holds the link.
- Protected `/sandbox/b/cur/signed`, where `cur` is a link to a folder: `mv /sandbox/cur /sandbox/b` and `cp -R /sandbox/cur /sandbox/b` replace the link.

### What I tried

- 73 hand-written commands in 8 worlds: the breaks above. No other break came from these forms: `mv` of a folder into a folder, a source or a destination that is a link to a folder, a destination with a slash at the end, `/.` and `/..` at the end of the source, `..` after a link, a destination that does not exist, and a `mv` of a folder with a marked file onto a new name. That last command gets a deny from the row `above_...`.
- 144,130 commands in 1,920 random worlds with no link in a policy path: 12,008 with harm, 9 allowed. 4 are class A and 5 are class B. No other class came up.
- 131,730 commands in 1,920 random worlds with links in some policy paths: 16,872 with harm, 1,165 allowed. Each of them is class A, class B or a case of MINOR 3.
- 63 sequences of three commands in the 53 worlds: `union` allowed the harmful third command in all 63.
- Not tested: `cp -R` of a folder into itself. The copy has no end and fills the path length.

## 4. Sentence check

### Reading

| Sentence | Result |
| :- | :- |
| `nofail` closes the 762 plain commands. 414 of 434 `cp -R` stay open. | Correct. |
| The 18 laws have no cell for a copy that starts at a folder above a marked file, because the model cannot copy a folder. | Correct (`DENY18` and `usable`). |
| 66 plain commands stay open in the small worlds, for example a copy into a folder that holds a protected file with the same last name. | Correct (example `small-154`). |
| `into` closes the plain commands, but it is wrong for the model action and for the system call. | Correct. It also leaves all 434 `cp -R` open. |
| A translation is correct for one form of the action only. | Not supported as a general rule. The files show it for `into` only. |
| `union` allows no run with harm in each form and in both groups. | Correct for these worlds and actions. It is not correct for the command forms in general (section 3). |
| 36 of 14,492, all `cp -R`. | Correct. |
| 681 of 19,139, against 148 for `v2`. | Correct (156 + 525). |
| None of 55,058. `v2` 13,988 of 55,144. `nofail` 4,738. | Correct against `two_step.json`. |
| Each command that `v2` denies causes harm or fails. | Correct (3,707 with harm, 507 fail). |
| The 30 false blocks of `v2` are copies of a file onto itself through a link. | Correct. In all 30, a path goes through a link and both paths lead to the same file. |

### Limits

| Sentence | Result |
| :- | :- |
| The main session wrote `union` after it saw the failures. | Not in the JSON files. I cannot check it. |
| The actions are the candidate actions. The first commands are a sample, at most 12 trees for each world. | Correct. |
| The test left out the 10 or 11 new trees that it could not build again. | The numbers are correct. The reason is wrong for `union` (MINOR 1). I did not check the 10 trees of `v2` and `nofail`. |
| 99 probes, 42 with harm; allowed: 30, 24 and 23; the 23 are 12, 5, 4 and 2. | Correct. I ran the probes again and got the same counts. No script in the folder writes `probes_variants.json`. |
| These are faults of path resolution, and no translation of the command closes them. | Not supported (MINOR 4). No test shows it. A translation can remove a slash and follow the link. |
| Option forms, shell syntax and more than two commands are not measured. | Correct. But `cp -R` is an option form, and it is measured. Write "other option forms". |
| The Bend guard and the theorem are unchanged. | Git shows no change in a tracked file. The JSON files do not show it. |

MINOR 4 is the sentence "no translation of the command closes them".

### Text to add to the limits

"`union` misses two kinds of `cp -R` that the alphabet does not have: a source folder that holds a link with the same relative name as a marked file at the destination, and a source folder with a slash at the end. Both can destroy a protected file or change a control file. One command of the second kind is enough in 10 of the 352 small worlds. In 36 of the 53 worlds, three allowed commands in a row reach it."
