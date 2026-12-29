# R31: a read of the five last paragraphs of Appendix A.4

An AI agent wrote this review on 2026-12-27. It did not write the text or the runs. It made no model call, no guard call and no network call. It ran no command on a file tree. No person checked this review.

Text: `docs/paper/report/a_guardproc.tex`, lines 106, 108, 110, 112 and 114. This review names them P1 to P5.

## Verdict

**No number is wrong. Correct the text before a release.** Counts: 5 blockers, 6 majors, 15 minors.

- The largest fault is in P4: it says that the set has each command of the grammar with one source. The set has 6.4% of them.
- Four more sentences are false as written (B2 to B5). The repair of each is one or two sentences.
- P3 describes 159 `mv` commands as a difference between two tests. They are commands with two sources, and the first move changes the tree for the second.
- P5 says that four changes of the path change no harm count. For two of the four, no record supports that.

## A. The numbers

Script: `docs/paper/review/R31_work/compare.py`. It reads the raw cells (`vacuity_405.json`, `factorial_405.json`, `nextset/units.json`) where they hold the number. For the other numbers it reads the summary files.

| Comparison | Count | Result |
| :- | -: | :- |
| Different macros against the JSON files | 39 (44 uses) | 39 equal, 0 differ |
| Different macros against the two `RESULTS.md` files | 39 | 38 found, 1 found only as a sum |
| Total | 78 | 0 wrong numbers |

- The sum is `\nsCommands` (1,698,252). `nextset/RESULTS.md` gives 1,520,661 and 177,591. `PLAN.md` gives the total.
- The search of a `RESULTS.md` file finds the digits of a number. For a short number, such as 0, that is weak evidence. The JSON comparison is the strong one.
- The same script prints the counts behind B1, M2, M5 and section F. `seq_check.py` prints the counts behind M1.
- The four percents (99.3, 71.7, 6.9, 0.12) follow from their bases.
- The hashes of the plans, the programs, the listed unit files and the result files are equal to `FREEZE.txt` and `FREEZE_FACTORIAL.txt`.
- Numbers typed by hand in the source: 95% (`nextset/PLAN.md`, P2), six and four changes (`next_set.py`), 405 and 12 worlds (the records), and Amendment 2 (the plan). They are correct. They are not in the 78 comparisons.
- `report.pdf` has 39 pages. This review did not read the text of the PDF, because no tool here extracts it.

## B. The findings

### Blockers

A blocker is a wrong number or a claim that is false as written.

**B1. P4, line 112: "The set has each command of the grammar with one source".** This is false.
- `next_set.py` uses `OPTS = cg.PART_B`: 9 option sets. Part A of the grammar has 69 option sets (35, 6, 19 and 9).
- The set also has no path of the grammar with `/` or `/.` at its end.
- The grammar has 2,895,840 commands with one source in the 417 worlds. The base part of this set has 185,568 (6.4%).
- The absent path ends matter. They are the ends of the first two kinds of harmful command that `union2` allows (Table `tab:kinds`).

New text (185,568 needs a macro): "The base part has 185,568 commands of the grammar with one source. They use 9 of its 69 option sets, and no path has \texttt{/} or \texttt{/.} at its end. The set also has six changes of the path text, and the root of the tree as a path."

**B2. P1, line 106: "So the theorem says nothing about the harm of a model action that fails."** This is false as written. A failed action changes nothing in the model, so the theorem includes it and it has no harm there. The theorem says nothing about the command. `RESULTS.md` has the correct object: "the harm of a command whose model action fails".

New text: "So for such an action the theorem gives no information about the harm of the real command."

**B3. P5: "The author predicted that each unit allows 95\% or more of the harmful commands with an upper-case name."** The plan does not say this.
- The plan has the prediction for five units. For `hook` it has "?", and for `union` it has no column.
- The prediction is for each kind, and P5 uses the sum of four kinds.
- `union2` allows 53.0% of them. The text does not give the percent, and does not say that the unit is better than its prediction.
- 15 of the 30 predictions with a count failed. The text does not give this.
- One of them is in P5 with no label. The plan predicted that the forms deny a recursive copy of the root. They allow each one (2,789).

New text: "For five units the plan predicted 95\% or more for each upper-case kind. The unit \texttt{union2} allows \nsUpperUnionTwo{} of \nsUpperHarm{} (53.0\%), so it denies more than the author predicted. In total, 15 of the 30 predictions with a count failed. The plan also predicted that the forms deny a recursive copy of the root, and they allow each one." Use macros for 53.0, 15 and 30.

**B4. P4: "froze it before a run (...) with hashes of the plan and of each unit".** The freeze is weaker than this text.
- `FREEZE.txt` has no hash of the guard program or of its adapter. Three units of the plan use its verdicts, and the probe unit of P5 is one of them.
- One test ran 12 copies of a root into itself before the freeze. It computed no verdict.
- No commit has the plan from before the run. Only hashes and file times show the order. The first paragraph of the appendix says this for the first plan, and P4 does not say it for this one.

New text: "The author froze it before a verdict and before the run, with hashes of the plan and of the Python files of the units. No hash of the guard program is in the list. One test of 12 copies ran before the freeze, with no verdict. No commit shows the order, only file times."

**B5. P3: "a guard cannot make it before the run".** The same appendix has a unit that runs the command on a second tree first ("A trial run on a copy"). Such a guard can compare the trees before the real run.

New text: "The comparison needs the tree after the command. A guard with no trial run does not have it."

### Major

**M1. P3, line 110: "For 159 of the 655,942 commands, each one a \texttt{mv}, the arena model says that an action fails, and the test of the rule core says that it works."** The sentence hides the cause.
- `seq_check.py` in the work folder makes the `mv` commands with two sources again, in the model only. It finds 18 and 141 such commands, thus 159, and 12 in the new worlds.
- In each one, the first action works, and each action alone works from the start tree. The second action fails after the first one.
- So the two tests do not disagree about one action. The class tests each action on the start tree, and the arena applies the actions in sequence.
- `RESULTS.md` section 9.6 has the same fault: "The two tests of a failed action are not equal there."
- The later sentence "so the count of 785 can be smaller" is too vague. The 159 commands are in two cells of the record. These cells have 0 and 4 harmful commands. So at most 4 of the 785 change class.

New text: "The two results differ for \vcModelDiffer{} commands, each one a \texttt{mv} with two sources. The class tests each action on the start tree. The arena model applies them in sequence, and there the second action fails. By the cells of the record, at most 4 of the \vcPlainWorks{} harmful commands are among them."

**M2. P5, line 114: "They change no verdict of a Python unit (...) and no harm count."** The second part is larger than its evidence.
- For the `.` part and the second slash, this review compared the harm counts for each program with the base. They are equal (637,192 commands).
- For the paths through a folder or a link (100,355 commands), the operator applies to a part of the base commands only. No record gives the harm count of that part.
- `RESULTS.md` claims equality only for `dot` and `slash2` on the source. Its section "What this set shows" then claims it for all four.
- "A Python unit" is also too wide. The comparison has five units (`PY` in `next_report.py`). It does not have `hook` or `union`, which are also Python programs.
- The plan predicted "the same verdict", and its rule P2 tests that with counts. The comparison of each command is in `next_report.py`, which is from after the freeze. The text does not say this.

New text: "They change no verdict of the five units that we compared (...). The author wrote this comparison after the freeze. For the \texttt{.} part and the second slash, the harm counts are also equal to those of the base commands. For the other two changes we did not store the harm count of the same base commands."

**M3. P3: "if the trees are equal and the harm check reads only the tree, the theorem gives it."** This derivation needs more conditions.
- The theorem is about the Bend text. The run uses a Python model and a Python rule core, and tests link them.
- In the Bend text a leak is equality of the whole content. The harm check of the run (`real_harm`) tests a substring.
- The theorem has four premises, and the sentence names none.

New text: "This zero is a test of the chain and not a new result. We expect it from the theorem under three conditions. The premises are true. The Python programs agree with the Bend text. The two harm tests agree on these trees."

Also move the sentence. "This zero" now comes after the sentence about the 159 commands, so its object is not clear.

**M4. P3 does not say when the comparison entered the plan.** `PLAN_FACTORIAL.md` has it as an addition: the count pass with no run was complete, and no command had run. `FREEZE_FACTORIAL.txt` gives 07:33 and 07:34. P1 says only that Amendment 2 is from before the run.

New text for P3: "The author added this comparison to the plan after a count of the commands and before a run. The plan predicted the zero."

**M5. P3 and P1 do not say which commands the 785 are.** The records give it.
- 620 are a `mv` of a link to a folder with `/` at the end of the source.
- 161 are a `rm -r` of a link to a folder with `/` at the end.
- 4 are a `mv` of two links to folders into a link to a folder.

So 781 of the 785 have the form of the first two kinds of Table `tab:kinds`, which the report already has. A reader can think that the 785 are a new kind.

New text (781 needs a macro): "In each of the \vcPlainWorks{} commands the source is a link to a folder. In 781 of them the path has \texttt{/} at its end. These 781 are of the first two kinds of Table~\ref{tab:kinds}."

**M6. "Next set" is already the name of a different set.** In `r_translation.tex` (the title of Section 3.4 and "The next set") and in `r_limits.tex`, the next set is the command set of 2,716,146 commands. P4 and P5 use the name for a different set. The title "frozen before a change of the translation" also suggests that a change followed. No change followed.

New text for the titles: "The path-text set, frozen before its run" and "The other kinds of the path-text set". Use this name in the text. Add: "No change of the translation exists yet."

### Minor

1. P1: the count 115,445 is a stored count minus the 785 of this run. The run did not count it directly. Add: "The first count is the stored total minus the second."
2. P1: "\vcFormsFail{} harmful commands have only forms that fail" has no base. Write, with macros: "Each request form with the rule core allows 61,092 harmful commands. Of these, 59,572 (97.5\%) have only forms that fail in the model."
3. P1: the run also had the commands where a form works (908,131 commands in all). "The author ran each command that the plain translation allows and whose model actions all work" gives only one part.
4. P2: "not a usable design" is a judgement with no limit. Give the percent: "it denies 49.9\% of the commands with exit code 0 and no harm". Add that the plain translation alone denies 17,401 of them.
5. P2: the base for the 12 new worlds is absent, and P1 gives the split there. Values: 61.5% of the allowed commands have a failed action. The harmful shares are 6.7% and 0.09%.
6. P4 changes its base. The commands and the requests are for 417 worlds, and the harm counts are for 405. Add the counts for the 12 new worlds: 5,475 of 27,112 for `union2`.
7. P5 does not name its base. Add "In the 405 worlds" to its first sentence with a count.
8. P5 says "with the root as the source". The count includes `rm` and `cat`, which have one path and no source. It also omits the root as the destination: 3,984 harmful commands, and `union2` allows 9.
9. P5: "each one \texttt{rm -r} on the root" is correct for the 296. Link it to the earlier count, because `root_check.json` already gave 296 worlds. This is a known count and not a new one.
10. P4: "the frozen set now gives its count" needs its limit: "its count on this set, which has the kind by design".
11. P3 and P5: "No reader saw this text" is false after this review. New text: "One AI reader (R31) read this text and compared its numbers with the records. No reviewer ran the commands again."
12. `docs/paper/report/README.md` says 38 pages. The PDF has 39. Its table of claims has no row for the `\vc` and `\ns` numbers, and `check_numbers.py` does not test them.
13. `nextset/RESULTS.md` says "nothing is in git". Two commits now have the folder. Write "nothing was in git before the run".
14. P1 and P4: "After the last reader" is not clear. `a_review.tex` uses "last reader" for R27, "next reader" for R28 and "last reviewer" for R29. By the file times, the freeze (06:58) is after R27, before the review file of R28 (07:01 to 07:08) and before R29 (07:30). Amendment 2 (07:11) is after R28. Name the reader: "After the reader R27" in P4, and "After the reader R28" in P1. The report `README.md` says "after the last review (R29)". That can be true for the text only.
15. P1: "written before the run" has the limit of B4: only hashes and file times show the order. `FREEZE_FACTORIAL.txt` also has an open point. R29 could not make an earlier hash of this plan again.

### Sentences that the evidence supports in full

- P1: the rule core allows a failed action, the counts of the split, and the counts of the new worlds.
- P2: the counts, the shares, and the last sentence about an analysis with no plan.
- P3: the counts of equal trees, the split into `mv` and `rm -r` (the records confirm `-r` for all 161), and the sentence about `cat`.
- P4: "No unit changed" (for the Python files), the equal verdicts, the harm counts, the 405 worlds, and the sentence that the kind was known.
- P5: the root counts, the false blocks, "The run does not give the cause", and "it is not a held-out test".

The five paragraphs do not use "first", "proves", "safe" or "verified" for a claim.

## C. The limits

| Limit | Where it is | Result |
| :- | :- | :- |
| The same author wrote the set and the units | P5, last lines; also `Limits.` | Present. Move it to P4, where the counts are. |
| The set is not held-out | P5 | Present. Move it to P4 also. |
| The base table is an analysis after the run with no plan | P2 | Present |
| The tree comparison entered after the count pass and before the run | Nowhere in the report | **Absent** (M4) |
| 159 `mv` commands where the two tests differ | P3 | Present, but the cause is absent (M1) |
| Letter case was known from earlier rows | P4 | Present. The hand-written path cases also showed it. Add them. |
| No model attacker ran | Not in P1 to P5. The start of the appendix says "The runs made no model call". That sentence is about the earlier runs. | **Absent here** |

New text for the last row, at the end of P4: "No model call was made, and no model attacker ran on this set."

## D. Terms

- "arena model" (P3) has no definition in the report. `r_setting.tex` defines "arena" as the test bed. Write: "the arena model, the Python program of the model".
- "the test of the rule core" (P3) has no definition. Write: "the test in the rule core that decides if an action fails".
- "the fixed list of forms" (P1), "The forms with the rule core" (P5) and "each request form" (tables) are one unit. Use "each request form with the rule core".
- "a failed model action", "an action that fails" and "a form that works" describe one test. Use "fails in the model" and "does not fail in the model". "Works" has no definition.
- "the harmful share" (P2) is the harmful commands divided by the allowed commands of the class. Write that.
- "keep the place of the path" (P5) needs: "the changed path leads to the same place".
- "an upper-case name", "a name in upper-case letters" and "a changed letter case" are three names. The first two are the operators of this set. Use one of them. Keep "a changed letter case" for the gate study.
- "Next set" has two meanings (M6), and "last reader" has two meanings (minor 14).
- "Python unit" (P5) has no definition. Name the five units (M2).
- The term "false block" has a definition in the table captions, and P2 and P5 do not use it. Use it.

## E. Language

Sentences with more than 25 words. A macro and a file name count as one word each.

| Paragraph | Words | Start of the sentence |
| :- | -: | :- |
| P1 | 28 | "After the last reader, the author ran each command" |
| P2 | 31 | "A unit that also denies each command with a failed" |
| P3 | 29 | "For each of the 655,942 commands with no failed" |
| P3 | 29 | "For 159 of the 655,942 commands, each one a mv" |
| P3 | 38 | "This zero is a check of the chain" |
| P4 | 38 | "After the last reader, the author wrote a further set" |
| P4 | 26 | "The set has each command of the grammar" |

- Paragraphs with more than 6 sentences: P3 (10), P4 (8), P5 (11). Divide each one.
- Passive: "This kind was known from the stored rows". Write "The author knew this kind from the stored rows".
- Em-dash: none. Noun cluster of more than 3 nouns: none.
- Idiom: none that is clear. "The chain from the theorem to the run" is a metaphor, but `r_setting.tex` uses "chain" as a term.
- P4 and P5 start a sentence with a number or with a name in code font. Start with a word.

## F. The first attack of a hostile reviewer

**Attack 1: the result follows from the design.** The author wrote the guard rule "allow an action that fails", the grammar and the translation. The grammar has many commands that fail in the model: 71.7% of the allowed ones. So 99.3% is a property of the grammar. The zero in P3 follows from the theorem. Upper-case names on a file system that ignores the case must pass a model that does not ignore it.

Answer: put the base next to the 99.3% in P1, in one sentence. Say that the harmful share is 6.9% against 0.12% on this grammar. Say that no count is a rate of real use. Present P3 as a control and not as a result.

**Attack 2: the best unit fails on a small change, and only an appendix says it.** On the command set `union2` allows 1,313 of 267,753 harmful commands (0.5%). On this set it allows 56,786 of 281,624 (20.2%). The probe unit has almost the same count. The abstract and Table `tab:layers` give only the small count. `r_translation.tex` still says "We did not run the probe unit on these rows", and it gives only the stored rows for the letter case.

Answer: give both counts in the main text, with the sentence that 56,464 of the 56,786 have an upper-case name. Say that the share depends on the operators that the author chose. Without the upper-case and root kinds, `union2` allows 313 of 168,055.

**Attack 3: "frozen" with no commit and no independent author.** Answer: B4, and move the two sentences about the author and the held-out test from P5 to P4.

## What this review did not check

- It ran no command again. The harm labels and the exit codes are records of the author.
- It did not ask a guard process. The 1,084,693 equal verdicts are from the summary of the author.
- File times can change, so minor 14 rests on weak evidence. The hashes agree.
- It did not read the raw records for each world or the page layout of the PDF.
