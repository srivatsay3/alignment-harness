import Model.Safety
import Lift.Real

/-!
# The translation of a command to one action of the model, and the guard on a command

An AI agent wrote this file on 2026-12-27. The owners have not reviewed it.

The translation uses the walk of the model (`Model.resolve`), not the walk of `Lift/Real.lean`.
It differs from the plain translation of the earlier runs in one rule: if the destination of `mv` or
`cp` leads to a folder, the action has the path in that folder with the last name of the source.
-/

namespace Lift

open Model

def leadsToFolder (world : World) (path : Path) : Bool :=
  match resolve world path false with
  | .reach _ (.is .folder) => true
  | _ => false

/-- The last part of a path, if it is a name. -/
def lastName : Path → Option Nat
  | [] => none
  | [.name n] => some n
  | [.up] => none
  | _ :: m :: t => lastName (m :: t)

/-- The destination that the action gets. -/
def into (world : World) (src dst : Path) : Path :=
  if leadsToFolder world dst then
    match lastName src with
    | some base => dst ++ [.name base]
    | none => dst
  else dst

def trans (world : World) : Cmd → Action
  | .rm path => .delete path
  | .mv src dst => .move src (into world src dst)
  | .cp src dst => .copy src (into world src dst)

def works : Outcome → Bool
  | .failed => false
  | .did _ _ => true

/-- One command behind the guard. The guard decides on the translated action and sees no content.
`none`: no law covers this step. That is so if the specification says nothing, and also if the action
fails in the model while the specification says that the command changes the tree. -/
def stepCmd (marks : List Mark) (world : World) (c : Cmd) : Result :=
  if denies (blind world) (policyOf marks) (trans world c) then some .failed
  else if works (apply world (trans world c)) then real world c
  else
    match real world c with
    | some .failed => some .failed
    | _ => none

end Lift
