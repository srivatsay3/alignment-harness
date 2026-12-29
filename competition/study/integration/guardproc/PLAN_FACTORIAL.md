# Plan: the missing cell of the two layers of `union2`

An AI agent (Claude) wrote this plan on 2026-12-27, before the run that it describes. No owner asked for this run by name: an owner asked for an autonomous analysis after the run of `PLAN.md`, and an AI referee (`docs/paper/review/R23_referee.md`, weakness 1 and weakness 5) found that the split of the layers is for one order only and that the false blocks have no base. No model call and no guard process call is made. The plan is not committed; its SHA-256 and the time are in `FREEZE_FACTORIAL.txt`.

## Question

`union2` has two parts: the request forms, and a changed core that does not stop at an action that fails in the model. The run of `PLAN.md` gives three of the four cells of the two parts:

| | Plain request | Each request form |
| :- | -: | -: |
| Unchanged core (the guard process gives the same verdicts) | 116,230 | 61,092 |
| Changed core | not measured | 1,313 |

(Allowed harmful commands of 267,753, on the 405 worlds.) The missing cell is the changed core on the plain request. With it, the effect of each part can be given for both orders.

A second gap: the count of false blocks has no base. The count of commands with exit code 0 and no harm is not stored.

## Run (`run_factorial.py`)

The runner of `../cmd_grammar.py` runs each command one more time on a real tree, with its four units and three more:

- `strictplain`: the changed core decides the plain request of the command (for a command with two sources: each of its requests). No request form.
- `v2forms`: the unchanged core denies one of the request forms. `run_units.py` has this unit, so it is a control.
- `denyall`: denies each command. Its count of false blocks is the count of commands with exit code 0 and no harm.

The 405 worlds come first, then the 12 new worlds of `../gate/worlds12.json`. No time is measured: other jobs of the session (AI readers, a Lean build) run in the same time.

## What is known before the run

- At the level of requests (`layers.py`): the changed core denies each request that the unchanged core denies, and `union2` denies each plain request that the forms on the unchanged core deny. So `strictplain` must allow at least the 1,313 commands that `union2` allows and at most the 116,230 that `v2` allows. The author has no number for it and makes no prediction.
- The author has seen all other counts of this table and of the 12 new worlds.

## Controls

1. Each counter of each cell of `../cmd_grammar.json` repeats for the four old units (405 worlds).
2. `v2forms` gives the counts of `units_405.json` and `units_new12.json` in each cell (denied, false blocks, allowed harmful).
3. `denyall` denies each command: its denied count is the count of commands in each cell, and it allows no harmful command.
4. In each cell: `v2` denied <= `strictplain` denied <= `union2` denied. This follows from the code if the code is correct.
5. No command at the time limit and no fault of a unit. If the computer sleeps in the run, the worlds in progress run again by the rule of `sleep_worlds.txt`.

## What each result means

- `strictplain` near 116,230: the changed core has almost no effect with no forms, so the forms are necessary first.
- `strictplain` near 1,313: the changed core alone gives almost all of the decrease, and the forms add little.
- Between: the report gives the four cells and the effect of each part in both orders. No part gets the name "most" unless both orders agree.
- The rate of false blocks of each unit is its false blocks divided by the `denyall` false blocks.

## Limits

The same as `PLAN.md`: one author, one system, four programs, trees of 6 to 11 nodes, a grammar that the author wrote. The changed core is the Python text of `strict_variant.py`, with no proof.

## Amendment 1 (2026-12-27, 05:03 PST, after the results of this plan and before the run of this amendment)

The reviewer R26 (`docs/paper/review/R26_factorial_recount.md`, part D) found that the two orders do not show one number: the harmful commands that each single part allows and that only the two parts together deny. It gave a range (49,962 to 52,436 for the 405 worlds; 3,877 to 4,434 for the 12 new worlds), because the records have no harm label for each command. The author read this range before this amendment.

Question: what is the exact count?

Method (`class_run.py`): for each command of the set, compute the verdicts of `v2`, `strictplain`, `v2forms` and `union2` with no command run. Run only the commands with the pattern "`strictplain` allows, `v2forms` allows, `union2` denies", with the runner of `../cmd_grammar.py`. Let X be the count of harmful commands in them. Then, with the stored counts of the run of this plan:

- the two single parts allow: X plus the harmful commands that `union2` allows;
- only the forms deny: the harmful commands that `strictplain` allows, less that count;
- only the changed core denies: the harmful commands that `v2forms` allows, less that count.

Controls: (1) in each cell, the count of commands and the denied counts of `v2`, `strictplain`, `v2forms`, `union2` are the stored counts of the run of this plan; (2) X is in the range of R26 for each of the two sets; (3) no command at the time limit and no fault of a unit.

## Amendment 2 (2026-12-27, 07:11 PST, after the results of this plan and of Amendment 1, and before the run of this amendment)

Question. Of the harmful commands that pass, how many have a model action that fails in the model?
A failed action changes nothing in the model, so the theorem says nothing about the harm of the command.
The reasons of the stricter requests (section 9.2 of `RESULTS.md`) show that each of them fails. They do not count the harmful commands.

Script: `vacuity_run.py`. No unit changes. A model action fails if `design_core.fails` is true (through `fail_reasons.reasons`).

- `plain_works`: `v2` allows the command, and no plain model action of the command fails.
- `forms_work`: `v2forms` allows the command, and one or more of its request forms does not fail.

Only the commands with one of the two patterns run on a real tree. The result is the harmful count in each pattern.
The harmful count with a failed action is the stored count (116,230 and 61,092; 11,344 and 4,959) minus that count.

Prediction of the author, before the count and the run: for the plain translation, more than 90% of the harmful commands that pass have a model action that fails.
For the request forms the author has no prediction.

Controls:
1. The counters of the verdicts of `v2`, `strictplain`, `v2forms` and `union2` for each cell are equal to the stored counters.
2. In no cell is the harmful count of a pattern larger than the stored count of allowed harmful commands of its unit.
3. Zero commands at the time limit, zero faults, and each command with a pattern ran.
4. The harmful count with a failed action (plain) is not smaller than the stored count that only the changed core denies (47,120 and 4,948), because the changed core differs from the rule core only for a failed action.

Addition to this amendment (written before a run of `vacuity_run.py` on a real tree; only the count with no run exists).
For each command of `plain_works` that ran, the script applies the plain model actions in the arena model and compares the model tree with the real tree after the command.
Prediction: no harmful command has a model tree that is equal to the real tree. This is a test of the chain from the theorem to the run, and not a control.
A harmful command with equal trees is a result that needs an explanation (a premise that is not true, the harm test, or a fault).
The `cat` commands change no tree, so for them equal trees say nothing about a leak through the output. The stored run has 0 harmful `cat` commands that `v2` allows.

Limits. The same author, the same worlds, the same grammar. The class "a model action fails" follows the Python rule core, and tests link it to the Bend model.
A command with two sources is in `plain_works` only if no action of it fails.
