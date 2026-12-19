import Base
import ./Spec.bend as Spec

# Reference program. solve(xs) is the largest element of xs, and 0n for the empty list.
def solve(xs: List<&2, Nat>) -> Nat:
  match xs:
    case Nil{}:
      0n
    case h <> t:
      Nat.max(h, solve(t))
