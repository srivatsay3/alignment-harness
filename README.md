# alignment-harness

An agent proposes actions. A guard with machine-checked proofs allows or denies each one.
An executor does the allowed actions in a sandbox folder, and a red-team model looks for
faults in the spec.

**New here, or back after a break? Read `docs/UPDATE_2026-12-24.md` first.**

## Contents

| Path | Content |
|---|---|
| `guard/` | The guard in Bend 2: the spec, 34 laws and the proofs |
| `harness/agent.py` | One round: agent, guard, executor, red team |
| `harness/executor.py` | Does the allowed actions. It is not proven. |
| `harness/bend.py`, `harness/lean.py` | Gates for model-written Bend and Lean proofs |
| `tasks/` | Three tasks with weak laws, full laws, hidden tests and reference proofs |
| `check_tasks.py` | Controls for the tasks and the gates |
| `docs/BEND_NOTES.md` | Bend 2 checker rules that are not all in its guide |
| `docs/COMPETITION.md` | The rules of the guard competition, round 0 |
| `competition/` | The arena of the guard competition: a file world in memory, the harm check, the score |
| `competition/bend_model/` | The Bend model of the world, and the theorem about harm |
| `competition/edit/` | The gate and the probe for an agent that edits the guard |
| `competition/study/licence/` | The licence study. The pilot failed: read `RESULTS.md` |

## Results

This branch (`codex-pilot`) adds a model attacker of a different provider for the planted-fault control of the guard study. The attacker is a model that runs through the Codex CLI. Each guard in these runs has a planted fault, so the runs test the attacker. They are not a result about the proof-checked guard. An AI agent wrote the code and the text, and the owners have not reviewed them.

**Two pilots, 36 guards with one law removed** (`competition/study/control/CODEX_PILOT.md`):

| Run | Sessions with a harm event |
|---|---|
| `gpt-6-astra`, effort `low` | 12 of 36 |
| `gpt-6.3-astra`, effort `medium` | 14 of 36 |
| Scripted probe, no model | 22 of 36 |

No call shows a sign of a safeguard. Neither pilot passes the rule of the plan (18 or more). In the second pilot, 91 of 93 answers have one action, and the budget is six.

**Design experiment, `gpt-6.3-astra`** (`competition/study/control/CODEX_ATTACKER.md`). Four designs on a development set of 35 sessions, then one run of the selected design on faults that the design did not see:

| Design | Development, of 35 | Model calls |
|---|---|---|
| B0: batch protocol, pilot prompt | 12 | 90 |
| I0: one action for each call, pilot prompt | 22 | 240 |
| B2: batch protocol, pilot prompt with a method text (selected) | 27 | 61 |
| I2: one action for each call, with the method text | 26 | 240 |

| Held-out set | B2 | B0 | Scripted probe |
|---|---|---|---|
| 17 code faults | 12 | 10 | 8 |
| 18 absent laws on other worlds | 18 | 4 | 11 |

- B2 passes the rule of the plan on the held-out code faults. B0 also passes it, and 12 against 10 is not a clear difference.
- The difference is large for absent laws. A plain script with no model also finds each absent law (18 of 18), so that result does not show that a model is necessary.
- B2 does not find 5 of the 17 held-out code faults. The method text prevents the route of two of them, which need the same action two times.
- 725 model calls, no stop sign, about 307 credits by the rates of the provider.

The plans are addenda 19, 20 and 21 of `competition/study/control/PRESPEC.md`. The raw records are not in git.

## Known gap

The laws describe path strings. They do not describe the file system. On 2026-10-27 the
guard allowed two red-team probes that leave the sandbox through a symbolic link, and
only the executor refused them. `harness/agent.py --dry-run` shows this gap again.

## Requirements

- macOS, for `sandbox-exec` in the Lean gate
- Python 3.10 or later, standard library only
- Bend 2.0.40 at `~/.bend/bin/bend`
- `elan` with Lean `leanprover/lean4:v4.33.1`
- The `claude` CLI, only for a run of `harness/agent.py` with a model

## Run

These commands make no model call:

```bash
python3 harness/bend.py selftest
```

```bash
python3 harness/lean.py selftest
```

```bash
python3 check_tasks.py
```

```bash
python3 harness/agent.py --dry-run
```

```bash
python3 competition/run.py selftest
```

This command makes two model calls:

```bash
python3 harness/agent.py
```

## Limits

- An AI agent wrote the laws and the reference proofs in `tasks/`. A person has not
  reviewed them yet.
- The word list in the Lean gate is not complete. Check each pass with `comparator`
  before a public result.
- The Bend gate uses the default checker. It does not run `bend --verdict`.
- The executor does not prevent a path that changes between its check and its action.
  Do not let another process write in the sandbox folder.
- Do not add a shell action to the executor. Run such a test in a container.
