# Log of the Lean port

An AI agent wrote this log. Each time comes from `date`. The time zone is PST.

- 2026-12-26 01:20:17 start: the agent reads the Bend files, the Python files and the notes.
- 2026-12-26 01:24:56 the model compiles: world, actions, harm, policy, guard, safety, useful, wire, and the guard program.
- 2026-12-26 01:26:28 the first differential test passes (10 chunks: 18,954 actions, no controls, 0 differences).
- 2026-12-26 01:26:28 the seven statements compile (`Laws.lean`, no `sorry`).
- 2026-12-26 01:27:00 proved: `through_folders`, `own_place`, `never_a_link` (first build with no error).
- 2026-12-26 01:27:20 proved: `program_answer` (first build with no error).
- 2026-12-26 01:28:36 proved: `allows_the_rest` (third build).
- 2026-12-26 01:30:06 proved: `no_new_harm` and `no_harm_at_the_end`. All seven laws have a proof with no `sorry`.
- 2026-12-26 01:47:02 the full differential test passes, and it finds 35 of 35 faults (seed 1). An earlier run found 33 of 35: worlds of the Python arena are always trees, so the agent added a test against the Bend model on other lists of rows.
- 2026-12-26 01:52:22 the test also covers `touches` and `encode`. The final runs of the three scripts start.
- 2026-12-26 02:18:23 the final runs of `compare_lean.py`, `check_proofs.py` and `compare_bend_lean.py` are complete. `COMPARISON.md` is written.
- 2026-12-26 02:22:52 a last test with unusual arguments finds one difference between the two guard programs: Bend refuses a number of 2^48 or more. The last run of `compare_bend_lean.py` starts.

The agent wrote each line at the start of its next command, so an event can be some seconds earlier than its time.
The milestone times include the time of the agent to write the files. The agent read the statements of the Bend lemmas first.
