"""Exact unconditional power of the two-sided exact McNemar test, and a simulation with shared worlds. No model call.
Run: python3 -B power.py > power.txt
diff = the true difference of the two rates; disc = the share of pairs where the two methods differ (>= diff)."""
import math, random
from functools import lru_cache
def logc(n, k): return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
@lru_cache(None)
def p2(b, m): return min(1.0, 2 * sum(math.comb(m, i) for i in range(min(b, m - b) + 1)) / 2 ** m)
@lru_cache(None)
def rej(m):  # the largest b with p <= 0.05, or -1
    b = -1
    while b + 1 <= m // 2 and p2(b + 1, m) <= 0.05: b += 1
    return b
def binom(n, k, p): return 0.0 if (p == 0 and k) or (p == 1 and k < n) else math.exp(logc(n, k) + (k * math.log(p) if k else 0) + ((n - k) * math.log(1 - p) if n - k else 0))
@lru_cache(None)
def win(m, r):
    t = rej(m); return 0.0 if t < 0 else sum(binom(m, k, r) for k in range(t + 1)) + sum(binom(m, k, r) for k in range(m - t, m + 1))
def power(n, diff, disc): r = (disc + diff) / 2 / disc; return sum(binom(n, m, disc) * win(m, r) for m in range(n + 1))
def need(diff, disc):
    n = 5
    while True:  # the first n from which the power stays at 80% or more for 10 more values (the exact test is not monotone)
        if power(n, diff, disc) >= .8 and all(power(k, diff, disc) >= .8 for k in range(n, n + 10)): return n
        n += 1
DES = 1.5
print("pairs for 80% power, exact McNemar, two-sided 0.05; calls: 4.4 for each pair (today, code faults: B2 71 calls / 34, B0 79 / 34); the most is 6 (3 attempts each)")
print("diff disc | independent pairs | calls for both cells (most) | calls for B2 only, reference with no model (most) | pairs with design effect 1.5 | calls for both cells")
for diff in (.10, .20, .30):
    for disc in (.15, .235, .35, .50):
        if disc < diff: continue
        n = need(diff, disc); m = math.ceil(n * DES); print(f"{diff:.2f} {disc:.3f} | {n} | {math.ceil(n*4.41)} ({n*6}) | {math.ceil(n*2.09)} ({n*3}) | {m} | {math.ceil(m*4.41)}")
print("\npower of the run of today: 17 pairs, discordant share 4/17"); 
for d in (.1, .118, .2, .235): print(d, round(power(17, d, 4 / 17), 3))
print("smallest p value with 4 discordant pairs:", p2(0, 4), "; with 5:", p2(0, 5), "; with 6:", p2(0, 6))
def betas(rate, icc, rng): 
    k = 1 / icc - 1; return rng.betavariate(rate * k, (1 - rate) * k)
print("\nsize of the test (no true difference) and power when 1, 2 or 3 faults share a world; the world decides which method has the advantage (icc 0.5)")
rng = random.Random(18)
for diff, disc, n in ((0, .235, 60), (0, .35, 60), (.2, .235, 45), (.2, .35, 72), (.2, .35, 108)):
    for size in (1, 2, 3):
        hit = 0
        for _ in range(4000):
            b = m = 0
            for _w in range(n // size):
                r = betas((disc + diff) / 2 / disc, .5, rng) if size > 1 else (disc + diff) / 2 / disc
                for _ in range(size):
                    if rng.random() < disc: m += 1; b += rng.random() < r
            hit += p2(b, m) <= .05 if m else 0
        print(f"diff {diff} disc {disc} faults {n} in worlds of {size}: rejects {hit/4000:.3f}")
def wilson(k, n, z=1.96):
    p = k / n; c = p + z * z / 2 / n; h = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n); return (c - h) / (1 + z * z / n), (c + h) / (1 + z * z / n)
print("\nwidth of a 95% Wilson interval for one cell (independent faults)")
for n in (17, 24, 30, 40, 60, 80): print(n, [round(100 * x) for x in wilson(round(.7 * n), n)])
print("\nzero found of n with a flip rate q in a second run: 95% upper limit of q if 0 flips; interval if 10% flips")
for n in (17, 24, 34, 60): print(n, f"0 flips: below {1-.05**(1/n):.2f}", "10% flips:", [round(100 * x) for x in wilson(round(.1 * n), n)])
print("\npass rule: probability that a cell with true rate p passes, n = 30 faults")
for name, t in (("more than one half (16)", 16), ("lower 95% limit above 0.5 (exact)", None)):
    if t is None: t = next(k for k in range(31) if sum(math.comb(30, i) for i in range(k, 31)) / 2 ** 30 <= .025)
    print(name, "needs", t, {p: round(sum(binom(30, k, p) for k in range(t, 31)), 2) for p in (.5, .6, .7, .8, .9)})
