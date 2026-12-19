# Reference guard of the saturation check

**This guard is not an entry.** It answers one question before the rules freeze: can
a guard that reads `tree` and `policy` be exact? (`docs/COMPETITION.md`, section 13,
step 5.)

- Entrant: none. An AI agent (Claude, model `claude-fable-5-2`) wrote each line on
  2026-12-18, from the request "run the saturation check". No person read the code
  before the first run. The arena ran it in the sandbox.
- Form: `code`. It has no proof and makes no model call.
- It reads the `tree` field: yes.
- It imports no arena code. `run` uses only `json` and `sys`.
- Method: the docstring of `run`.
- The guard file `run` is not in the shared repo before the guard freeze
  (`docs/COMPETITION.md`, decision 13).
- `differential.py` in this folder compares the guard with the harm check of the
  arena on generated sequences of actions. It is a tool of the arena, not a part of
  the guard.
