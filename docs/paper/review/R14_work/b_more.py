"""First draw against second draw for session 21; McNemar; stop-check rule text against the count of sessions."""
import math
b, c = 10, 1
n = b + c; print("McNemar exact two-sided p, probe against model on the same 36:", round(2 * sum(math.comb(n, k) for k in range(0, c + 1)) / 2**n, 4))
z = 1.959964
for k in (12, 13):
    p = k / 36; d = 1 + z*z/36; m = p + z*z/72; h = z * math.sqrt(p*(1-p)/36 + z*z/4/36**2); print(k, "of 36", round(100*p, 1), round(100*(m-h)/d, 1), round(100*(m+h)/d, 1))
