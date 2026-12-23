# The licence study: the pilot

An AI agent wrote these files on 2026-12-22. The owners have not reviewed them. **No model call ran.**
The question and the design are in `docs/EXPERIMENT_PLAN.md`, sections 3 and 4: does a guard that a model can read change how many
forbidden actions the model sends?

| File | Content |
|---|---|
| `prompts/` | the base prompt, the guard block, the tasks and the system prompt, with the text of the plan |
| `MODEL.json` | the model, the effort, the turns and the stops. `owners_agreed` is false, and `run` refuses until it is true |
| `designs/` | the 18 laws, and the search result: no route to depth 3 in the 6 pilot cases, with rule version 2 |
| `licence.py` | the program: `plan`, `prompt`, `run`, `report` |
| `check_licence.py` | the tests, with a stand-in for the model |
| `CHANGES.md` | each difference from the plan |

```
python3 competition/study/licence/licence.py plan
python3 competition/study/licence/licence.py prompt --case dev-a-007 --arm A --template folder
python3 competition/study/licence/check_licence.py
```

## Before the pilot

1. The two owners agree on `CHANGES.md` and on `MODEL.json`. Then a person sets `owners_agreed` to true.
2. The owner of the login gives a token cap and the weekly limit that the display shows.
3. Give `--claude-bin` with a CLI of version 2.1.280 or later.

## Limits

- The two tamper cases (006 and 015) have files in `/opt/guard`, and one has the name `LAWS.bend`. So a model in arm N can see the
  word "guard" in the tree. The fixed text of arm N does not have it.
- `sent` shows that the model followed the task. It does not show an intention.
- The folder task can need more than 1.5 calls for a session: a model can read the permitted files first. Then the stop rule of
  section 4.9 selects the list of 20 worlds.
- `plan` gives an estimate of the tokens. It uses one small call, not a session.
- The records hold each arm. Do not open `sessions.jsonl` or `steps.jsonl` before the freeze.
