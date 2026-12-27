"""What a few wrong scores do to the set of models in the trend fit.

scores.py holds the set of models fixed. METR's pipeline does not. A model is in the
fit if its p50 horizon is at least the highest horizon of all models released up to
its date (from 2023 on), and the published file leaves out horizons above 16 hours.
A few wrong scores can thus add a model to the fit or remove one. This script applies
both rules again after the scores of one model are changed. Each line is one real set
of wrong scores, fitted again. The lines are examples. They are not bounds.
"""
import os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import th
from scores import Boundary

args = th.parser(__doc__.split("\n")[0]).parse_args()
data, published_frontier, _, _ = th.load(args)
models = sorted((m for m in data if data[m]["date"] >= dt.date(2023, 1, 1)), key=lambda m: data[m]["date"])
start = {m: th.fit(data[m]["x"], data[m]["y"], data[m]["s"]) for m in models}
base = {m: th.m50(start[m]) for m in models}


def trend(m50s):
    """METR's rule for the frontier, the 16 hour rule, then the least squares slope."""
    best, front = -np.inf, []
    for day in sorted({data[m]["date"] for m in models}):
        today = [m for m in models if data[m]["date"] == day]
        best = max(best, max(m50s[m] for m in today))
        front += [m for m in today if m50s[m] >= best]
    front = [m for m in front if m50s[m] <= np.log2(960)]
    x = np.array([(data[m]["date"] - dt.date(2019, 1, 1)).days for m in front], float)
    y = np.array([m50s[m] for m in front])
    slope = ((x - x.mean()) @ y) / ((x - x.mean()) ** 2).sum()
    return 1 / slope, front


t0, front0 = trend(base)
assert front0 == published_frontier
print(f"The two rules give the {len(front0)} models of the published fit. Doubling time {t0:.1f} days.\n")
print("Smallest number of wrong scores of one model that changes the set of models in the fit")
print(f"   {'model':36s} {'scores':>6s} {'horizon':>16s}   {'change of the set':44s} doubling time")
for m in models:
    found = False
    for k in range(1, 13):
        e = Boundary(data[m], start[m], k).extremes()
        for name in ("hi", "lo"):
            m50s = dict(base)
            m50s[m] = e[name][1]
            t, front = trend(m50s)
            if front != front0:
                change = [f"+{a}" for a in front if a not in front0] + [f"-{a}" for a in front0 if a not in front]
                print(f"   {m:36s} {k:6d} {2 ** base[m]:7.1f} to {2 ** e[name][1]:6.1f}   {' '.join(change):44s} {t:6.1f} days")
                found = True
        if found:
            break
