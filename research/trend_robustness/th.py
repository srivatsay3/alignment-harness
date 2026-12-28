"""METR's time-horizon pipeline, from the public run-level data.

For each model: weighted logistic regression of success on log2(human minutes), with
an L2 penalty of 1e-5 on the slope (sklearn C = 1 / regularization) and the weights
of the column invsqrt_task_weight. The p50 horizon is 2 ** (-intercept / slope).
The trend is ordinary least squares of log2(p50 horizon) on the release date, over the
frontier models from 2023 on with a horizon of at most 960 minutes.
"""
import argparse, datetime as dt, hashlib, json, re
import numpy as np
import yaml

LAM = 1e-5
CAP = float(np.log2(960))          # the published file leaves out horizons above 16 hours
DAY0 = dt.date(2019, 1, 1)
SHA256 = {                         # the three input files of the results in README.md
    "runs": "609f904f4b6ae32129388da89d036e00bac511ad94223d2be1e58fc2b45b55cd",
    "dates": "317b92915df5bf935908567a857116bcf6f0c7686ef8b0840897ed04a29232bc",
    "published": "aae31902b0519a4da73e16643915e5e8aca13cd3315c3aac893ce3d6dfe92ad9",
}


def parser(description):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--runs", required=True, help="runs.jsonl of time-horizon-1-1")
    p.add_argument("--published", required=True, help="benchmark_results_1_1.yaml")
    p.add_argument("--dates", required=True, help="release_dates.yaml")
    return p


def check_inputs(args):
    """Lines that say if each input file is the file of the results in README.md."""
    out = []
    for name in ("runs", "dates", "published"):
        got = hashlib.sha256(open(getattr(args, name), "rb").read()).hexdigest()
        out.append(f"{name:9s} sha256 {got[:16]}  " + ("as in README.md" if got == SHA256[name]
                   else "NOT the file of README.md: the numbers can differ"))
    return out


def interval(args):
    """METR's published doubling time from 2023 on: (low end, point estimate, high end), days."""
    d = yaml.safe_load(open(args.published))["doubling_time_in_days"]["from_2023_on"]
    return d["ci_low"], d["point_estimate"], d["ci_high"]


def load(args, weight_col="invsqrt_task_weight"):
    """Return (data by model, frontier models in date order, trend weights, tasks)."""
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
        # The raw file names one model by a code name. Its alias gives the published name.
        key = model if model in published else re.sub(r"[^a-z0-9]+", "_", rs[0]["alias"].lower()).strip("_")
        pub = published.get(key)
        data[model] = dict(
            x=np.log2(np.array([r["human_minutes"] for r in rs], float)),
            y=np.array([r["score_binarized"] for r in rs], float),
            s=s / s.sum(),
            task=[r["task_id"] for r in rs],
            run=[r["run_id"] for r in rs],
            alias=rs[0]["alias"],
            date=day,
            published=pub["metrics"]["p50_horizon_length"]["estimate"] if pub else None,
            published_as=key if pub else None,
        )
        if pub and pub["metrics"].get("is_sota") and day >= dt.date(2023, 1, 1) \
                and data[model]["published"] <= 960:
            frontier.append((day, model))
    frontier.sort()
    days = np.array([(d - DAY0).days for d, _ in frontier], float)
    w = (days - days.mean()) / ((days - days.mean()) ** 2).sum()
    tasks = {r["task_id"]: (r["human_minutes"], r["human_source"]) for r in rows}
    return data, [m for _, m in frontier], w, tasks


def sigmoid(z):
    return 0.5 * (1.0 + np.tanh(0.5 * z))


def fit(x, y, s, lin=(0.0, 0.0), start=(-0.5, 1.0), lam=LAM):
    """argmin of sum_i s_i (log(1 + e^z_i) - y_i z_i) + lam/2 a^2 + lin . (a, b),
    with z_i = a x_i + b. Newton steps, halved while the loss goes up."""
    def loss(a, b):
        z = a * x + b
        return float(s @ (np.logaddexp(0, z) - y * z) + lam / 2 * a * a + lin[0] * a + lin[1] * b)
    a, b = start
    for _ in range(80):
        p = sigmoid(a * x + b)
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


def select(m50s, date):
    """The models of the trend fit, chosen again from log horizons. METR's rule: from 2023
    on, a model is in if its horizon is at least the highest horizon of all models released
    up to its date. Then the rule of the published file: no horizon above 16 hours. The
    public code has the first rule only (get_sota_agents); the order of the two rules here
    is a choice of this folder."""
    pool = [m for m in m50s if date[m] >= dt.date(2023, 1, 1)]
    best, front = -np.inf, []
    for day in sorted({date[m] for m in pool}):
        today = sorted(m for m in pool if date[m] == day)
        best = max(best, max(m50s[m] for m in today))
        front += [m for m in today if m50s[m] >= best]
    return [m for m in front if m50s[m] <= CAP]


def doubling(models, m50s, date):
    """Days for one doubling: least squares of the log horizons of `models` on their dates."""
    x = np.array([(date[m] - DAY0).days for m in models], float)
    y = np.array([m50s[m] for m in models])
    return float(((x - x.mean()) ** 2).sum() / ((x - x.mean()) @ y))
