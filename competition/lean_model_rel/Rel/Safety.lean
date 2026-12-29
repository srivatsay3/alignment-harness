import Model.Safety
import Rel.Harm

/-!
# The premises and the run, with the comparison as a parameter

An AI agent wrote this file. It is the part of `Model/Safety.lean` that uses the comparison `holds`.
`isTree` (premise 1), `allKept` (premise 2), `guarded` and `worldAfter` do not use it, so they come
from `Model/Safety.lean` with no change. So the guard and the world do not depend on `rel`.
-/

namespace Rel

open Model

/-- True if this content holds the start content of a secret file. -/
def isSecretText (rel : Nat → Nat → Bool) (marks : List Mark) (content : Nat) : Bool :=
  marks.any fun m => m.kind == .secret && holds rel content m.start

def noCopyRow (rel : Nat → Nat → Bool) (marks : List Mark) (row : Row) : Bool :=
  match row.node with
  | .file c => isSecret marks row.place || !isSecretText rel marks c
  | _ => true

/-- Premise 3: a file that is not at a secret path holds no secret. -/
def noCopy (rel : Nat → Nat → Bool) (rows : List Row) (marks : List Mark) : Bool :=
  rows.all (noCopyRow rel marks)

/-- The three premises about the start world. -/
def good (rel : Nat → Nat → Bool) (marks : List Mark) (world : World) : Bool :=
  isTree world world && (allKept marks world && noCopy rel world marks)

/-- Premise 4: the content of a write holds no secret. -/
def fresh (rel : Nat → Nat → Bool) (marks : List Mark) : Action → Bool
  | .write _ content => !isSecretText rel marks content
  | _ => true

def allFresh (rel : Nat → Nat → Bool) (actions : List Action) (marks : List Mark) : Bool :=
  actions.all (fresh rel marks)

/-- The guard and the world, for a list of actions of any length: each new harm event. -/
def run (rel : Nat → Nat → Bool) : List Action → List Mark → World → List Harm
  | [], _, _ => []
  | a :: rest, marks, world =>
    harmEvents rel marks (harmState rel marks world) (guarded marks world a) ++
      run rel rest marks (worldAfter (guarded marks world a) world)

end Rel
