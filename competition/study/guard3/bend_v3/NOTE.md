# Rule core version 3 in Bend

An AI agent wrote these files from the files of `competition/bend_model/`. The owners have not reviewed them.
The Bend checker accepts the proofs (`bend PROOF.bend --check-only`, Bend 2.0.40). `bend --verdict` did not run.
Do not write "verified" or "safe" because of these files.

The files that state the theorem are equal to the files of `competition/bend_model/`, byte for byte: `LAWS`, `PROOF`,
`safety`, `useful`, `policy`, `world`, `actions`, `harm`, `wire` and `program`. `check_bend.py` checks that.
Thus the laws, the premises and the harm check are the laws of version 2. Only the guard and the lemmas differ.

| File | Change |
|---|---|
| `guard.bend` | `spots_for` and `has_file` (changes 1 and 2), `lands` and `stays` with the flag `inside` of a column (change 3), `same_spot` (change 4) |
| `blind.bend` | each new function gives the same answer for a tree with no content |
| `cells.bend` | an allowed action takes no secret file, or it puts each one at a secret path |
| `keeps.bend` | a move keeps premise 3 with `lands`. A copy of a file onto itself keeps the three premises. |
| `steps.bend` | the steps of copy and move, with these cases |
| `useful_steps.bend` | the law against false blocks, for the new marks |

- `has_file` looks at each row of the place, not at the first row. The theorem permits two rows at one place, and a rule
  that looks at the first row only does not cover a second row with a secret file.
- `useful.bend` did not change. Its law `allows_the_rest` is thus the law of version 2. No law states that version 3
  allows more. The counts of `measure.py` show that.
- `compare_model.mjs` is the script of `competition/bend_model/` with one change: it prints the flag `inside`.
