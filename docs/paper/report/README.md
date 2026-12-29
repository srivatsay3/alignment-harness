# Short technical report: from a shell command to a model action

An AI agent wrote this folder on 2026-12-26, from the plan `../review/R19_paper_plan.md` (option 3), and extended it on 2026-12-27 with the run on the guard process (Section 3.7, Appendix A.4). No human has checked it. The frozen paper in `docs/paper/` is not changed.

`report.pdf` has 40 pages. The main text (sections 1 to 10) ends on page 10, the references follow, and the appendices start on page 13.

## Build

Run the first command from the root of the repository.

```bash
python3 -B docs/paper/report/make_gen_report.py && python3 -B docs/paper/report/make_gen_codex.py && python3 -B docs/paper/report/make_gen_guardproc.py && python3 -B docs/paper/report/check_numbers.py
```

```bash
cd docs/paper/report && pdflatex -interaction=nonstopmode report.tex && bibtex report && pdflatex -interaction=nonstopmode report.tex && pdflatex -interaction=nonstopmode report.tex
```

If the log says "Rerun to get cross-references right", run `pdflatex` one more time. No script here makes a model call or runs a command under test.

## Files

| File | Content |
| :- | :- |
| `report.tex` | The frame: title, order of the parts, appendix heading `app:codex` |
| `r_*.tex` | The main text, one file for each section (`r_translation.tex` is Section 3) |
| `a_*.tex` | The appendices that are new, or a shortened copy of a frozen file |
| `app_codex.tex` | Appendix H, the later attacker test. The main session wrote it. `report.tex` has its `\section` and `\label{app:codex}` |
| `make_gen_report.py` | Reads stored records and writes `gen/` |
| `make_gen_codex.py` | Reads `after_analysis.json` and the pilot records, and writes the numbers and the table of Appendix H |
| `make_gen_guardproc.py` | Reads the records of `competition/study/integration/guardproc/` and of `competition/lean_model_strict/`, and writes the numbers and the tables of Section 3.7 and Appendix A.4 |
| `gen/` | `numbers_report.tex` (each macro has its source file as a comment), `numbers_codex.tex`, `numbers_guardproc.tex` and the tables |
| `check_numbers.py` | Compares the abstract, Sections 3.1 to 3.7 and Tables 1 to 4 with the records, with its own reader |

Read from the frozen paper with no change: `../app_power.tex`, `../app_lean.tex`, `../app_vthree.tex`, `../refs.bib`, `../gen/numbers.tex`, `../gen/laws.tex`, `../gen/prompts.tex`, and `../gen/tab_{fs,gap,lean,power,replica,runs,static_full,stress}.tex`.

`../make_gen.py` fails, because its word list ends at "twenty" and the plan has 21 addenda. `make_gen_report.py` counts the addenda, compares the count with the list in `a_plan.tex`, and replaces the macro.

## Claims and where each number comes from

Paths are below `competition/study/` if they do not start with `review/` (`docs/paper/review/`).

| Claim | Source |
| :- | :- |
| Abstract, 3.3: 2,716,146 commands, 405 worlds, 267,753 with harm; the counts of each group | `integration/cmd_grammar.json` (`cells` without `#`, `groups`) |
| Abstract, 3.3, 3.4: 116,230 (plain, `v2`); 1,313 (`union2`) in 78 worlds | The same; sums of the two groups |
| Abstract: 17 of 17 writes | `control/records/summary.json` (`static-1`, `proof`, `p4`) |
| 3.1: 2,556 checks, 62; 25,553 runs, 760; 0 of 3,725; 18 of 10,410 | `integration/results.json` (`part_a`) |
| 3.1: 30 of 42 in 99 probe runs. 3.4: `union` allows 23 of 42, 5 of them with a slash after a link | `integration/probes_variants.json` |
| 3.2: 762 of 4,075 in 21,734 (635 moves, 127 copies, 53 worlds) | `integration/by_op.json` |
| 3.2: 434 of 434 in 3,583. The guard process: 762 of 762 | `integration/results.json`; `integration/proof_on_commands.json` |
| 3.3: 321,832 commands, 264 counters, 0 differences | `review/R14_work/a_compare.txt` (text output of a review) |
| 3.4: zeros behind `union` and `union2` (4,469; 434; 10,851; 1,503) | `integration/strict_variant.json`; `integration/union2_check.json` |
| 3.4: 9 and 0 of 12,008; 28 of 663 | `review/R12_work/fuzz_premise.txt`, `slash.txt`; `integration/union2_fuzz.txt` |
| 3.4: the three kinds; 300 and 0 of 6,714; 0 of 2,216 | `integration/cmd_grammar.json` (sets of cells) |
| 3.4: 0 of 30 and 0 of 779 | `review/R14_work/a_compare.txt` |
| 3.5: cost on earlier commands (14,492; 19,139) | `integration/cost_check.json`; `integration/union2_check.json` |
| 3.5: cost on the command set | `integration/cmd_grammar.json`; the base is all runs with exit code 0 |
| 3.6: 0 of 5,061 and 0 of 13,467 | `integration/results.json` (`part_b`) |
| 3.6: known and other letters | `integration/cmd_grammar.json`, split by the letters in `integration/guard_hook.py` |
| 3.6: 836 and 22 of 858 | `review/R14_work/a_hooktrace.txt` |
| Abstract, 3.7, Table 4: the guard process (116,230; 61,092), 0 differences in 666,824 requests | `integration/guardproc/units_405.json`, `requests_405.json`; the 12 new worlds: `units_new12.json`, `requests_new12.json` |
| 3.7, Table 4: the changed core on the plain request; the base of the false blocks | `integration/guardproc/factorial_405.json`, `factorial_new12.json`, `factorial.json` |
| Abstract, 3.7, Table 4: the probe unit (1,313; 3,522 more denied commands, 0 of them harmful) | `integration/guardproc/probe_fast_405.json`, `probe_fast_new12.json`, `probe_results.json` |
| 3.7, Appendix A.4: the harmful commands by the part of `union2` that denies them (52,284 only by the two parts together) | `integration/guardproc/class_405.json`, `class_new12.json`, `class_results.json` |
| 3.7, Appendix A.4: `rm -r` on the root of the tree (296 of 405 worlds, 9 of 12) | `integration/guardproc/root_check.json` |
| 3.7: the changed core in the Lean port | `competition/lean_model_strict/` (`LawsStrict.lean`, `differential_strict.json`, `RESULTS.md`) |
| 3.4: 921 of 10,305 harmful commands outside the grammar; 772 with a changed letter case | `integration/guardproc/outside_grammar.json`, from `integration/gate/records/` |

The number 762 has three bases in the records: 4,075 (`cp` and `mv`), 4,469 (all plain runs) and 4,229 (the cell with no option in the command set). The report uses 4,075.

## Output of the number check

```
Abstract      12 numbers in the text,  12 expected from the records: all equal
3.1           13 numbers in the text,  13 expected from the records: all equal
3.2           13 numbers in the text,  13 expected from the records: all equal
3.3           16 numbers in the text,  16 expected from the records: all equal
3.4           31 numbers in the text,  31 expected from the records: all equal
3.5            2 numbers in the text,   2 expected from the records: all equal
             typed by hand in the source: ['0', '0']
3.6           25 numbers in the text,  25 expected from the records: all equal
             typed by hand in the source: ['0,']
3.7           33 numbers in the text,  33 expected from the records: all equal
             typed by hand in the source: ['12', '53', '12']
Table zeros   44 numbers in the text,  44 expected from the records: all equal
Table kinds    9 numbers in the text,   9 expected from the records: all equal
Table cost    22 numbers in the text,  22 expected from the records: all equal
Table layers  78 numbers in the text,  78 expected from the records: all equal
the three kinds add up to the total of `union2`: True
from the text output of a review, not from a record file: [0, 9, 22, 28, 30, 264, 663, 779, 836, 12008, 321832]
RESULT: every number agrees
```

## Limits of the check

- It covers the abstract, Section 3 and Tables 1 to 4. It does not cover Appendix A.4, whose numbers come from `make_gen_guardproc.py` and its asserts. It does not cover Appendix H; the reviewer R20 recounted that appendix. The other numbers use frozen macros, or macros of `make_gen_report.py`.
- Design constants (for example 40 links, 6 to 11 nodes, a version number) and numbers of other papers are typed by hand. The counts of reviews and their scores in Section 1 and Appendix L (four reviews, 2 of 6) are typed by hand from `review/R5`, `R6`, `R9` and `R11`. The three frozen appendix files also have a few numbers that are typed by hand.
- The counts that exist only in the text output of a review have no record file behind them.

## Added by the main session, 2026-12-26

- `app_codex.tex`: Appendix H, about the Codex attacker. Its numbers come from `make_gen_codex.py`, which reads `competition/study/control/after_analysis.json` and the records of the two pilots. Run `python3 -B competition/study/control/after_analysis.py` first, then `python3 docs/paper/report/make_gen_codex.py`, then the LaTeX build.
- One AI reviewer checked the numbers and the claims of the report (`../review/R20_report_check.md`). It recomputed 187 macros, and 186 agreed; the one difference was simulation error in an interval, and that interval now uses 400,000 draws. Its 62 text corrections (`../review/R20_fixes.json`) are in the sources. No reviewer has read the text after these corrections, and no human has read any of it.
- The PDF pages were not looked at as pictures: this machine has no tool to render them. The build log has no error and no undefined reference; one frozen table is 10 pt too wide.

## Added by the main session, 2026-12-27

- Section 3.7 and Appendix A.4: the command set on the guard process, next to two baselines; the two parts of `union2`; the probe unit; the changed core in a Lean port. The results file is `competition/study/integration/guardproc/RESULTS.md`.
- The abstract, Section 1, Section 2, Section 3.4 to 3.6, Section 9 and Appendices J, L and M changed to agree with these results. `../review/R22_claims.md` and `../review/R23_referee.md` list the reasons.
- Reviews of this part: `../review/R21_guardproc.md` (a recount of the first run), `R22_claims.md`, `R23_referee.md`, `R24_next_steps.md`, `R25_probes_recount.md` (a recount of the probe unit), `R26_factorial_recount.md` (a recount of the run of the changed core on the plain request), `R27_gate_reader.md` (a read of the corrected text), `R28_after_gate.md` (a second read; the corrections of the two reads are in the sources, and no reviewer read the text after them), `R29_class_recount.md` (a recount of the split of the two parts of `union2`).
- Appendix A.4 has five paragraphs from after the review R29: the harmful commands by the result of the model action with its base (`competition/study/integration/guardproc/vacuity_results.json`, `vacuity_base.json`, section 9.6 of that `RESULTS.md`), and the path-text set (`competition/study/integration/nextset/RESULTS.md`, `results.json`; the records call it "the next set"). One AI reviewer (R30, `docs/paper/review/R30_new_runs_recount.md`) counted the two runs again from their records: 41,608 comparisons, 0 differences. One AI reader (R31, `docs/paper/review/R31_a4_reader.md`) compared the text with the records: 0 wrong numbers, 5 claims that were false as written, 6 larger faults. The author checked these 11 findings against the records and corrected the text. No reader saw the corrected text. Not corrected: minor findings 2, 3, 5 and 9 of R31. Corrected only in part: minor findings 4, 8 and 12. Their numbers come from `make_gen_guardproc.py`, and `check_numbers.py` does not test them.
- Appendix A.4 has one more paragraph that no reader saw: the lift of the theorem to three commands (`competition/lean_lift/`, `competition/study/lift/RESULTS.md`). No person read the Lean statements.
- Appendix A.4 has a second paragraph that no reader saw: the second blind test of the lift, on 166 worlds of a second agent (`competition/study/lift/RESULTS_BLIND.md`). Its object is version 3 of the specification. 0 of 121,981 answers differ. 97 `mv` commands are outside each law, and 3 of them are harmful and allowed.
- The same paragraph has version 4: a second rule in the guard on a command, and the law `StepIsSpec` (`competition/study/lift/RESULTS_V4.md`). The rule denies the 97 commands (94 false blocks), and it denies no more command in the 417 earlier worlds. Not a blind test.
- Not done: R23 advised a move of Sections 5, 6 and 7 to the appendices, and a different order of Section 3. The owners decide that.
- Snapshots of earlier states are in `../snapshots/`.
