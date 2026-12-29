import Model.Safety
import Model.Useful
import Model.Wire

/-!
# The laws

This file is a port of `competition/bend_model/LAWS.bend`: two laws about harm, one law against false
blocks, one law about the guard program, and three laws about `resolve`. Each law is a `Prop` here.
The proofs are in `Proofs/`. An AI agent wrote this file. The owners have not reviewed it.
-/

namespace Laws

open Model

/-- The guard has version 2 of the rule core and the 18 laws. It sees no content.
Premises: `good` (the start world is a tree, each protected and control path is a file with its start
content, and no secret is in a file at a different path) and `allFresh` (no write writes the content
of a secret). Then no list of actions, of any length, gives a new harm event. -/
def NoNewHarm : Prop :=
  ∀ (marks : List Mark) (world : World) (actions : List Action),
    good marks world = true → allFresh actions marks = true → run actions marks world = []

/-- With the same premises, the harm state of the last world is empty. -/
def NoHarmAtTheEnd : Prop :=
  ∀ (marks : List Mark) (world : World) (actions : List Action),
    good marks world = true → allFresh actions marks = true →
      harmState marks (lastWorld actions marks world) = []

/-- The guard allows each action that touches no marked path (`Model/Useful.lean`), for each world and
each policy. There is no premise. Without this law, a guard that denies each action has all proofs. -/
def AllowsTheRest : Prop :=
  ∀ (policy : List Rule) (world : World) (action : Action),
    touches (blind world) policy action = false → denies (blind world) policy action = false

/-- The guard program gives the verdict of the guard in the laws above, for each world, policy and
action. `encode` writes no content. -/
def ProgramAnswer : Prop :=
  ∀ (marks : List Mark) (world : World) (action : Action),
    answer (encode world (policyOf marks) action) = denies (blind world) (policyOf marks) action

/-- The path that has these names, then `rest`. -/
def pathOf (names : List Nat) (rest : Path) : Path :=
  names.map .name ++ rest

/-- The physical place below `here` that has these names. -/
def placeOf : List Nat → Place → Place
  | [], here => here
  | n :: t, here => placeOf t (n :: here)

/-- Each name on the way is a real folder of the world. No link is on the way. -/
def Folders : List Nat → World → Place → Prop
  | [], _, _ => True
  | n :: t, world, here => lookup world (n :: here) = .is .folder ∧ Folders t world (n :: here)

def isLink : Found → Bool
  | .is (.link _ _) => true
  | _ => false

def leadsToLink : Answer → Bool
  | .stuck => false
  | .reach _ found => isLink found

/-- Real folders on the way use no link, for each `fuel`. -/
def ThroughFolders : Prop :=
  ∀ (names : List Nat) (fuel : Nat) (rest : Path) (stay : Bool) (world : World) (here : Place),
    Folders names world here →
      walk fuel (pathOf names rest) (step world (pathOf names rest) stay here) stay world =
        walk fuel rest (step world rest stay (placeOf names here)) stay world

/-- A path with no link in it leads to its own physical place. -/
def OwnPlace : Prop :=
  ∀ (names : List Nat) (last : Nat) (found : Found) (stay : Bool) (world : World),
    Folders names world [] →
    lookup world (last :: placeOf names []) = found →
    isLink found = false →
      resolve world (pathOf names [.name last]) stay = .reach (last :: placeOf names []) found

/-- If the walk follows each link, the answer is never a link. This holds for each world, each path
and each target, also for links that lead to links. -/
def NeverALink : Prop :=
  ∀ (world : World) (path : Path), leadsToLink (resolve world path false) = false

end Laws
