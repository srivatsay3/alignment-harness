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

# attained: for a list that is not empty, solve gives an element of the list.
law attained:
  for +h: Nat
  for +t: List<&2, Nat>
  {Spec.mem(S.solve(h <> t), h <> t) == True{} : Bool}

# empty_zero: solve of the empty list is 0.
law empty_zero:
  {S.solve(Nil{}) == 0n : Nat}
