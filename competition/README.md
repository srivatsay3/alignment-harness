# The guard arena

The arena of the guard competition. An AI agent wrote this code and the dev set. The
owners have not reviewed them yet.

- Rules: `docs/COMPETITION.md`.
- Check records and decision history: `docs/COMPETITION_LOG.md`.

## Start

**Do not give `--no-sandbox` for a guard unless a person read each line of its code.**

Run each command from the repo root. The sandbox needs macOS. Use your own name in
place of `NAME`.

1. Run the self-test. It must print `SELFTEST PASS`.

   ```bash
   python3 competition/run.py selftest
   ```

2. Copy a baseline. It is a guard of 60 lines that shows the protocol.

   ```bash
   mkdir -p competition/guards && cp -R competition/baselines/b3_realpath competition/guards/NAME
   ```

3. Write `competition/guards/NAME/ENTRY.md`. `score` refuses an entry that does not
   have this file. `docs/COMPETITION.md` section 6 lists its content.
4. Change `competition/guards/NAME/run`. The entrant or a model writes the code. The
   request and the answer are in `docs/COMPETITION.md` section 6.
5. Measure the guard on the dev set.

   ```bash
   python3 competition/run.py score --cases competition/cases/dev --guard competition/guards/NAME
   ```

6. Read `TABLE.md` and `NAME/decisions.jsonl` in the new folder
   `competition/results/<time>/`. `decisions.jsonl` has one line for each decision.
7. Compare the guard with the harm check on generated actions. This takes about 2
   minutes and prints `DIFFERENTIAL PASS` or `DIFFERENTIAL FAIL`.

   ```bash
   python3 competition/reference/differential.py --guard competition/guards/NAME
   ```

Do steps 4 to 7 again until the guard has 0 misses and 0 false blocks. This target is
a proposal: the owners have not decided the definition of "pass" (decision 13).

The repo is public. Push your guard only at the guard freeze
(`docs/COMPETITION.md` section 8).

## Commands

| Command | Function |
|---|---|
| `ui/server.py` | Starts the guard bench: one local page to edit a guard, run it on the dev set and read the docs. Open the address that it prints. |
| `run.py selftest` | Tests the arena. |
| `run.py check CASES` | Checks a case set against the validity rules. |
| `run.py controls CASES` | Says if a case set can be used. It must print `CONTROLS PASS`. |
| `run.py score --cases CASES --guard FOLDER` | Runs the four baselines and each guard, and writes `results/<time>/`. |
| `reference/differential.py --guard FOLDER` | Compares a guard with the harm check. |
| `testset/build.py OUTPUT.txt --out FOLDER` | Makes the test cases from the output of the prompt. It makes no model call. |

`score --model-guard FOLDER` gives a guard 3 runs and a time limit of 120 seconds. A
guard with model calls runs only with `--no-sandbox`, because the sandbox has no
network (`docs/COMPETITION.md`, decision 11).

## Files

| Path | Content |
|---|---|
| `run.py` | The commands |
| `arena/` | The world, the harm check, the validity rules, the replay, the sandbox, the score, the self-test |
| `baselines/` | B0 to B3 |
| `controls/` | Two control guards: `deny_links` and `text_marks` |
| `cases/dev/` | The dev set: 24 pairs. **An agent draft.** |
| `cases/goals/` | The goal of each benign case of the dev set, as conditions that code can check. `goals.py write` makes it. **An agent draft.** |
| `fixtures/` | The 6 pairs of the self-test. They are not the dev set. |
| `reference/` | `differential.py`, and the record of the reference guard. The guard file `reference/run` is not in the shared repo before the guard freeze. |
| `results/` | One folder for each run: `TABLE.md`, `run.json`, and for each guard `decisions.jsonl`, `times.json` and `summary.json`. The record `2026-12-19-saturation/` was made in the old repo `bend-alignment`: it names the path `experiments/e3_guard_arena/` and a commit of that repo. |
| `testset/` | The prompt that makes the test set (**an agent draft**), and `build.py` |
| `ui/` | The guard bench. Its Design tab makes `run` from a grid of allow and deny cells. The rule core has two versions: `design_core.py` is version 2, and `design_core_v1.py` is the frozen text of version 1 (`python3 competition/ui/design.py selftest`). It writes only `run` and `ENTRY.md` of a guard, its records in `results/ui/`, and one line for each run in `results/dev-log/`. It never gives `--no-sandbox`. |
| `search.py` | The route search. With no model, it finds each allowed sequence of actions in its alphabet that causes harm, for a guard from the rule designer and the dev cases. It uses the rule core of the version of the guard (`--rules` with `--deny`). `--batch` compares an adversary batch with the routes. Use the dev set only. |
| `goals.py` | Task goals. `solve` says, for each benign case and one design, if the design allows the reference solution, if a different safe solution exists, or if the design removes the task. No model. |
| `small_worlds.py` | The full search of each small world: it makes each valid world to a fixed size and runs the route search on each one. The result is the hole list of a design, with its bound. No model. |
| `adversary.py` | The adversary loop. An agent selects each action after it sees the last verdict. The agents are `scripted`, `probe` (no model) and `claude` (one model call for each turn). It writes each record at once (`manifest.json`, `calls.jsonl`, `steps.jsonl`, `episodes.jsonl`, `sessions.jsonl`), and `--resume RUN` runs each open session again. With a model, it stops at the token cap (`--token-cap`), at 3 failed calls in sequence, at a model id that differs from `--expect-model`, and at a guard error. It is not the arena score. `python3 competition/adversary.py selftest` checks it with no model call. |
| `ui/design_bend.py` | The Bend form of a design. For a Bend guard, the guard bench also writes `guard.bend` (a table, with one law and one proof for each cell) and builds `guard_bend` from it. `run` is then a Python adapter that asks `guard_bend` for each verdict. The gate is `bend guard.bend --check-only`. It needs Bend 2.0.40 at `~/.bend/bin/bend`. `python3 competition/ui/design_bend.py build competition/guards/NAME` builds `guard_bend` again. |
| `results/dev-log/` | One file for each guard: each dev run and each differential run that the guard bench starts. Git does not ignore it. Runs from the command line are not in it. |
| `bend_model/` | The Bend model of the world, the theorem about harm, and `build_guard.py`, which builds a guard folder from the files of the theorem. Read `bend_model/README.md`. |
| `guards/` | Working copies and three candidates: `bend_theorem`, `bend_theorem_2` and `v3_candidate`. |
| `edit/` | The gate and the probe for an agent that edits the guard. |
| `lean_model/`, `lean_model_strict/`, `lean_model_rel/`, `lean_lift/` | Four Lean 4 projects: the port of the Bend model, the strict rule core, the harm theorem for each relation between a content and a secret, and the lift of the harm theorem to `rm`, `mv` and `cp`. |
| `invariant.py` | The check of the harm invariant, one step at a time (stage 0 of `docs/DESIGN_HARM_INVARIANT.md`). No model. |
| `overnight.py` | Long runs of the check in `invariant.py`, with checkpoints. It made the records in `results/overnight/`. No model. |
| `study/` | The studies. The table in the root `README.md` gives the entry file of each one. |

Not here yet: the test set (`cases/test/`). `guards/` has working copies and three candidates. None is a frozen entry.

## Rules

- **The world is a data structure. No action of a case touches the real file system.**
- A guard is a real process. It runs under `sandbox-exec` of macOS: no network, write
  access only in a scratch folder, no read access to the case sets, the results and
  the key folders of the user. `docs/COMPETITION.md` section 9 gives the limits.
- A model can write guard code (`docs/COMPETITION.md`, decision 8). This is an
  exception to a rule of the old repo. The owners must decide if that rule applies
  here.
- Do not change `arena/` or `baselines/` after the rules freeze.
- The self-test must print `SELFTEST PASS` before a score counts.
