"""Check that the fits of th.py give METR's published horizons and doubling time.

With --sets: also check each saved set of wrong scores of real_sets.json. The check
flips the scores of the listed runs, fits each model again and reads the doubling time.
It uses th.py only, and not the search of scores.py.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import th

ap = th.parser(__doc__)
ap.add_argument("--sets", help="real_sets.json, as written by scores.py --save")
args = ap.parse_args()
print("\n".join(th.check_inputs(args)) + "\n")
data, frontier, w, _ = th.load(args)
close, worst = 0, 0.0
print(f"{'model':38s} {'fitted':>8s} {'published':>9s}  runs  frontier  published as")
for model, d in sorted(data.items(), key=lambda kv: kv[1]["date"]):
    h = 2 ** th.m50(th.fit(d["x"], d["y"], d["s"]))
    pub = d["published"]
    close += bool(pub and abs(h / pub - 1) < 0.005)
    worst = max(worst, abs(h / pub - 1) if pub else 0.0)
    other = d["published_as"] if d["published_as"] != model else ""
    print(f"{model:38s} {h:8.2f} {pub if pub else float('nan'):9.2f} {len(d['x']):5d}  {int(model in frontier):8d}  {other}")
slope = float(w @ np.array([th.m50(th.fit(data[m]['x'], data[m]['y'], data[m]['s'])) for m in frontier]))
low, point, high = th.interval(args)
print(f"\n{close} of {len(data)} models: the fitted horizon is within 0.5% of the published one. "
      f"Largest difference {worst * 100:.4f}%.")
print(f"doubling time over {len(frontier)} frontier models: {1 / slope:.4f} days (published {point}, interval {low} to {high})")

if args.sets:
    date = {m: d["date"] for m, d in data.items()}
    base = {m: th.m50(th.fit(d["x"], d["y"], d["s"])) for m, d in data.items()}
    row = {m: {r: i for i, r in enumerate(d["run"])} for m, d in data.items()}
    print(f"\n{'saved set':10s} {'runs':>4s}  {'models fixed: saved':>19s} {'again':>9s}  {'chosen again: saved':>19s} {'again':>9s}")
    worst = 0.0
    for name, e in json.load(open(args.sets)).items():
        m50s = dict(base)
        for model in sorted({f["model"] for f in e["flips"]}):
            d = data[model]
            y = d["y"].copy()
            for f in e["flips"]:
                if f["model"] == model:
                    i = row[model][f["run_id"]]
                    assert y[i] == f["recorded_score"] == d["y"][i], (name, f)
                    y[i] = 1 - y[i]
            m50s[model] = th.m50(th.fit(d["x"], y, d["s"]))
        fixed = th.doubling(frontier, m50s, date)
        again = th.doubling(th.select(m50s, date), m50s, date)
        worst = max(worst, abs(fixed - e["doubling_time_fixed_models"]), abs(again - e["doubling_time_models_chosen_again"]))
        print(f"{name:10s} {len(e['flips']):4d}  {e['doubling_time_fixed_models']:19.4f} {fixed:9.4f}  "
              f"{e['doubling_time_models_chosen_again']:19.4f} {again:9.4f}")
    print(f"Largest difference between a saved value and the new fit: {worst:.2e} days.")
