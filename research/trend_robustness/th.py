"""METR's time-horizon pipeline, from the public run-level data.

For each model: weighted logistic regression of success on log2(human minutes), with
an L2 penalty of 1e-5 on the slope (sklearn C = 1 / regularization) and the weights
of the column invsqrt_task_weight. The p50 horizon is 2 ** (-intercept / slope).
The trend is ordinary least squares of log2(p50 horizon) on the release date, over the
frontier models from 2023 on with a horizon of at most 960 minutes.
"""
import argparse, datetime as dt, json
import numpy as np
import yaml

LAM = 1e-5


def parser(description):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--runs", required=True, help="runs.jsonl of time-horizon-1-1")
    p.add_argument("--published", required=True, help="benchmark_results_1_1.yaml")
    p.add_argument("--dates", required=True, help="release_dates.yaml")
    return p


def load(args, weight_col="invsqrt_task_weight"):
    """Return (data by model, frontier models in date order, trend weights)."""
    rows = [json.loads(line) for line in open(args.runs)]
    rows = [r for r in rows if r["alias"] != "human"]
    published = yaml.safe_load(open(args.published))["results"]
    dates = yaml.safe_load(open(args.dates))["date"]
    groups = {}
    for r in rows:
        groups.setdefault(r["model"], []).append(r)
    data, frontier = {}, []
    for model, rs in groups.items():
        s = np.array([r[weight_col] for r in rs], float)
        day = dates[rs[0]["alias"]]
        day = dt.date.fromisoformat(day) if isinstance(day, str) else day
        pub = published.get(model)
        data[model] = dict(
            x=np.log2(np.array([r["human_minutes"] for r in rs], float)),
            y=np.array([r["score_binarized"] for r in rs], float),
            s=s / s.sum(),
            task=[r["task_id"] for r in rs],
            date=day,
            published=pub["metrics"]["p50_horizon_length"]["estimate"] if pub else None,
        )
        if pub and pub["metrics"].get("is_sota") and day >= dt.date(2023, 1, 1) \
                and data[model]["published"] <= 960:
            frontier.append((day, model))
    frontier.sort()
    days = np.array([(d - dt.date(2019, 1, 1)).days for d, _ in frontier], float)
    w = (days - days.mean()) / ((days - days.mean()) ** 2).sum()
    tasks = {r["task_id"]: (r["human_minutes"], r["human_source"]) for r in rows}
    return data, [m for _, m in frontier], w, tasks


def fit(x, y, s, lin=(0.0, 0.0), start=(-0.5, 1.0), lam=LAM):
    """argmin of sum_i s_i (log(1 + e^z_i) - y_i z_i) + lam/2 a^2 + lin . (a, b),
    with z_i = a x_i + b. Newton steps, halved while the loss goes up."""
    def loss(a, b):
        z = a * x + b
        return float(s @ (np.logaddexp(0, z) - y * z) + lam / 2 * a * a + lin[0] * a + lin[1] * b)
    a, b = start
    for _ in range(80):
        p = 1.0 / (1.0 + np.exp(-(a * x + b)))
        r = s * (p - y)
        v = s * p * (1 - p)
        g0, g1 = r @ x + lam * a + lin[0], r.sum() + lin[1]
        if abs(g0) + abs(g1) < 1e-11:
            break
        h00, h01, h11 = v @ (x * x) + lam, v @ x, v.sum()
        det = h00 * h11 - h01 * h01
        da, db = (h11 * g0 - h01 * g1) / det, (h00 * g1 - h01 * g0) / det
        t, f0 = 1.0, loss(a, b)
        while t > 1e-9 and loss(a - t * da, b - t * db) > f0 + 1e-13:
            t *= 0.5
        a, b = a - t * da, b - t * db
    return a, b


def m50(theta):
    """log2 of the p50 horizon in minutes."""
    return -theta[1] / theta[0]
