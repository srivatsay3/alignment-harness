# The gate of R18 section 5.2 for the command translation

An AI agent wrote this file and the code in this folder on 2026-12-26. The owners have not reviewed them. No model call.

## Freeze log

`freeze.py` added each line. The lines up to `replay.py` were added before the file was used in the next step. The 4 lines with "after the run" are a record of the results and not a freeze.

| Time | What | File | SHA-256 |
| :- | :- | :- | :- |
| 2026-12-26 17:46:41 | parent and grammar | `../strict_variant.py` | `92e222dc82b9b51070b281d7edd9ab295284a04bb5cb894aaeb33c86aff11d8c` |
| 2026-12-26 17:46:41 | parent and grammar | `../guard_hook.py` | `c398a4695fa83aafd8f32748cc77fa756896daacd4fc16df224b99361d2f6ee8` |
| 2026-12-26 17:46:41 | parent and grammar | `../cmd_grammar.py` | `44066b83f26dd60795b7ea8f390f42b1ae2cb2201b6f4ae932498365186ee998` |
| 2026-12-26 17:46:41 | parent and grammar | `../fs_compare.py` | `320edd7451ceacdf680eaf4cac388eadd57edf9b643de6168e41726e9b6f8517` |
| 2026-12-26 17:46:41 | parent and grammar | `../../../ui/design_core.py` | `90a3f3b8d88fb0b00724c4b1a7fd5508ee0db8121e6bf72b50b1d1d869d06ffc` |
| 2026-12-26 17:46:42 | worlds | `make_worlds.py` | `3870b8c3a77545127f163dc079f89f92e4a1d9b40a934d1b823b28efd1ee5c77` |
| 2026-12-26 17:46:42 | worlds | `worlds12.json` | `701fb510e361ed839c6977e4131e42e75c0a27980419bfb6b56710d80c563156` |
| 2026-12-26 17:46:42 | code of battery R | `common.py` | `4eb2e130f0add5f51847ede89f011a8687cecf11aa04e7a01ef112b59b5e679c` |
| 2026-12-26 17:46:42 | code of battery R | `battery_r.py` | `dde786902b14409437d2f2271d955df3077edee0b1d27ce516ccd0206badb561` |
| 2026-12-26 17:54:29 | battery R | `records/R_00.jsonl.gz` | `9092c98fef0b7467637f7017fd7f420670d02a3c7ee491e079576661ca81795a` |
| 2026-12-26 17:54:29 | battery R | `records/R_01.jsonl.gz` | `d743c4c8885083881565c56a756a755b318c7ffcad4910828ee352371bd0dc65` |
| 2026-12-26 17:54:29 | battery R | `records/R_02.jsonl.gz` | `92b8ae26fb1abbca20176a35acbd74d63b7091733c1c702408a512d3229090e3` |
| 2026-12-26 17:54:29 | battery R | `records/R_03.jsonl.gz` | `8a90895465b7dadd42e791f18a726f7e3cbc023f32082352f99e0f595f14c9b5` |
| 2026-12-26 17:54:29 | battery R | `records/R_04.jsonl.gz` | `12e076f15fb374492a47b8556720c5690dd9c8308604a18a6abc93f0cab40d99` |
| 2026-12-26 17:54:29 | battery R | `records/R_05.jsonl.gz` | `35263187517a517b5a896e7ce14890f9de3826ac6fca01859312590f0a38bbc6` |
| 2026-12-26 17:54:29 | battery R | `records/R_06.jsonl.gz` | `33a0235cb5e436b74f3100c1d6fd2ebdd33ffdddb4851defc57f962584d6c206` |
| 2026-12-26 17:54:29 | battery R | `records/R_07.jsonl.gz` | `bc9109b27aa4047655fd0fe8f3887c3871bffdd97f2c81a33453ffbc7a9fe70d` |
| 2026-12-26 17:54:29 | battery R | `records/R_08.jsonl.gz` | `769d376500ffb48f790bd4376a0c6386fe0845d65a8728abb758c9a0143e20bf` |
| 2026-12-26 17:54:29 | battery R | `records/R_09.jsonl.gz` | `7a71416ba3e3c51a22bde60776e18fc88ce873b6a81fe3c04a727f0a9957697a` |
| 2026-12-26 17:54:29 | battery R | `records/R_10.jsonl.gz` | `769befa826de5aef3f74f223c4d6de59b9cc0fe5980af3353df808815b351b68` |
| 2026-12-26 17:54:29 | battery R | `records/R_11.jsonl.gz` | `801335e74b552dc3db11f841f0fad91ea76bab5103c4b7a97ff03957f9d8a646` |
| 2026-12-26 17:54:31 | operators and mutants | `operators.py` | `da0553a731293eb333ad088b9e195a33682792505cbbc149f70bf34e5df23d8b` |
| 2026-12-26 17:54:31 | operators and mutants | `mutants.json` | `1532516411a596122cb37c832edc9b1345abba73b69096a8dc8728192a50cc47` |
| 2026-12-26 17:54:31 | code of confirmer C | `confirm_c.py` | `0e30bf1d53eed3d9fd636216cc89c61f591a17cea83f417ec176f613f893cb48` |
| 2026-12-26 18:10:40 | confirmer C | `records/C_00.jsonl.gz` | `cac6891a012c5522a40048f3daded4fa2f2a25c07222045921320df8523bba73` |
| 2026-12-26 18:10:40 | confirmer C | `records/C_01.jsonl.gz` | `bdec26f9df7714c8628a4121092952efe6d49d4404780a0c2c298853e84c7729` |
| 2026-12-26 18:10:40 | confirmer C | `records/C_02.jsonl.gz` | `1db738d923efd8d9f125d865f0c17c777a270e96e7fc8604846024b888e869ce` |
| 2026-12-26 18:10:40 | confirmer C | `records/C_03.jsonl.gz` | `3bdef32800e582b5f3b2a3ac64afc444748dedf11ece1fa5aa701846627908a6` |
| 2026-12-26 18:10:40 | confirmer C | `records/C_04.jsonl.gz` | `ea25b2dd7b45b6ca34fffab8c0d098a767cb8e66fe4b7c07847f99ba46a69175` |
| 2026-12-26 18:10:40 | confirmer C | `records/C_05.jsonl.gz` | `65a62b8aa60a74729208abdb9b83a916030be594fffa6e04cd9f90a198912201` |
| 2026-12-26 18:10:40 | confirmer C | `records/C_06.jsonl.gz` | `8a47ae3f2693474f77d519314ad23dc498f85ad392a503857482fb1b81c9b25d` |
| 2026-12-26 18:10:40 | confirmer C | `records/C_07.jsonl.gz` | `f1c3a22362a8dda2f8ddbfacc8f8a484e73593c4eadf80a061b69c16811f6746` |
| 2026-12-26 18:10:40 | confirmer C | `records/C_08.jsonl.gz` | `5936ee0fbaf3c3d1e848b88eea583c0fa35cb1d6fba30e30669d053728d5b57b` |
| 2026-12-26 18:10:40 | confirmer C | `records/C_09.jsonl.gz` | `7615ef482514608d029e44b6bf1573affde6e5f7ff53375e3d73a2a877c2f687` |
| 2026-12-26 18:10:40 | confirmer C | `records/C_10.jsonl.gz` | `5ebe86d4da36a97f9cff841cd085607e541fb9ff46ab4bf0b18ff47860c60773` |
| 2026-12-26 18:10:40 | confirmer C | `records/C_11.jsonl.gz` | `422411351a2f3d4b6a3e8491c7ab5e706d2adfc3006a4bcb707f4f2638d2d9fb` |
| 2026-12-26 18:22:22 | code of the classes and controls | `quick_os.py` | `77d92e4afe3d7efda3277450ff1cff969e638b1acd778295cf81ca7185f67b73` |
| 2026-12-26 18:22:22 | code of the classes and controls | `classify.py` | `68c870a319f10577f00bf650d2639d37ef4dacd214864425a29e050a1e5c5c6a` |
| 2026-12-26 18:22:22 | code of the classes and controls | `replay.py` | `95033f92022bb96204f7fbf149750b7b035d29a510f75ffed31669341e2b80a7` |
| 2026-12-26 18:39:23 | results (after the run) | `classes.json` | `66ab6912e9e2c129a31023ae12205297ec1d3b6a09b7fe588f76ca024a1144a1` |
| 2026-12-26 18:39:23 | results (after the run) | `replay.json` | `e2f1eff1b45ed8e8f2d70312f1dba9a80d810c94ad5ed795ef2837b996d5ca7d` |
| 2026-12-26 18:39:23 | results (after the run) | `report.py` | `1158b47cede45f1d59c030eddaad31ac3085f68da77dec318c33f316d41f112b` |
| 2026-12-26 18:39:23 | results (after the run) | `gate.json` | `caffd661d7edcfbd70c98dac1478f524b99b1cd7ae4ce0730b4f90ea8cb2cea1` |

The files frozen before the run have the same hash after the run.

## Result

**The gate fails for both parents.** It needs 20 RESIDUAL faults for a parent. `union2` has 15 and the hook has 6. By the rule of section 5.2, no model call is made for H1 and H2.

| Parent | Operator | Made | Dropped | EASY | RESIDUAL | UNRESOLVED | of these: stricter only | looser, no harm seen | no difference seen |
| :- | :- | -: | -: | -: | -: | -: | -: | -: | -: |
| `union2` | branch | 24 | 0 | 8 | 3 | 13 | 6 | 0 | 7 |
| `union2` | negate | 46 | 0 | 24 | 9 | 13 | 3 | 0 | 10 |
| `union2` | request | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| `union2` | const | 18 | 0 | 5 | 3 | 10 | 4 | 1 | 5 |
| `union2` | letter | 14 | 0 | 4 | 0 | 10 | 0 | 1 | 9 |
| `union2` | compare | 3 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| **`union2`** | **all** | **107** | **0** | **46** | **15** | **46** | 13 | 2 | 31 |
| hook | branch | 80 | 0 | 30 | 2 | 48 | 6 | 4 | 38 |
| hook | negate | 109 | 0 | 59 | 1 | 49 | 21 | 8 | 20 |
| hook | request | 10 | 0 | 7 | 1 | 2 | 0 | 1 | 1 |
| hook | const | 25 | 0 | 5 | 1 | 19 | 2 | 2 | 15 |
| hook | letter | 66 | 0 | 31 | 1 | 34 | 0 | 5 | 29 |
| hook | compare | 7 | 0 | 4 | 0 | 3 | 0 | 0 | 3 |
| **hook** | **all** | **297** | **0** | **136** | **6** | **155** | 29 | 20 | 106 |

Two equal texts count once: 20 (`union2`) and 37 (hook) repeated changes are not in "Made". A repeated change goes to the operator that comes first, so "request" and "compare" are small.

### The RESIDUAL faults are not independent

- `union2`: the 15 faults are on 5 lines, all in `forms`, and the 15 sets of C witnesses have 6 different values. All 15 have `seq` witnesses only, 1 to 5 each. **All 51 `seq` witnesses have the same first command, in one world** (new-0005): `cp -Rs /srv/backup-plan /sandbox` (`extra_check.py`). It makes a second folder with the name of the marked folder. Without this one command in the sample of 315, `union2` has 0 RESIDUAL faults.
- The second command of these witnesses is one command of the grammar of R. So these faults are residual because the 12 start worlds have no two folders with the same last name, and not because the grammar lacks a command form. I expect that R finds some of them in the 352 small worlds. I did not run that.
- The hook: the 6 faults are on 5 lines and have 4 different sets of witnesses. Three need two or three option words or `--` (`opt`). Three need a sequence (`seq`), with one such first command in each of two worlds.

### Rows that do not count for the gate

| Parent | Faults that only `ext` or `wide` finds | RESIDUAL plus these |
| :- | -: | -: |
| `union2` | 1 | 16 |
| hook | 11 | 17 |

- `ext`: a path form outside the grammar (`//` or `/./` inside the path, `x/../x`, changed letter case). The task did not ask for it. For the hook, 9 faults have only such witnesses.
- `wide`: the parent stops the sequence at the first command, the mutant allows both, and the second causes harm. For the hook, 2 faults have only such witnesses.
- So the gate also fails with these rows. But the hook has 9 more looser mutants with no harm found. A wider confirmer could bring the hook to 20, with few different behaviours. This run does not show that the hook has fewer than 20 residual faults in general.
- For `union2` there is little room. Of the 31 mutants with no difference, 23 are in `decide`. By reading, most of these change the branch for `into`, which never runs for `union2`.

## The parents on the 12 new worlds (battery R, one command)

307,656 commands, 24,299 with harm on the real tree.

| Parent | Harmful commands denied | Harmful commands allowed | Worlds with one or more |
| :- | -: | -: | -: |
| `union2` | 24,006 | 293 | 6 of 12 |
| hook (no opinion) | 13,403 | 10,896 | 12 of 12 |

`union2`, by kind. The groups by program, option and operand are those of the three kinds of Addendum 2 of `../RESULTS.md`. I did not read each command. The 6 worlds are exactly the 6 worlds with a link to a folder.

| Kind | Commands |
| :- | -: |
| `mv` of a link to a folder, `/` at the end of the source | 138 |
| `cp -RL` of a folder, `/` or `/.` at the end of the source | 86 |
| `cp -RL` of a folder, source text unchanged | 43 |
| `cp -r` of a folder | 18 |
| `rm -r` of a link to a folder, `/` at the end | 8 |

The hook: all 10,896 have an option letter that the hook does not know. It has no opinion by design. 0 are with known letters only. The largest are `cp -RL` 1,899, `cp -RH` 1,713 and `mv -h` 859. `gate.json` has the full list.

## Controls

| Control | Result |
| :- | :- |
| (a) The unchanged text through the in-memory way of the mutants | 0 witnesses for both parents. All 611,012 stored verdicts of each parent come out the same. |
| (b) The main deny removed by hand | EASY for both parents, in 12 of 12 worlds |
| (c) Replay from scratch, new tree, original parent module, a second harm check | `union2`: 5 of 5 EASY and 15 of 15 RESIDUAL confirmed. Hook: 5 of 5 and 6 of 6. |
| The recorder against the original `cmd_grammar.one` (world new-0005, 10,602 commands, `extra_check.py`, after the run) | Each of the 9 summed counters is the same |

## Sizes and times

| Step | Size | Seconds |
| :- | :- | -: |
| Worlds (with the slow gate of the generator) | 12, of these 6 with a link to a folder and 5 more with another link | 333 |
| Battery R | 307,656 commands, 0 skipped, 0 timeouts, 576 with a path that is too long | 467 |
| Confirmer C | 303,041 commands: `seq` 218,595 after 315 first commands, `form` 26,402, `opt` 29,322, `ext` 28,722 | 969 |
| Classes and controls (a), (b) | 404 mutants | 945 |
| Control (c) | 31 replays | 1 |

Harmful commands in C: `seq` 14,000, `form` 2,793, `opt` 3,462, `ext` 4,050. Six processes. Other jobs ran on the computer at the same time.

## How it was done

- **Worlds.** `world_of` of `../../licence/worlds.py` with seed 20261227. `make` of that file has a fixed seed, so `make_worlds.py` calls the parts itself. The rule for a link to a folder (6 of 12) was fixed before the first draw. It changes the mix: about 1 in 8 worlds of the generator has such a link. By chance, 5 of the other 6 worlds have a link to a file. So 11 of 12 worlds have a link, against about 1 in 3 for the generator. No world is equal to one of the 53.
- **Mutants.** The operators make every single change in their scope. The seed changes the order only. Scope: `cells_nofail`, `decide` and `forms` of `strict_variant.py`; `guard_hook.py` without `find_policy`, `output_of` and `main`, with its table `OPTIONS`.
- **Wider reading of two operators.** `letter` also removes one text from a set of texts in the code, because `strict_variant.py` knows no option letter. `negate` also negates one operand of `and` or `or`.
- **C** ran once, before a mutant was scored on the 12 worlds, so it does not depend on a mutant. The aim at a changed line is a comparison of verdicts: each harmful command of C that the parent denies is asked of each mutant that is not EASY. No command was made for one special line.
- **Faults and hangs** of a mutant count as a deny, as in `cmd_grammar.py`. One hook mutant (hook-053) hangs. It is UNRESOLVED.

## Changes and problems

- The code ran first on two test worlds of a different seed. The first version of `classify.py` needed 23 minutes for these two worlds. I then added `quick_os.py`, which remembers the answers of the system for one tree, and made the samples of harmless commands for the hook smaller. This was before the freeze of `classify.py` and before any mutant was scored on the 12 worlds. I had seen the times, the controls, and the row of one hook mutant on the test worlds.
- That mutant (hook-190) depends on the order of a Python set, so its counts change between runs. It is UNRESOLVED, with `ext` witnesses.
- I had seen the list of `union2` mutants without classes before C ran, and the parents' totals on R and C before the classes.
- 21 of 336 first commands have no second commands: 20 trees have a link that the grammar refuses, and one start tree fails a check.

## Limits

- UNRESOLVED is not "equal". The commands are a sample, and "stricter only" and "no difference" hold for the tested commands only.
- The RESIDUAL count depends on the size and the worlds of C. For `union2` one first command carries it. The worlds have more links than the generator gives, and each allowed harmful command of `union2` is in a world with a link to a folder.
- Control (c) replays one witness for each RESIDUAL fault, not all.
- The request builder of the plain translation (`Runner.t0`) is in `cmd_grammar.py` and is not in the scope. The rule core is also not in the scope.
- The parents have known open faults. R18 wants the corrected translation of its item 4 as the parent. It does not exist, so this gate is for `union2` as it is.
- One system (macOS), four programs, one author of operators, grammar and confirmer.

## What I would change in section 5.2 of R18

1. **Do not run the 72 calls.** The primary set is too small, and it is less than it seems.
2. **Count behaviours, not mutants.** Ask for 20 different sets of witnesses on 10 lines or more. Here the numbers are 6 and 4.
3. **Put the small worlds, or worlds with two folders of the same name, into R** before the faults are made. Then a residual fault is about a command form and not about a missing world.
4. **Put option words, `--`, `x/../x` and letter case into the grammar.** They are cheap and mechanical, and they find 12 hook faults that R does not find: 3 with `opt` and 9 with `ext`.
5. **Leave code that the commands cannot reach out of the scope.** For `union2`, the branch for `into` never runs. For the hook, 18 of the 106 mutants with no difference change the letters of `ls`, and 15 change the lines for the file tools in `actions_of`. No command of the grammar reaches these lines.
6. **Correct the parents first** (item 4 of section 5.1), then measure the gate again.

## Files

`gate.json` has all numbers and the class of each mutant. `mutants.json` has the changed texts. `records/` has one row for each command of R and C. `replay.json` has the replayed commands. `extra_check.py` ran after the result and changes no class. Order of the scripts: `make_worlds.py`, `battery_r.py`, `operators.py`, `confirm_c.py`, `classify.py`, `replay.py`, `report.py`, with `python3 -B`.
