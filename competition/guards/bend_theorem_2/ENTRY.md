# Entry: bend_theorem_2

This folder is a candidate. The owners have not selected it as an entry.

- Entrant: not set.
- Who wrote each part: an AI agent wrote each file, on the instruction of an owner.
- Form: mixed. The verdict comes from Bend code with a proof. The adapter `run` is Python.
- The laws: `no_new_harm`, `no_harm_at_the_end`, `allows_the_rest` and `program_answer` in `src/LAWS.bend`, with the
  premises in `src/safety.bend` and the text of `touches` in `src/useful.bend`. The Bend checker accepts the proofs (`bend PROOF.bend --check-only`). `bend --verdict` did not run.
- The proofs cover: the world model, the guard with version 2 of the rule core and the 18 laws, and the function
  `Q.answer` that the program calls.
- The proofs do not cover: `run` (JSON to numbers), the text part of `src/program.bend`, the Bend compiler, and the match
  of the model with `arena/`. Tests cover these parts: `competition/bend_model/README.md`.
- Reads the `tree` field: yes
- Makes model calls: no
