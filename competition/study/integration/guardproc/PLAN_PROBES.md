# Plan: a unit that asks only the proof-checked guard, with one more request for each path

An AI agent (Claude) wrote this plan on 2026-12-27, before the run that it describes. No owner asked for this run by name: an owner asked for an autonomous analysis after the run of `PLAN.md`. An AI reader proposed the design (`docs/paper/review/R24_next_steps.md`, candidate (c)). No model call is made. The guard process is called only through `control.Proof()`, as in `list_requests.py`. The plan is not committed; its SHA-256 and the time are in `FREEZE_PROBES.txt`.

## Question

`union2` asks a changed copy of the rules in Python (`nofail`), which has no Bend text and no proof. Can a unit that asks only the compiled guard `bend_theorem_2` deny the same commands? The unit asks, for each request form of a command, the request and one more request for each path (a "probe"):

- copy: `read` of the source, and `write` of the destination (content: the empty text);
- move: `move` of the source to the free name `/free-name-for-a-probe`, and `delete` of the destination if the destination is not a folder.

The unit denies the command if the guard denies one of these requests. The four probe rules are in `probes.py`. The author fixed them before the first run of that file and does not change them.

## What is known before the run

- The author has seen each count of `PLAN.md` and `PLAN_FACTORIAL.md` runs that exist at this time, and the counts of `layers.py` and `fail_reasons.py`.
- `probes.py` ran with the Python rule core on the 744,524 stored requests. The changed core denies and the probe unit allows: 0 requests. The probe unit denies and the changed core allows: 11,792 requests, each a move that does not fail in the model. At the level of plain requests with their forms: 0 looser, 2,484 stricter.
- So if the code is correct and the guard process gives the verdicts of the Python rule core on the new requests, the unit denies each command that `union2` denies. Its count of allowed harmful commands is then at most 1,313 (405 worlds) and at most 293 (12 new worlds). This is known before the run and is not a result.
- Not known: the verdicts of the guard process on the probe requests (73,365 requests that are not in the records, with `read`, `write` and `delete` requests, which the first run did not have for `write`); if the count is below 1,313; the false blocks.
- The design is post hoc for both sets of worlds. A result here is not evidence for a different set of commands.

## Run (`run_probes.py`)

1. `requests`: for each world, each probe request that is not in the records of Phase 1 goes to the Python rule core and to a new guard process. The verdicts go to `records/probes/`.
2. `units`: the runner of `../cmd_grammar.py` runs each command one more time on a real tree, with its four units and three more:
   - `procprobe`: the unit of this plan, with verdicts of the guard process only;
   - `pyprobe`: the same with the Python rule core (a control);
   - `procforms`: the guard process on each form, with no probe (a control: `run_units.py` has this unit).
   The 405 worlds come first, then the 12 new worlds. No time is measured.

## Controls

1. Each counter of each cell of `../cmd_grammar.json` repeats for the four old units (405 worlds).
2. `procforms` gives the counts of `units_405.json` and `units_new12.json` in each cell.
3. The guard process and the Python rule core give the same verdict on each probe request, and each answer is a verdict of the Bend guard. If not, the report gives each difference, and `pyprobe` and `procprobe` can differ.
4. In each cell, `procprobe` denies at least the commands that `union2` denies, and it allows at most the harmful commands that `union2` allows. A cell out of order is an error of the code or of the request-level result.
5. No command at the time limit and no fault of a unit. If the computer sleeps in the run, the worlds in progress run again by the rule of `sleep_worlds.txt`.

## What each result means

- `procprobe` allows 1,313 and 293: on this set the changed core is not necessary. Each verdict of the best unit can come from the compiled guard. The code with no proof is then the choice of the requests only.
- `procprobe` allows less: the same, and the unit is stricter on some harmful commands. The report gives the cells.
- A difference in control 3: the report gives it first. The guard process and the Python rule core then differ on a request kind that the first run did not test.
- In each case the false blocks of `procprobe` go next to those of `union2`.

## Limits

One author, one system, four programs, small trees, a grammar that the author wrote, and a design that the author fixed after the results. The probe rules are new Python code with no proof and no review by a person. The theorem covers no rule of the form "deny if one of several requests gets a deny".

## Amendment 1 (2026-12-27, 03:35 PST, before a result of the `units` phase)

The `units` phase did not start. The run of `PLAN_FACTORIAL.md` is slower than the estimate (some `cp -R` commands of the small worlds make deep trees), and a second full run of the 2,716,146 commands would end after the time that the owner gave. So the method changes, and the question, the unit and the probe rules do not change.

New method (`probe_fast.py`):

1. For each command of the set, compute the verdict of each unit with no command run: `v2`, `union`, `union2`, `procforms`, `procprobe`, `pyprobe`. The verdict of a unit depends only on the world and the operands.
2. Run again only the commands where `procprobe` or `pyprobe` differs from `union2`, with the runner of `../cmd_grammar.py`. Each command of the set runs alone from the start tree, so a run of a part of the commands gives the same result for each of them.
3. For each cell, the counters of `procprobe` are the stored counters of `union2` (`records/units/`, the first run), corrected by the commands of step 2.

Controls of the new method, in place of controls 1 and 2 (controls 3, 4 and 5 stay):

- 1'. In each cell, the count of commands of step 1 is the stored count of runs, and the counts of denied commands of `v2`, `union`, `union2` and `procforms` are the stored counts. So step 1 gives the verdicts of the first run.
- 2'. After the run of `PLAN_FACTORIAL.md` ends, the full method of this plan (`run_probes.py units`) runs on the 53 main worlds and on the 12 new worlds. Each counter of `procprobe`, `pyprobe` and `procforms` must be the counter of the new method in each cell. The small worlds have the new method only.
