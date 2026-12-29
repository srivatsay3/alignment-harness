# Paper draft of 2026-12-26

An AI agent wrote this folder in one unattended session. No human has checked the text, the code or the numbers. The owners agreed to none of the design choices. The folder is in git since the commit `09ad35f` of 2026-12-27.

**Status.** The draft is not at the quality of a main-track paper. Automated reviewers in the role of an area chair recommended rejection each time (`review/R5`, `R6`, `R9`, `R11`: 2 of 6 each). The study with a model as the attacker is invalid (Appendix H of the PDF).

## Files

| Path | Content |
| :- | :- |
| `main.pdf` | The paper: 9 pages of main text, then references and the appendix. |
| `main.tex`, `sec_*.tex`, `app_*.tex`, `appendix.tex` | The sources. |
| `gen/` | Numbers, tables and figures that `make_gen.py` writes from the records. Do not edit these by hand. |
| `refs.bib`, `SOURCES.md`, `CITATION_CHECK.md` | The references and the record of the source check. |
| `review/` | The briefs and the reports of the automated reviewers (`R1` to `R11`), and `R3_sequences.json`. `R12` is a review of the addendum on the command translation, which is not in the paper. `R13` is a fact check of the sentences that changed after `R11`. No reader saw the full final text. |

## Where the studies are

| Path | Content |
| :- | :- |
| `competition/study/control/` | The harness (`control.py`), the analysis (`analyze.py`), the plan with 17 addenda (`PRESPEC.md`), the test sets. |
| `competition/results/adversary/control/` | The raw records of each run (not in git). |
| `competition/study/gap/` | The audit of the running guard. |
| `competition/study/guard3/`, `competition/guards/v3_candidate/` | Version 3 of the rule code. |
| `competition/lean_model/` | The Lean port of the seven theorem statements. |
| `competition/lean_model_rel/` | The Lean theorem for any content relation, with the substring instance. |
| `competition/study/power/` | The study of planted faults. |
| `competition/study/integration/` | The model against a real file system, the hook prototype (not installed), and changes of the rule core and of the command translation (addendum of `RESULTS.md`, not in the paper). |

## Build

Run each command from the root of the repository.

```bash
python3 competition/study/control/analyze.py > /dev/null && python3 docs/paper/make_gen.py
```

```bash
cd docs/paper && pdflatex -interaction=nonstopmode main.tex && bibtex main && pdflatex -interaction=nonstopmode main.tex && pdflatex -interaction=nonstopmode main.tex
```

The page format is the `article` class with a text block of 5.5 by 9 inches. It is not the official style file of a conference, which this session did not download.

## Held for the owners

- Do not run `control.py sessions` (a model as the attacker), and do not run `control.py custom` with `review/R3_sequences.json`, before the owners decide how the stop rule applies.
- The classifier did not run on the audit cases `gap-m01` to `gap-m14`.
- The attacker prompts are in the code and not in the paper.

## Snapshots

`snapshots/` has copies of earlier states of this folder and of `report/`. The snapshot `2026-12-26_1650` had 39 tracked files, and each one was byte-identical to a file in this folder or in `gen/`. The cleanup of 2026-12-28 removed it. Git history has it (commit `09ad35f`).
