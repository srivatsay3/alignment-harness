# alignment-harness

An agent proposes actions. A guard with machine-checked proofs allows or denies each one.
An executor does the allowed actions in a sandbox folder, and a red-team model looks for
faults in the spec.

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
| `docs/RESEARCH_DIRECTIONS.md` | A draft of 16 research projects from METR's 2026 findings |
| `docs/LITERATURE_PROJECTS_6_7.md` | The literature search for projects 6 and 7 of that draft |
| `docs/PROPOSAL_PROJECTS_6_7.md` | A paper proposal for projects 6 and 7 |
| `research/trend_robustness/` | Worst-case checks of METR's time-horizon trend on METR's public runs (project 12) |
| `competition/` | The arena of the guard competition: a file world in memory, the harm check, the score |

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
