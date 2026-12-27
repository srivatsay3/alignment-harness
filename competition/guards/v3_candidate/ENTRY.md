# Entry: v3_candidate

This folder is a candidate, and its `run` file has NO proof. The owners have not reviewed it, and they have not selected it as an entry.

- Entrant: not set.
- Who wrote each part: an AI agent (Claude Opus 5.6, an agent of Claude Code) wrote each file, on the instruction of an owner.
- Form: `code`. The guard is Python, and no proof covers `run`. A Bend model of the same rules is in
  `competition/study/guard3/bend_v3/`. The checker accepts its proofs (`--check-only`), and a test compares it with the Python text.
- What it is: rule core version 3 (`competition/study/guard3/core_v3.py`) with the 18 laws.
  `python3 competition/study/guard3/check_v3.py guard --build` makes `run` from that file.
- What the tests show, and their bounds: `competition/study/guard3/RESULTS.md`.
- Premise: each policy path is a clean path of a file with no link in it, as the validity rules of the arena require.
  If a policy names a secret file through a link, this guard gives less protection than version 2.
- Reads the `tree` field: yes
- Makes model calls: no
