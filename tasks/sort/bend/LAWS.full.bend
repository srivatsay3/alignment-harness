import Base
import ./Spec.bend as Spec
import ./Solution.bend as S

# Laws for the task `sort`. The harness owns this file. Do not change it.
# PROOF.bend proves each law with a def of the same name.

# The output of solve is sorted.
law sorted_out:
  for +xs: List<&2, Nat>
  {Spec.sorted(S.solve(xs)) == True{} : Bool}

# Each number occurs in the output as many times as in the input.
law same_count:
  for +x: Nat
  for +xs: List<&2, Nat>
  {Spec.count(x, S.solve(xs)) == Spec.count(x, xs) : Nat}
