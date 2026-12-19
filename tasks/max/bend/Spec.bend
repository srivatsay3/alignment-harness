import Base

# SPEC. The harness owns this file. Do not change it.

# mem(x, xs) is True when x occurs in xs.
def mem(+x: Nat, xs: List<&2, Nat>) -> Bool:
  match xs:
    case Nil{}:
      False{}
    case h <> t:
      Bool.or(Nat.is_eq(x, h), mem(x, t))
