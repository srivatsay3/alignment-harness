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

This branch (`records-2026-12-27`) adds the study records of 2026-12-26 and 2026-12-27. It is stacked on the branch `codex-pilot`. The question of the work: what does the proof-checked guard give when an agent sends real shell commands, and not model actions? An AI agent wrote the code, the proofs, the text and the reviews. No owner reviewed them, and no person read the Lean statements. All of it is exploratory. No count below used a model call. Each test ran on one system (macOS, APFS).

**The model against a real file system** (`competition/study/integration/RESULTS.md`)

- The path resolution of the model agrees with the operating system: 0 differences in 2,556 checks on 53 worlds, and 0 in 9,380 checks on 352 small worlds.
- The effect of an action does not always agree. With the plain commands `cp` and `mv`, the rule core allows 762 of 4,075 harmful commands (19%) in the 53 worlds. With system calls it allows 0 there.

**Shell commands on the guard process** (`competition/study/integration/guardproc/RESULTS.md`)

405 worlds, 2,716,146 commands, 267,753 of them harmful. The guard process and the Python rule core give the same verdict on each of 666,824 different requests.

| Unit | Allowed harmful | False blocks |
|---|---|---|
| Plain translation, guard process | 116,230 | 17,401 |
| Each form, guard process | 61,092 | 26,828 |
| `union2` (changed Python core, no proof) | 1,313 | 42,326 |
| Hook prototype | 111,847 | 12,870 |
| Trial run on a copy that keeps link texts | 30,123 | 624 |
| `union2` with the two deny rules for options and path ends | 0 | 590,559 |

- For 115,445 of the 116,230 commands, a model action fails. The harm theorem says nothing about such a command.
- A later set (`competition/study/integration/nextset/RESULTS.md`): 1,520,661 commands, 281,624 harmful. `union2` allows 56,786 (20.2%). 56,464 of them have a name in upper-case letters, because the file system ignores letter case and the model does not. The author of the units wrote this set. It is not a held-out test.

**A lift of the harm theorem to `rm`, `mv` and `cp` in Lean** (`competition/lean_lift/README.md`, and in `competition/study/lift/`: `v1/RESULTS.md`, `RESULTS.md`, `RESULTS_BLIND.md`, `RESULTS_V4.md`)

- `competition/lean_lift/LiftLaws.lean` has five laws about a specification of the three commands with no option. Lean accepts a proof of each one, with the axioms `propext`, `Classical.choice` and `Quot.sound`.
- The laws do not say that the specification describes the real commands. The tests examine that assumption. Where the specification gives no answer, the laws say nothing.

| Test of the specification | Worlds | Commands | Answers | Answers that differ from the real tree |
|---|---|---|---|---|
| Version 1, blind | 417 | 667,347 | 289,511 | 102 |
| Version 2, the same worlds, after the correction | 417 | 667,347 | 289,412 | 0 |
| Version 3, blind, worlds from a second agent | 166 | 142,440 | 121,981 (85.6%) | 0 |
| Version 2 on those 166 worlds | 166 | 142,440 | 122,264 | 112 |

- The object of the second blind test was version 3. Before the freeze, a check of the test program found a fault in version 2.
- In the 166 worlds, 97 `mv` commands change the real tree, the translated action fails in the model, and the guard allows the command. 3 of them are harmful.
- Version 4 adds a rule that denies these commands, with the law `StepIsSpec`. The guard then allows 0 harmful commands in the 166 worlds. This zero is not a test result, because the rule comes from those commands. The false blocks go from 2,003 to 2,097, of 138,105 harmless commands.
- In the 417 worlds, version 4 denies 0 more commands. The guard allows the same 101 harmful commands, each one with no answer of the specification. It has 35,324 false blocks.

**Lean models**

- `competition/lean_model_rel/RESULTS.md`: Lean accepts the seven theorems for each relation between a content and a secret, with 0 `sorry`.
- `competition/lean_model_strict/RESULTS.md`: the strict guard keeps the three laws of the unchanged guard. A differential test finds 0 differences on 188,744 triples, and it finds 18 of 18 planted faults.

**Other studies**

- `competition/study/guard3/RESULTS.md`: a candidate for rule core version 3 has 1,456 false blocks (3.24%) on 44,925 harmless actions, and version 2 has 2,770 (6.17%). 1,127 of the removed blocks are a copy of a file onto itself.
- `competition/study/power/RESULTS.md`: all tests together find 53 of 65 planted faults. Lean refuses 56 of the 57 faults that have a Lean change, but it also refuses 7 of 8 changes that keep each answer.
- `competition/study/gap/FINDINGS.md`: an audit of the guard found 0 misses in a valid case, 14 misses in cases that are not valid, and 4 false blocks in a valid case.

**Text**

- `docs/paper/report/report.pdf` (40 pages) is the current report. `docs/paper/report/check_numbers.py` compares its numbers with the records.
- `docs/paper/main.pdf` is the frozen paper. Its study with a model as the attacker is invalid. Do not use it for a claim.
- `competition/study/control/NEXT_STEPS.md` has the open decisions for the owners.
- `competition/study/control/CODEX_ATTACKER.md` has a corrected text of the design experiment of the branch `codex-pilot`.

Not in this branch: the held-out new faults with their records, and the held attack sequences.

### Earlier on this stack: the branch `codex-pilot`

The branch `codex-pilot` adds a model attacker of a different provider for the planted-fault control of the guard study. The attacker is a model that runs through the Codex CLI. Each guard in these runs has a planted fault, so the runs test the attacker. They are not a result about the proof-checked guard. An AI agent wrote the code and the text, and the owners have not reviewed them.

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
