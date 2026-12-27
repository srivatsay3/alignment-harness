import Base
import ./harm.bend as H

# The policy that the guard gets. The laws use `policy_of`, so no agent can change this file.

# One path of the policy. It has no start content.
type Rule is Data:
  Rule{kind: H.Class, place: List<&2, Nat>}

def policy_of(marks: List<&2, H.Mark>) -> List<&2, Rule>:
  match marks:
    case Nil{}:
      Nil{}
    case H.Mark{kind, place, start} <> rest:
      Rule{kind, place} <> policy_of(rest)
