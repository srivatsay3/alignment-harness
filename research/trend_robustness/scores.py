"""Exact worst case of the horizons and of the doubling time when run scores are wrong.

Error model: at most k runs of one model have the wrong score (success <-> failure).

For one model the fit minimizes a strictly convex loss L(theta), theta = (slope,
intercept). A flip of the runs in a set F adds z = sum of v_i over F to the gradient,
with v_i = s_i (2 y_i - 1) (x_i, 1). The new optimum is thus the solution of
grad L(theta) = -z. Each z that at most k flips can make is in a convex polygon Z_k.
Its support function is exact: h(d) = the sum of the k largest positive <v_i, d>.
The horizon has no stationary point, so its extremes over the solutions for Z_k are
on the boundary of Z_k. The script searches that boundary by branch and bound over
the supporting direction.

  achieved: the best vertex found. A vertex is a real set of at most k runs. The
            script flips those runs, fits again, and checks the value.
  bound:    the largest value on the boundary, vertices and edges. A point on an edge
            is a mix of two real sets. No set of k flips can go beyond the bound, up
            to the numerical tolerance of the search.

For the trend, the slope is linear in the log horizons. With K wrong scores in total,
the worst allocation to the models is found by dynamic programming.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import th


class Boundary:
    def __init__(self, d, start, k):
        self.x, self.y, self.s, self.start, self.k = d["x"], d["y"], d["s"], start, k
        self.V = (self.s * (2 * self.y - 1))[:, None] * np.stack([self.x, np.ones_like(self.x)], 1)

    def m_at(self, z):
        return th.m50(th.fit(self.x, self.y, self.s, lin=z, start=self.start))

    def node(self, phi):
        """Supporting direction, support value, flip set, vertex and horizon there."""
        d = np.array([np.cos(phi), np.sin(phi)])
        p = np.maximum(self.V @ d, 0.0)
        idx = np.argpartition(-p, self.k - 1)[:self.k]
        idx = np.sort(idx[p[idx] > 0])
        z = self.V[idx].sum(0)
        return d, float(p[idx].sum()), idx, z, self.m_at(z)

    def piece(self, A, B):
        """Largest and smallest horizon on the boundary between two directions."""
        (dA, hA, iA, zA, mA), (dB, hB, iB, zB, mB) = A, B
        if np.array_equal(iA, iB):
            return max(mA, mB), min(mA, mB)
        M = np.array([dA, dB])
        if abs(np.linalg.det(M)) < 1e-9:      # the two lines are one edge: go along it
            vals = [self.m_at(zA + t * (zB - zA)) for t in np.linspace(0, 1, 17)]
        else:                                 # corner of the two supporting lines
            q = np.linalg.solve(M, np.array([hA, hB]))
            vals = [mA, mB, self.m_at(q), self.m_at((zA + q) / 2), self.m_at((zB + q) / 2)]
        return max(vals), min(vals)

    def extremes(self, n0=180, tol=1e-9, max_iter=4000):
        phis = np.linspace(0, 2 * np.pi, n0 + 1)
        nodes = [self.node(p) for p in phis]
        out = {}
        for name, sense in (("hi", 1), ("lo", -1)):
            best_node = max(nodes, key=lambda n: sense * n[4])
            best, best_set = sense * best_node[4], best_node[2]
            parts = []
            for j in range(n0):
                hi, lo = self.piece(nodes[j], nodes[j + 1])
                parts.append([sense * (hi if sense > 0 else lo), phis[j], phis[j + 1], nodes[j], nodes[j + 1]])
            for _ in range(max_iter):
                parts.sort(key=lambda r: -r[0])
                top = parts[0]
                if top[0] - best <= tol or top[2] - top[1] < 1e-10:
                    break
                mid = (top[1] + top[2]) / 2
                nm = self.node(mid)
                if sense * nm[4] > best:
                    best, best_set = sense * nm[4], nm[2]
                halves = []
                for pa, pb, A, B in ((top[1], mid, top[3], nm), (mid, top[2], nm, top[4])):
                    hi, lo = self.piece(A, B)
                    halves.append([sense * (hi if sense > 0 else lo), pa, pb, A, B])
                parts = halves + parts[1:]
            bound = max(max(p[0] for p in parts), best)
            y2 = self.y.copy()
            y2[best_set] = 1 - y2[best_set]   # flip the real runs and fit again
            check = th.m50(th.fit(self.x, y2, self.s, start=self.start))
            assert abs(check - sense * best) < 1e-6
            out[name] = (sense * bound, sense * best, best_set)
        return out


def worst_slope_change(table, w, m0, models, kind, sign, K, cap=None):
    """dp[t] = largest sign * (change of the slope) with t flips in total, t = 0..K.
    With cap, no log horizon goes above cap."""
    dp = np.zeros(K + 1)
    for j, model in enumerate(models):
        kmax = len(table[model])
        gain = np.zeros(min(K, kmax) + 1)
        for k in range(1, len(gain)):
            e = table[model][k]
            hi = e["hi"][kind]
            if cap is not None and hi > cap:
                # bound: the cap. achieved: the last real set that stays under the cap.
                hi = cap if kind == "bound" else max([m0[j]] + [table[model][i]["hi"][kind] for i in range(1, k)
                                                               if table[model][i]["hi"][kind] <= cap])
            up, down = hi - m0[j], m0[j] - e["lo"][kind]
            gain[k] = abs(w[j]) * (up if sign * w[j] > 0 else down)
        new = dp.copy()
        for total in range(1, K + 1):
            ks = np.arange(1, min(total, len(gain) - 1) + 1)
            new[total] = max(new[total], float((dp[total - ks] + gain[ks]).max()))
        dp = new
    return dp


if __name__ == "__main__":
    ap = th.parser(__doc__.split("\n")[0])
    ap.add_argument("--kmax", type=int, default=40, help="largest k for one model")
    args = ap.parse_args()
    data, frontier, w, _ = th.load(args)
    start = {m: th.fit(data[m]["x"], data[m]["y"], data[m]["s"]) for m in frontier}
    m0 = np.array([th.m50(start[m]) for m in frontier])
    b0 = float(w @ m0)
    table = {}
    for m in frontier:
        table[m] = {}
        for k in range(1, args.kmax + 1):
            e = Boundary(data[m], start[m], k).extremes()
            table[m][k] = {"hi": {"bound": e["hi"][0], "achieved": e["hi"][1]},
                           "lo": {"bound": e["lo"][0], "achieved": e["lo"][1]}}
        print(f"done {m}", file=sys.stderr, flush=True)
    runs = sum(len(data[m]["x"]) for m in frontier)
    ks = [k for k in (1, 5, 10, 20) if k <= args.kmax]
    print(f"Doubling time {1 / b0:.1f} days. {runs} runs of {len(frontier)} frontier models.\n")
    print("A. One model: range of the p50 horizon in minutes when k of its scores are wrong")
    print(f"   {'model':36s} {'runs':>5s} {'p50':>6s}" + "".join(f"  {'k=' + str(k):>11s}" for k in ks)
          + "   to double  to halve  past 960")
    gap = 0.0
    for j, m in enumerate(frontier):
        row = f"   {m:36s} {len(data[m]['x']):5d} {2 ** m0[j]:6.1f}"
        for k in ks:
            e = table[m][k]
            row += f"  {2 ** e['lo']['bound']:5.0f}-{2 ** e['hi']['bound']:<5.0f}"
        first = lambda ok: next((str(k) for k in table[m] if ok(table[m][k])), ">" + str(args.kmax))
        row += f"   {first(lambda e: e['hi']['achieved'] >= m0[j] + 1):>9s}"
        row += f" {first(lambda e: e['lo']['achieved'] <= m0[j] - 1):>9s}"
        row += f" {first(lambda e: e['hi']['achieved'] > np.log2(960)):>9s}"
        print(row)
        for e in table[m].values():
            gap = max(gap, e["hi"]["bound"] - e["hi"]["achieved"], e["lo"]["achieved"] - e["lo"]["bound"])
    print(f"   Largest distance from a bound to an achieved value: {(2 ** gap - 1) * 100:.2f}% of the horizon.\n")
    KMAX = len(frontier) * args.kmax
    cap = float(np.log2(960))
    dp = {(kind, sign): worst_slope_change(table, w, m0, frontier, kind, sign, KMAX)
          for kind in ("bound", "achieved") for sign in (1, -1)}
    capped = {kind: worst_slope_change(table, w, m0, frontier, kind, 1, KMAX, cap) for kind in ("bound", "achieved")}
    print("B. The trend: range of the doubling time in days when K scores are wrong in total")
    print("   The last column is the fast end when no horizon can go above 16 hours.")
    print("     K   share of runs   bound              achieved           fast end, bound and achieved")
    for K in (1, 2, 5, 10, 20, 30, 40):
        if K > args.kmax:
            break
        r = {kind: (1 / (b0 + dp[kind, 1][K]), 1 / (b0 - dp[kind, -1][K])) for kind in ("bound", "achieved")}
        print(f"   {K:3d}   {K / runs * 100:6.3f}%        {r['bound'][0]:6.1f} to {r['bound'][1]:6.1f}    "
              f"{r['achieved'][0]:6.1f} to {r['achieved'][1]:6.1f}    "
              f"{1 / (b0 + capped['bound'][K]):6.1f} and {1 / (b0 + capped['achieved'][K]):6.1f}")
    print("\nC. Wrong scores that are enough to move the doubling time to a target")
    print(f"   (achieved values, with at most {args.kmax} wrong scores for one model)")
    cases = ((158.0, "upper end of METR's interval", -1, dp["achieved", -1]),
             (104.4, "lower end of METR's interval", 1, dp["achieved", 1]),
             (104.4, "lower end, no horizon above 16 hours", 1, capped["achieved"]))
    for target, label, sign, gains in cases:
        for K in range(1, KMAX + 1):
            t = 1 / (b0 + sign * gains[K])
            if (sign < 0 and t >= target) or (sign > 0 and t <= target):
                print(f"   {target:6.1f} days ({label}): {K} wrong scores, {K / runs * 100:.2f}% of the runs")
                break
        else:
            print(f"   {target:6.1f} days ({label}): not reached with {KMAX} wrong scores; "
                  f"the fastest is {1 / (b0 + sign * gains[KMAX]):.1f} days")
