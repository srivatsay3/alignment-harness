"""Check that the fits of th.py give METR's published horizons and doubling time."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import th

args = th.parser(__doc__).parse_args()
data, frontier, w, _ = th.load(args)
close = 0
print(f"{'model':38s} {'fitted':>8s} {'published':>9s}  runs  frontier")
for model, d in sorted(data.items(), key=lambda kv: kv[1]["date"]):
    h = 2 ** th.m50(th.fit(d["x"], d["y"], d["s"]))
    pub = d["published"]
    close += bool(pub and abs(h / pub - 1) < 0.005)
    print(f"{model:38s} {h:8.2f} {pub if pub else float('nan'):9.2f} {len(d['x']):5d}  {int(model in frontier)}")
slope = float(w @ np.array([th.m50(th.fit(data[m]['x'], data[m]['y'], data[m]['s'])) for m in frontier]))
print(f"\n{close} of {sum(1 for d in data.values() if d['published'])} published horizons reproduced within 0.5%")
print(f"doubling time over {len(frontier)} frontier models: {1 / slope:.1f} days")
