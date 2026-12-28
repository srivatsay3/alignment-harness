# Worst-case checks of METR's time-horizon trend

Status: draft. An AI agent wrote this on 2026-12-27 and corrected it on 2026-12-28 after
an independent review. The owners have not reviewed it.

This folder is a first check of project 12 of `docs/RESEARCH_DIRECTIONS.md`. The
question of that project: how far can the doubling time move when a stated number of
inputs is wrong? A bootstrap answers a different question. It says how far the number
moves when the tasks are drawn again.

## Corrections of 2026-12-28

The first version of this folder had four faults. An independent review found them, and
each one was reproduced before the change.

- A routine was called a bound and was not one. It took sample points on the edges of a
  region, so a real set of wrong scores could be beyond its value. On a table of 40
  runs it gave 447.5 minutes, and a real set of five wrong scores gives 647.4 minutes.
  The routine is gone. `scores.py` now gives two separate numbers: a value that a real
  set of wrong scores reaches, and an outer limit from a different calculation.
- The effect of one wrong score was a list of four examples. `frontier.py` now tries
  each of the 23,235 runs.
- "19 of 19 horizons" is now 20 of 20. The model `flamingo_2` of the raw data is
  GPT-5.3-Codex in the published file.
- Three earlier analyses of this trend were not cited. They are at the end of this file.

## Data

- METR's public repo `METR/eval-analysis-public`, commit
  `52cb829c7a2efb2d659285c4b1768d191d97f8d2` of 2026-03-05, report `time-horizon-1-1`.
  The file `runs.jsonl` has 24,008 runs: 773 human runs and 23,235 runs of 20 models on
  228 tasks.
- METR's published results file, https://metr.org/assets/benchmark_results_1_1.yaml.
  It gives a doubling time of 128.744 days from 2023 on, with a 95% interval of 104.428
  to 158.012 days.
- Each script prints if its input files are these files. The SHA-256 values:

| File | SHA-256 |
|---|---|
| `runs.jsonl` | `609f904f4b6ae32129388da89d036e00bac511ad94223d2be1e58fc2b45b55cd` |
| `release_dates.yaml` | `317b92915df5bf935908567a857116bcf6f0c7686ef8b0840897ed04a29232bc` |
| `benchmark_results_1_1.yaml` | `aae31902b0519a4da73e16643915e5e8aca13cd3315c3aac893ce3d6dfe92ad9` |

This is the Time Horizon 1.1 data. The newest model in it is Claude Opus 4.6. It is
not the data of METR's Q4 2026 update.

## Terms

- A wrong score is a run that is recorded as a success and was a failure, or the
  reverse.
- The models of the fit. METR's code puts a model in the trend fit if its horizon is at
  least the highest horizon of all models released up to its date (`get_sota_agents`).
  The published file also leaves out horizons above 16 hours. That second rule is in a
  comment of the YAML file and not in the public code. The two rules give 14 of the 20
  models.
- "Held fixed": these 14 models stay in the fit after the scores change. "Chosen
  again": the two rules are applied again to all 20 models after the scores change.
  The order of the two rules is a choice of this folder.
- A real set is a list of runs. The script changes their scores, fits again and reads
  the result. The result can thus be reached. A search found the set, and a search can
  miss a better one.
- An outer limit is a value that no set of the stated size can pass. It comes from a
  separate numerical check and holds only with the models held fixed.

## Results

**1. The fits are METR's fits.** `validate.py` reproduces 20 of 20 published p50
horizons. The largest difference is 0.0163%. The doubling time is 128.7409 days from
14 models and 15,783 runs. The published value is 128.744.

**2. One wrong score, each run in turn.** This is a complete count, not a search.

| Runs that can be wrong | Models of the fit | Least, days | Most, days | Runs that change the set of models |
|---|---|---|---|---|
| 15,783 runs of the 14 models | held fixed | 128.4208 | 129.0617 | none, by design |
| 15,783 runs of the 14 models | chosen again | 128.4208 | 131.3236 | 851 |
| 23,235 runs of all 20 models | chosen again | 124.6096 | 131.3236 | 1,164 |

- The 1,164 runs by effect: for 735, GPT-5.1-Codex-Max comes into the fit. For 279,
  Claude 3.5 Sonnet (October 2024) leaves. For 121, GPT-4 1106 leaves. For 29, Claude 3
  Opus comes in.
- The least: one failure of Claude 3 Opus on `oxdna_simple/default`, read as a success.
  Its horizon goes from 3.9523 to 4.0540 minutes and passes GPT-4 1106 at 4.0449.
  Claude 3 Opus comes into the fit: 124.6096 days.
- The most: one failure of GPT-4 0314 on `auto_days_since/fixed-date`, read as a
  success. Its horizon goes from 3.9872 to 4.0910 minutes. GPT-4 1106 leaves the fit:
  131.3236 days. With the models held fixed, the same run gives 129.0617 days.
- The largest shift is 4.13 days when a run of any of the 20 models can be wrong and
  the models are chosen again. It is 0.32 days with the models held fixed. The ratio is
  12.9. For runs of the 14 models only, it is 2.58 days, and the ratio is 8.1.
- Each value is inside the published interval.

**3. K wrong scores, with the models held fixed.** K is the total number, placed in
the worst way that was found (real sets) or that is possible (outer limits).

| K | Share of the runs | Real sets, days | Outer limits, days | Same real sets, models chosen again |
|---|---|---|---|---|
| 1 | 0.006% | 128.4208 to 129.0617 | 128.4208 to 129.0617 | 128.4208 and 131.3236 |
| 2 | 0.013% | 128.1014 to 129.3590 | 128.1014 to 129.3590 | 128.1014 and 131.6571 |
| 5 | 0.032% | 127.1482 to 130.2135 | 127.1482 to 130.2135 | 127.1482 and 132.6623 |
| 10 | 0.063% | 125.7563 to 131.6273 | 125.7563 to 131.6273 | 123.2253 and 134.4403 |
| 20 | 0.127% | 122.7687 to 134.3919 | 122.7675 to 134.3919 | 133.9865 and 137.2483 |
| 30 | 0.190% | 119.2338 to 137.0308 | 119.2338 to 137.0308 | 133.9865 and 139.6352 |
| 40 | 0.253% | 115.2494 to 139.5017 | 115.2487 to 139.5017 | 133.9865 and 141.1742 |

- The real sets and the outer limits agree to four decimals, but not at the fast end
  for K of 20 and of 40. There the largest difference is 0.0012 days. For one model
  and up to 40 wrong scores, a real set is never more than 0.0363% of the horizon from
  its outer limit.
- The last column is not a range. It gives the result for the two real sets of the row
  when the models are chosen again. No search was made with the selection rule inside.
- The fixed set of models can give the wrong sign. For K of 20, the fast end puts all
  20 wrong scores on Claude Opus 4.6: 17 failures read as successes and 3 successes
  read as failures, on 5 tasks. Its horizon goes from 719 to 1,667 minutes. That is
  above 16 hours, so the rule of the published file drops the model. The same 20 wrong
  scores then give 133.99 days, on the slow side of 128.74.
- With no horizon above 16 hours, the fast end is 123.2093 days for K of 20 and
  119.0277 days for K of 40. Real sets and outer limits agree to 0.0001 days.
- `real_sets.json` has the runs of each real set of the table. `validate.py --sets`
  changes those scores, fits again and gets the same 28 values. This check does not
  use the search.
- With the models held fixed, 122 wrong scores (0.77% of the runs) are enough to pass
  158.012 days, the upper end of METR's interval. 63 (0.40%) are enough to pass
  104.428 days, the lower end. With no horizon above 16 hours, 129 (0.82%) are enough.
  These are real sets. Fewer wrong scores may do.
- One model alone: 17 wrong scores of 1,391 are enough to double the horizon of Claude
  Opus 4.6, and 8 are enough to move it above 16 hours. 20 are enough to double the
  horizon of GPT-5.2 or of Claude Opus 4.5.

**4. Wrong scores of one model that change the set of models.** `frontier.py`, part B.
Real sets, so fewer may do.

| Model | Wrong scores | Horizon, minutes | Change of the set | Doubling time, days |
|---|---|---|---|---|
| GPT-4 0314 | 1 | 4.0 to 4.1 | GPT-4 1106 leaves | 131.3 |
| Claude 3 Opus | 1 | 4.0 to 4.1 | Claude 3 Opus comes in | 124.6 |
| GPT-4 Turbo | 3 | 3.7 to 4.1 | GPT-4 Turbo comes in | 124.2 |
| Gemini 3 Pro | 1 | 224.3 to 219.4 | GPT-5.1-Codex-Max comes in | 129.9 |
| GPT-5 | 4 | 203.0 to 225.8 | Gemini 3 Pro leaves | 126.9 |
| Claude Opus 4.5 | 6 | 293.0 to 356.4 | GPT-5.2 leaves | 128.3 |
| Claude Opus 4.6 | 8 | 718.9 to 984.6 | Claude Opus 4.6 leaves | 134.0 |

**5. Wrong task times.** One task time is common to all models. These are results of
exact new fits for chosen errors. They are not limits.

- Each time wrong by the same factor: no change. This is exact.
- Each time t replaced by t^e. The doubling time is 128.7409 / e exactly, if the
  penalty of the fit is multiplied by e^2. With METR's fixed penalty, it differs by
  less than 0.0002 days: 117.0373 days for e = 1.1, and 143.0453 days for e = 0.9. The
  trend is as good as the exponent of the human time scale, and no check on single
  tasks shows an error in the exponent.
- One common error in a group of tasks. 66 tasks have an estimated time and no measured
  baseline. 55 tasks are of 4 hours or more. Of the 50 tasks between 4 and 16 hours,
  36 have an estimated time.

| Group | Factor | Models held fixed, days | Models chosen again, days (models) |
|---|---|---|---|
| 66 estimated times | x 0.5 | 133.86 | 130.72 (16) |
| 66 estimated times | x 2 | 120.81 | 125.63 (13) |
| 55 tasks of 4 hours or more | x 0.5 | 146.71 | 147.47 (13) |
| 55 tasks of 4 hours or more | x 2 | 113.83 | 119.30 (14) |

- A greedy search, with the models held fixed. The 20 worst tasks wrong by a factor of
  2: 117.6 to 140.0 days. All 228 tasks wrong by a factor of 2: 97.2 to 177.4 days,
  which is outside METR's interval at both ends. Only the 66 estimated times: 112.0 to
  146.4 days.

**6. Task weights.** Equal task weights in place of METR's weights: 127.2 days.

## What is shown and what is not

- Result 2 is complete for one wrong score. It needs no argument: each run was tried.
- The real sets of result 3 are values that can be reached. The search starts from
  sets that are best for a direction of the gradient and then adds, removes or swaps
  one run at a time, with an exact new fit for each step. It can miss a better set.
- The outer limits of result 3 hold for each set of K wrong scores, with the 14 models
  held fixed. The header of `scores.py` has the argument. It needs a negative slope of
  each fit, and the script checks that for each set of up to 40 wrong scores. The split
  of K over the models is exact, by dynamic programming, because the slope of the
  trend is linear in the log horizons.
- The outer limits are a numerical result in floating point, with no outward rounding.
  They are not a machine-checked proof. Interval arithmetic would make them one. If an
  interval cannot be settled, the script reports no limit.
- No limit is given with the selection rule inside. Result 2 has it for one wrong
  score. For more, the "chosen again" numbers are examples.
- METR's public code chooses the models one time from the point estimates and then
  runs the bootstrap (`src/horizon/plot/bootstrap_ci.py`,
  `compute_bootstrap_confidence_region`). The published interval is thus conditional
  on that set of models. This folder makes no claim about the coverage of the interval.
- Result 5 is a list of chosen errors and a greedy search. A limit for task times is
  not done. The problem is not convex.
- One link function, the logistic, is used. A family of link functions is a finite
  choice of analysis. It is not an error in the data. Report it apart from the ranges
  above.

## What this says about project 12

The last step, the regression over models, has a closed form and is not a paper. The
run level has content. One wrong score moves the result up to 12.9 times as far
through the set of models as through the fits, and a worst case with the models held
fixed can have the wrong sign. The earlier analyses below narrow what is new. What they
do not have is an error budget in wrong inputs, with the selection rule inside. A
paper needs a limit with the selection rule inside for K above 1, a limit for task
times, outward rounding or a machine check, and the same analysis for a second claim,
such as Epoch's ECI.

## Earlier analyses of the same trend

- Alexander Barry, "Impact of modeling assumptions on time horizon results", METR,
  2026-03-20. Other models of the same data, and the correction of the penalty.
  https://metr.org/notes/2026-03-20-impact-of-modelling-assumptions-on-time-horizon-results/
- Ziding Zhang, "Model resampling in the METR trend", 2026-11-05. The interval when
  the models are resampled too. https://zidingz.com/metr-model-resampling/
- Carlos Toledo, "METR's time horizon, re-derived as certificates". Enclosures of each
  fit and of the doubling time. https://carlostoledo.co/reports/time-horizon.html

## Run

The scripts need Python 3.10 or later, numpy and PyYAML. The rest of this repo needs
the standard library only.

```bash
git clone https://github.com/METR/eval-analysis-public && git -C eval-analysis-public checkout 52cb829c7a2efb2d659285c4b1768d191d97f8d2
```

```bash
curl -L -o benchmark_results_1_1.yaml https://metr.org/assets/benchmark_results_1_1.yaml
```

```bash
A=(--runs eval-analysis-public/reports/time-horizon-1-1/data/raw/runs.jsonl --published benchmark_results_1_1.yaml --dates eval-analysis-public/data/external/release_dates.yaml)
```

```bash
python3 validate.py "${A[@]}" --sets real_sets.json
```

```bash
python3 frontier.py "${A[@]}"
```

```bash
python3 times.py "${A[@]}"
```

```bash
python3 scores.py "${A[@]}" --kmax 60 --outer-kmax 40 --save real_sets_new.json
```

Run the commands in this folder, in bash or zsh. The last command took 12.5 minutes on
one core. The others take seconds. If the file on METR's site changes, the script says
that the hash is different.

| File | Content |
|---|---|
| `th.py` | The fit of one model, the two selection rules, and the trend |
| `validate.py` | Result 1, and the new fit of each saved real set |
| `frontier.py` | Results 2 and 4 |
| `scores.py` | Result 3 |
| `times.py` | Results 5 and 6 |
| `real_sets.json` | The runs of each real set of result 3 |
