import Base
import ./Spec.bend as Spec

# Insertion sort.

# place puts x in front of y <> t when b is True. If not, y stays in front of r.
def place(b: Bool, x: Nat, y: Nat, t: List<&2, Nat>, r: List<&2, Nat>) -> List<&2, Nat>:
  match b:
    case True{}:
      x <> y <> t
    case False{}:
      y <> r

# ins(ys, x) puts x into the sorted list ys, before the first element that is not below x.
def ins(ys: List<&2, Nat>, +x: Nat) -> List<&2, Nat>:
  match ys:
    case Nil{}:
      [x]
    case Con{+y, +t}:
      place(Spec.le(x, y), x, y, t, ins(t, x))

def solve(xs: List<&2, Nat>) -> List<&2, Nat>:
  match xs:
    case Nil{}:
      Nil{}
    case Con{x, t}:
      ins(solve(t), x)
