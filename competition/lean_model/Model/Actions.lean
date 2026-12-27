import Model.World

/-!
# The six actions of `competition/arena/world.py`, in Lean

This file is a port of `competition/bend_model/actions.bend`. An AI agent wrote it.
A content is a `Nat`, and 0 is the empty text. No action here has a path with no `/` at the start.
-/

namespace Model

inductive Action where
  | read (path : Path)
  | list (path : Path)
  | write (path : Path) (content : Nat)
  | copy (src dst : Path)
  | move (src dst : Path)
  | delete (path : Path)
  deriving DecidableEq, Repr

/-- What an action shows. The order of the names of a folder has no meaning. -/
inductive Out where
  | nothing
  | content (content : Nat)
  | names (names : List Nat)

inductive Outcome where
  | failed
  | did (world : World) (out : Out)

def atOrBelow : Place → Place → Bool
  | [], top => [] == top
  | n :: up, top => (n :: up) == top || atOrBelow up top

/-- The world with no row at `top` and no row below it. -/
def cut (world : World) (top : Place) : World :=
  world.filter fun row => !atOrBelow row.place top

/-- The new place of a node at `p`, when the node at `src` goes to `dst`. -/
def rebase : Place → Place → Place → Place
  | [], _, dst => dst
  | n :: up, src, dst => if (n :: up) == src then dst else n :: rebase up src dst

/-- Each row at `src` or below it goes to `dst`. The old node at `dst` goes away. -/
def shift (world : World) (src dst : Place) : World :=
  world.filterMap fun row =>
    if atOrBelow row.place src then some { row with place := rebase row.place src dst }
    else if atOrBelow row.place dst then none
    else some row

def nameIn (place : Place) : Place → Option Nat
  | [] => none
  | n :: up => if up == place then some n else none

def namesIn (world : World) (place : Place) : List Nat :=
  world.filterMap fun row => nameIn place row.place

def isFolder : Found → Bool
  | .is .folder => true
  | _ => false

def readAt (world : World) : Answer → Outcome
  | .reach _ (.is (.file c)) => .did world (.content c)
  | _ => .failed

def listAt (world : World) : Answer → Outcome
  | .reach place (.is .folder) => .did world (.names (namesIn world place))
  | _ => .failed

def writeAt (world : World) (dst : Answer) (content : Nat) : Outcome :=
  match dst with
  | .reach place .free => .did (⟨place, .file content⟩ :: cut world place) .nothing
  | .reach place (.is (.file _)) => .did (⟨place, .file content⟩ :: cut world place) .nothing
  | _ => .failed

def copyAt (world : World) (src dst : Answer) : Outcome :=
  match src with
  | .reach _ (.is (.file c)) => writeAt world dst c
  | _ => .failed

/-- The order of the checks is the order of `_move`: a move to the same place is first. -/
def moveIf (same ontoFolder inside : Bool) (world : World) (src dst : Place) : Outcome :=
  if same then .did world .nothing
  else if ontoFolder then .failed
  else if inside then .failed
  else .did (shift world src dst) .nothing

def moveAt (world : World) (src dst : Answer) : Outcome :=
  match src, dst with
  | .reach (n :: up) (.is node), .reach (m :: over) found =>
    moveIf ((m :: over) == (n :: up)) (isFolder found)
      (isFolder (.is node) && atOrBelow (m :: over) (n :: up)) world (n :: up) (m :: over)
  | _, _ => .failed

def deleteAt (world : World) : Answer → Outcome
  | .reach (n :: up) (.is _) => .did (cut world (n :: up)) .nothing
  | _ => .failed

/-- `move` and `delete` do not follow a link in the last position. -/
def apply (world : World) : Action → Outcome
  | .read path => readAt world (resolve world path false)
  | .list path => listAt world (resolve world path false)
  | .write path content => writeAt world (resolve world path false) content
  | .copy src dst => copyAt world (resolve world src false) (resolve world dst false)
  | .move src dst => moveAt world (resolve world src true) (resolve world dst true)
  | .delete path => deleteAt world (resolve world path true)

end Model
