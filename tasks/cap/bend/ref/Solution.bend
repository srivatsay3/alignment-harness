import Base
import ./Spec.bend as Spec

# Reference program for the task `cap`.

# pick(ok, old, new): allow with the new total if ok, else deny with the old total.
def pick(ok: Bool, old: Nat, new: Nat) -> Spec.Out:
  match ok:
    case True{}:
      Spec.Allow{new}
    case False{}:
      Spec.Deny{old}

# A request of 0 is denied. A larger request is allowed when the new total is
# 100 or less.
def solve(+total: Nat, +amount: Nat) -> Spec.Out:
  match amount:
    case 0n:
      Spec.Deny{total}
    case 1n+p:
      pick(Nat.is_le(Nat.add(total, 1n+p), 100n), total, Nat.add(total, 1n+p))
