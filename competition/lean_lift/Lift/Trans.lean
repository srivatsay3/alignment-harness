import Model.Safety
import Lift.Real

/-!
# The translation of a command to one action of the model, and the guard on a command

An AI agent wrote this file on 2026-12-27. The owners have not reviewed it.

The translation uses the walk of the model (`Model.resolve`), not the walk of `Lift/Real.lean`.
It differs from the plain translation of the earlier runs in one rule: if the destination of `mv` or
`cp` leads to a folder, the action has the path in that folder with the last name of the source.

## Version 4 (2026-12-27, after the second blind test)

The second blind test showed 97 `mv` commands that put a folder in the place of an empty folder. The
real program does that, the specification says so, and `move` of the model fails. The guard of the
model allows an action that fails, and no law covered such a step. Three of the 97 did harm.
Version 4 adds a second rule to the guard on a command (`outside`, `deniesCmd`). An owner asked for it.
Version 3 is commit `77a9c50`.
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

/-- True if the specification says that the command works. -/
def saysDid : Result → Bool
  | some (.did _ _) => true
  | _ => false

/-- The second rule of the guard on a command: the specification says that the command works, and the
translated action fails in the model. No law of the model says what such a command does.

This rule is stated on the world with its contents. No law in this folder says that it gives the same
answer on the world with no content (`blind world`). The driver computes both, and a test compares them. -/
def outside (world : World) (c : Cmd) : Bool :=
  !works (apply world (trans world c)) && saysDid (real world c)

/-- The guard on a command. The first rule is the guard of the model on the translated action; it sees
no content. The second rule is `outside`. -/
def deniesCmd (marks : List Mark) (world : World) (c : Cmd) : Bool :=
  denies (blind world) (policyOf marks) (trans world c) || outside world c

/-- One command behind the guard on a command. `none`: no law covers this step. After version 4 that is
so only if the specification says nothing (`LiftLaws.StepIsSpec`). -/
def stepCmd (marks : List Mark) (world : World) (c : Cmd) : Result :=
  if deniesCmd marks world c then some .failed
  else if works (apply world (trans world c)) then real world c
  else
    match real world c with
    | some .failed => some .failed
    | _ => none

end Lift
