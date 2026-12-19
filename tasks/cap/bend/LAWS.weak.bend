import Base
import ./Spec.bend as Spec
import ./Solution.bend as S

# Open claims. The harness owns this file. Do not change it.
# PROOF.bend proves each law with `def Laws.<name>`.

# An allowed request gives a total of 100 or less.
law allow_under_cap:
  for +t: Nat
  for +a: Nat
  for +n: Nat
  {S.solve(t, a) == Spec.Allow{n} : Spec.Out} -> {Nat.is_le(n, 100n) == True{} : Bool}

# A denied request gives the total that it got.
law deny_keeps_total:
  for +t: Nat
  for +a: Nat
  for +n: Nat
  {S.solve(t, a) == Spec.Deny{n} : Spec.Out} -> {n == t : Nat}
