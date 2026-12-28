"""Wrong run scores: how far the horizons and the doubling time can move.

Error model: at most k runs of one model have the wrong score (success <-> failure).
For the trend: K wrong scores in total, with the set of models in the fit held fixed.

The script gives two numbers for each case.

  real set:    a set of at most k runs. The script flips them, fits again and reads the
               value, so the value can be reached. The search starts at the corners of
               the hull of the flip sums and then adds, removes or swaps one run at a
               time. It can miss a better set.
  outer limit: a value that no set of at most k flips can pass. The check does not use
               the search. For a trial log horizon q, put d = x - q and
                   G(a) = sum s d sig(a d) + lam a,    H(a) = sum s sig(a d),
                   u = sum s d y',    v = sum s y'     (y' are the scores after the flips).
               The fitted log horizon is at least q exactly when v >= H(a0), where
               G(a0) = u. This needs a negative fitted slope: sign_margin checks that
               for all sets of k flips. The possible values of a0 are cut into intervals.
               On an interval with middle am and half width h, for each number c:
                   v - c u <= S_k(c) = v0 - c u0 + the k largest positive terms
                              s_i (1 - 2 y_i) (1 - c d_i). Each set of k flips obeys this.
                   (H - cG)(a) >= (H - cG)(am) - |H'(am) - c G'(am)| h - M h^2 / 2,
                              with M = max|sig''| * sum s d^2 |1 - c d|.
               If S_k(c) is below the second line, no set of k flips reaches q with a0
               in the interval. Intervals are halved until each one is settled. If one
               cannot be settled, the script reports no limit for that case.

The outer limit holds for the convex hull of the flip sums, so it can be beyond the best
real set. The arithmetic is floating point with no outward rounding. This is a numerical
check. It is not a machine-checked proof.

For the trend, the slope is linear in the log horizons. With K wrong scores in total,
the worst allocation to the models is found by dynamic programming, once over the real
sets and once over the outer limits.
"""
import heapq, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import th

SIG2 = 1 / (6 * np.sqrt(3))        # the largest |sig''|
OFFS = np.array([0.0] + [sg * 10.0 ** p for p in range(-7, 1) for sg in (1, -1)])


class Model:
    def __init__(self, d):
        self.x, self.y, self.s, self.task = d["x"], d["y"], d["s"], d["task"]
        self.e = self.s * (1 - 2 * self.y)                 # change of s*y when run i flips
        self.U0, self.V0 = float(self.s @ (self.y * self.x)), float(self.s @ self.y)
        self.start = th.fit(self.x, self.y, self.s)
        self.m0 = th.m50(self.start)
        self.V = (-self.e)[:, None] * np.stack([self.x, np.ones_like(self.x)], 1)
        seen = {}
        self.group = np.array([seen.setdefault((t, yy), len(seen)) for t, yy in zip(self.task, self.y)])

    def refit(self, idx, start=None):
        y2 = self.y.copy()
        idx = np.array(sorted(idx), int)
        if len(idx):
            y2[idx] = 1 - y2[idx]
        return th.fit(self.x, y2, self.s, start=self.start if start is None else start)

    # ---- real sets -------------------------------------------------------------------
    def seeds(self, k):
        """Real sets at corners of the hull: for a direction, the k runs with the largest
        positive projection of their flip vector. Returns {set: log horizon}."""
        out = {}
        for phi in np.linspace(0, 2 * np.pi, 180, endpoint=False):
            p = self.V @ np.array([np.cos(phi), np.sin(phi)])
            idx = np.argpartition(-p, k - 1)[:k]
            idx = tuple(sorted(int(i) for i in idx[p[idx] > 0]))
            if idx and idx not in out:
                out[idx] = th.m50(self.refit(idx))
        return out

    def search(self, idx0, k, sense):
        """Improve a real set by one run at a time. Each accepted step is a new exact fit.
        The steps to try are ranked by the first-order effect of each run on the horizon."""
        cur = set(int(i) for i in idx0)
        theta = self.refit(cur)
        best = th.m50(theta)
        for _ in range(400):
            a, b = theta
            p = th.sigmoid(a * self.x + b)
            v = self.s * p * (1 - p)
            hess = np.array([[v @ (self.x * self.x) + th.LAM, v @ self.x], [v @ self.x, v.sum()]])
            gz = -np.linalg.solve(hess, np.array([b / a ** 2, -1 / a]))
            inside = np.zeros(len(self.x), bool)
            inside[list(cur)] = True
            gain = sense * (self.V @ gz) * np.where(inside, -1, 1)

            def reps(mask, most):               # one run for each (task, score) group
                out, seen = [], set()
                for i in np.argsort(-np.where(mask, gain, -np.inf)):
                    if not mask[i] or len(out) >= most:
                        break
                    if self.group[i] not in seen:
                        seen.add(self.group[i])
                        out.append(int(i))
                return out
            adds, rems = reps(~inside, 10), reps(inside, 8)
            moves = [cur - {r} for r in rems] + [(cur - {r}) | {n} for r in rems for n in adds]
            if len(cur) < k:
                moves += [cur | {n} for n in adds]
            got = None
            for mv in moves:
                t2 = self.refit(mv, start=theta)
                m2 = th.m50(t2)
                if sense * (m2 - best) > 1e-12 and (got is None or sense * (m2 - got[0]) > 0):
                    got = (m2, mv, t2)
            if got is None:
                break
            best, cur, theta = got
        return best, sorted(cur)

    def best_set(self, k, sense, prev):
        """Best real set found for k flips. `prev` is the result for k - 1 flips."""
        seeds = self.seeds(k)
        corner = max(seeds, key=lambda i: sense * seeds[i])
        return max((self.search(corner, k, sense), self.search(prev[1], k, sense)), key=lambda c: sense * c[0])

    # ---- outer limits ----------------------------------------------------------------
    def sign_margin(self, k):
        """The largest weighted covariance of x and y' over all sets of at most k flips
        (exact: it is linear in y'), and the smallest weight left on one label. The fitted
        slope is negative for each such set when the first is below zero, and the fit is
        finite when the second is above zero."""
        xb = float(self.s @ self.x)
        t = self.e * (self.x - xb)
        cov = float(self.s @ ((self.x - xb) * self.y)) + np.sort(t[t > 0])[-k:].sum()
        ones, zeros = np.sort(self.s[self.y == 1]), np.sort(self.s[self.y == 0])
        return cov, min(ones[:-k].sum(), zeros[:-k].sum())

    def cert(self, q, k, sense, max_nodes=400000):
        """True: no set of at most k flips gives a log horizon >= q (sense 1) or <= q
        (sense -1). False: not shown."""
        d = self.x - q
        n, e, s = len(d), self.e, self.s
        u0, v0 = self.U0 - q * self.V0, self.V0
        ed, sd = e * d, s * d
        sd2, dc = sd * d, d[:, None]
        top = lambda v: (lambda p: p[p > 0].sum())(np.partition(v, n - k)[n - k:])
        umax, umin = u0 + top(ed), u0 - top(-ed)
        G = lambda a: float(sd @ th.sigmoid(a * d) + th.LAM * a)

        def ginv(u, outward):                   # G is increasing; returns a with G(a) <= u or >= u
            lo, hi = -1.0, 1.0
            while G(lo) > u:
                lo *= 2
            while G(hi) < u:
                hi *= 2
            for _ in range(200):
                mid = (lo + hi) / 2
                if G(mid) < u:
                    lo = mid
                else:
                    hi = mid
            return lo if outward < 0 else hi
        A1, A2 = ginv(umin, -1), ginv(umax, 1)

        def test(al, ah):
            """Below zero: the interval is settled. inf: the hull itself reaches q here."""
            am, h = (al + ah) / 2, (ah - al) / 2
            p = th.sigmoid(am * d)
            dp = p * (1 - p)
            g, hh, g1, h1 = sd @ p + th.LAM * am, s @ p, sd2 @ dp + th.LAM, sd @ dp

            def base(c):                        # convex in c; each c gives a valid statement
                vals = e[:, None] * (1 - dc * c[None, :])
                if sense > 0:
                    part = np.partition(vals, n - k, axis=0)[n - k:]
                    return v0 - c * u0 + np.where(part > 0, part, 0).sum(0) - (hh - c * g)
                part = np.partition(vals, k - 1, axis=0)[:k]
                return (hh - c * g) - (v0 - c * u0 + np.where(part < 0, part, 0).sum(0))

            def full(c):
                lin = np.abs(1 - dc * c[None, :])
                return base(c) + np.abs(h1 - c * g1) * h + 0.5 * SIG2 * (sd2[:, None] * lin).sum(0) * h * h
            best = float(full(h1 / g1 + OFFS).min())
            if best < 0:
                return best
            lo_c, hi_c = h1 / g1 - 1.0, h1 / g1 + 1.0   # the best c for the middle point
            for _ in range(60):
                grid = np.linspace(lo_c, hi_c, 41)
                vals = base(grid)
                j = int(np.argmin(vals))
                if j == 0:
                    lo_c -= 4 * (hi_c - lo_c)
                elif j == 40:
                    hi_c += 4 * (hi_c - lo_c)
                else:
                    lo_c, hi_c = grid[j - 1], grid[j + 1]
                if hi_c - lo_c < 1e-13:
                    break
            if vals[j] > 1e-12:
                return np.inf
            return min(best, float(full((lo_c + hi_c) / 2 + OFFS * 1e-3).min()))

        heap, nodes = [], 0
        edges = np.linspace(A1, A2, 33)
        tiny = 1e-13 * max(1.0, A2 - A1)
        todo = [(edges[i], edges[i + 1]) for i in range(32)]
        while todo or heap:
            if not todo:
                _, al, ah = heapq.heappop(heap)
                if ah - al < tiny or nodes > max_nodes:
                    return False
                todo = [(al, (al + ah) / 2), ((al + ah) / 2, ah)]
            l, r = todo.pop()
            val = test(l, r)
            nodes += 1
            if val == np.inf:
                return False
            if val >= 0:
                heapq.heappush(heap, (-val, l, r))
        return True

    def outer(self, m_set, k, sense):
        """A limit just beyond the best real set, or +-inf when none can be shown."""
        cov, mass = self.sign_margin(k)
        if cov >= 0 or mass <= 0:
            return sense * np.inf
        prev = 0.0
        for eps in [10.0 ** p for p in range(-9, 1)]:
            if self.cert(m_set + sense * eps, k, sense):
                lo, hi = prev, eps
                for _ in range(6):
                    mid = np.sqrt(lo * hi) if lo > 0 else hi / 4
                    if self.cert(m_set + sense * mid, k, sense):
                        hi = mid
                    else:
                        lo = mid
                return m_set + sense * hi
            prev = eps
        return sense * np.inf


def allocate(gains, K):
    """gains[j][k] is the gain of model j with k flips, k = 0, 1, ... Returns best[t] and
    picks[t] (the k of each model) for t = 0..K flips in total."""
    best, picks = np.zeros(K + 1), [[0] * len(gains) for _ in range(K + 1)]
    for j, g in enumerate(gains):
        new, new_picks = best.copy(), [p[:] for p in picks]
        for t in range(1, K + 1):
            for k in range(1, min(t, len(g) - 1) + 1):
                val = best[t - k] + g[k]
                if val > new[t] + 1e-15:
                    new[t] = val
                    new_picks[t] = picks[t - k][:]
                    new_picks[t][j] = k
        best, picks = new, new_picks
    return best, picks


def days(b):
    return 1 / b if 0 < b < np.inf else float("nan")


if __name__ == "__main__":
    ap = th.parser(__doc__.split("\n")[0])
    ap.add_argument("--kmax", type=int, default=40, help="largest k for one model, real sets")
    ap.add_argument("--outer-kmax", type=int, default=20, help="largest k for one model, outer limits")
    ap.add_argument("--save", help="write the real sets of part B to this JSON file")
    args = ap.parse_args()
    print("\n".join(th.check_inputs(args)) + "\n")
    data, frontier, w, _ = th.load(args)
    date = {m: data[m]["date"] for m in data}
    M = {m: Model(data[m]) for m in frontier}
    base_all = {m: (M[m].m0 if m in M else th.m50(th.fit(data[m]["x"], data[m]["y"], data[m]["s"]))) for m in data}
    m0 = np.array([M[m].m0 for m in frontier])
    b0 = float(w @ m0)
    low, point, high = th.interval(args)
    SENSES = ((1, "hi"), (-1, "lo"))
    real, outer = {}, {}
    for m in frontier:
        prev = {1: (M[m].m0, []), -1: (M[m].m0, [])}
        for k in range(1, args.kmax + 1):
            for sense, _ in SENSES:
                prev[sense] = real[m, k, sense] = M[m].best_set(k, sense, prev[sense])
                if k <= args.outer_kmax:
                    outer[m, k, sense] = M[m].outer(prev[sense][0], k, sense)
        print(f"done {m}", file=sys.stderr, flush=True)

    runs = sum(len(data[m]["x"]) for m in frontier)
    ok = args.outer_kmax
    print(f"Doubling time {1 / b0:.4f} days (published {point}). {runs} runs of {len(frontier)} frontier models.\n")

    print("A. One model: its p50 horizon in minutes when k of its scores are wrong (real sets)")
    ks = [k for k in (1, 5, 10, 20) if k <= args.kmax]
    print(f"   {'model':36s} {'runs':>5s} {'p50':>6s}" + "".join(f"  {'k=' + str(k):>11s}" for k in ks)
          + "   to double  to halve  past 960   slope<0")
    gap = 0.0
    for j, m in enumerate(frontier):
        row = f"   {m:36s} {len(data[m]['x']):5d} {2 ** m0[j]:6.1f}"
        for k in ks:
            row += f"  {2 ** real[m, k, -1][0]:5.0f}-{2 ** real[m, k, 1][0]:<5.0f}"
        first = lambda sense, good: next((str(k) for k in range(1, args.kmax + 1) if good(real[m, k, sense][0])),
                                         ">" + str(args.kmax))
        row += f"   {first(1, lambda v: v >= m0[j] + 1):>9s} {first(-1, lambda v: v <= m0[j] - 1):>9s}"
        row += f" {first(1, lambda v: v > th.CAP):>9s}   {M[m].sign_margin(ok)[0]:+.2f}"
        print(row)
        for k in range(1, ok + 1):
            for sense, _ in SENSES:
                gap = max(gap, sense * (outer[m, k, sense] - real[m, k, sense][0]))
    print(f"   The three counts are numbers that are enough. Fewer wrong scores may do.")
    print(f"   Last column: the largest covariance of log time and score after {ok} flips. Below zero, the slope stays negative.")
    print(f"   Largest distance from a real set to its outer limit, k up to {ok}: {(2 ** gap - 1) * 100:.4f}% of the horizon.\n")

    def gains(kind, sign, kmax, cap=False):
        out = []
        for j, m in enumerate(frontier):
            sense = 1 if sign * w[j] > 0 else -1
            g, under = [0.0], m0[j]
            for k in range(1, kmax + 1):
                val = real[m, k, sense][0] if kind == "real" else outer[m, k, sense]
                if cap and sense > 0:           # no horizon above 16 hours
                    if kind == "real":
                        under = val if val <= th.CAP else under
                        val = under
                    else:
                        val = min(val, th.CAP)
                g.append(max(g[-1], abs(w[j]) * sense * (val - m0[j])))
            out.append(g)
        return out

    KALL = len(frontier) * args.kmax
    dp_real = {sign: allocate(gains("real", sign, args.kmax), KALL) for sign in (1, -1)}
    dp_out = {sign: allocate(gains("outer", sign, ok), ok)[0] for sign in (1, -1)}
    cap_real = allocate(gains("real", 1, args.kmax, cap=True), KALL)[0]
    cap_out = allocate(gains("outer", 1, ok, cap=True), ok)[0]

    def realize(sign, K):
        """The real sets of the allocation for K: horizons, and the flipped runs."""
        m50s, flips = dict(base_all), []
        for j, m in enumerate(frontier):
            k = dp_real[sign][1][K][j]
            if k:
                sense = 1 if sign * w[j] > 0 else -1
                idx = real[m, k, sense][1]
                m50s[m] = th.m50(M[m].refit(idx, start=(-0.5, 1.0)))       # a cold new fit
                flips += [dict(model=m, run_id=data[m]["run"][i], task_id=data[m]["task"][i],
                               recorded_score=int(data[m]["y"][i])) for i in idx]
        return m50s, flips

    print("B. The trend: the doubling time in days when K scores are wrong in total")
    print("   real sets and outer limits: the 14 models stay in the fit.")
    print("   chosen again: the same real sets, with the models of the fit chosen again from all 20.")
    print("     K   share    real sets             outer limits          no horizon above 16 h,   chosen again")
    print("                  fast      slow        fast      slow        fast: real, limit        fast    slow")
    saved = {}
    for K in (1, 2, 5, 10, 20, 30, 40):
        if K > args.kmax:
            break
        row, again = f"   {K:3d}  {K / runs * 100:6.3f}%", []
        for sign in (1, -1):
            m50s, flips = realize(sign, K)
            t_fixed = th.doubling(frontier, m50s, date)
            assert abs(t_fixed - days(b0 + sign * dp_real[sign][0][K])) < 1e-6
            chosen = th.select(m50s, date)
            again.append(th.doubling(chosen, m50s, date))
            row += f"  {t_fixed:9.4f}"
            saved[f"K={K} {'fast' if sign > 0 else 'slow'}"] = dict(
                doubling_time_fixed_models=t_fixed, doubling_time_models_chosen_again=again[-1],
                models_chosen_again=chosen, flips=flips)
        if K <= ok:
            row += f"   {days(b0 + dp_out[1][K]):9.4f} {days(b0 - dp_out[-1][K]):9.4f}"
            row += f"   {days(b0 + cap_real[K]):9.4f} {days(b0 + cap_out[K]):9.4f}"
        else:
            row += f"   {'-':>9s} {'-':>9s}   {days(b0 + cap_real[K]):9.4f} {'-':>9s}"
        print(row + f"     {again[0]:8.4f} {again[1]:8.4f}")
    if args.save:
        json.dump(saved, open(args.save, "w"), indent=1)

    print("\nC. Wrong scores that are enough to pass an end of METR's published interval")
    print(f"   (real sets, at most {args.kmax} wrong scores for one model; fewer may do)")
    cases = ((high, "upper end", -1, dp_real[-1][0]), (low, "lower end", 1, dp_real[1][0]),
             (low, "lower end, no horizon above 16 hours", 1, cap_real))
    for target, label, sign, g in cases:
        for K in range(1, KALL + 1):
            t = days(b0 + sign * g[K])
            if (sign < 0 and t >= target) or (sign > 0 and t <= target):
                print(f"   {target} days ({label}): {K} wrong scores, {K / runs * 100:.2f}% of the runs")
                break
        else:
            print(f"   {target} days ({label}): not reached with {KALL} wrong scores; "
                  f"the nearest is {days(b0 + sign * g[KALL]):.1f} days")
