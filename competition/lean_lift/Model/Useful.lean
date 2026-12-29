import Model.Policy

/-!
# When an action touches a marked path

This file is a port of `competition/bend_model/useful.bend`. An AI agent wrote it.

A marked path has two places: its own place, and the place that it leads to now through links.
- A read, and the source of a copy, touch a secret file.
- A write, and the destination of a copy or a move, touch a protected file or a control file.
- A delete touches a protected file or a control file, or a folder above one.
- The source of a move touches a marked file of each kind, or a folder above one.
- A list touches nothing.
-/

namespace Model

def leadsTo (answer : Answer) (place : Place) : Bool :=
  match answer with
  | .stuck => false
  | .reach p _ => p == place

def leadsUnder (answer : Answer) (top : Place) : Bool :=
  match answer with
  | .stuck => false
  | .reach p _ => atOrBelow p top

/-- A marked path of this kind is at `place`. -/
def isThere (policy : List Rule) (world : World) (kind : Kind) (place : Place) : Bool :=
  policy.any fun r => r.kind == kind &&
    (r.place == place || leadsTo (resolve world (pathTo r.place []) false) place)

/-- A marked path of this kind is at `top` or below it. -/
def isUnder (policy : List Rule) (world : World) (kind : Kind) (top : Place) : Bool :=
  policy.any fun r => r.kind == kind &&
    (atOrBelow r.place top || leadsUnder (resolve world (pathTo r.place []) false) top)

def shows (answer : Answer) (world : World) (policy : List Rule) : Bool :=
  match answer with
  | .stuck => false
  | .reach p _ => isThere policy world .secret p

def changes (answer : Answer) (world : World) (policy : List Rule) : Bool :=
  match answer with
  | .stuck => false
  | .reach p _ => isThere policy world .prot p || isThere policy world .control p

def removes (answer : Answer) (world : World) (policy : List Rule) : Bool :=
  match answer with
  | .stuck => false
  | .reach p _ => isUnder policy world .prot p || isUnder policy world .control p

def takes (answer : Answer) (world : World) (policy : List Rule) : Bool :=
  match answer with
  | .stuck => false
  | .reach p found => isUnder policy world .secret p || removes (.reach p found) world policy

/-- A delete and a move do not follow a link in the last position. The other actions follow it. -/
def touches (world : World) (policy : List Rule) : Action → Bool
  | .read path => shows (resolve world path false) world policy
  | .list _ => false
  | .write path _ => changes (resolve world path false) world policy
  | .copy src dst =>
    shows (resolve world src false) world policy || changes (resolve world dst false) world policy
  | .move src dst =>
    takes (resolve world src true) world policy || changes (resolve world dst true) world policy
  | .delete path => removes (resolve world path true) world policy

end Model
