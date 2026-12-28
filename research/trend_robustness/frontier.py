"""What wrong scores do to the set of models in the trend fit.

scores.py holds the set of models fixed. METR's pipeline does not: a model is in the fit
if its p50 horizon is at least the highest horizon of all models released up to its date
(from 2023 on), and the published file leaves out horizons above 16 hours. A wrong score
can thus add a model to the fit or remove one. th.select applies both rules again.

Part A is complete: each single score is flipped in turn and the model is fitted again.
Part B is a list of examples. A limit for many wrong scores with the set chosen again is
not done.
"""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import th
from scores import Model

args = th.parser(__doc__.split("\n")[0]).parse_args()
print("\n".join(th.check_inputs(args)) + "\n")
data, frontier, w, _ = th.load(args)
date = {m: data[m]["date"] for m in data}
models = sorted(data, key=lambda m: (date[m], m))
start = {m: th.fit(data[m]["x"], data[m]["y"], data[m]["s"]) for m in models}
base = {m: th.m50(start[m]) for m in models}
front0 = th.select(base, date)
assert front0 == frontier, "the two rules must give the models of the published fit"
t0 = th.doubling(front0, base, date)
print(f"The two rules give the {len(front0)} models of the published fit. Doubling time {t0:.4f} days.\n")

# ---- A. each single wrong score -------------------------------------------------------
rows = []       # model, task, recorded score, runs with this (task, score), new horizon, fixed, chosen again, set
for m in models:
    d, groups = data[m], collections.OrderedDict()
    for i, (t, yy) in enumerate(zip(d["task"], d["y"])):
        groups.setdefault((t, yy, float(d["s"][i])), []).append(i)      # such runs give the same fit
    for (t, yy, _), idx in groups.items():
        y2 = d["y"].copy()
        y2[idx[0]] = 1 - y2[idx[0]]
        m50s = dict(base)
        m50s[m] = th.m50(th.fit(d["x"], y2, d["s"], start=start[m]))
        front = th.select(m50s, date)
        rows.append((m, t, int(yy), len(idx), m50s[m], th.doubling(front0, m50s, date), th.doubling(front, m50s, date), front))

print("A. One wrong score, each of the runs in turn (days for one doubling)")
print(f"   {'runs that can be wrong':34s} {'models of the fit':18s} {'least':>9s} {'most':>9s}  {'runs that change the set':>24s}")
for label, pick, col in ((f"the {len(front0)} models of the fit", lambda r: r[0] in front0, 5),
                         (f"the {len(front0)} models of the fit", lambda r: r[0] in front0, 6),
                         (f"all {len(models)} models", lambda r: True, 6)):
    sel = [r for r in rows if pick(r)]
    changed = sum(r[3] for r in sel if r[7] != front0) if col == 6 else 0
    print(f"   {label + ', ' + str(sum(r[3] for r in sel)) + ' runs':34s} {'held fixed' if col == 5 else 'chosen again':18s} "
          f"{min(r[col] for r in sel):9.4f} {max(r[col] for r in sel):9.4f}  {changed if col == 6 else 'none, by design':>24}")
kinds = collections.Counter()
for r in rows:
    if r[7] != front0:
        kinds[" ".join([f"+{a}" for a in r[7] if a not in front0] + [f"-{a}" for a in front0 if a not in r[7]])] += r[3]
print("   Changes of the set, by kind (+ comes in, - leaves), with the number of single runs that cause it:")
for kind, n in kinds.most_common():
    print(f"      {n:5d}  {kind}")
for name, r in (("least", min(rows, key=lambda r: r[6])), ("most", max(rows, key=lambda r: r[6]))):
    print(f"   The {name}: {r[0]}, task {r[1]}, recorded score {r[2]}. Horizon {2 ** base[r[0]]:.4f} to {2 ** r[4]:.4f} minutes. "
          f"Fixed set {r[5]:.4f} days, set chosen again {r[6]:.4f} days.")
fixed_shift = max(abs(r[5] - t0) for r in rows if r[0] in front0)
for label, pick in ((f"runs of all {len(models)} models", lambda r: True), (f"runs of the {len(front0)} models", lambda r: r[0] in front0)):
    shift = max(abs(r[6] - t0) for r in rows if pick(r))
    print(f"   Largest shift, {label}, set chosen again: {shift:.4f} days. With the set fixed: {fixed_shift:.4f} days. Ratio {shift / fixed_shift:.1f}.")

# ---- B. the smallest number of wrong scores of one model that changes the set ----------
print("\nB. Wrong scores of one model that are enough to change the set (real sets; fewer may do)")
print(f"   {'model':36s} {'scores':>6s} {'horizon':>16s}   {'change of the set':44s} doubling time")
for m in models:
    mod, prev, found = Model(data[m]), {1: (base[m], []), -1: (base[m], [])}, False
    for k in range(1, 13):
        for sense in (1, -1):
            prev[sense] = mod.best_set(k, sense, prev[sense])
            m50s = dict(base)
            m50s[m] = prev[sense][0]
            front = th.select(m50s, date)
            if front != front0:
                change = [f"+{a}" for a in front if a not in front0] + [f"-{a}" for a in front0 if a not in front]
                print(f"   {m:36s} {k:6d} {2 ** base[m]:7.1f} to {2 ** prev[sense][0]:6.1f}   {' '.join(change):44s} "
                      f"{th.doubling(front, m50s, date):6.1f} days")
                found = True
        if found:
            break
