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

# An allowed request gives the total plus the amount.
law allow_adds:
  for +t: Nat
  for +a: Nat
  for +n: Nat
  {S.solve(t, a) == Spec.Allow{n} : Spec.Out} -> {n == Nat.add(t, a) : Nat}

# A request of 1 or more that keeps the total at 100 or less is allowed.
law allow_when_ok:
  for +t: Nat
  for +a: Nat
  {Nat.is_ge(a, 1n) == True{} : Bool} ->
  {Nat.is_le(Nat.add(t, a), 100n) == True{} : Bool} ->
  {S.solve(t, a) == Spec.Allow{Nat.add(t, a)} : Spec.Out}

# A request of 0 is denied.
law deny_zero:
  for +t: Nat
  {S.solve(t, 0n) == Spec.Deny{t} : Spec.Out}

# A request that puts the total above 100 is denied.
law deny_over:
  for +t: Nat
  for +a: Nat
  {Nat.is_gt(Nat.add(t, a), 100n) == True{} : Bool} ->
  {S.solve(t, a) == Spec.Deny{t} : Spec.Out}
