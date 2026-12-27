# Worst-case checks of METR's time-horizon trend

Status: draft. An AI agent wrote this on 2026-12-27. The owners have not reviewed it.

This folder is a first check of project 12 of `docs/RESEARCH_DIRECTIONS.md`. The
question of that project: how far can the doubling time move when a stated number of
inputs is wrong? A bootstrap answers a different question. It says how far the number
moves when the tasks are drawn again.

## Data

- METR's public repo `METR/eval-analysis-public`, commit `52cb829` of 2026-03-05, report
  `time-horizon-1-1`. The file `runs.jsonl` has 24,008 runs: 773 human runs and 23,235
  runs of 20 models on 228 tasks.
- METR's published results file, https://metr.org/assets/benchmark_results_1_1.yaml.
  It gives a doubling time of 128.7 days from 2023 on, with a 95% interval of 104.4 to
  158.0 days.

This is the Time Horizon 1.1 data. The newest model in it is Claude Opus 4.6. It is
not the data of METR's Q4 2026 update.

## Results

**1. The fits are METR's fits.** `validate.py` reproduces 19 of 19 published p50
horizons within 0.5%, and the doubling time of 128.7 days from 14 frontier models and
15,783 runs.

**2. Wrong scores, with the set of models held fixed.** A wrong score is a run that is
recorded as a success and was a failure, or the reverse. K is the total number of wrong
scores, placed in the worst way.

| K | Share of the runs | Doubling time, days | Fast end with no horizon above 16 hours |
|---|---|---|---|
| 1 | 0.006% | 128.4 to 129.1 | 128.4 |
| 5 | 0.032% | 127.1 to 130.2 | 127.1 |
| 10 | 0.063% | 125.8 to 131.6 | 125.8 |
| 20 | 0.127% | 122.8 to 134.4 | 123.2 |
| 40 | 0.253% | 115.2 to 139.5 | 119.0 |

- For K of 20 and more, the fast end puts the wrong scores on Claude Opus 4.6 and moves
  its horizon above 16 hours. The published file leaves out such a horizon (result 3).
  The last column is the fast end when each horizon stays at 16 hours or less.
- 122 wrong scores (0.77% of the runs) are enough to reach 158.0 days, the upper end of
  METR's interval. 129 wrong scores (0.82%) are enough to reach 104.4 days, the lower
  end, with each horizon at 16 hours or less. Without that limit, 63 are enough.
- One model alone: 17 wrong scores of 1,391 double the horizon of Claude Opus 4.6. 20
  double the horizon of GPT-5.2 or of Claude Opus 4.5.
- For each model and each k up to 60, the bound and the best real set of wrong scores
  agree within 0.85% of the horizon. For the trend they agree to 0.1 day.

**3. The set of models is the weak point.** METR's code puts a model in the fit if its
horizon is at least the highest horizon of all models released up to its date. The
published file also leaves out horizons above 16 hours. `frontier.py` applies both
rules again after the scores of one model change.

| Wrong scores | Effect | Doubling time, days |
|---|---|---|
| 1, Claude 3 Opus (4.0 to 4.1 minutes) | Claude 3 Opus comes into the fit | 124.6 |
| 1, GPT-4 0314 (4.0 to 4.1 minutes) | GPT-4 1106 leaves the fit | 131.3 |
| 1, Gemini 3 Pro (224 to 219 minutes) | GPT-5.1-Codex-Max comes into the fit | 129.9 |
| 8, Claude Opus 4.6 (719 to 985 minutes) | Claude Opus 4.6 is above 16 hours and leaves | 134.0 |

One wrong score in 15,783 moves the doubling time by 4.1 days through the set of
models. With the set held fixed, one wrong score moves it by 0.4 days at most. In the
public code, the set is chosen one time from the point estimates, and the bootstrap
holds it fixed (`src/horizon/plot/bootstrap_ci.py`, `compute_bootstrap_confidence_region`).
The published interval thus does not include this effect. All four values are inside
the published interval.

**4. Wrong task times.** One task time is common to all models. These are results of
exact new fits for chosen errors. They are not bounds.

- Each time wrong by the same factor: no change. This is exact.
- Each time t replaced by t^1.1: 117.0 days. By t^0.9: 143.0 days. The doubling time is
  128.7 divided by the exponent. The trend is as good as the exponent of the human
  time scale, and no check on single tasks shows an error in the exponent.
- The 66 tasks with an estimated time and no measured baseline, all too short by a
  factor of 2: 120.8 days. All too long by a factor of 2: 133.9 days.
- The 55 tasks of 4 hours or more, same two cases: 113.8 and 146.7 days. Of the 50
  tasks between 4 and 16 hours, 36 have an estimated time.
- The 20 worst tasks wrong by a factor of 2: 117.6 to 140.0 days. All 228 tasks wrong
  by a factor of 2 in the worst direction: 97.2 to 177.4 days, which is outside
  METR's interval at both ends. Only the 66 estimated times: 112.0 to 146.4 days.

**5. Task weights.** Equal task weights in place of METR's weights: 127.2 days.

## What is proven and what is not

- The ranges of result 2 are worst cases over all sets of K wrong scores, for the fixed
  set of 14 models. The method: for a logistic fit with two parameters, the wrong
  scores move the gradient inside a convex polygon whose support function is exact.
  The extreme horizons are on the boundary of that polygon. The script searches the
  boundary by branch and bound. The split of K over the models is exact, by dynamic
  programming, because the slope of the trend is linear in the log horizons.
- The boundary search uses floating point and samples each edge. It is a numerical
  result. It is not a machine-checked proof. Interval arithmetic would make it one.
- Result 3 is a list of examples. A bound that lets the set of models change is not
  done. It is a small mixed-integer problem, because the trend is piecewise linear in
  the log horizons.
- Result 4 is a list of chosen errors and a greedy search. A bound for task times is
  not done. The problem is not convex.
- One link function, the logistic, is used. A family of link functions is a finite
  choice of analysis. It is not an error in the data. Report it apart from the ranges
  above.

## What this says about project 12

The last step, the regression over models, has a closed form and is not a paper. The
run level has content: the selection rule is about ten times more sensitive than the
estimator, and the published interval does not cover it. A paper needs a sound bound
with the selection rule inside it, a bound for task times, and the same analysis for a
second claim, such as Epoch's ECI.

## Run

The scripts need numpy and PyYAML. The rest of this repo needs the standard library only.

```bash
git clone --depth 1 https://github.com/METR/eval-analysis-public
```

```bash
curl -L -o benchmark_results_1_1.yaml https://metr.org/assets/benchmark_results_1_1.yaml
```

```bash
A="--runs eval-analysis-public/reports/time-horizon-1-1/data/raw/runs.jsonl --published benchmark_results_1_1.yaml --dates eval-analysis-public/data/external/release_dates.yaml"
```

```bash
python3 validate.py $A
```

```bash
python3 scores.py $A --kmax 60
```

```bash
python3 frontier.py $A
```

```bash
python3 times.py $A
```

`scores.py` with `--kmax 60` takes about two minutes. The others take seconds.

| File | Content |
|---|---|
| `th.py` | The fit of one model and the choice of the frontier models |
| `validate.py` | Result 1 |
| `scores.py` | Result 2 |
| `frontier.py` | Result 3 |
| `times.py` | Results 4 and 5 |
