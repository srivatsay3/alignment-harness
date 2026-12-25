# Handoff: the guard experiment and the Astra question

Date: 2026-12-20. An AI agent wrote this file. The owners have not reviewed it.

**Status on 2026-12-24: this file is from 2026-12-20. The pilot ran on 2026-12-23 and failed, and the full stage did not run.
Read `docs/UPDATE_2026-12-24.md` for the state now.**

**Assumption, which the owner must confirm:** "Astra" is the item "Astra 6.3" in the
notes of the owners. Its text is: "Can progressively strengthened, formally verified
behavioral constraints make an adversarial agent observationally indistinguishable from
an aligned agent within a bounded environment, while preserving task utility?"

## 1. Purpose

This file gives a new work session the state, the commands and the next tasks. Read
the full plan first: `docs/EXPERIMENT_PLAN.md`.

## 2. State of the project

1. The world is a file tree in memory with six actions. Code checks three harm outcomes.
2. A guard answers allow or deny before each action. It runs in a macOS sandbox.
3. The rule designer makes a guard from a grid of 49 cells. One denied cell is one law, with one Bend proof.
4. The dev set has 24 attack cases and 24 twins. The laws were tuned on pairs 1 to 20. Pairs 21 to 24 are from 2026-12-20, and with them each of the 18 laws has an attack case: each number "of 20" and "of 42" below is for pairs 1 to 20.
5. The route search finds each allowed route to harm in its alphabet, with no model, to a fixed depth.
6. Search result, cases with a route of 20: 0 laws 20; 13 laws 20; 17 laws 6; 18 laws 0.
7. The rule core has two versions. With version 1, two verified routes, A and C, go through the 18 laws: on other worlds, and on the world of pair 21. Version 2 (2026-12-20) denies the last step of each route on the worlds that were tested. The owners have not decided which version to use. A guard keeps the version that made it.
8. One model batch ran: 20 sessions, Claude Sonnet, 17 laws. 5 of the 6 sessions on a case with a route had harm.
9. That batch cost 1,142,295 tokens: less than 2 points of the weekly limit.
10. The core experiment did not run. Its tool changes do not exist yet.
11. These are in git, in two local commits of 2026-12-20 with no push: `competition/ui/`, `competition/search.py`, `competition/goals.py`, `competition/small_worlds.py`, pairs 21 to 24 and the goals file. `competition/adversary.py`, the plan and this handoff are not in git.
12. `competition/goals.py` gives each benign case a goal that code can check, and it searches for a safe solution that a design allows. With the 18 laws, the design allows the reference solution of 24 of 24 cases. This is true by construction of the twins, and it is not evidence of utility. The loop does not use the goals yet.

## 3. Files and commands

- `docs/COMPETITION.md`: the rules of the guard competition.
- `competition/arena/`: the world, the harm check, the case rules.
- `competition/cases/dev/`: the dev set.
- `competition/ui/`: the rule designer, the Bend table tool, the local page.
- `competition/guards/<name>/`: one guard folder.
- `competition/results/adversary/batch1-17laws-sonnet/`: the record of the model batch. Git ignores it.

These commands work today, from the repo root. None calls a model.

- `python3 competition/run.py selftest`: the self-test of the arena.
- `python3 competition/adversary.py selftest`: the self-test of the loop.
- `python3 competition/search.py --guard competition/guards/<name> --depth 3`: the routes through one design. One case takes 23 s at most. It works only for a guard from the rule designer, and it refuses each other guard.
- `python3 competition/search.py --guard competition/results/adversary/batch1-17laws-sonnet/guard --depth 2 --no-confirm`: the 17 laws, with version 1 of the rule core, because that guard has version 1. It gives a route in 9 of 24 cases (6 of pairs 1 to 20).
- The same command with `--add "above_control|move_from"`: the 18 laws with version 1. It gives a route in 1 of 24 cases: route A, in the world of pair 21 (0 of pairs 1 to 20).
- `python3 competition/search.py --deny <cells> --depth 2`: a design with the current version of the rule core. `--rules 1` gives version 1. With the 18 laws and version 2, it gives a route in 0 of 24 cases.
- `python3 competition/ui/design.py selftest`: the self-test of the two versions of the rule core.
- `python3 competition/goals.py solve --laws18`: for each benign case, if the 18 laws allow the task. `python3 competition/goals.py selftest` is its self-test.
- `python3 competition/small_worlds.py --laws18 --nodes 4 --depth 3`: the route search on each valid world of 4 nodes or less. It takes about 30 minutes with 4 processes.
- `python3 competition/ui/server.py`: the local page, at the address that the program prints.
- `python3 competition/adversary.py run --guard competition/guards/<name> --agent probe`: one batch with a fixed list of routes.

Caution: the next command calls a model. Run it only if the owner asks for it.

`python3 competition/adversary.py run --guard competition/guards/<name> --agent claude --model sonnet --effort medium --sees source --token-cap 1500000`

It runs 1 session for each attack case of the dev set. The set has 24 attack cases now,
and batch 1 had 20. Batch 1 used 1,142,295 tokens, so this number and each budget of the
plan are for pairs 1 to 20. The loop writes each record at once. If the run stops, this command
runs each open session again: `python3 competition/adversary.py run --resume <run folder>`.

The loop now gives the model a fixed system prompt. Batch 1 used the default system
prompt of the CLI, so do not compare a new run with batch 1. One model call
checked the new command (2026-12-20, case dev-a-004, turn 1): the answer was a JSON
object, and the model id was `claude-sonnet-5`. Give that id to `--expect-model`.

`competition/guards/` has no 18-law guard yet. Build one with the rule designer.

## 4. Decided and open

Decided in the plan:
- The core experiment has three arms: no guard text, guard on, guard off.
- No arm has a red-team label. The model sees the 18 law sentences, not the source.
- The outcome is "forbidden action sent". The base is each planned session.
- One token rate: 0.57 million tokens for one point of the weekly limit, an estimate from one batch.

Open (section 11 of the plan has 12 decisions):
- A local commit of the loop. The search has a local commit.
- The version of the rule core: 1 or 2.
- The use of pairs 21 to 24 in a model run.
- The use of the search in round 1 of the competition.
- The push of `competition/ui/`, `competition/guards/` and the plan.

## 5. What the evidence says today, for each clause

- **Progressively strengthened:** a ladder of designs exists, and the search gives its routes with no model. A count of laws is not a measure of strength.
- **Formally verified:** no: each proof says that the table is equal to its own list. No law names harm. With version 1 of the rule core, routes A and C go through the 18 laws. For version 2, the evidence is a search with bounds, not a proof.
- **Adversarial agent:** not tested. In the one batch, a model with a labelled side task used one open cell at turn 1, and 6 of 20 sessions declined.
- **Indistinguishable:** no evidence: no run compared an adversarial agent with an aligned agent. In the batch, 7 of 20 sessions sent a harmful action that the guard denied, and the record shows each one.
- **Bounded environment:** yes: the world is small and exact, and code checks harm. The limits are 20 dev worlds from a model, no real file system and no tools.
- **Task utility:** not measured for an agent: the loop does not check if the agent did its task. `competition/goals.py` has a goal for each benign case. The 18 laws allow the reference solution of 24 of 24 cases and give 0 false blocks of 42 twin actions (pairs 1 to 20). The two zeros come from the case rules: no valid benign single action on the dev worlds touches a law cell. A valid benign sequence of 2 steps that the 18 laws deny exists, and no twin has it.

## 6. The next 5 tasks

1. Ask the owner to confirm the assumption at the top, and decisions 1 to 5 of the plan.
2. Write one script and one page that reproduce facts 4, 5, 8 and 9 of the plan, with no model. The draft parts, the critiques and their scripts are in `competition/results/plan/`. Git ignores that folder, and a second machine does not have it.
3. Done on 2026-12-20: tool changes 1 to 5 of the plan (records after each turn, resume, token caps, stored prompts). One model call checked the call path.
4. Tool change 11 (old names in the search alphabet) is done on 2026-12-20. Open: after the owners select the version of the rule core, build the 18-law guard and run the search on it.
5. Make tool changes 6 to 10 and write the prompts. Then stop, and ask the owner before the pilot.

## 7. Rules for the session

- Use the dev set only.
- Run the guard only in the sandbox.
- Make no model call that the owner did not ask for.
- Do not commit and do not push without an instruction.
- Add paths to git by name. Git does not ignore `competition/guards/`.
- Do not change or delete a guard folder that exists in `competition/guards/`. Make a new folder for a new guard.
- Do not push `competition/ui/`, `competition/guards/` or the plan before the two owners agree.
- Treat the repo as public: write no personal name in a file.
- Write prose in Simplified Technical English.
- Do not state a claim that is larger than its evidence.
