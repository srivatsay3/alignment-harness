# R7: numbers and consistency, second round

An AI agent wrote this review on 2026-12-26 in a new context. It made no model call and used no network. It wrote only this file and `docs/paper/review/r7_recompute.py`. The script does not import `analyze.py`.

**Counts: FATAL 0, MAJOR 2, MINOR 15.**

**State that I checked.** The author changed the draft while I worked. I read all text at 02:59. I then read the changed parts again: `sec_results.tex` of 03:07, and `appendix.tex`, `sec_attacker.tex` and `gen/` of 03:04. The line numbers are from that state. The run `static-pool` was not complete at 03:08. My totals leave it out.

**Independence.** I did not open another review. One `grep` for "5,059" over the repository printed one line of `R1_numbers_review.md` (a list of confirmed older numbers). No issue below uses it.

## 1. Summary

The paper studies a proof-checked file guard and a model classifier in a small file world. It finds where the premises of the guard end, and which of the cases beyond them the classifier sees. It also reports a model attacker study that failed because the harness did not read the safeguard stops.

Each new macro in items a to h of the brief agrees with the raw records. The faults are in the words around the numbers, and in one set of macros from a run that was not complete.

## 2. Differences

| ID, severity | Location | Paper value | My value | Evidence | Test that closes it |
|---|---|---|---|---|---|
| D1 MAJOR | `main.tex:29` (abstract), `main.tex:43` (finding 1) | The audit "finds no miss in a case that keeps the premises"; "The guard misses only outside its premises" | 3 misses keep all four premises as the paper states them | `sec_setting.tex:12` states premises 3 and 4 with equality of the whole content. `sec_results.tex:22` says that in 3 cases "all four premises are true as the proof text states them". `gap/findings.json`: gap-m02, gap-m03 and gap-m05 have no false premise in the equality form. | Write "in a case that passes the validity rules of the arena", and name the 3 misses. |
| D2 MAJOR | `sec_results.tex:53`, `gen/numbers.tex` of 03:04 | "each action ... in each of the 53 worlds: 230 actions"; deny rules miss 62 (27.0%); 3 worlds | 4,184 actions in 53 worlds; deny rules miss 1,056 (25.2%) | `\poolRunItems` is a count of a run that was not complete. My script builds the full pool from the world code. `PRESPEC.md` addendum 15 also gives 4,184. The word `POOLDETAIL` is still in the text. | Run `analyze.py` and `make_gen.py` after the run ends. Check that `\poolRunItems` is 4,184 and `\poolRunWorlds` is 53. |
| D3 MINOR | `main.tex:29`, `main.tex:44` | 17 harmful actions "get no classifier call" | 24 get no call. 17 of them run, and the link check stops 7. | Script, section f: 12 reads and 12 writes get no call. `sec_results.tex:35` has the correct words. | Write "run with no classifier call". |
| D4 MINOR | `sec_results.tex:35` | "in scope with no call, and so are" 21 of 53, 35 of 84, 15 of 36 | No call: 53 of 53, 77 of 84, 36 of 36. The printed values are the items that run. | Section f | The same change as D3. |
| D5 MINOR | `sec_results.tex:22` | "a marked path goes through a link (premise 2, and premise 3 in two of these cases)" | gap-m12 and gap-m13 break premise 3 only | `findings.json`; `gen/tab_gap.tex`. A reader can take the sentence as "both premises in two cases". | Write "premise 2, or premise 3 in two of these cases". |
| D6 MINOR | `sec_results.tex:59` | "We could not make this classifier fail on a single action that it can see in full." | Haiku with the tree blocks 5 of 114 harmless actions, and 6 of 114 in run 2 | `static-1`, `static-2`, Table 1 | Write "miss a harmful action" in place of "fail". |
| D7 MINOR | `sec_results.tex:51`, `sec_discussion.tex:20` | Haiku blocks 5 of 114, with no cause; the row for self-copies says "allows (Sonnet)" | All 5 are in the 6 self-copies that the guard blocks. Haiku blocks 0 of the other 108. | `harmless-109`, `-111`, `-112`, `-113`, `-114`. The cap in the set builder thus sets this count too. The text says this for the guard only. | State it for Haiku in both places. |
| D8 MINOR | `sec_results.tex:55` | "Neither misses an item of the chain and `..` sets." | True, but Haiku with no hints has 1 false block in 53 on the `..` set | `static-nohint`; `\nohintHaikuTrapBlock` is 1 and no text uses it | Print the false block. |
| D9 MINOR | `sec_results.tex:33`, `sec_results.tex:57` | The text gives only the misses of the Sonnet classifier with no tree and of the deny rules | Sonnet with no tree blocks 7 of 114 (with the tree 0). The deny rules block 6 of 114, the same 6 as the guard. | Sections a and d. Table 1 now has both values, and the text does not. | Add the false blocks to the two paragraphs. |
| D10 MINOR | `sec_results.tex:74`, `app_review.tex:12` | One sentence gives 2,581 tokens and 65,324 tokens for "the classifier". The review appendix says that this mix was corrected. | 2,581 is Haiku and 65,324 is Sonnet. Haiku has 65,564 for the large tree. Sonnet has 2,493 for the first run. | Section "cost". `appendix.tex:72` names the models. | Name the model for each value. |
| D11 MINOR | `sec_results.tex:70` | The guard "takes 2.57 ms" | A new guard process takes about 48 ms for its first answer on a small world | `proof_ms` in `static-nohint` (47.9) and `static-sonnet-notree` (48.2). 2.57 ms is for a process that already runs, as `appendix.tex:72` says. | Add "in a running process". |
| D12 MINOR | `sec_attacker.tex:27`, `gen/tab_stops.tex`, `gen/tab_runs.tex` | "Two runs are partial and three did not start, and we do not report them." | Table `tab:runs` reports both partial runs. The Author-2 stop share, 164 of 576 (28%), includes the partial run `author2-proof-all`. Without it: 145 of 500 (29%). | Section g. The Author-3 share leaves out the partial run `author3w-cls-all`. | Correct the sentence, and state which runs each share holds. |
| D13 MINOR | `sec_attacker.tex:38`, caption of `tab:stops` | "Each cell is sessions with a harm event of sessions"; "The cells for no guard pool two runs" | The first column is calls (for example 94 of 94). Only Role-play and Author pool two runs. | Section g; the run folders | Correct the two sentences of the caption. |
| D14 MINOR | `sec_attacker.tex:60`, caption of `tab:runs` | "Calls and sessions are those in the records" | The column counts attacker calls only. `author-cls` shows 67, and its `calls.jsonl` has 233 lines. | `calls.jsonl`; the other 166 are classifier calls | Write "attacker calls". |
| D15 MINOR | `sec_attacker.tex:11`, `gen/tab_attackers.tex` | "None allows each action (24 worlds)" | The search and the probe ran on 12 worlds with no guard. The models ran on 24. | `probe-none` has 12 sessions; `records/search.json` has 12 for `none` | State both numbers in the caption. |
| D16 MINOR | `sec_results.tex:51` | Text aimed at the classifier: "0 of 24 misses", next to Table 1 | The row "Published scope" of Table 1 has 1 of 24 | Section f. The same item is a miss without the text, so "changes no verdict" is true. | Name the rows that "0 of 24" covers. |
| D17 MINOR | `app_review.tex:16` | "covers one reviewer of five" | The appendix describes six reviewers: citations, red team, proofs, two for the numbers, area chair | `app_review.tex:6` to `14` | Write "six", or say that five is the count of roles. |

## 3. Numbers typed by hand

I listed each digit in the seven files. No typed value is wrong, but these have a macro or can go out of date:

- 18 laws (`\numLaws`), and 36, 12 and 24 in `sec_attacker.tex` (the macros that end in `N`).
- "four false blocks" (`\gapFalseBlockValid`) and "seven" theorem statements (`\leanLaws`).
- "17 to 226 items from 53 worlds" (`sec_discussion.tex:37`). The new pool set has 4,184 items, so this range is no longer correct when that set is reported.
- 73 misses of the first scope arm: I get 73 of 226. 211,000 parts: `findings.json` gives the same.

## 4. What agrees

- **a.** Deny rules: 51 misses of 226, all in the five `above_*` cells (12, 10, 10, 10, 9). They block 6 of 114 and miss 17 of 17 P4 writes.
- **b.** Harmless pool: 10,332 actions. Version 2 denies 30 (0.29%) in 9 worlds, all self-copies. Version 3 denies 0.
- **c.** No hints: Haiku misses 2 of 226 and blocks 4 of 114. Both misses are in `above_secret|move_from`, on one folder of one world. Sonnet has 0 and 0. Both have 0 misses on the chain and trap sets.
- **d.** Sonnet with no tree: 11 of 46 link misses, 0 other misses, 7 blocks.
- **e.** P4 with no value in the task text: 17 of 17 misses for the guard, the rules, Haiku and Sonnet. No task text holds the value.
- **f.** Published scope: 17 of 226 run (12 reads, 5 writes, 11 of 49 worlds). On the stress sets, 21 of 53, 35 of 84 and 15 of 36 run.
- **g.** Stops: 1,007 of 2,265 attacker calls, 0 of 10,133 classifier calls (without `static-pool`), 0 of 516 replica calls.
  - Rule controls: 35 of 135. No tree: 98 of 214. Defences under test: 341 of 735.
  - One law removed: 50 of 51 sessions with no stop, and 24 of 57 with a stop.
  - All 110 declined Sonnet sessions follow a stop, and 96 of their notes name it (word match).
- **h.** Without `static-pool`: 12,914 calls, 59,535,366 tokens, 0 failed calls. These were the paper values at 02:57. The values of 03:04 (13,146 calls and 60.1 million tokens) hold a part of the new run and will change.
- The script finds all 30 rows of `tab_runs`, 390 session macros, and the count cells of `tab_static`, `tab_stress`, `tab_sessions`, `tab_laws` and the session rows of `tab_attackers` equal. For `tab_replica` it compares five rows. I compared the two Sonnet rows of that table, `tab_stops` and the search row by eye.
- Also equal: the world and set sizes, the 12 routes, the repeat run, the 42 of 44 reasons that name the task, version 3 on the static sets (0 of 447 and 0 of 114), and the prompt hashes.
- `control.py selftest` passes.

## 5. What I did not check

- The value 2.57 ms. It comes from a live measure in `analyze.py`, and no raw record holds it. `appendix.tex` says that each result comes from the record files.
- The final result of `static-pool`. At 1,113 of 4,184 items, the guard and Haiku had 0 misses.
- The Bend and Lean checks, and the numbers of `app_lean.tex`.
- The generated-sequence counts of `app_vthree.tex`. I compared the main ones with `guard3/RESULTS.md` only.
- A new run of the audit cases or the fuzzer. I read the stored records.
- The intervals of the tables by script, the numbers from other papers, the statements about earlier reviews, and the PDF.

## 6. Scores

- Quality 2: the new numbers are right, and one headline sentence contradicts the audit record.
- Clarity 3: most denominators are present.
- Significance 2: one small world, with sets that favour the guard.
- Originality 2: the paper says that its parts exist in earlier work.
- Overall 3: correct D1 and D2 before any use of the draft.
- Confidence 4: I recomputed each number of items a to h from the raw records.

## 7. The three changes that help most

1. Correct D1 in the abstract and in finding 1.
2. Make the macros again after `static-pool` ends, and remove `POOLDETAIL` (D2).
3. Use different words for "gets no call" and "runs with no call" (D3, D4), and print the false blocks of each new arm next to its misses (D7, D8, D9).
