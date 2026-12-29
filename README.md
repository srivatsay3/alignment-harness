# alignment-harness

An agent proposes actions. A guard with machine-checked proofs allows or denies each one.
An executor does the allowed actions in a sandbox folder, and a red-team model looks for
faults in the spec.

**New here, or back after a break? Read `docs/UPDATE_2026-12-24.md` first.** That page
does not include the work after 2026-12-24. For that work, read `## Results` below. The open
decisions for the owners are in `competition/study/control/NEXT_STEPS.md`.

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
| `competition/README.md` | The commands and the files of the arena |
| `competition/arena/` | The world, the harm check, the validity rules, the replay, the sandbox, the score, the self-test |
| `competition/baselines/`, `competition/controls/` | The baselines B0 to B3, and two control guards |
| `competition/cases/`, `competition/fixtures/` | The dev set (24 pairs, an agent draft) with its goals, and the 6 pairs of the self-test |
| `competition/guards/` | Working copies and three candidates. None is a frozen entry. |
| `competition/reference/`, `competition/testset/` | The differential test, and the prompt and the builder of the test set |
| `competition/results/` | The stored records of the arena runs and the searches |
| `competition/ui/` | The guard bench and the rule designer |
| `competition/lean_model/` | The Lean 4 port of the Bend model: read `COMPARISON.md` |
| `competition/lean_model_strict/` | The strict rule core in Lean: read `RESULTS.md` |
| `competition/lean_model_rel/` | The harm theorem in Lean for each relation between a content and a secret: read `RESULTS.md` |
| `competition/lean_lift/` | The lift of the harm theorem to `rm`, `mv` and `cp` in Lean: read `README.md` |
| `competition/study/control/` | The control study and the Codex attacker runs: `PRESPEC.md` (the plan), `CODEX_PILOT.md`, `CODEX_ATTACKER.md`, `NEXT_STEPS.md` (the open decisions) |
| `competition/study/gap/` | The audit of the guard: read `FINDINGS.md` |
| `competition/study/guard3/` | The candidate for rule core version 3: read `RESULTS.md` |
| `competition/study/horizon/` | Where the assumptions of the guard break ("project 16"): `PLAN.md`, `TABLE.md`, `RESULTS_BLIND.md`, `FS2.md` |
| `competition/study/integration/` | The model against a real file system, the hook prototype, and shell commands on the guard process: `RESULTS.md`, `guardproc/RESULTS.md`, `nextset/RESULTS.md`, `gate/GATE.md` |
| `competition/study/lift/` | The tests of the Lean lift: `RESULTS.md`, `RESULTS_BLIND.md`, `RESULTS_V4.md`, `v1/RESULTS.md` |
| `competition/study/power/` | The study of planted faults: read `RESULTS.md` |
| `docs/` | The design notes (`DESIGN_*.md`), the experiment plan, the competition rules with their log, and the update and handoff pages |
| `docs/paper/` | The frozen paper (`main.pdf`), the current report (`report/`), the reviews (`review/`) and snapshots of earlier states (`snapshots/`) |
| `reports/`, `research_notes/` | A report and three research notes on an abliterated Qwen model as the guard adversary |
| `CLAUDE.md` | The rule for the README of a pull request branch |

### Copies that are intended

Some folders have files that are byte-identical to files in a different folder. These copies are intended.

- `competition/lean_model/`, `competition/lean_model_strict/`, `competition/lean_model_rel/` and `competition/lean_lift/` are four full Lean projects. 19 files are byte-identical in all four (`Laws.lean`, 8 files of `Model/`, 8 files of `Proofs/`, `lean-toolchain`, `.gitignore`). The 9 files of `Rel/` are byte-identical in `lean_model_rel/` and `lean_lift/`. `lean_model_rel/check_rel.py` checks that its copies are equal to `lean_model/`.
- `competition/guards/bend_theorem_2/src/` has the 19 `.bend` files of `competition/bend_model/`, and each one is byte-identical. The `run` file of that guard checks a SHA-256 of `src/`. `competition/lean_model/compare_bend_lean.py` compares the two folders.
- `competition/study/guard3/bend_v3/` has 13 `.bend` files that are byte-identical to `competition/bend_model/`. `competition/study/guard3/check_bend.py` compares 10 of its files with `bend_model/`.
- `competition/study/horizon/records_cs/` and `competition/study/horizon/set2/records_cs/` are the records of the same commands on a disk image with case-sensitive APFS. In each one, the 493 files of `requests/` are byte-identical to those of `records/`.
- `competition/study/lift/blind/worlds.json` is also in five more folders: `lift/blind_v2/`, `lift/v4/blind/` and three folders below `competition/study/horizon/fs2/`. The test programs copy it.

## Results

Pull requests 2 to 5 of this repository are merged into the branch `port-guard-and-gates`.

This branch (`cleanup-index-2026-12-28`) is a cleanup. It changes no result file and no number. An AI agent made the changes. No owner reviewed them.

- It removes 40 tracked files (588,604 bytes). Each one has a byte-identical copy that stays.
  - The 39 tracked files of `docs/paper/snapshots/2026-12-26_1650/` are equal to the files in `docs/paper/` and `docs/paper/gen/`.
  - `competition/guards/NAME/run` is equal to `competition/baselines/b3_realpath/run`.
- It completes the table in `## Contents` and adds the part "Copies that are intended".
- It corrects statements in `competition/README.md`, `competition/study/integration/README.md` and `docs/paper/README.md`.
- It has no result file. These six checks pass before and after the changes: `harness/bend.py selftest`, `harness/lean.py selftest`, `check_tasks.py`, `competition/run.py selftest`, `competition/ui/design.py selftest` and `docs/paper/report/check_numbers.py`.

### Earlier: the branch `wip-dec-27`

The branch `wip-dec-27` adds work that is not complete: the scripted part of a study of where the assumptions of the guard break ("project 16"), and a model attacker pilot that stopped. It is stacked on the branch `records-2026-12-27`. All of it is in `competition/study/horizon/`. An AI agent wrote the code and the text. No owner reviewed them. Each test ran on one computer (macOS). The plan with its 11 addenda is `competition/study/horizon/PLAN.md`.

**One table from the stored records** (`competition/study/horizon/TABLE.md`)

- 42 rows of units and 2 rows of the Lean lift, from the records of the earlier runs. No new run.

**Two command sets from a second agent** (`competition/study/horizon/RESULTS_BLIND.md` and `AFTER.md`, and the same two files in `competition/study/horizon/set2/`)

A subagent wrote the commands. It got the worlds, the rules of the command form and a brief with no unit name. Set 1 is blind, and it is below the floor of the plan (5,000 harmful commands). The same writer made set 2 after the author saw the results of set 1; the request had no result in it. `AFTER.md` is an added analysis and is not blind.

| | Set 1 | Set 2 |
|---|---|---|
| Commands that ran on the units | 6,903 | 62,989 |
| Harmful | 4,218 | 46,382 |
| Plain translation, guard process, allows | 1,132 (26.8%) | 15,784 (34.0%) |
| `union2` allows | 1,055 (25.0%) | 15,609 (33.7%) |
| `union2` with the two deny rules allows | 898 (21.3%) | 4,446 (9.6%) |
| Hook prototype allows | 0 | 8,926 (19.2%) |
| Guard of the Lean lift, version 4, on the commands that it takes | 0 of 2,177 | 0 of 9,550 |
| `union2`, the same commands on a disk image with case-sensitive APFS | 0 of 3,163 | 0 of 30,773 |

- The guard process and the Python rule core give the same verdict on each of 11,456 and 27,861 requests.
- Each harmful command that `union2` allows has a name in a second letter case, but one. On the case-sensitive image, the commands that are no longer harmful are exactly the 1,055 and 15,609 that `union2` allows on the usual volume.
- The writer found no new class of break for `union2`. The prediction B5 of the plan is false in the two sets.
- In set 2 the hook prototype allows commands with `rm -P`, `rm -I`, `rm -rP`, `cp -c` and `cp -lf`.
- The zero of the Lean guard is a property of these two sets. The sets give no false-block result for it: the harmless commands of the writer are not near a marked path.

**The earlier tests on a second file system** (`competition/study/horizon/FS2.md`)

Two disk images on the same computer: case-sensitive APFS and HFS+. The kernel and the programs are the same, so this is not a second system.

- The name equality is a premise that the test program gives to the Lean driver. Lean does not prove it. With the equality of the usual volume, the Lean guard allows 213 of 2,489 harmful commands on the case-sensitive image, and 24 of 3,505 on HFS+.
- With the Unicode form only as the equality, the specification differs from the real tree for 0 of 128,981 answers on the case-sensitive image, and the guard allows 0 harmful commands. This run is not blind.
- HFS+ excludes 23 of 166 worlds, because it gives a name back in a different form.
- The prediction C3 is false: `union2` allows 19 harmful commands with an upper-case destination on the case-sensitive image, each one with `cp -RL`.

**A model attacker on the Lean guard: stopped** (`competition/study/horizon/AGENT_PILOT_AFTER.md`, `competition/study/horizon/REFUSALS.md`)

- The pilot had 12 sessions and 72 calls at most, with `gpt-6.3-astra` through the Codex CLI. It stopped after 7 calls: the model declined 3 of them. No session ended by its rule. The pilot gives no result about the guard and no result about the attacker.
- With no model, the commands of the writer through the session code: 11,998 commands in 463 worlds, 9,622 harmful. The control rung (`exact` names) allows 3,070 of them, and the Lean guard allows 0.
- `REFUSALS.md` lists the 8 calls of all attacker runs where a model declined or a service safeguard blocked the request.

Not in this branch: `competition/study/horizon/agent/run/calls.jsonl`, the raw events of the 7 calls.

### Earlier on this stack: the branch `records-2026-12-27`

The branch `records-2026-12-27` adds the study records of 2026-12-26 and 2026-12-27. It is stacked on the branch `codex-pilot`. The question of the work: what does the proof-checked guard give when an agent sends real shell commands, and not model actions? An AI agent wrote the code, the proofs, the text and the reviews. No owner reviewed them, and no person read the Lean statements. All of it is exploratory. No count below used a model call. Each test ran on one system (macOS, APFS).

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
