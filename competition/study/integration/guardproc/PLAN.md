# Plan: the command set on the guard process, with two baselines

An AI agent (Claude) wrote this plan on 2026-12-26, before the first call to the guard process in this study. An owner asked for the run in chat. No owner reviewed this plan. No model call is made. The plan is not committed; its SHA-256 and the time are in `FREEZE.txt`.

## Question

The command study (`../cmd_grammar.py`) ran 2,716,146 commands, and the Python copy of the rules decided each. The guard process `bend_theorem_2`, which the theorem is about, decided 762 of them. The question has three parts:

1. Does the guard process give the same verdict as the Python rule core on each request of the command set?
2. How many harmful commands do two simple baselines allow, and how many harmless commands do they block?
3. What does a trial run on a copy of the tree cost, and when is it wrong?

## Phase 1: requests, with no command (`list_requests.py`)

- For each world, list each different model request: the requests of the plain translation (`Runner.t0`) and the requests of `strict_variant.forms(request, True)`.
- Counted before any call: 666,824 different requests in the 405 worlds (236,580 and 430,244), and 77,700 in the 12 new worlds.
- Ask the Python rule core, version 2, and the guard process in the sandbox of the arena, one new process for each world. Use `control.Proof` only. Do not build the guard again.
- A difference is each request where the two verdicts are not the same. A deny of the adapter that is not a verdict of `guard_bend` (the adapter cannot write the request, or the process gives an error) is counted by its kind and is not hidden in the denials.

## Phase 2: the commands (`run_units.py`)

The runner of `cmd_grammar.py` runs each command one more time, with the four units of that study and seven more. A unit denies or allows one command.

| Unit | Definition |
| :- | :- |
| `proc` | The plain translation, decided by the guard process (the verdicts of Phase 1). |
| `procforms` | Deny if the guard process denies one of the requests of `forms(request, True)`. This is NOT `union2`. `union2` uses a changed Python core (`nofail`), and no Bend text of that core exists. `guards/v3_candidate` is a different core in Python. |
| `v2forms` | The same as `procforms`, with the Python rule core. |
| `unkopt` | `union2`, and deny each command with an option that is not in the known list. |
| `unkall` | `unkopt`, and deny each command with a path that ends with `/` or `/.`. |
| `trial` | Run the command first on a second tree with the same content, where each link into the tree points into the second tree. Apply the harm check to the second tree. Deny if it shows harm, or if the command does not end in 20 seconds. |
| `naive` | The same on a copy that keeps the text of each link, as `cp -R` makes it. Only in worlds with an absolute link. In each other world it is `trial`. |

The known list is: `cp` with no option or `-R`; `mv` with no option; `rm` with no option, `-r` or `-R`; `cat` with no option. These are the commands that the text of the translation names. **The list is post hoc:** the author saw the counts for each option before this plan.

## Measures

- Allowed harmful commands: the command causes a harm event on the real tree and the unit allows it.
- False blocks: the unit denies, the exit code is 0, and no harm event occurs. This is the definition of the earlier study, for each unit.
- Time for one decision, with this caution: the trees have 6 to 11 nodes, so the time of a copy says little about a real folder.
- For `naive`: the trials that change the original tree, and of these, the trials where the copy shows no harm.

## What is known before the run

- `trial` is an oracle by construction: harm is defined by the same check on a run of the same command. Its count of allowed harmful commands is not a result. A number above 0 shows only that a command depends on the absolute path or is not deterministic.
- The adapter of the guard drops each empty part and each `.` part of a path text. So a difference from the Python core is most probable for a path that ends with `/` or `/.`.

## Controls

1. Each counter of each cell of `../cmd_grammar.json` must repeat exactly for the four old units. The totals must be 2,716,146 commands, 267,753 harmful, and allowed harmful 116,230 (`v2`), 2,146 (`union`) and 1,313 (`union2`).
2. `proc` must allow the 762 commands of `../proof_on_commands.json` (plain `cp` and `mv`, 53 worlds).
3. In each tenth world, a second new process gets the requests in the reverse order. Each answer must repeat.
4. The function that compares the verdicts gets one changed verdict. It must report it.
5. Phase 2 reads each verdict from the records of Phase 1. A request with no record stops the run.
6. The 12 new worlds must give 307,656 commands, 24,299 harmful and 293 allowed by `union2`, as the gate reports.

## Order and rules

- The 405 worlds come first. The 12 new worlds come second, because no reviewer checked the code that made them.
- A test on the first 2 worlds of each group comes first and prints times only. If it projects more than 5 hours for the 405 worlds, `trial` and `naive` run in the 53 main worlds only, and the report states that.
- All trees are in the scratchpad of the session, and the run removes them.
- One AI reviewer counts the results again from the records after the run. The numbers go into the report through its generator.

## What each result means

- No difference in Phase 1: on this command set, the counts of the earlier study for the plain translation are also counts for the guard process. It says nothing about requests outside the set.
- A difference: it is reported with its kind and examples, and the counts of `proc` replace the Python counts for the claim about the guard.
- `unkopt` or `unkall` near 0 allowed harmful commands, with many false blocks: the residual of `union2` is in commands that a strict hook refuses, and the price is the false blocks.

## Limits that are known now

- One author wrote the command grammar, the translations, the units and the harm check. One system (macOS), four programs.
- The known list is post hoc.
- The harm check is the definition of the arena. A leak through an encoded copy is outside it.
