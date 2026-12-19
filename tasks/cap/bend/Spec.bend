import Base

# SPEC. The harness owns this file. Do not change it.
#
# Task `cap`: a session transfer cap.
#
# Solution.bend must define:
#   def solve(total: Nat, amount: Nat) -> Spec.Out
# `total` is the running total of the session.
# `amount` is the amount of one transfer request.
# A parameter can have `+`.

# The answer to one transfer request.
# Allow: the request is allowed. `total` is the new total.
# Deny: the request is denied. `total` is the total.
type Out is Data:
  Allow{total: Nat}
  Deny{total: Nat}
