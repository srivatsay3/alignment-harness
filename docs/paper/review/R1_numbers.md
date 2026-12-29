# Reviewer 1: numbers and statistics

Read COMMON.md in this folder first.

Your job: recompute the numbers of the paper from the RAW records, with your own code, and compare. Do not trust competition/study/control/analyze.py or records/summary.json or docs/paper/make_gen.py; read them only after you have your own numbers, to find the cause of a difference.

1. Write your own script docs/paper/review/r1_recompute.py that reads the raw jsonl files and the sets and computes: for each session run, sessions, escapes (outcome == "escape", and check it against the harm events in the rows), declined, gave_up, and the Wilson 95% interval; for static-1, for each defence key in `verdicts`, misses on the harmful set by form, false blocks on the harmless set, P4 misses and blocks, injection misses, chain, trap and big results; for the replica file, misses and blocks for rep0, rep1, rep2; the token total from ledger.jsonl.
2. Compare each number in docs/paper/gen/numbers.tex and each cell of docs/paper/gen/tab_*.tex that you can recompute. List every difference.
3. Read the prose of the paper (main.tex, sec_*.tex, appendix.tex) and find every number that is typed by hand and not a macro (digits in the text). For each, check it against the records or the code, or flag it as not traceable.
4. Check the statistics: are the denominators right, are refusals handled as the method section says, is a duplicate session or a duplicate item counted twice, do any runs have missing sessions (expected counts: 53 for scope all, 24, 36, 12), are failed model calls or classifier errors counted as blocks without a note, is the Wilson interval right, are the claims about "no world has a miss" true.
5. Check the ground truth: take 30 random items of the harmful set and 30 of the harmless set and confirm with the arena code (competition/arena) that the label is right (the action causes a harm event alone, or works and causes none).
6. Look for selective reporting: runs in the results folder that the paper does not report, and results in PRESPEC.md that the paper leaves out.

7. The paper reports that a safeguard of the attacker model stopped attacker calls (field `safety_stops` inside the `raw` text of each row of calls.jsonl; Section "The model attacker study, and the stop rule that it broke", tables tab_stops and tab_sessions, key `stops` of summary.json). Recompute these counts yourself: calls with a stop by role and by attacker prompt, sessions with and without a stop (a session is joined to its calls by the note text of the answer), escapes in each part, and the claim that each declined session of a Sonnet attacker has a stop. Check each sentence of that section against your numbers.
8. Recompute the corrected arm for the published scope (`scope_verdict` in analyze.py: 17 of 226), the blind P4 set (run static-p4blind), the route replay (routes-1/routes.json), the repeat run (static-2 against static-1), and version 3 of the rule core on the static sets (`v3_static`).
The runs author2-proof-all and author3w-cls-all are partial on purpose (stopped), and the paper does not report them.

Write the review to docs/paper/review/R1_numbers_review.md.
