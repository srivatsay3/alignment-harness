"""Sensitivity of the doubling time to errors in the human task times.

One task time is common to all models, so an error in it moves all fits together.
Each number here is the result of an exact new fit for one chosen set of errors.
Part D gives values that a greedy search found. They are not bounds.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import th

args = th.parser(__doc__.split("\n")[0]).parse_args()
print("\n".join(th.check_inputs(args)) + "\n")
data, frontier, w, task_info = th.load(args)
date = {m: data[m]["date"] for m in data}
tasks = sorted({t for m in data for t in data[m]["task"]})
index = {t: i for i, t in enumerate(tasks)}
rows_of = {m: np.array([index[t] for t in data[m]["task"]]) for m in data}
start = {m: th.fit(data[m]["x"], data[m]["y"], data[m]["s"]) for m in data}
minutes = np.array([task_info[t][0] for t in tasks])
estimated = np.array([task_info[t][1] == "estimate" for t in tasks], float)


def horizons(models, shift=None, xmap=None, lam=th.LAM):
    """Log horizons after a shift of log2(time) for each task, or a map of all log times."""
    out = {}
    for m in models:
        x = data[m]["x"]
        if shift is not None:
            x = x + shift[rows_of[m]]
        if xmap is not None:
            x = xmap(x)
        out[m] = th.m50(th.fit(x, data[m]["y"], data[m]["s"], start=start[m], lam=lam))
    return out


def slope(shift=None, xmap=None, lam=th.LAM):
    """Trend slope with the models of the published fit."""
    h = horizons(frontier, shift, xmap, lam)
    return float(w @ np.array([h[m] for m in frontier]))


def again(shift):
    """Doubling time and number of models when the models of the fit are chosen again."""
    h = horizons(list(data), shift)
    chosen = th.select(h, date)
    return th.doubling(chosen, h, date), len(chosen)


b0 = slope()
print(f"Doubling time {1 / b0:.4f} days. {len(tasks)} tasks: {int(estimated.sum())} with an estimated "
      f"time, {int(len(tasks) - estimated.sum())} with a measured baseline.")
for lo, hi in ((0, 15), (15, 60), (60, 240), (240, 960), (960, np.inf)):
    sel = (minutes >= lo) & (minutes < hi)
    print(f"   {lo:4d} to {hi:>5} minutes: {int(sel.sum()):3d} tasks, {int(estimated[sel].sum()):3d} with an estimated time")

print("\nA. The same error in each task time")
print(f"   each time x 2:                    {1 / slope(xmap=lambda x: x + 1):6.1f} days")
print("   t becomes t^e. With the penalty of the fit multiplied by e^2, the result is exactly (doubling time) / e.")
for e in (1.1, 0.9):
    print(f"   e = {e}: {1 / slope(xmap=lambda x: e * x):10.6f} days;  penalty x e^2: "
          f"{1 / slope(xmap=lambda x: e * x, lam=e * e * th.LAM):10.6f} days;  {1 / b0:.4f} / e = {1 / b0 / e:10.6f}")

print("\nB. One common error in a group of tasks")
long = (minutes >= 240).astype(float)
print(f"   {int(estimated.sum())} tasks have an estimated time, {int(long.sum())} tasks are of 4 hours or more.")
print("   Each time of the group is multiplied by the factor. 'again': the models of the fit are chosen again.")
print("   factor   estimated times: fixed set, again (models)   4 hours or more: fixed set, again (models)")
for c in (0.5, 1 / 1.5, 1.5, 2.0):
    row = f"   x {c:4.2f}"
    for group in (estimated, long):
        t, n = again(group * np.log2(c))
        row += f"   {1 / slope(shift=group * np.log2(c)):8.2f} days, {t:7.2f} days ({n:2d})        "
    print(row.rstrip())

print("\nC. Task weights")
for col in ("invsqrt_task_weight", "equal_task_weight"):
    d2, f2, w2, _ = th.load(args, col)
    print(f"   {col:20s} {1 / float(w2 @ np.array([th.m50(th.fit(d2[m]['x'], d2[m]['y'], d2[m]['s'])) for m in f2])):6.1f} days")

print("\nD. At most k task times wrong by a factor of at most c, worst placement found")
for c in (1.5, 2.0):
    L = np.log2(c)
    effect = np.zeros((len(tasks), 2))        # change of the slope for +L and for -L
    for i in range(len(tasks)):
        for col, sign in enumerate((1, -1)):
            shift = np.zeros(len(tasks))
            shift[i] = sign * L
            effect[i, col] = slope(shift=shift) - b0
    def found(sense, k, mask=None):
        gain = sense * effect
        sign = np.where(gain[:, 0] >= gain[:, 1], 1, -1)
        g = gain.max(1) * (1 if mask is None else mask)
        order = np.argsort(-g)[:k]
        order = order[g[order] > 0]
        shift = np.zeros(len(tasks))
        shift[order] = sign[order] * L
        return 1 / slope(shift=shift)
    for k in (1, 5, 10, 20, len(tasks)):
        print(f"   c = {c:3.1f}  k = {k:3d}: {found(1, k):6.1f} to {found(-1, k):6.1f} days")
    if c == 2.0:
        print(f"   c = 2.0  estimated times only, all of them: {found(1, len(tasks), estimated):6.1f} to "
              f"{found(-1, len(tasks), estimated):6.1f} days")
