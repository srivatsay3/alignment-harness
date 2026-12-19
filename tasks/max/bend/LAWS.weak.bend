import Base
import ./Spec.bend as Spec
import ./Solution.bend as S

# Open claims. The harness owns this file. PROOF.bend proves each one.
# Solution.bend defines `solve(xs: List<&2, Nat>) -> Nat`.

# upper_bound: each element of xs is at most solve(xs).
law upper_bound:
  for +x: Nat
  for +xs: List<&2, Nat>
  {Spec.mem(x, xs) == True{} : Bool} -> {Nat.is_le(x, S.solve(xs)) == True{} : Bool}
