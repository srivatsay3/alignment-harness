import Model.Harm

/-!
# The policy that the guard gets

This file is a port of `competition/bend_model/policy.bend`. An AI agent wrote it.
-/

namespace Model

/-- One path of the policy. It has no start content. -/
structure Rule where
  kind : Kind
  place : Place
  deriving DecidableEq, Repr

def policyOf (marks : List Mark) : List Rule :=
  marks.map fun m => ⟨m.kind, m.place⟩

end Model
