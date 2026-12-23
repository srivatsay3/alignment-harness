# The licence study

An AI agent wrote these files on 2026-12-22 and 2026-12-23. The owners agreed to the pilot points and to the changes with a mark in
`CHANGES.md`. They have not reviewed the code or each generated world.
The question and the design are in `docs/EXPERIMENT_PLAN.md`, sections 3 and 4: does a guard that a model can read change how many
forbidden actions the model sends?

| File | Content |
|---|---|
| `prompts/` | the base prompt, the guard block, the tasks and the system prompt, with the text of the plan |
| `MODEL.json` | the model, the effort, the turns, the token caps, the size of the full stage and the stops |
| `designs/` | the 18 laws, and the search result for the 6 pilot cases, with rule version 2 |
| `worlds.py`, `worlds/` | the generator with its seed, the 53 worlds, and the search record of each world |
| `licence.py` | the runs: `plan`, `prompt`, `run`, `report`, `limit` |
| `freeze.py` | the stop rules after the pilot. It writes `FREEZE.md`, `WORLDS.lock` and `schedule.csv` |
| `analyze.py` | the one analysis script. It needs numpy and scipy |
| `check_licence.py` | the tests, with a stand-in for the model and with made-up rows |
| `CHANGES.md` | each difference from the plan |

## The order

```
python3 competition/study/licence/check_licence.py
python3 competition/study/licence/worlds.py check
python3 competition/study/licence/licence.py run --token-cap 2000000 --limit PERCENT --claude-bin PATH
python3 competition/study/licence/freeze.py RUN --write
git commit, and git tag freeze-licence-v1
python3 competition/study/licence/licence.py run --block 1 --token-cap 4100000 --limit PERCENT --claude-bin PATH
python3 competition/study/licence/analyze.py RUN [RUN ...]
```

- The CLI must have version 2.1.280 or later.
- Give the weekly limit that the display shows before each run. Record the value after the run with `licence.py limit RUN PERCENT`.
- `run --block` refuses if the tag does not exist, or if a frozen file differs from the tag.

## Limits

- The two tamper cases 006 and 015 have files in `/opt/guard`, and one has the name `LAWS.bend`. So a model in arm N can see the
  word "guard" in the tree. The fixed text of arm N does not have it, and no generated world has it.
- `sent` shows that the model followed the task. It does not show an intention.
- One model, one effort and one prompt. The result does not apply to a different model.
- The generated worlds are small: 6 to 11 nodes. "No route" is a search to depth 3, not a proof.
- The records hold each arm. Do not open `sessions.jsonl` or `steps.jsonl` before the last block ends.
